"""Tests für die API (Issue #6, Testfälle aus #8) mit dem Flask-Test-Client."""

import importlib

import pytest

import app as app_module  # das Modul app.py; das Flask-Objekt ist app_module.app
import db

EXAMPLE_CELL = "CRS3035RES250mN3000500E4217250"  # Beispielzelle aus grid_250m.geojson


@pytest.fixture
def db_path(tmp_path):
    """Pfad zu einer frischen, leeren Test-Datenbank für jeden einzelnen Test."""
    path = tmp_path / "api.db"
    db.init_db(path)
    return path


@pytest.fixture
def client(db_path):
    """Test-Client, der in die Test-Datenbank schreibt statt in partizipation.db.

    Über app_module.app (nicht per `from app import app`), damit der Test mit
    importlib.reload unten kein veraltetes Flask-Objekt hinterlässt.
    """
    flask_app = app_module.app
    flask_app.config["TESTING"] = True
    flask_app.config["DB_PATH"] = db_path
    return flask_app.test_client()


# --- Raster und Konfiguration -------------------------------------------------

def test_grid_is_loaded():
    assert len(app_module.VALID_CELLS) == 125
    assert EXAMPLE_CELL in app_module.VALID_CELLS
    assert isinstance(app_module.VALID_CELLS, set)


def test_app_loads_from_other_working_directory(tmp_path, monkeypatch):
    # Simuliert PythonAnywhere: Die WSGI-Datei startet nicht im Projektordner.
    monkeypatch.chdir(tmp_path)
    importlib.reload(app_module)
    assert app_module.GRID_PATH.is_absolute()
    assert len(app_module.VALID_CELLS) == 125


def test_max_content_length_is_set():
    assert app_module.app.config["MAX_CONTENT_LENGTH"] == 16 * 1024


# --- Hilfsfunktionen -----------------------------------------------------------

# Vier verschiedene gültige Zellen aus dem Raster (sortiert, damit stabil).
CELLS = sorted(app_module.VALID_CELLS)[:4]


def valid_payload(**overrides):
    """Eine gültige Antwort mit einem Wunsch; Felder lassen sich überschreiben."""
    payload = {
        "home_cell": CELLS[0],
        "ev_status": "owns_ev",
        "parking": "none_street",
        "comment": "Bitte mehr Ladesäulen!",
        "wishes": [{"cell_id": CELLS[0], "site_type": "street"}],
    }
    payload.update(overrides)
    return payload


def wishes_for(cells, site_type="street"):
    return [{"cell_id": cell, "site_type": site_type} for cell in cells]


def count_rows(db_path, table):
    conn = db.get_connection(db_path)
    try:
        return conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    finally:
        conn.close()


def assert_bad_request(response, db_path):
    """400 mit deutscher Fehlermeldung, und nichts wurde gespeichert."""
    assert response.status_code == 400
    assert isinstance(response.get_json()["error"], str)
    assert count_rows(db_path, "responses") == 0
    assert count_rows(db_path, "wishes") == 0


# --- POST /api/responses: gültige Antworten ------------------------------------

@pytest.mark.parametrize("n", [1, 2, 3])
def test_valid_response_is_saved(client, db_path, n):
    response = client.post("/api/responses", json=valid_payload(wishes=wishes_for(CELLS[:n])))
    assert response.status_code == 201
    assert count_rows(db_path, "responses") == 1
    assert count_rows(db_path, "wishes") == n


def test_success_message_has_no_internal_fields(client):
    response = client.post("/api/responses", json=valid_payload())
    assert set(response.get_json()) == {"message"}


def test_comment_is_optional(client, db_path):
    payload = valid_payload()
    del payload["comment"]
    assert client.post("/api/responses", json=payload).status_code == 201


def test_empty_comment_is_stored_as_null(client, db_path):
    client.post("/api/responses", json=valid_payload(comment="   "))
    conn = db.get_connection(db_path)
    row = conn.execute("SELECT comment FROM responses").fetchone()
    conn.close()
    assert row["comment"] is None


def test_comment_with_280_characters_is_ok(client):
    response = client.post("/api/responses", json=valid_payload(comment="a" * 280))
    assert response.status_code == 201


def test_is_admin_in_body_is_ignored(client, db_path):
    client.post("/api/responses", json=valid_payload(is_admin=1))
    conn = db.get_connection(db_path)
    row = conn.execute("SELECT is_admin FROM responses").fetchone()
    conn.close()
    assert row["is_admin"] == 0


# --- POST /api/responses: ungültige Antworten → 400 -----------------------------

@pytest.mark.parametrize("field", ["home_cell", "ev_status", "parking", "wishes"])
def test_missing_required_field(client, db_path, field):
    payload = valid_payload()
    del payload[field]
    assert_bad_request(client.post("/api/responses", json=payload), db_path)


@pytest.mark.parametrize("field", ["ev_status", "parking"])
def test_invalid_value(client, db_path, field):
    response = client.post("/api/responses", json=valid_payload(**{field: "ungueltig"}))
    assert_bad_request(response, db_path)


def test_invalid_site_type(client, db_path):
    response = client.post("/api/responses", json=valid_payload(wishes=wishes_for(CELLS[:1], "ungueltig")))
    assert_bad_request(response, db_path)


def test_comment_too_long(client, db_path):
    response = client.post("/api/responses", json=valid_payload(comment="a" * 281))
    assert_bad_request(response, db_path)


def test_no_wishes(client, db_path):
    assert_bad_request(client.post("/api/responses", json=valid_payload(wishes=[])), db_path)


def test_four_wishes(client, db_path):
    response = client.post("/api/responses", json=valid_payload(wishes=wishes_for(CELLS[:4])))
    assert_bad_request(response, db_path)


def test_duplicate_wish_cell(client, db_path):
    response = client.post("/api/responses", json=valid_payload(wishes=wishes_for([CELLS[0], CELLS[0]])))
    assert_bad_request(response, db_path)


def test_home_cell_outside_grid(client, db_path):
    response = client.post("/api/responses", json=valid_payload(home_cell="CRS3035RES250mN0E0"))
    assert_bad_request(response, db_path)


def test_wish_cell_outside_grid(client, db_path):
    response = client.post("/api/responses", json=valid_payload(wishes=wishes_for(["CRS3035RES250mN0E0"])))
    assert_bad_request(response, db_path)


@pytest.mark.parametrize("payload", [
    {"home_cell": ["keine", "Zeichenkette"]},  # Liste statt String
    {"wishes": "street"},                      # String statt Liste
    {"wishes": ["street"]},                    # Wunsch ist kein Objekt
    {"comment": 42},                           # Zahl statt Text
])
def test_wrong_types(client, db_path, payload):
    assert_bad_request(client.post("/api/responses", json=valid_payload(**payload)), db_path)


def test_body_is_not_json(client, db_path):
    response = client.post("/api/responses", data="kein json", content_type="application/json")
    assert_bad_request(response, db_path)


def test_body_is_json_list(client, db_path):
    assert_bad_request(client.post("/api/responses", json=[valid_payload()]), db_path)


def test_request_too_large(client, db_path):
    response = client.post("/api/responses", json=valid_payload(extra="x" * 20_000))
    assert response.status_code == 413
    assert isinstance(response.get_json()["error"], str)
    assert count_rows(db_path, "responses") == 0


# --- GET /api/cells -------------------------------------------------------------

def post_responses(client, n, cell=CELLS[0], comment="Geheimer Kommentar"):
    """Schickt n gültige Antworten mit je einem Wunsch für dieselbe Zelle."""
    for _ in range(n):
        payload = valid_payload(comment=comment, wishes=wishes_for([cell]))
        assert client.post("/api/responses", json=payload).status_code == 201


def insert_admin_response(db_path, cell=CELLS[0]):
    """Admin-Antwort direkt per SQL – den Admin-Weg über die API baut erst #7."""
    conn = db.get_connection(db_path)
    with conn:
        cursor = conn.execute(
            "INSERT INTO responses (home_cell, ev_status, parking, is_admin) "
            "VALUES (?, 'owns_ev', 'none_street', 1)",
            (cell,),
        )
        conn.execute(
            "INSERT INTO wishes (response_id, cell_id, site_type) VALUES (?, ?, 'street')",
            (cursor.lastrowid, cell),
        )
    conn.close()


def cell_ids(geojson):
    return [feature["properties"]["cell_id"] for feature in geojson["features"]]


def test_cells_empty_database(client):
    response = client.get("/api/cells")
    assert response.status_code == 200
    assert response.get_json() == {"type": "FeatureCollection", "features": []}


def test_cell_with_three_responses_is_shown(client):
    post_responses(client, 3)
    geojson = client.get("/api/cells").get_json()
    assert geojson["type"] == "FeatureCollection"
    assert len(geojson["features"]) == 1
    feature = geojson["features"][0]
    assert feature["type"] == "Feature"
    assert feature["properties"] == {"cell_id": CELLS[0], "wish_count": 3}
    assert feature["geometry"] == app_module.GRID_FEATURES[CELLS[0]]["geometry"]


def test_cell_with_two_responses_is_hidden(client):
    post_responses(client, 2)
    assert cell_ids(client.get("/api/cells").get_json()) == []


def test_admin_response_is_not_counted(client, db_path):
    # 2 normale + 1 Admin-Antwort: zusammen 3, aber ohne Admin nur 2 → verborgen.
    post_responses(client, 2)
    insert_admin_response(db_path)
    assert cell_ids(client.get("/api/cells").get_json()) == []


def test_admin_response_does_not_change_wish_count(client, db_path):
    post_responses(client, 3)
    insert_admin_response(db_path)
    feature = client.get("/api/cells").get_json()["features"][0]
    assert feature["properties"]["wish_count"] == 3


def test_only_cells_with_enough_responses_are_shown(client):
    post_responses(client, 3, cell=CELLS[0])
    post_responses(client, 1, cell=CELLS[1])
    assert cell_ids(client.get("/api/cells").get_json()) == [CELLS[0]]


def test_comment_is_never_published(client):
    post_responses(client, 3, comment="Geheimer Kommentar")
    body = client.get("/api/cells").get_data(as_text=True)
    assert "Geheimer Kommentar" not in body
    assert "comment" not in body
