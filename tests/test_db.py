import re
import sqlite3
from pathlib import Path

import pytest

import db

PROJECT_DIR = Path(__file__).resolve().parent.parent
CELL = "CRS3035RES250mN3000500E4217250"  # Beispielzelle aus grid_250m.geojson


@pytest.fixture
def conn(tmp_path):
    """Frische, leere Test-Datenbank für jeden einzelnen Test."""
    path = tmp_path / "test.db"
    db.init_db(path)
    connection = db.get_connection(path)
    yield connection
    connection.close()


def insert_response(conn, **overrides):
    """Fügt eine gültige Antwort ein; einzelne Felder lassen sich überschreiben."""
    values = {
        "home_cell": CELL,
        "ev_status": "owns_ev",
        "parking": "none_street",
        "comment": None,
    }
    values.update(overrides)
    columns = ", ".join(values)
    placeholders = ", ".join("?" for _ in values)
    cursor = conn.execute(
        f"INSERT INTO responses ({columns}) VALUES ({placeholders})",
        tuple(values.values()),
    )
    return cursor.lastrowid


def insert_wish(conn, response_id, site_type="street", cell_id=CELL):
    conn.execute(
        "INSERT INTO wishes (response_id, cell_id, site_type) VALUES (?, ?, ?)",
        (response_id, cell_id, site_type),
    )


def column_names(conn, table):
    return [row["name"] for row in conn.execute(f"PRAGMA table_info({table})")]


# --- Aufbau der Tabellen ---------------------------------------------------

def test_tables_have_expected_columns(conn):
    assert column_names(conn, "responses") == [
        "id", "created_at", "home_cell", "ev_status", "parking", "comment", "is_admin",
    ]
    assert column_names(conn, "wishes") == ["id", "response_id", "cell_id", "site_type"]


def test_no_personal_data_columns(conn):
    forbidden = {"lat", "lon", "lng", "latitude", "longitude", "x", "y",
                 "ip", "ip_address", "user_agent", "user_id"}
    for table in ("responses", "wishes"):
        assert forbidden.isdisjoint(column_names(conn, table))


def test_init_db_creates_file_and_is_idempotent(tmp_path):
    path = tmp_path / "neu.db"
    assert not path.exists()
    db.init_db(path)
    db.init_db(path)  # zweiter Aufruf darf keinen Fehler werfen
    assert path.exists()


# --- Fremdschlüssel --------------------------------------------------------

def test_foreign_keys_are_enabled(conn):
    assert conn.execute("PRAGMA foreign_keys").fetchone()[0] == 1


def test_wish_without_response_is_rejected(conn):
    with pytest.raises(sqlite3.IntegrityError):
        insert_wish(conn, response_id=999)


def test_valid_wish_is_saved(conn):
    response_id = insert_response(conn)
    insert_wish(conn, response_id)
    assert conn.execute("SELECT COUNT(*) FROM wishes").fetchone()[0] == 1


# --- Erlaubte Werte (CHECK) ------------------------------------------------

@pytest.mark.parametrize("value", db.EV_STATUS)
def test_valid_ev_status(conn, value):
    insert_response(conn, ev_status=value)


@pytest.mark.parametrize("value", db.PARKING)
def test_valid_parking(conn, value):
    insert_response(conn, parking=value)


@pytest.mark.parametrize("value", db.SITE_TYPES)
def test_valid_site_type(conn, value):
    insert_wish(conn, insert_response(conn), site_type=value)


@pytest.mark.parametrize("field", ["ev_status", "parking"])
def test_invalid_response_values_are_rejected(conn, field):
    with pytest.raises(sqlite3.IntegrityError):
        insert_response(conn, **{field: "ungueltig"})


def test_invalid_site_type_is_rejected(conn):
    response_id = insert_response(conn)
    with pytest.raises(sqlite3.IntegrityError):
        insert_wish(conn, response_id, site_type="ungueltig")


def test_constants_match_issue():
    assert db.EV_STATUS == ("owns_ev", "planned_3m", "planned_6m", "planned_12m", "not_planned")
    assert db.PARKING == ("own_with_charging", "own_without_charging", "none_street")
    assert db.SITE_TYPES == ("street", "retail_parking", "garage", "residential", "station_pr")


# --- Einzelne Felder -------------------------------------------------------

def test_comment_length(conn):
    insert_response(conn, comment=None)
    insert_response(conn, comment="a" * 280)
    with pytest.raises(sqlite3.IntegrityError):
        insert_response(conn, comment="a" * 281)


def test_home_cell_is_required(conn):
    with pytest.raises(sqlite3.IntegrityError):
        insert_response(conn, home_cell=None)


def test_is_admin_default_and_check(conn):
    response_id = insert_response(conn)
    row = conn.execute("SELECT is_admin FROM responses WHERE id = ?", (response_id,)).fetchone()
    assert row["is_admin"] == 0
    with pytest.raises(sqlite3.IntegrityError):
        insert_response(conn, is_admin=2)


def test_created_at_is_utc_iso(conn):
    response_id = insert_response(conn)
    row = conn.execute("SELECT created_at FROM responses WHERE id = ?", (response_id,)).fetchone()
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", row["created_at"])


# --- App-Start --------------------------------------------------------------

def test_app_import_uses_temporary_database():
    project_db = PROJECT_DIR / "partizipation.db"
    existed_before = project_db.exists()

    import app  # noqa: F401  – löst init_db() aus

    assert Path(db.DB_PATH).parent != PROJECT_DIR
    assert Path(db.DB_PATH).exists()
    assert project_db.exists() == existed_before


# --- save_response (Transaktion) ---------------------------------------------

def count_rows(conn, table):
    return conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]


def test_save_response_saves_response_and_wishes(conn):
    wishes = [{"cell_id": CELL, "site_type": "street"},
              {"cell_id": "CRS3035RES250mN3000750E4217250", "site_type": "garage"}]
    db.save_response(conn, CELL, "owns_ev", "none_street", None, wishes)
    assert count_rows(conn, "responses") == 1
    assert count_rows(conn, "wishes") == 2


def test_save_response_rolls_back_on_error(conn):
    # Der zweite Wunsch verletzt die CHECK-Klausel. Ohne Transaktion bliebe die
    # Antwort mit nur einem Wunsch in der Datenbank zurück.
    wishes = [{"cell_id": CELL, "site_type": "street"},
              {"cell_id": CELL, "site_type": "ungueltig"}]
    with pytest.raises(sqlite3.IntegrityError):
        db.save_response(conn, CELL, "owns_ev", "none_street", None, wishes)
    assert count_rows(conn, "responses") == 0
    assert count_rows(conn, "wishes") == 0


def test_save_response_admin_flag(conn):
    wishes = [{"cell_id": CELL, "site_type": "street"}]
    db.save_response(conn, CELL, "owns_ev", "none_street", None, wishes)
    db.save_response(conn, CELL, "owns_ev", "none_street", None, wishes, is_admin=True)
    values = [row["is_admin"] for row in conn.execute("SELECT is_admin FROM responses ORDER BY id")]
    assert values == [0, 1]
