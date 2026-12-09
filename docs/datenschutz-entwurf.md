# Entwurf: Datenschutz, Impressum, Quellen (#12)


---

## Seite „Datenschutz“ (`/datenschutz`)

# Datenschutzerklärung

**Kurz gesagt:** Ihre Angaben speichern wir nur anonym. Wir kennen weder Ihren Namen noch Ihre Adresse, und auch nicht Ihre genaue Position auf der Karte. Gespeichert wird nur, in welchen 250-m-Quadraten Sie wohnen und laden möchten.

### 1. Wer ist verantwortlich?

Finn Pfleging
c/o Frankfurt University of Applied Sciences
Fachbereich 1 – Architektur · Bauingenieurwesen · Geomatik
Nibelungenplatz 1
60318 Frankfurt am Main
E-Mail: finn.pfleging@stud.fra-uas.de

Die Umfrage ist ein studentisches Projekt im Modul Projektmanagement des Studiengangs Geodatenmanagement an der Frankfurt University of Applied Sciences (Wintersemester 2026/27). Die Ergebnisse werden in Abstimmung mit der Stadt Frankfurt am Main an diese weitergeleitet. Die Stadt hat die Umfrage nicht beauftragt und betreibt sie nicht.


### 2. Was die Umfrage speichert

Wenn Sie „Antwort senden“ tippen, speichern wir:

- **Wohnzelle:** das 250 × 250 m große Rasterquadrat, in dem Sie wohnen. Gespeichert wird keine Adresse und kein Punkt, sondern nur die Kennung des Quadrats, z. B. `CRS3035RES250mN3065000E4176000`.
- **Wunschzellen:** 1 bis 3 Rasterquadrate, in denen Sie sich eine Ladesäule wünschen, jeweils mit dem bevorzugten **Standorttyp**: Straßenrand, Supermarkt- oder Kundenparkplatz, Parkhaus, Wohnanlage oder Bahnhof/P+R.
- **E-Auto-Status:** ob Sie ein E-Auto haben oder wann Sie eines planen.
- **Stellplatz:** ob Sie einen eigenen Stellplatz mit oder ohne Lademöglichkeit haben oder auf der Straße parken.
- **Kommentar:** freiwillig, höchstens 280 Zeichen. Bitte schreiben Sie keine Namen, Adressen oder anderen persönlichen Angaben hinein.
- **Zeitpunkt** der Antwort.

### 3. Was die Umfrage nicht speichert

- keine Adresse und keine Koordinate: Der Punkt, den Sie auf der Karte antippen, wird sofort in die Kennung des Rasterquadrats umgewandelt und nicht übertragen
- keine IP-Adresse
- keinen Namen und keine E-Mail-Adresse
- kein Benutzerkonto
- keine Analyse- oder Tracking-Werkzeuge
- keine eigenen Cookies

Die gespeicherten Antworten lassen sich deshalb keiner Person zuordnen.

### 4. Wofür wir die Angaben verwenden

Die Angaben dienen dazu, den Bedarf an öffentlichen Ladesäulen in Frankfurt-Sossenheim zu ermitteln. Daraus entsteht

1. eine öffentliche Übersichtskarte in der Umfrage selbst und
2. eine Tabelle für die Stadt Frankfurt am Main als Planungshilfe.

Beide Auswertungen sind zusammengefasst:

- Je Rasterquadrat werden nur Anzahlen gezeigt.
- Quadrate mit weniger als 3 Antworten werden nicht einzeln ausgewiesen.
- Kommentare werden weder veröffentlicht noch an die Stadt weitergegeben. Sie dienen nur der Auswertung im Projekt.

### 5. Rechtsgrundlage

Die Teilnahme ist freiwillig. Mit dem Absenden willigen Sie ein, dass Ihre Angaben wie hier beschrieben verarbeitet werden (Art. 6 Abs. 1 lit. a DSGVO). Soweit die Angaben anonym sind, gilt die DSGVO für sie nicht. Wir halten uns trotzdem an diese Erklärung.

Den technischen Betrieb (Abschnitt 7) und den Schutz vor Missbrauch (Abschnitt 8) stützen wir auf unser berechtigtes Interesse an einer sicheren und funktionsfähigen Umfrage (Art. 6 Abs. 1 lit. f DSGVO).

### 6. Speicherdauer

- Die einzelnen Antworten löschen wir spätestens am **31.03.2027**, nach Abschluss des Projekts.
- Danach bleibt nur die zusammengefasste Tabelle (siehe Abschnitt 4).
- Weil die Antworten anonym sind, können wir eine einzelne Antwort nachträglich nicht wiederfinden und deshalb auch nicht einzeln löschen.

### 7. Hosting

Die Umfrage läuft bei **PythonAnywhere LLP** auf Servern in der EU. Wie bei jeder Website verarbeitet der Hoster beim Aufruf technische Daten, darunter Ihre IP-Adresse, den Browser und die Uhrzeit, und speichert sie in Zugriffsprotokollen. Diese Protokolle führt PythonAnywhere, nicht die Umfrage. Mit PythonAnywhere besteht ein Vertrag zur Auftragsverarbeitung. Mehr dazu: https://www.pythonanywhere.com/privacy/

### 8. Schutz vor Missbrauch

Damit niemand die Umfrage mit automatisierten Antworten füllt, begrenzt die Umfrage die Zahl der Antworten je Anschluss. Dafür wird aus Ihrer IP-Adresse ein nicht umkehrbarer Prüfwert (Hash) gebildet:

- Der Prüfwert liegt nur im Arbeitsspeicher und wird nie in die Datenbank geschrieben.
- Er wird spätestens nach einer Stunde oder beim nächsten Neustart des Servers gelöscht.
- Die IP-Adresse selbst speichert die Umfrage nicht.

### 9. Hinweis im Browser („Schon teilgenommen“)

Nach dem Absenden legt die Umfrage in Ihrem Browser einen Merker ab (`localStorage`, Wert `ladewunsch-teilgenommen = 1`), damit Sie nicht versehentlich doppelt teilnehmen. Der Merker wird nicht an uns übertragen. Sie können ihn jederzeit löschen, indem Sie die Websitedaten in Ihrem Browser löschen.

### 10. Hintergrundkarte (basemap.de)

Die Hintergrundkarte lädt Ihr Browser direkt vom Kartendienst **basemap.de** des Bundesamts für Kartographie und Geodäsie (BKG), Richard-Strauss-Allee 11, 60598 Frankfurt am Main:

- Dabei erhält das BKG technisch notwendige Daten, vor allem Ihre IP-Adresse, Browsertyp und -version, Betriebssystem und die aufrufende Seite.
- Der Dienst kann ein technisches Cookie setzen.
- Verantwortlich dafür ist das BKG. Datenschutzbeauftragter: dsb@bkg.bund.de, Datenschutzerklärung: https://www.bkg.bund.de/datenschutz
- Wir nutzen die Karte, damit Sie Ihren Standort auf einer amtlichen Karte finden können (Art. 6 Abs. 1 lit. f DSGVO).

Alle anderen Bestandteile der Umfrage (Kartenbibliothek Leaflet, Schriften, Rasterdaten) liefern wir selbst aus. Externe Dienste wie Google Fonts oder ein CDN werden nicht eingebunden.


### 11. Ihre Rechte

Sie haben das Recht auf

- Auskunft,
- Berichtigung,
- Löschung,
- Einschränkung der Verarbeitung,
- Widerspruch (Art. 15–18 und 21 DSGVO) und
- Widerruf einer Einwilligung mit Wirkung für die Zukunft (Art. 7 Abs. 3 DSGVO).

Da wir Ihre Antwort keiner Person zuordnen können, können wir diese Rechte für die Umfragedaten praktisch nur eingeschränkt erfüllen (Art. 11 DSGVO). Schreiben Sie uns trotzdem gern.

Sie können sich außerdem bei einer Datenschutz-Aufsichtsbehörde beschweren, z. B. beim **Hessischen Beauftragten für Datenschutz und Informationsfreiheit**, Postfach 3163, 65021 Wiesbaden, https://datenschutz.hessen.de

### 12. Kontakt

Fragen zum Datenschutz: finn.pfleging@stud.fra-uas.de

Stand: 09.12.2026

---

## Seite „Impressum“ (`/impressum`)

# Impressum

Angaben nach § 5 Digitale-Dienste-Gesetz (DDG)

Finn Pfleging
Adresse der Hochschule:
c/o Frankfurt University of Applied Sciences
Fachbereich 1 – Architektur · Bauingenieurwesen · Geomatik
Nibelungenplatz 1
60318 Frankfurt am Main
E-Mail: finn.pfleging@stud.fra-uas.de

Diese Website ist ein nicht-kommerzielles studentisches Projekt im Modul Projektmanagement des Studiengangs Geodatenmanagement an der Frankfurt University of Applied Sciences (WiSe 2026/27). Sie ist kein offizielles Angebot der Hochschule oder der Stadt Frankfurt am Main.

Verantwortlich für den Inhalt nach § 18 Abs. 2 MStV: Finn Pfleging, Anschrift wie oben.

---

## Seite „Quellen & Lizenzen“ (`/quellen`)

# Quellen und Lizenzen

- **Hintergrundkarte:** basemap.de Web Raster Grau © GeoBasis-DE / BKG (2026), Lizenz CC BY 4.0
- **Stadtteilgrenze Sossenheim:** © Stadt Frankfurt am Main, Datenlizenz Deutschland – Namensnennung – Version 2.0 (DL-DE BY 2.0), https://geodatenkatalog.frankfurt.de/geonetwork/srv/api/records/0b9fba41-e091-4411-8ebc-513f9b7f560d
- **Ladesäulen:** Ladesäulenregister der Bundesnetzagentur, Stand 12.11.2026, Lizenz CC BY 4.0. Ausschnitt auf Sossenheim und aufbereitet (nur Ladesäulen „In Betrieb“, einer Rasterzelle zugeordnet).
- **Rasterzellen:** eigene Berechnung nach dem INSPIRE-Gitter (EPSG:3035, 250 m)
- **Kartenbibliothek:** Leaflet 1.9.4 © Volodymyr Agafonkin, BSD-2-Clause-Lizenz
- **Quellcode der Umfrage:** https://github.com/finnpfl/Partizipations-Tool-E-Lade-Standorte

> ⚠️ Die Stände der Daten (Datum, Link zum Datensatz) stehen als Konstanten oben in `scripts/prepare_data.py`. Dort abschreiben.
