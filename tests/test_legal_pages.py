"""Tests für Datenschutz, Impressum und Quellen (Issue #12).

Wie in test_frontend.py prüft pytest nur, was der Server ausliefert –
das JavaScript läuft hier nicht.
"""

from html.parser import HTMLParser
from pathlib import Path

import pytest

PROJECT_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = PROJECT_DIR / "static"

# Route → Überschrift (h1) der Seite
LEGAL_PAGES = {
    "/datenschutz": "Datenschutzerklärung",
    "/impressum": "Impressum",
    "/quellen": "Quellen und Lizenzen",
}

CDN_NAMES = ("unpkg", "cdnjs", "jsdelivr", "googleapis")

SEND_HINT = "Wir speichern nur Rasterzellen, keine Adresse und keine IP."


@pytest.fixture
def index_html(client):
    return client.get("/").get_data(as_text=True)


# --- Die drei Seiten -----------------------------------------------------------

@pytest.mark.parametrize("route, heading", LEGAL_PAGES.items())
def test_legal_page_is_served(client, route, heading):
    response = client.get(route)
    assert response.status_code == 200
    assert response.mimetype == "text/html"
    html = response.get_data(as_text=True)
    response.close()
    assert f"<h1>{heading}</h1>" in html


@pytest.mark.parametrize("route", LEGAL_PAGES)
def test_legal_page_uses_stylesheet_and_back_link(client, route):
    html = client.get(route).get_data(as_text=True)
    assert 'href="/static/css/style.css"' in html
    assert '<a href="/">Zurück zur Karte</a>' in html


@pytest.mark.parametrize("route", LEGAL_PAGES)
def test_legal_page_has_no_warnings_and_no_cdn(client, route):
    # Die ⚠️-Absätze aus dem Entwurf sind Notizen für uns, nicht für die Seite.
    html = client.get(route).get_data(as_text=True)
    assert "⚠" not in html
    for cdn in CDN_NAMES:
        assert cdn not in html


class VisibleText(HTMLParser):
    """Sammelt den sichtbaren Text einer Seite.

    handle_data bekommt nur Text zwischen Tags – Kommentare (<!-- … -->)
    gehen an handle_comment und zählen hier nicht mit.
    """

    def __init__(self):
        super().__init__()
        self.text = ""

    def handle_data(self, data):
        self.text += data


@pytest.mark.parametrize("route", LEGAL_PAGES)
def test_legal_page_has_no_placeholders(client, route):
    # Platzhalter wie [Datum] oder <LINK EINSETZEN> sind vor dem Go-live ersetzt.
    html = client.get(route).get_data(as_text=True)
    parser = VisibleText()
    parser.feed(html)
    assert "[" not in parser.text
    assert "EINSETZEN" not in parser.text
    # HTMLParser macht aus "&lt;" schon "<" – darum beides prüfen: das
    # Zeichen im sichtbaren Text und die Schreibweise im rohen HTML.
    assert "<" not in parser.text
    assert "&lt;" not in html


# Links auf der Quellenseite: Datensatz der Stadt und die Lizenztexte.
SOURCE_LINKS = [
    "https://geodatenkatalog.frankfurt.de/geonetwork/srv/api/records/0b9fba41-e091-4411-8ebc-513f9b7f560d",
    "https://creativecommons.org/licenses/by/4.0/deed.de",
    "https://www.govdata.de/dl-de/by-2-0",
    "https://github.com/Leaflet/Leaflet/blob/main/LICENSE",
]


@pytest.mark.parametrize("url", SOURCE_LINKS)
def test_sources_page_links(client, url):
    html = client.get("/quellen").get_data(as_text=True)
    assert f'href="{url}"' in html


def test_sources_page_links_cc_by_twice(client):
    # CC BY 4.0 gilt für basemap.de und für die Bundesnetzagentur.
    html = client.get("/quellen").get_data(as_text=True)
    assert html.count('href="https://creativecommons.org/licenses/by/4.0/deed.de"') == 2


def test_privacy_page_says_hash_is_not_reversible(client):
    html = client.get("/datenschutz").get_data(as_text=True)
    assert "nicht umkehrbarer Prüfwert (Hash)" in html
    assert "verschlüsselt" not in html


# --- Links von der Startseite und der Karte -------------------------------------

@pytest.mark.parametrize("route", LEGAL_PAGES)
def test_index_links_to_legal_page(index_html, route):
    assert f'href="{route}"' in index_html


@pytest.mark.parametrize("route", LEGAL_PAGES)
def test_map_attribution_links_to_legal_page(route):
    # Die Quellenangabe auf der Karte baut map.js zusammen.
    js = (STATIC_DIR / "js" / "map.js").read_text(encoding="utf-8")
    assert f'href="{route}"' in js


def test_index_has_hint_before_sending(index_html):
    assert SEND_HINT in index_html
    # Der Hinweis steht über dem Button „Antwort senden“.
    assert index_html.index(SEND_HINT) < index_html.index('id="primary-button"')


def test_index_has_comment_help_text(index_html):
    assert "Bitte keine Namen oder Adressen eintragen." in index_html


def test_map_attribution_short_form_order():
    # Am Handy zwei Zeilen: „Datenschutz · Impressum · Quellen“ und darunter
    # „© GeoBasis-DE/BKG · Stadt Frankfurt · BNetzA · Leaflet“.
    js = (STATIC_DIR / "js" / "map.js").read_text(encoding="utf-8")
    legal = js[js.index('class="attr-legal"'):js.index('class="attr-short"')]
    # Was das Handy zeigt: die Kurzform und alles nach der langen Fassung
    # (dort steht „Leaflet“, das für beide Fassungen gilt).
    start_long = js.index('class="attr-long"')
    end_long = js.index("</span>", start_long)
    end_text = js.index("`;", end_long)
    short = js[js.index('class="attr-short"'):start_long] + js[end_long:end_text]
    positions = [legal.index(word) for word in ("Datenschutz", "Impressum", "Quellen")]
    assert positions == sorted(positions)
    positions = [short.index(word) for word in ("GeoBasis-DE/BKG", "Stadt Frankfurt", "BNetzA", "Leaflet")]
    assert positions == sorted(positions)


@pytest.mark.parametrize("text", ["Datensatz im Geodatenkatalog Frankfurt", "Repository auf GitHub"])
def test_sources_page_link_texts(client, text):
    # Sprechende Linktexte statt langer URLs (lesbar, auch für Screenreader).
    html = client.get("/quellen").get_data(as_text=True)
    assert f">{text}</a>" in html
