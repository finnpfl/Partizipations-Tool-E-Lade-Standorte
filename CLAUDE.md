# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Projekt

Beteiligungstool zur Bedarfsermittlung von E-Ladesäulen in Frankfurt, Pilotgebiet Sossenheim (studentisches Projekt, WiSe 2026/27). Bürger:innen melden Standortwünsche auf einer Karte, plus anonymisierte Angaben (E-Auto-Status, Stellplatzsituation, bevorzugter Standorttyp). **Datenschutz:** Wünsche werden nicht als exakte Koordinate gespeichert, sondern nur als Zelle des INSPIRE-Rasters (250 m). Projektsprache (Doku, Commits, UI) ist Deutsch.

## Befehle

```bash
python3 -m venv .venv && source .venv/bin/activate   # venv, nicht conda (ggf. vorher `conda deactivate`)
pip install -r requirements.txt                      # nur Flask – nicht `pip install flask` direkt
flask --app app run --debug                          # lokal: http://127.0.0.1:5000/ und /health
pip install -r requirements-dev.txt                  # zusätzlich GeoPandas, nur für die Datenaufbereitung
python scripts/prepare_data.py                       # aus dem Projektordner starten (relative Pfade)
flask --app app run --host 0.0.0.0 --port 5001       # Test am Handy im selben WLAN: http://<IP des Macs>:5001/ (IP: ipconfig getifaddr en0)
```

Port 5000 ist unter macOS vom AirPlay-Empfänger belegt (antwortet im WLAN mit 403, „AirTunes“). Für den Handy-Test deshalb Port 5001.

**Feste Regel:** `--debug` nie zusammen mit `--host 0.0.0.0`. Der Debugger von Werkzeug erlaubt Codeausführung über den Browser, und mit `0.0.0.0` erreicht ihn jedes Gerät im Netz. `--debug` nur lokal (127.0.0.1).

```bash
pytest                                               # alle Tests (pytest steht in requirements-dev.txt)
pytest tests/test_db.py::test_comment_length         # einzelner Test
```

Tests laufen nie gegen `partizipation.db`: `tests/conftest.py` setzt `DB_PATH` vor jedem Import von `app` auf eine Temp-Datei (nötig, weil `app.py` beim Import `init_db()` aufruft). Einzeltests nutzen zusätzlich das Fixture `conn` mit `tmp_path`. API-Tests (`tests/test_api.py`) nutzen den Flask-Test-Client; das Fixture `client` setzt `app.config["DB_PATH"]` je Test auf eine frische Datenbank in `tmp_path`.

## Architektur

Zwei getrennte Welten mit unterschiedlichen Abhängigkeiten:

1. **Datenaufbereitung (lokal, GeoPandas)** – `scripts/prepare_data.py` liest Rohdaten aus `data/raw/` (nicht im Repo) und schreibt `data/area_boundary.geojson`, `data/grid_250m.geojson`, `data/stations.geojson` (alle WGS84). Ablauf: Stadtteilgrenze filtern (`STTLNAME == "Sossenheim"`) → BNetzA-Ladesäulen laden (nur Status „In Betrieb“) → auf Grenze clippen → 250-m-Raster in EPSG:3035 erzeugen (nur Zellen, die die Grenze schneiden) → Stationen per `sjoin` einer Zelle zuordnen. Die Ergebnis-GeoJSONs sind eingecheckt; das Skript muss nur bei neuen Rohdaten laufen (Dateinamen/Stand als Konstanten oben im Skript).
2. **Web-App (Flask, `app.py`)** – benötigt nur `requirements.txt`. `db.py` enthält Schema, erlaubte Werte (`EV_STATUS`, `PARKING`, `SITE_TYPES`), `get_connection()` (aktiviert `PRAGMA foreign_keys` je Verbindung) und `init_db()`, das `app.py` beim Import aufruft. Die Datenbank liegt in `partizipation.db` im Projektordner, überschreibbar per Umgebungsvariable `DB_PATH`. GeoPandas gehört **nicht** in `requirements.txt` (Speicherlimit 512 MiB auf dem Server); die App liest nur die fertigen GeoJSONs und ruft zur Laufzeit keine externen Dienste auf (Allowlist für ausgehende Verbindungen auf PythonAnywhere).

3. **Frontend (`static/`)** – `/` liefert `static/index.html` (alle Ansichten des Bottom-Sheets stehen fest im HTML); Gestaltung in `static/css/style.css` (Tokens aus `docs/design.md` als CSS-Variablen, keine Farbwerte im Code). Drei klassische Skripte, Reihenfolge wichtig: `static/js/state.js` (das eine Zustandsobjekt `state`, `missingItems()`, `buildPayload()`, localStorage-Merkmarke, `#admin`), `static/js/map.js` (Karte; `renderMap()` zeichnet Zellen aus `state`), `static/js/survey.js` (`render()`, `showView()`, Rastpunkte, `submitResponse()`). Regel: Ereignisse ändern nur `state`, danach `render()`; das DOM ist nie Datenquelle. Leaflet 1.9.4 liegt lokal unter `static/vendor/leaflet/` (kein CDN, Lizenz liegt bei). Die drei GeoJSONs kommen über `/data/<name>` (Allowlist `PUBLIC_DATA_FILES` in `app.py`). Unter `SELECT_MIN_ZOOM` (15) zoomt ein Tipp auf die Zelle; ab 15 geht er über `handleCellSelect()` an `onCellSelected()` in survey.js. Eine Antwort pro Browser (#11) und Admin-Weg über `/#admin`: siehe `docs/schutzkonzept.md`. Textseiten `/datenschutz`, `/impressum`, `/quellen` liefern `static/*.html` (Text aus `docs/datenschutz-entwurf.md`, Klasse `page` in style.css). Hintergrundkarte: basemap.de Web Raster Grau (maxZoom 19). Hinweis für den Datenschutztext: Die Kacheln lädt der Browser vom BKG-Server `sgx.geodatenzentrum.de` (dabei geht die IP an das BKG).

**Zellen-IDs** folgen der INSPIRE-Konvention `CRS3035RES250mN{y}E{x}` (linke untere Ecke in EPSG:3035-Metern); zusätzlich `parent_500m` (`CRS3035RES500mN…E…`) für eine gröbere Aggregation. `cell_id` ist der Schlüssel, der Raster, Ladesäulen und später die Wünsche verbindet.

**Rohdaten-Fallen:** BNetzA-CSV ist cp1252, `;`-getrennt, Dezimalkomma, 10 Kopfzeilen überspringen, PLZ als String. Die CSV nie in Excel/Editor öffnen und speichern (Umlaute gehen verloren).

## Datenmodell (Issues #5/#6, verbindliche Werte)

- Tabelle `responses`: `id`, `created_at` (UTC, ISO-8601-Text), `home_cell` (INSPIRE-ID, Pflicht), `ev_status`, `parking`, `comment` (optional, ≤ 280 Zeichen), `is_admin` (0/1)
- Tabelle `wishes`: `id`, `response_id` (Fremdschlüssel → `responses.id`), `cell_id`, `site_type`; 1–3 Wünsche pro Antwort (Prüfung in der API)
- `ev_status`: `owns_ev` · `planned_3m` · `planned_6m` · `planned_12m` · `not_planned`
- `parking`: `own_with_charging` · `own_without_charging` · `none_street`
- `site_type`: `street` · `retail_parking` · `garage` · `residential` · `station_pr`
- Zellen-IDs werden gegen `data/grid_250m.geojson` validiert. Werte nicht umbenennen oder erweitern, ohne nachzufragen – sie gehen 1:1 in den Export an die Stadt.

## Datenschutz (harte Regeln)

- Niemals speichern: IP-Adressen, User-Agent, Koordinaten, Adressen, Namen, E-Mails, Nutzer-IDs. Rate-Limit nur im Arbeitsspeicher.
- Kommentare werden nie öffentlich ausgeliefert und nicht exportiert.
- Öffentliche Auswertungen und Exporte: Zellen mit < 3 Antworten nicht einzeln ausweisen.
- Admin-Antworten (`is_admin = 1`) sind in allen öffentlichen Ausgaben und Exporten herausgefiltert.

## Arbeitsweise

Dieses Repo ist ein Lernprojekt. Der Entwickler (Geomatiker, lernt Python) muss jede Änderung verstehen und erklären können.

- **Ein GitHub-Issue = ein Auftrag.** Die Akzeptanzkriterien im Issue sind verbindlich. Vor dem Umsetzen die Issue-Beschreibung lesen (`gh issue view <nr>`), falls nicht mitgeliefert.
- **Erst planen, dann umsetzen.** Vorgehen kurz skizzieren (Dateien, Funktionen, Tests) und auf Freigabe warten.
- **Tests zuerst**, sobald `pytest` eingerichtet ist (#8): aus den Akzeptanzkriterien Tests ableiten, dann Code, bis sie grün sind. Tests nutzen nie `*.db` aus dem Projektordner, sondern eine temporäre Test-Datenbank.
- **Kleine Schritte:** eine Funktion bzw. ein Endpunkt pro Schritt, danach ausführen/testen.
- **Erklären:** Nach jeder Änderung kurz (2–4 Sätze, Deutsch) erklären, was sich warum geändert hat, und auf neue Konzepte hinweisen (z. B. Transaktion, parametrisierte Query). Keine unnötig cleveren Lösungen – lesbarer, einfacher Code mit deutschen Kommentaren bei nicht offensichtlichen Stellen.
- **Git:** nie direkt auf `main` committen (geschützt). Branch-Namen `feature/<issue>-<kurz>`, `docs/<issue>-<kurz>`, `fix/<issue>-<kurz>`. Commit-Präfixe `feat:`, `fix:`, `docs:`, `test:`, `refactor:`, `chore:` mit deutscher Beschreibung. Commits und Pushes nur nach Rückfrage; PRs schreibt der Entwickler selbst (mit `Closes #<nr>`).
- **🧠-Tickets** (Label „🧠 selbst“, z. B. #15 Auswertung/Export): keinen Code schreiben – nur Hinweise, Stichworte zur Recherche und Review des vorhandenen Codes.

## Grenzen

- `data/raw/` nicht lesen, verändern oder löschen (große Rohdaten, empfindliche Kodierung).
- `data/*.geojson` nicht von Hand bearbeiten – nur über `scripts/prepare_data.py` neu erzeugen.
- `.env` und andere Geheimnisse nicht öffnen oder ausgeben.
- Keine neuen Abhängigkeiten ohne Rückfrage (Speicherlimit auf dem Server); falls nötig, mit fester Version in die passende requirements-Datei.
- Keine externen Dienste/CDNs zur Laufzeit im Backend aufrufen. Im Frontend (Leaflet, Kacheln) sind sie erlaubt; Attribution für Kartenkacheln, Stadt Frankfurt (DL-DE BY 2.0) und Bundesnetzagentur (CC BY 4.0) muss sichtbar sein.

## Deployment

PythonAnywhere (EU, Free-Tier), Details in `docs/deployment.md`. Live ist immer `main`: Änderungen nur per gemergtem PR, auf dem Server nur `git pull` (+ `pip install -r requirements.txt` bei geänderten Abhängigkeiten), dann „Reload“ im Web-Reiter. Die WSGI-Datei erwartet das Flask-Objekt als `app` in `app.py` – Modul- und Variablennamen nicht umbenennen, ohne die WSGI-Datei anzupassen. Server-Python ist 3.13 (lokal getestet mit 3.14) – keine 3.14-only-Features verwenden. Geheimnisse über Umgebungsvariablen, nie ins Repo: `ADMIN_KEY` steht auf dem Server in der WSGI-Datei, lokal in `.env` (Vorlage `.env.example`, geladen von python-dotenv aus `requirements-dev.txt`). Rate-Limit (Flask-Limiter, `memory://`) setzt einen einzigen Web-Worker voraus und liest die Client-IP aus `X-Real-IP`.
