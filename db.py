"""Datenbank: SQLite-Schema für Antworten und Wunschzellen (Issue #5).

Grundregel für alle Abfragen: Werte nie per f-String in SQL einbauen, sondern
immer als Parameter übergeben (Platzhalter ?). Das schützt vor SQL-Injection:
    conn.execute("SELECT * FROM wishes WHERE cell_id = ?", (cell_id,))
"""

import os
import sqlite3
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent

# Pfad zur Datenbankdatei. Über die Umgebungsvariable DB_PATH lässt er sich
# ändern (z. B. in den Tests, siehe tests/conftest.py).
DB_PATH = Path(os.environ.get("DB_PATH", PROJECT_DIR / "partizipation.db"))

# Erlaubte Werte. Sie müssen zu den CHECK-Klauseln in SCHEMA passen.
# Die API (#6) nutzt sie für die Validierung, der Export an die Stadt übernimmt
# sie 1:1. Deshalb nicht umbenennen oder erweitern, ohne nachzufragen.
EV_STATUS = ("owns_ev", "planned_3m", "planned_6m", "planned_12m", "not_planned")
PARKING = ("own_with_charging", "own_without_charging", "none_street")
SITE_TYPES = ("street", "retail_parking", "garage", "residential", "station_pr")

# Zwei Tabellen statt einer (Normalisierung): Eine Antwort hat 1–3 Wünsche
# (Beziehung 1:n). Datenschutz: keine Koordinaten, keine IP-Adresse, kein
# User-Agent, keine Nutzer-ID – Orte nur als INSPIRE-Zellen-ID.
SCHEMA = """
CREATE TABLE IF NOT EXISTS responses (
    id          INTEGER PRIMARY KEY,
    created_at  TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now')),  -- UTC
    home_cell   TEXT    NOT NULL,  -- INSPIRE-ID der Wohnzelle
    ev_status   TEXT    NOT NULL CHECK (ev_status IN
                    ('owns_ev', 'planned_3m', 'planned_6m', 'planned_12m', 'not_planned')),
    parking     TEXT    NOT NULL CHECK (parking IN
                    ('own_with_charging', 'own_without_charging', 'none_street')),
    comment     TEXT    CHECK (comment IS NULL OR length(comment) <= 280),
    is_admin    INTEGER NOT NULL DEFAULT 0 CHECK (is_admin IN (0, 1))
);

-- Max. 3 Wünsche pro Antwort wird in der API geprüft (#6), nicht im Schema.
CREATE TABLE IF NOT EXISTS wishes (
    id           INTEGER PRIMARY KEY,
    response_id  INTEGER NOT NULL REFERENCES responses(id) ON DELETE CASCADE,
    cell_id      TEXT    NOT NULL,  -- INSPIRE-ID der Wunschzelle
    site_type    TEXT    NOT NULL CHECK (site_type IN
                     ('street', 'retail_parking', 'garage', 'residential', 'station_pr'))
);

-- Beschleunigt die Auswertung je Zelle (GROUP BY cell_id).
CREATE INDEX IF NOT EXISTS idx_wishes_cell_id ON wishes (cell_id);
"""


def get_connection(db_path=DB_PATH):
    """Öffnet eine Verbindung mit aktivierten Fremdschlüsseln."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row  # Spalten per Name ansprechbar: row["cell_id"]
    # SQLite prüft Fremdschlüssel nur, wenn das für JEDE Verbindung
    # eingeschaltet wird – es ist keine Einstellung der Datei.
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(db_path=DB_PATH):
    """Legt Datenbankdatei und Tabellen an, falls sie noch nicht existieren."""
    conn = get_connection(db_path)
    try:
        conn.executescript(SCHEMA)
    finally:
        conn.close()


def save_response(conn, home_cell, ev_status, parking, comment, wishes, is_admin=False):
    """Speichert eine Antwort samt Wünschen in EINER Transaktion.

    Erwartet bereits geprüfte Werte (Validierung in app.py). `wishes` ist eine
    Liste von dicts mit den Schlüsseln "cell_id" und "site_type".
    is_admin=True markiert Testantworten des Betreibers (Issue #7); sie
    erscheinen in keiner öffentlichen Auswertung.
    """
    # "with conn:" bündelt alle INSERTs zu einer Transaktion: Läuft der Block
    # fehlerfrei durch, wird gespeichert (commit). Wirft ein INSERT einen
    # Fehler, wird ALLES zurückgenommen (rollback) – es bleibt keine Antwort
    # ohne ihre Wünsche zurück. Die Verbindung schließt "with conn:" nicht.
    with conn:
        cursor = conn.execute(
            "INSERT INTO responses (home_cell, ev_status, parking, comment, is_admin) "
            "VALUES (?, ?, ?, ?, ?)",
            (home_cell, ev_status, parking, comment, int(is_admin)),
        )
        response_id = cursor.lastrowid  # ID der gerade eingefügten Antwort
        for wish in wishes:
            conn.execute(
                "INSERT INTO wishes (response_id, cell_id, site_type) VALUES (?, ?, ?)",
                (response_id, wish["cell_id"], wish["site_type"]),
            )
