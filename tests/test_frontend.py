"""Tests für die Kartenseite und die Geodaten-Route (Issue #9) sowie das
Formular (Issue #10) und die Sperre „eine Antwort pro Browser“ (Issue #11).

Das JavaScript selbst läuft hier nicht – pytest prüft nur, was der Server
ausliefert: welche Ansichten, Felder und Texte in der Seite stehen.
"""

import json
from html.parser import HTMLParser
from pathlib import Path

import pytest

import db

PROJECT_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = PROJECT_DIR / "static"
DATA_FILES = ["area_boundary.geojson", "grid_250m.geojson", "stations.geojson"]

# Eigene Skripte (ohne static/vendor/), in der Reihenfolge der Einbindung.
OWN_SCRIPTS = ["state.js", "map.js", "survey.js"]

# Ansicht (data-view) → Überschrift, Texte aus docs/design.md, „Ablauf“.
VIEWS = {
    "start": "Wo fehlt Ihnen eine Ladesäule?",
    "home": "Wo wohnen Sie?",
    "car": "Ihr Auto und Ihr Stellplatz",
    "wishes": "Wo fehlt Ihnen eine Ladesäule?",
    "thanks": "Danke für Ihre Antwort",
    "done-before": "Sie haben schon teilgenommen",
}

CDN_NAMES = ("unpkg", "cdnjs", "jsdelivr", "googleapis")


class PageParser(HTMLParser):
    """Sammelt aus dem HTML die Ansichten, ihre Überschriften und die Formularwerte.

    HTMLParser ruft handle_starttag/handle_data/handle_endtag nacheinander
    für jedes Stück der Seite auf. attrs kommt als Liste von Paaren, darum
    jeweils dict(attrs).
    """

    def __init__(self):
        super().__init__()
        self.views = {}           # data-view → {"heading": Text, "tabindex": Wert}
        self.radio_values = {}    # name → [value, …]
        self.select_options = {}  # name → [(value, Text), …]
        self._current_view = None
        self._in_h2 = False
        self._current_select = None
        self._current_option = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "data-view" in attrs:
            self._current_view = attrs["data-view"]
            self.views[self._current_view] = {"heading": "", "tabindex": None}
        elif tag == "h2" and self._current_view:
            self._in_h2 = True
            self.views[self._current_view]["tabindex"] = attrs.get("tabindex")
        elif tag == "input" and attrs.get("type") == "radio":
            self.radio_values.setdefault(attrs.get("name"), []).append(attrs.get("value"))
        elif tag == "select":
            self._current_select = attrs.get("name")
            self.select_options.setdefault(self._current_select, [])
        elif tag == "option" and self._current_select:
            self._current_option = [attrs.get("value"), ""]

    def handle_data(self, data):
        if self._in_h2:
            self.views[self._current_view]["heading"] += data
        if self._current_option is not None:
            self._current_option[1] += data

    def handle_endtag(self, tag):
        if tag == "h2":
            self._in_h2 = False
        elif tag == "option" and self._current_option is not None:
            value, text = self._current_option
            self.select_options[self._current_select].append((value, text.strip()))
            self._current_option = None
        elif tag == "select":
            self._current_select = None


@pytest.fixture
def html(client):
    return client.get("/").get_data(as_text=True)


@pytest.fixture
def page(html):
    parser = PageParser()
    parser.feed(html)
    return parser


def read_static(*parts):
    return (STATIC_DIR.joinpath(*parts)).read_text(encoding="utf-8")


# --- Startseite -----------------------------------------------------------------

def test_index_serves_map_page(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.mimetype == "text/html"
    html = response.get_data(as_text=True)
    assert 'id="map"' in html
    assert "/static/vendor/leaflet/leaflet.js" in html
    assert "viewport-fit=cover" in html


def test_index_sets_theme_color(client):
    # Färbt die Browserleiste passend zur Karte ein.
    html = client.get("/").get_data(as_text=True)
    assert '<meta name="theme-color"' in html


def test_map_uses_basemap_de(client):
    # Hintergrundkarte: basemap.de Web Raster Grau (BKG) statt OpenStreetMap.
    response = client.get("/static/js/map.js")
    js = response.get_data(as_text=True)
    response.close()
    assert "sgx.geodatenzentrum.de/wmts_basemapde/tile/1.0.0/de_basemapde_web_raster_grau" in js
    assert "tile.openstreetmap.org" not in js
    assert "GeoBasis-DE" in js


def test_index_uses_no_cdn(html):
    # Datenschutz: Leaflet kommt vom eigenen Server, nicht von einem CDN.
    for cdn in CDN_NAMES:
        assert cdn not in html
    # Kein Skript von einem fremden Server.
    assert '<script src="http' not in html


@pytest.mark.parametrize("path", [("css", "style.css")] + [("js", name) for name in OWN_SCRIPTS])
def test_own_files_use_no_cdn(path):
    text = read_static(*path)
    for cdn in CDN_NAMES:
        assert cdn not in text


def test_leaflet_is_served_locally(client):
    response = client.get("/static/vendor/leaflet/leaflet.js")
    assert response.status_code == 200
    response.close()
    # Die Lizenz muss mit ausgeliefert werden (BSD-2-Clause).
    assert (PROJECT_DIR / "static" / "vendor" / "leaflet" / "LICENSE").is_file()


def test_health_unchanged(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


# --- Geodaten-Route -------------------------------------------------------------

@pytest.mark.parametrize("filename", DATA_FILES)
def test_data_route_returns_geojson(client, filename):
    response = client.get(f"/data/{filename}")
    assert response.status_code == 200
    assert response.mimetype == "application/geo+json"
    geojson = json.loads(response.get_data(as_text=True))
    response.close()
    assert geojson["type"] == "FeatureCollection"
    assert len(geojson["features"]) >= 1


@pytest.mark.parametrize("filename", [
    "partizipation.db",
    "grid_250m.json",
    "raw",
    "..%2Fapp.py",
    "app.py",
])
def test_data_route_rejects_other_files(client, filename):
    assert client.get(f"/data/{filename}").status_code == 404


# --- Formular: Ansichten (Issue #10/#11) ---------------------------------------

def test_page_contains_all_views(page):
    assert set(page.views) == set(VIEWS)


@pytest.mark.parametrize("view, heading", VIEWS.items())
def test_view_heading(page, view, heading):
    assert page.views[view]["heading"].strip() == heading


@pytest.mark.parametrize("view", VIEWS)
def test_view_heading_is_focusable(page, view):
    # tabindex="-1": per JavaScript fokussierbar (Screenreader sagt den
    # neuen Schritt an), aber nicht mit der Tab-Taste erreichbar.
    assert page.views[view]["tabindex"] == "-1"


@pytest.mark.parametrize("script", OWN_SCRIPTS)
def test_scripts_are_included_and_served(client, html, script):
    assert f'src="/static/js/{script}"' in html
    response = client.get(f"/static/js/{script}")
    assert response.status_code == 200
    response.close()


def test_scripts_in_right_order(html):
    # state.js muss vor map.js und survey.js laufen, weil beide den Zustand lesen.
    positions = [html.index(f"/static/js/{script}") for script in OWN_SCRIPTS]
    assert positions == sorted(positions)


# --- Formular: Werte stimmen mit db.py überein ---------------------------------
# Die Werte gehen 1:1 an die API und in den Export – ein Tippfehler im HTML
# würde erst beim Senden als 400 auffallen.

def test_ev_status_values_match_db(page):
    assert sorted(page.radio_values["ev_status"]) == sorted(db.EV_STATUS)


def test_parking_values_match_db(page):
    assert sorted(page.radio_values["parking"]) == sorted(db.PARKING)


def test_site_type_values_match_db(page):
    options = page.select_options["site_type"]
    values = [value for value, _text in options if value]
    assert sorted(values) == sorted(db.SITE_TYPES)


def test_site_type_has_no_preselection(page):
    # Erste Option leer: Wer nichts wählt, kann nicht senden.
    assert page.select_options["site_type"][0] == ("", "Bitte wählen")


# --- Formular: Pflichttexte ----------------------------------------------------

@pytest.mark.parametrize("text", [
    "250-m-Quadrat",                          # Datenschutz in Schritt 1
    "keine Adresse",
    "Bitte keine persönlichen Angaben",       # Kommentar
    "280",                                    # Zeichengrenze
    "Pro Browser nehmen wir eine Antwort an", # Begründung der Sperre (#11)
    "Aus diesem Browser ist keine zweite Antwort möglich.",
    "Liste öffnen",                           # Standorttypen bei kleinem Sheet
])
def test_page_contains_text(html, text):
    assert text in html


# --- #11: Sperre und Admin-Weg -------------------------------------------------

def test_admin_form_uses_password_field(html):
    assert 'type="password"' in html
    assert "Admin-Schlüssel" in html
    assert "Testmodus starten" in html


@pytest.mark.parametrize("script", OWN_SCRIPTS)
def test_scripts_use_no_cookies_and_no_prompt(script):
    # Merkmarke nur in localStorage, nie als Cookie; Admin-Schlüssel über das
    # Passwortfeld, nicht über prompt().
    text = read_static("js", script)
    assert "document.cookie" not in text
    assert "prompt(" not in text
