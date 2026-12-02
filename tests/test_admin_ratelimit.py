"""Tests für Rate-Limit und Admin-Schlüssel (Issue #7)."""

import pytest

import app as app_module
import db

CELL = sorted(app_module.VALID_CELLS)[0]
ADMIN_KEY = "test-admin-schluessel"


def payload(**overrides):
    data = {
        "home_cell": CELL,
        "ev_status": "owns_ev",
        "parking": "none_street",
        "wishes": [{"cell_id": CELL, "site_type": "street"}],
    }
    data.update(overrides)
    return data


def post(client, data=None, ip="203.0.113.1", admin_key=None):
    """POST /api/responses als Client mit der angegebenen IP (Header wie auf PythonAnywhere)."""
    headers = {"X-Real-IP": ip}
    if admin_key is not None:
        headers["X-Admin-Key"] = admin_key
    return client.post("/api/responses", json=data or payload(), headers=headers)


def admin_values(db_path):
    """Liste der is_admin-Werte aller gespeicherten Antworten."""
    conn = db.get_connection(db_path)
    try:
        return [row["is_admin"] for row in conn.execute("SELECT is_admin FROM responses")]
    finally:
        conn.close()


@pytest.fixture
def admin_enabled():
    app_module.app.config["ADMIN_KEY"] = ADMIN_KEY


# --- Rate-Limit -------------------------------------------------------------------

def test_rate_limit_blocks_after_20_requests(client, db_path):
    for _ in range(20):
        assert post(client).status_code == 201
    response = post(client)
    assert response.status_code == 429
    assert isinstance(response.get_json()["error"], str)
    assert len(admin_values(db_path)) == 20


def test_invalid_requests_count_towards_limit(client, db_path):
    for _ in range(20):
        assert post(client, payload(ev_status="ungueltig")).status_code == 400
    assert post(client).status_code == 429
    assert admin_values(db_path) == []


def test_clients_have_separate_limits(client):
    for _ in range(20):
        post(client, ip="203.0.113.1")
    assert post(client, ip="203.0.113.1").status_code == 429
    assert post(client, ip="203.0.113.2").status_code == 201


def test_rate_limit_key_does_not_contain_ip():
    ip = "203.0.113.77"
    with app_module.app.test_request_context(headers={"X-Real-IP": ip}):
        key = app_module.rate_limit_key()
    assert ip not in key
    assert len(key) == 64  # SHA-256 als Hex-Text


def test_rate_limit_key_is_stable_per_ip():
    with app_module.app.test_request_context(headers={"X-Real-IP": "203.0.113.5"}):
        first = app_module.rate_limit_key()
    with app_module.app.test_request_context(headers={"X-Real-IP": "203.0.113.5"}):
        second = app_module.rate_limit_key()
    assert first == second


# --- read_admin_key ------------------------------------------------------------------

@pytest.mark.parametrize("environ", [{}, {"ADMIN_KEY": ""}, {"ADMIN_KEY": "   "}])
def test_read_admin_key_missing_or_empty(environ):
    assert app_module.read_admin_key(environ) is None


def test_read_admin_key_returns_value():
    assert app_module.read_admin_key({"ADMIN_KEY": "abc"}) == "abc"


# --- Admin-Weg -----------------------------------------------------------------------

def test_without_header_response_is_normal(client, db_path, admin_enabled):
    assert post(client).status_code == 201
    assert admin_values(db_path) == [0]


def test_admin_response_is_marked(client, db_path, admin_enabled):
    assert post(client, admin_key=ADMIN_KEY).status_code == 201
    assert admin_values(db_path) == [1]


def test_admin_bypasses_rate_limit(client, db_path, admin_enabled):
    for _ in range(25):
        assert post(client, admin_key=ADMIN_KEY).status_code == 201
    assert admin_values(db_path) == [1] * 25


def test_admin_requests_do_not_use_up_normal_limit(client, admin_enabled):
    for _ in range(25):
        post(client, admin_key=ADMIN_KEY)
    assert post(client).status_code == 201


def test_admin_responses_not_in_cells(client, admin_enabled):
    for _ in range(3):
        post(client, admin_key=ADMIN_KEY)
    assert client.get("/api/cells").get_json()["features"] == []


def test_wrong_admin_key(client, db_path, admin_enabled):
    response = post(client, admin_key="falsch")
    assert response.status_code == 403
    assert isinstance(response.get_json()["error"], str)
    assert admin_values(db_path) == []


@pytest.mark.parametrize("configured", [None, ""])
@pytest.mark.parametrize("sent", ["", "irgendwas", ADMIN_KEY])
def test_admin_disabled_without_key(client, db_path, configured, sent):
    # Ohne gesetzten ADMIN_KEY gibt es keinen Admin-Weg – auch ein leerer
    # Header darf nicht zu einem Treffer "" == "" führen.
    app_module.app.config["ADMIN_KEY"] = configured
    assert post(client, admin_key=sent).status_code == 403
    assert admin_values(db_path) == []
