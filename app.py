import hashlib
import hmac
import json
import os
import secrets
from pathlib import Path

from flask import Flask, abort, request, send_from_directory
from flask_limiter import Limiter

import db
from db import init_db

# Absoluter Pfad, ausgehend vom Ordner dieser Datei. Ein relativer Pfad wie
# "data/grid_250m.geojson" hinge vom Arbeitsverzeichnis ab – und das ist unter
# der WSGI-Datei auf PythonAnywhere nicht der Projektordner.
PROJECT_DIR = Path(__file__).resolve().parent
DATA_DIR = PROJECT_DIR / "data"
GRID_PATH = DATA_DIR / "grid_250m.geojson"
# Nur diese Dateien aus data/ sind öffentlich (Allowlist). Alles andere dort,
# z. B. data/raw/, bleibt unerreichbar.
PUBLIC_DATA_FILES = {"area_boundary.geojson", "grid_250m.geojson", "stations.geojson"}


def load_grid(path=GRID_PATH):
    """Liest das 250-m-Raster und gibt ein dict cell_id → GeoJSON-Feature zurück."""
    with open(path, encoding="utf-8") as f:
        geojson = json.load(f)
    return {feature["properties"]["cell_id"]: feature for feature in geojson["features"]}


# Einmal beim Start laden, nicht bei jeder Anfrage.
GRID_FEATURES = load_grid()
# Ein set prüft "x in VALID_CELLS" in konstanter Zeit, egal wie viele Zellen
# es gibt – eine Liste müsste jedes Element einzeln vergleichen.
VALID_CELLS = set(GRID_FEATURES)

MAX_WISHES = 3
MAX_COMMENT_LENGTH = 280
# Datenschutz: Zellen mit weniger Antworten werden öffentlich nicht ausgewiesen.
MIN_RESPONSES = 3

# Fehlermeldungen für fehlende Pflichtfelder. Das Frontend zeigt sie direkt an.
REQUIRED_FIELDS = {
    "home_cell": "Bitte wählen Sie die Zelle, in der Sie wohnen.",
    "ev_status": "Bitte geben Sie an, ob Sie ein E-Auto haben oder planen.",
    "parking": "Bitte geben Sie an, wo Sie parken.",
    "wishes": "Bitte wählen Sie mindestens einen Wunschstandort.",
}


def is_valid_cell(value):
    """True, wenn value eine Zellen-ID aus dem Raster ist."""
    # Erst den Typ prüfen: "in" auf einem set wirft bei einer Liste einen
    # TypeError (Listen sind nicht hashbar).
    return isinstance(value, str) and value in VALID_CELLS


def validate_response(data):
    """Prüft eine Antwort. Gibt None zurück oder die erste Fehlermeldung."""
    if not isinstance(data, dict):
        return "Die Anfrage enthält keine gültigen Daten."

    # Pflichtfelder: fehlend, None, "" und [] gelten alle als "nicht angegeben".
    for field, message in REQUIRED_FIELDS.items():
        if data.get(field) in (None, "", []):
            return message

    if not is_valid_cell(data["home_cell"]):
        return "Die Wohnzelle liegt nicht im Pilotgebiet Sossenheim."
    if data["ev_status"] not in db.EV_STATUS:
        return "Ungültige Angabe zum E-Auto."
    if data["parking"] not in db.PARKING:
        return "Ungültige Angabe zum Stellplatz."

    comment = data.get("comment")
    if comment is not None:
        if not isinstance(comment, str):
            return "Der Kommentar muss ein Text sein."
        if len(comment) > MAX_COMMENT_LENGTH:
            return f"Der Kommentar darf höchstens {MAX_COMMENT_LENGTH} Zeichen lang sein."

    wishes = data["wishes"]
    if not isinstance(wishes, list):
        return "Die Wunschstandorte enthalten keine gültigen Daten."
    if len(wishes) > MAX_WISHES:
        return f"Bitte wählen Sie höchstens {MAX_WISHES} Wunschstandorte."

    seen_cells = set()
    for wish in wishes:
        if not isinstance(wish, dict):
            return "Die Wunschstandorte enthalten keine gültigen Daten."
        if not is_valid_cell(wish.get("cell_id")):
            return "Ein Wunschstandort liegt nicht im Pilotgebiet Sossenheim."
        if wish.get("site_type") not in db.SITE_TYPES:
            return "Bitte wählen Sie für jeden Wunschstandort einen gültigen Standorttyp."
        if wish["cell_id"] in seen_cells:
            return "Jede Zelle kann nur einmal als Wunschstandort gewählt werden."
        seen_cells.add(wish["cell_id"])

    return None

app = Flask(__name__)
# Die Endpunkte lesen den DB-Pfad aus der Konfiguration, damit die Tests eine
# eigene Datenbank unterschieben können.
app.config["DB_PATH"] = db.DB_PATH
# Anfragen über 16 KiB lehnt Flask mit 413 ab (eine gültige Antwort hat < 1 KiB).
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024


# --- Admin-Schlüssel (Issue #7) ---------------------------------------------

ADMIN_HEADER = "X-Admin-Key"


def read_admin_key(environ):
    """Liest ADMIN_KEY aus den Umgebungsvariablen; fehlt er oder ist er leer → None.

    Es gibt bewusst keinen Standardwert: Ohne gesetzten Schlüssel ist der
    Admin-Weg komplett abgeschaltet.
    """
    value = environ.get("ADMIN_KEY", "").strip()
    return value or None


app.config["ADMIN_KEY"] = read_admin_key(os.environ)


def admin_key_status():
    """Prüft den Header X-Admin-Key: "none" (kein Header), "valid" oder "invalid"."""
    sent = request.headers.get(ADMIN_HEADER)
    if sent is None:
        return "none"
    configured = app.config["ADMIN_KEY"]
    if not configured:
        return "invalid"  # Admin-Weg deaktiviert
    # compare_digest braucht immer gleich lang, egal an welcher Stelle sich
    # die Werte unterscheiden. Bei "==" könnte man an der Antwortzeit ablesen,
    # wie viele Zeichen schon stimmen (Timing-Angriff).
    if hmac.compare_digest(sent.encode(), configured.encode()):
        return "valid"
    return "invalid"


def is_admin_request():
    return admin_key_status() == "valid"


# --- Rate-Limit (Issue #7) ---------------------------------------------------

# 20 statt 10 pro Stunde: Mobilfunk-IPs werden oft von vielen Nutzer:innen
# geteilt (Carrier-Grade NAT), und fehlerhafte Versuche zählen mit.
RATE_LIMIT = "20 per hour"

# Zufälliger Schlüssel, neu bei jedem Start und nirgends gespeichert.
_RATE_LIMIT_SALT = secrets.token_bytes(32)


def rate_limit_key():
    """Kennung des Clients für das Rate-Limit – ein Hash, nie die IP selbst."""
    # Auf PythonAnywhere steht die echte Client-IP im Header X-Real-IP, den
    # der Load-Balancer setzt; remote_addr wäre dort der Load-Balancer selbst.
    ip = request.headers.get("X-Real-IP") or request.remote_addr or ""
    # Datenschutz: Statt der IP merkt sich der Zähler nur einen Hash. Ohne
    # den Salt (der nur im Arbeitsspeicher liegt) lässt er sich nicht auf
    # die IP zurückführen – auch nicht im Log von Flask-Limiter.
    return hmac.new(_RATE_LIMIT_SALT, ip.encode(), hashlib.sha256).hexdigest()


# Zähler nur im Arbeitsspeicher ("memory://"), nie in der Datenbank. Er geht
# bei jedem Reload verloren, und mehrere Prozesse hätten je einen eigenen
# Zähler. Auf PythonAnywhere (Free-Tier) läuft nur ein Web-Worker – das passt.
limiter = Limiter(key_func=rate_limit_key, app=app, storage_uri="memory://")

# Legt die Datenbank beim Start an, falls sie fehlt (läuft beim Import,
# also auch unter der WSGI-Datei auf PythonAnywhere).
init_db()

@app.route('/')
def index():
    """Startseite: die Karte aus static/index.html."""
    return app.send_static_file("index.html")


@app.get("/datenschutz")
def privacy():
    """Datenschutzerklärung (Issue #12)."""
    return app.send_static_file("datenschutz.html")


@app.get("/impressum")
def imprint():
    """Impressum mit Anschrift und Hinweis auf das Hochschulprojekt."""
    return app.send_static_file("impressum.html")


@app.get("/quellen")
def sources():
    """Quellen und Lizenzen der Daten und der Kartenbibliothek."""
    return app.send_static_file("quellen.html")


@app.route('/health')
def health():
    return {"status": "ok"}


@app.get("/data/<filename>")
def data_file(filename):
    """Liefert eine der drei Geodaten-Dateien für die Karte aus."""
    # Allowlist statt Pfadprüfung: Nur Namen aus PUBLIC_DATA_FILES sind
    # erlaubt, alles andere (auch Tricks wie "../app.py") ergibt 404.
    if filename not in PUBLIC_DATA_FILES:
        abort(404)
    return send_from_directory(DATA_DIR, filename, mimetype="application/geo+json")


@app.errorhandler(413)
def request_too_large(error):
    # Flask antwortet sonst mit einer englischen HTML-Seite.
    return {"error": "Die Anfrage ist zu groß."}, 413


@app.errorhandler(429)
def too_many_requests(error):
    return {"error": "Zu viele Anfragen. Bitte versuchen Sie es später erneut."}, 429


@app.post("/api/responses")
# Admin-Anfragen mit korrektem Schlüssel sind vom Limit ausgenommen. Alle
# anderen zählen – auch fehlerhafte und solche mit falschem Schlüssel.
@limiter.limit(RATE_LIMIT, exempt_when=is_admin_request)
def create_response():
    admin_status = admin_key_status()
    if admin_status == "invalid":
        # Nichts speichern: Ein Tippfehler im Schlüssel soll nicht als echte
        # Antwort in den Daten landen.
        return {"error": "Ungültiger Admin-Schlüssel."}, 403

    # silent=True: Bei kaputtem JSON None statt Fehlerseite – validate_response
    # liefert dann die passende Meldung.
    data = request.get_json(silent=True)
    error = validate_response(data)
    if error:
        return {"error": error}, 400

    # Leerer Kommentar (oder nur Leerzeichen) wird als NULL gespeichert.
    comment = (data.get("comment") or "").strip() or None
    # Nur die geprüften Felder weitergeben – alles andere im JSON (z. B.
    # "is_admin") wird ignoriert.
    wishes = [{"cell_id": w["cell_id"], "site_type": w["site_type"]} for w in data["wishes"]]

    conn = db.get_connection(app.config["DB_PATH"])
    try:
        db.save_response(conn, data["home_cell"], data["ev_status"], data["parking"],
                         comment, wishes, is_admin=(admin_status == "valid"))
    finally:
        conn.close()

    return {"message": "Vielen Dank! Ihre Antwort wurde gespeichert."}, 201


@app.get("/api/cells")
def get_cells():
    """Anzahl der Wünsche je Rasterzelle als GeoJSON (öffentlich)."""
    conn = db.get_connection(app.config["DB_PATH"])
    try:
        # JOIN mit responses, um Admin-Antworten herauszufiltern. HAVING filtert
        # NACH dem Gruppieren: nur Zellen mit mindestens MIN_RESPONSES
        # verschiedenen Antworten. Kommentar und Wohnzelle werden nicht gelesen.
        rows = conn.execute(
            """
            SELECT w.cell_id, COUNT(*) AS wish_count
            FROM wishes w
            JOIN responses r ON r.id = w.response_id
            WHERE r.is_admin = 0
            GROUP BY w.cell_id
            HAVING COUNT(DISTINCT w.response_id) >= ?
            ORDER BY w.cell_id
            """,
            (MIN_RESPONSES,),
        ).fetchall()
    finally:
        conn.close()

    features = [
        {
            "type": "Feature",
            "properties": {"cell_id": row["cell_id"], "wish_count": row["wish_count"]},
            "geometry": GRID_FEATURES[row["cell_id"]]["geometry"],
        }
        for row in rows
        # Nur Zellen, die es im Raster (noch) gibt – z. B. nach neuen Rohdaten.
        if row["cell_id"] in GRID_FEATURES
    ]
    return {"type": "FeatureCollection", "features": features}
