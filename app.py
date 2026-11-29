import json
from pathlib import Path

from flask import Flask, request

import db
from db import init_db

# Absoluter Pfad, ausgehend vom Ordner dieser Datei. Ein relativer Pfad wie
# "data/grid_250m.geojson" hinge vom Arbeitsverzeichnis ab – und das ist unter
# der WSGI-Datei auf PythonAnywhere nicht der Projektordner.
PROJECT_DIR = Path(__file__).resolve().parent
GRID_PATH = PROJECT_DIR / "data" / "grid_250m.geojson"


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

# Legt die Datenbank beim Start an, falls sie fehlt (läuft beim Import,
# also auch unter der WSGI-Datei auf PythonAnywhere).
init_db()

@app.route('/')
def index():
    return "Dieses Projekt heißt: \"Partizipations-Tool\""


@app.route('/health')
def health():
    return {"status": "ok"}


@app.errorhandler(413)
def request_too_large(error):
    # Flask antwortet sonst mit einer englischen HTML-Seite.
    return {"error": "Die Anfrage ist zu groß."}, 413


@app.post("/api/responses")
def create_response():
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
                         comment, wishes)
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
