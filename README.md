# Partizipations-Tool-E-Lade-Standorte

Dieses Tool dient als Beteiligungsinstrument zur Bedarfsermittlung von E-Ladesäulen in der Stadt Frankfurt (Pilotgebiet: Stadtteil Sossenheim). Es wird im Rahmen eines studentischen Projektes im WiSe 2026/2027 entwickelt. Die Kernfunktionalität besteht aus der kartenbasierten Erfassung von Standortwünschen der Bürger:innen, ergänzt um anonymisierte Sachinformationen (E-Auto-Status, Stellplatzsituation, bevorzugter Standorttyp). Die Wünsche werden aus Datenschutzgründen nicht als exakte Standorte, sondern je 250-m-Zelle des INSPIRE-Rasters erfasst.

## Unterschied conda und python -m venv
Der Unterschied besteht in erster Linie in den betreuten Paketen. `conda` verwaltet Python selbst und externe Nicht-Python-Bibliotheken. `venv` hingegen nutzt eine vorhandene Python-Installation und verwaltet Python-Pakete per `pip`.

## Lokal starten
- getestet mit: Python 3.14.5

1. Um das Projekt lokal auszuführen, muss zunächst das Repo von GitHub mit  
```bash
git clone https://github.com/finnpfl/Partizipations-Tool-E-Lade-Standorte.git
cd Partizipations-Tool-E-Lade-Standorte
``` 
geklont und in den jeweiligen Bearbeitungsordner gewechselt werden. 

2. Zur Paketverwaltung wird `venv` verwendet. Bei einer aktivierten conda Umgebung muss diese zunächst deaktiviert werden `conda deactivate`. Danach wird `venv` angelegt und aktiviert 
```bash 
python3 -m venv .venv 
source .venv/bin/activate
```
3. Nun werden die benötigten Pakete installiert. Hierzu wird 
```bash 
pip install -r requirements.txt
``` 
ausgeführt. 
*Achtung!*: Hier sicherheitshalber auf `pip install flask` verzichten, da es sonst zu Komplikation in Bezug auf die Installation neuerer Versionen kommen kann.
4. Anschließend kann der Server mit `flask --app app run --debug` gestartet werden. Zum Testen der Funktionsfähigkeit des Servers können folgende zwei URLs verwendet werden: `http://127.0.0.1:5000/` und `http://127.0.0.1:5000/health`

## Datenbank

Beim Start legt die App automatisch die SQLite-Datei `partizipation.db` im Projektordner an (`init_db()` in `db.py`). Sie steht in der `.gitignore` und wird nicht ins Repository übernommen. Mit der Umgebungsvariable `DB_PATH` lässt sich ein anderer Speicherort wählen.

## API

| Methode | Pfad | Zweck |
|---|---|---|
| `POST` | `/api/responses` | Antwort mit 1–3 Wunschzellen speichern → `201` bzw. `400` mit `{"error": "…"}` (deutsche Meldung). Höchstens 20 Anfragen pro Stunde je Client, danach `429` |
| `GET` | `/api/cells` | Anzahl der Wünsche je Rasterzelle als GeoJSON. Zellen mit weniger als 3 Antworten und Admin-Antworten sind nicht enthalten |

Beispiel mit `curl` (Server läuft lokal):

```bash
curl -i -X POST http://127.0.0.1:5000/api/responses \
  -H 'Content-Type: application/json' \
  -d '{"home_cell": "CRS3035RES250mN3000500E4217250", "ev_status": "owns_ev",
       "parking": "none_street", "comment": "optional, max. 280 Zeichen",
       "wishes": [{"cell_id": "CRS3035RES250mN3000500E4217250", "site_type": "street"}]}'

curl http://127.0.0.1:5000/api/cells
```

Erlaubte Werte für `ev_status`, `parking` und `site_type` stehen in `db.py`. Anfragen über 16 KiB werden mit `413` abgelehnt. Kommentare werden nie öffentlich ausgeliefert.

### Admin-Testantworten

Mit dem Header `X-Admin-Key` lassen sich Testantworten absenden. Sie werden mit `is_admin = 1` gespeichert, unterliegen nicht dem Rate-Limit und erscheinen in keiner öffentlichen Auswertung. Ein falscher Schlüssel ergibt `403`, und es wird nichts gespeichert.

```bash
cp .env.example .env    # dann ADMIN_KEY in .env eintragen, flask run liest sie automatisch
curl -i -X POST http://127.0.0.1:5000/api/responses \
  -H 'Content-Type: application/json' -H 'X-Admin-Key: <dein-schlüssel>' \
  -d '{"home_cell": "CRS3035RES250mN3000500E4217250", "ev_status": "owns_ev",
       "parking": "none_street",
       "wishes": [{"cell_id": "CRS3035RES250mN3000500E4217250", "site_type": "street"}]}'
```

Ist `ADMIN_KEY` nicht gesetzt oder leer, ist der Admin-Weg abgeschaltet. Auf dem Server wird der Schlüssel in der WSGI-Datei gesetzt (siehe `docs/deployment.md`).

## Tests ausführen

Die Tests nutzen `pytest`, das in `requirements-dev.txt` steht:

```bash
pip install -r requirements-dev.txt
pytest                                         # alle Tests
pytest tests/test_db.py::test_comment_length   # einzelner Test
```

Die Tests legen eine temporäre Test-Datenbank an und verändern die echte `partizipation.db` nicht.

## Datenquellen
**Daten der Stadtteile** \
Open Data Datenlizenz Deutschland – Namensnennung – Version 2.0 \
Stadt Frankfurt a.M., Bürgeramt Statistik und Wahlen, 2025 (Daten verändert)

**Daten der Ladesäulen** \
Creative Commons Lizenz „CC BY 4.0 - Namensnennung 4.0 International“ \
Herausgeber der Daten: bundesnetzagentur.de

## Daten aufbereiten

Das Skript `scripts/prepare_data.py` erzeugt aus den Rohdaten die Geodaten für die Karte: Stadtteilgrenze, INSPIRE-Raster (250 m, EPSG:3035) und Ladesäulen mit Zellen-ID. Die Ergebnisse liegen in `data/` und sind bereits im Repository enthalten. Neu erzeugen muss man sie nur, wenn sich die Rohdaten ändern.

1. Rohdaten herunterladen und unter diesen Namen in `data/raw/` ablegen (der Ordner ist nicht im Repository):
   - Stadtteilgrenzen Frankfurt (Open Data Frankfurt): `Frankfurt_am_Main_Stadtteile_5461406520595846193.geojson`
   - Ladesäulenregister der Bundesnetzagentur (CSV): `Ladesaeulenregister_BNetzA_2026-11-12.csv`

   **Achtung:** Die CSV nach dem Download nicht in Excel oder einem Editor öffnen und speichern. Sie ist in Windows-Kodierung (cp1252) gespeichert, beim erneuten Speichern gehen die Umlaute verloren.

2. Entwicklungs-Pakete installieren (zusätzlich zu Flask wird GeoPandas benötigt):
   ```bash
   pip install -r requirements-dev.txt
   ```

3. Skript aus dem Projektordner ausführen:
   ```bash
   python scripts/prepare_data.py
   ```

Das Skript erzeugt `data/area_boundary.geojson`, `data/grid_250m.geojson` und `data/stations.geojson` (WGS84) und gibt eine Übersicht der Betreiber mit Anzahl der Ladeeinrichtungen und Ladepunkte aus. Bei neuen Rohdaten mit anderem Dateinamen oder Stand die Konstanten oben im Skript anpassen.