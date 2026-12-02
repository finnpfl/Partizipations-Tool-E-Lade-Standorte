"""Tests für die Kartenseite und die Geodaten-Route (Issue #9)."""

import json
from pathlib import Path

import pytest

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_FILES = ["area_boundary.geojson", "grid_250m.geojson", "stations.geojson"]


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


def test_index_uses_no_cdn(client):
    # Datenschutz: Leaflet kommt vom eigenen Server, nicht von einem CDN.
    html = client.get("/").get_data(as_text=True)
    for cdn in ("unpkg", "cdnjs", "jsdelivr"):
        assert cdn not in html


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
