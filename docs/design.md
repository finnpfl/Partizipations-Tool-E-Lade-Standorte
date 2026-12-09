# Designkonzept: Ladewunsch Sossenheim

> Quelle: Designsystem „Ladewunsch Sossenheim“ (claude.ai, Stand 02.12.2026), überarbeitet am 02.12.2026 nach den Leitlinien „Apple Design“ (Bewegung, Material, Typografie, Barrierefreiheit) und „Taste“ (ein System, klare Sprache, keine Effekte ohne Zweck). Diese Datei ist die Arbeitsfassung im Repo. Änderungen hier bitte auch im Designsystem nachziehen.

**Wo fehlt Ihnen eine Ladesäule?**

Ladewunsch Sossenheim ist eine kartenbasierte Bürgerbefragung der Frankfurt University of Applied Sciences (Modul Projektmanagement, WiSe 2026/27). Menschen in Frankfurt-Sossenheim tippen auf einer Karte an, wo sie wohnen und wo ihnen eine öffentliche Ladesäule fehlt. Die Ergebnisse gehen als Tabelle je 250-m-Rasterzelle an das Amt für Straßenbau und Erschließung (ASE) der Stadt Frankfurt.

Dieses Designsystem gilt für die Web-App, den Flyer, das Plakat, den QR-Anhänger und den Newsletter-Beitrag. Der Name ist ein Vorschlag und kann sich noch ändern.

## Haltung

- **Ruhig und sachlich.** Es geht um Infrastruktur im eigenen Viertel, nicht um Werbung für E-Autos. Keine Ausrufezeichen, keine Versprechen.
- **Einladend.** Wer kein E-Auto hat oder keins plant, ist genauso gefragt. Das steht sichtbar auf der Startansicht.
- **Ehrlich.** Die Befragung ergänzt die Bedarfsanalyse der Stadt. Sie entscheidet nichts allein.
- **Die Karte ist der Star.** Alles andere tritt zurück: wenig Farbe in der Oberfläche, Farbe nur dort, wo sie etwas bedeutet.
- **Direkt.** Jede Berührung zeigt sofort eine Reaktion. Nichts wartet auf eine Animation, nichts blockiert die Eingabe.

## Sprache

- Anrede **„Sie“**, einfache Sprache, kurze Sätze, aktive Verben.
- Jeder Schritt sagt, was zu tun ist: „Tippen Sie auf das Quadrat, in dem Sie wohnen.“
- Datenschutz konkret statt allgemein: „Wir speichern nur das 250-m-Quadrat, keine Adresse.“
- Nutzen ehrlich benennen (Hinweis Sanierungsmanagement, 19.11.2026): Die Ergebnisse gehen an das ASE und fließen in die Planung ein. Keine Zusage, dass ein Wunsch umgesetzt wird.
- **Buttons nennen die Handlung:** Verb plus Gegenstand („Wohnort bestätigen“), nicht „OK“ oder „Weiter“ allein.
- **Überschriften nennen die Sache:** „Ihr Auto“, nicht „Schritt 2“ allein.
- Keine Werbewörter („einfach“, „schnell“, „smart“, „gemeinsam gestalten“), keine Anglizismen, wo es ein deutsches Wort gibt.

| So | Nicht so |
| --- | --- |
| Ihre Antwort geht an das Amt für Straßenbau und Erschließung. | Ihre Stimme entscheidet, wo die nächste Ladesäule steht! |
| Wählen Sie bis zu 3 Orte, an denen Ihnen eine Ladesäule fehlt. | Markieren Sie Ihre Wunsch-Locations. |
| Das hat nicht geklappt. Bitte versuchen Sie es in ein paar Minuten erneut. | Error 429: Too many requests. |
| Sie haben schon 3 Orte gewählt. Tippen Sie auf einen davon, um ihn zu entfernen. | Maximum erreicht. |
| Antwort senden | Absenden / Fertig! |

### Texte für die Zustände

Jede Rückmeldung gehört zu einer von vier Arten. Sie steht als Text dort, wo sie entsteht, nicht in einem Pop-up.

| Art | Wann | Beispiel |
| --- | --- | --- |
| Status | Während etwas läuft | Button zeigt „Wird gesendet …“ und ist gesperrt. |
| Erledigt | Nach dem erfolgreichen Senden | „Danke. Ihre Antwort ist gespeichert. Die Ergebnisse gehen nach Ende der Befragung an das ASE.“ |
| Hinweis | Bevor ein Problem entsteht | In der Hinweiszeile oben auf der Karte, weil der Hinweis beim Tippen auf die Karte entsteht: „Sie haben schon 3 Orte gewählt. Tippen Sie auf einen davon, um ihn zu entfernen.“ |
| Fehler | Wenn etwas fehlt oder schiefgeht | Unter dem Feld: „Bitte wählen Sie, ob Sie ein E-Auto haben.“ Beim Senden unter dem Haupt-Button: „Das hat nicht geklappt. Bitte versuchen Sie es in ein paar Minuten erneut.“ |

Die Erfolgsmeldung erscheint erst, wenn der Server die Antwort wirklich gespeichert hat.

## Farben

Eine Blau-Palette in fünf Stufen: `#021024` (Nachtblau), `#052659` (Marineblau), `#5483B3` (Mittelblau), `#7DA0CA` (Graublau), `#C1E8FF` (Hellblau). Blau steht für alles Bestehende und für Aktionen: Nachtblau für Text, Marineblau für Buttons und Ladesäulen, ein abgedunkeltes Mittelblau für Kanten, Hellblau für Flächen, Graublau für die Ladesäulen-Zellen auf der Karte und im Print-Motiv. Dazu kommt Orange (`#b4500a`) als einzige warme Farbe: Es gehört dem Wunsch der Teilnehmenden. Die Oberfläche ist überwiegend `surface`, `surface-raised` und `ink`.

Fünf Werte sind abgeleitet, weil die Palette keinen passenden Ton hat: `surface`, `ink-muted` (Mittelblau erreicht als Text nur 4,0:1), `line`, `grid` (Mittelblau erreicht auf der grauen Karte nur 2,9:1) und der gesperrte Button. `danger` bleibt rot, denn Fehler brauchen ein eigenes Signal.

| Token | Rolle | Regel |
| --- | --- | --- |
| `surface` | Seitenhintergrund | Hinter Karte und Sheet |
| `surface-raised` | Bottom-Sheet, Popups | Alles, was über der Karte schwebt |
| `surface-glass` | Legende, Kartenknöpfe | Halbtransparent über der Karte, nur kleine Flächen |
| `ink` | Text, Rand der Wohnzelle | Standardtextfarbe |
| `ink-muted` | Hilfstexte, Quellen | Nur auf `surface`, `surface-raised` oder `surface-glass` |
| `line` | Trennlinien | Nie für Text, nie auf der Karte, nie als Feldrahmen |
| `grid` | Rasterkanten auf der Karte, Rahmen von Eingabefeldern | Mindestens 3:1 zum Grund |
| `brand` | Buttons, Links, Fokus, Ladesäulen-Marker | Weißer Text darauf |
| `brand-tint` | Hinweise, gewählte Radio-Zeile | Fläche, kein Text in `brand-tint`, nicht auf der Karte |
| `station-fill` | Zellen mit Ladesäule | Nur auf der Karte und in der Legende, kein Text darauf |
| `accent` | Wunschzellen, ein Aufruf pro Medium | Weißer Text darauf, sparsam |
| `accent-tint` | Zelle beim Antippen, Wunsch-Hinweis | Vorstufe zu `accent` |
| `danger` | Fehlermeldungen | Nur Text und Feldrahmen |

**Kein Dunkelmodus in Version 1.** Die Kacheln von basemap.de (Web Raster Grau) sind hell. Ein dunkles Sheet über einer hellen Karte würde springen und blenden. Die Seite setzt deshalb `color-scheme: light`. Stattdessen reagiert sie auf „Mehr Kontrast“ und „Transparenz reduzieren“ (siehe Barrierefreiheit).

## Die Karte

Die Karte zeigt das INSPIRE-Raster (250 m) über der Hintergrundkarte **basemap.de Web Raster Grau** des Bundesamts für Kartographie und Geodäsie (BKG, Zoomstufen bis 19). In der Graufassung sind Blau und Orange der Zellen die einzigen Farben. Die Karte füllt den ganzen Bildschirm und reicht mit `viewport-fit=cover` bis unter die Statusleiste des iPhones, ohne Streifen in der Seitenfarbe. Nur Knöpfe, Hinweis, Legende und Quellen rücken um den sicheren Bereich (`env(safe-area-inset-*)`) nach innen.

### Zellzustände

Jede Zelle hat einen Grundzustand. Die Zustände unterscheiden sich in **Helligkeit und Form**, nicht nur im Farbton, damit sie auch bei Farbschwäche lesbar bleiben. Die Karte selbst ist zweistufig: Siedlungsflächen `#dddddd` (72 % Leuchtdichte), Straßen und Freiflächen weiß (100 %). Die Füllungen von hell nach dunkel: angetippt (61 %), Ladesäule (34 %), Wunsch (16 %). Die Ladesäulen-Zelle hebt sich mit 2,0:1 von den Siedlungsflächen ab (2,7:1 zu Weiß). Die angetippte Zelle tut das kaum (1,16:1), deshalb trägt dort der gestrichelte Rand die Unterscheidung. Zwischen den Füllungen liegen 1,7:1 (angetippt/Ladesäule) und 1,9:1 (Ladesäule/Wunsch); Punkt, gestrichelter Rand und Nummer unterscheiden zusätzlich.

| Zustand | Füllung (Leuchtdichte) | Formmerkmal |
| --- | --- | --- |
| Neutral | keine (Karte, 72–100 %) | 1,5px-Rand in `grid` |
| Ladesäule vorhanden | `station-fill` (34 %) | Runder Punkt in `brand` mit weißem Ring, 12px (`brand` auf `station-fill` 5,4:1) |
| Angetippt (Finger liegt auf) | `accent-tint` (61 %) | 2px-Rand in `accent`, gestrichelt |
| Wohnzelle | keine | 3px-Rand in `ink`, durchgezogen |
| Wunschzelle | `accent` (16 %) | Weiße Nummer 1, 2 oder 3 in der Mitte, 1px-Rand in Weiß |

Hinweis: Zwei benachbarte Ladesäulen-Zellen trennt nur die Rasterkante mit 1,7:1 (`grid` auf `station-fill`). Die Zellen bleiben trotzdem als Block erkennbar, und jede trägt ihren eigenen Punkt.

### Kombinationen

Eine Zelle kann zwei Rollen haben. Dann gilt:

- **Wunsch + Ladesäule:** Füllung `accent`, der Ladesäulen-Punkt bleibt sichtbar (oben rechts in der Zelle statt in der Mitte, damit er die Nummer nicht verdeckt).
- **Wohnort + Wunsch:** Füllung `accent` mit Nummer, darüber der 3px-Rand in `ink`. Damit der Rand sich klar abhebt (`ink` auf `accent` nur 3,7:1), liegt zwischen beiden ein 2px-Rand in Weiß. Technisch: die Wohnzelle als eigene Ebene über den Wunschzellen.
- **Wohnort + Ladesäule:** Füllung `station-fill`, Punkt, 3px-Rand in `ink` (7,0:1 zur Füllung).

### Antippen

- **Rückmeldung beim Aufsetzen des Fingers,** nicht erst beim Loslassen: Die Zelle wechselt sofort in „Angetippt“.
- **Auswahl beim Loslassen,** aber nur, wenn sich der Finger weniger als 10px bewegt hat. Bewegt er sich weiter, ist es ein Verschieben der Karte: Die Markierung verschwindet ohne Auswahl.
- Ein zweites Tippen auf eine Wunschzelle entfernt den Wunsch. Die Nummern rücken nach (aus 1, 2, 3 wird nach Entfernen der 2 wieder 1, 2).
- Popups (z. B. „Ihr Wohnort“) öffnen sich an der Zelle, aus der sie kommen, und schließen dorthin.

### Legende und Quellen

Unten links steht eine kleine Legende auf `surface-glass` mit genau diesen fünf Zuständen, jeweils als Mini-Zelle mit Text. Am Handy ist sie eingeklappt: Sichtbar ist nur der Knopf „Legende“ (mindestens 44 × 44px, `aria-expanded`, `aria-controls`). Antippen klappt die Liste nach oben auf, erneutes Antippen klappt sie zu; jeder Besuch beginnt eingeklappt. Ab Breakpoint `wide` (768px) ist sie immer offen, ohne Knopf (#28). Die Quellenangaben (basemap.de © GeoBasis-DE / BKG CC BY 4.0, Stadt Frankfurt DL-DE BY 2.0, Bundesnetzagentur CC BY 4.0) stehen in `caption` unten links unter der Legende, darüber die Zeile „Datenschutz · Impressum · Quellen“ (Zeilenhöhe 1,5rem, damit die Links mindestens 24px hoch antippbar sind, WCAG 2.2). Am Handy steht die Kurzform („© GeoBasis-DE/BKG · Stadt Frankfurt · BNetzA · Leaflet“, jeweils verlinkt) über die volle Breite, zusammen zwei Zeilen (auf 375px drei); ab 768px die lange Fassung, höchstens 20rem breit. Die vollständigen Angaben stehen auf der Seite Quellen (#12). Legende und Quellen halten denselben Abstand zum Kartenrand (`space-3`) und rücken mit dem Sheet nach oben.

## Layout

- **Mobil zuerst.** Die Karte füllt den Bildschirm. Das Formular liegt als Bottom-Sheet darüber: `surface-raised`, obere Ecken `radius-lg`, Innenabstand `space-4` links und rechts.
- **Sicherer Bereich:** `viewport-fit=cover` im Viewport-Meta-Tag; unten im Sheet `padding-bottom: max(var(--space-4), env(safe-area-inset-bottom))`, damit der Home-Balken des iPhones nichts verdeckt.
- **Gleiche Kanten:** Text, Felder und Buttons im Sheet stehen auf denselben Linien links und rechts (16px). Nichts ragt auf einer Seite hinaus.
- **Ab 768px Breite** wird das Sheet zur festen Seitenleiste links (Breite 400px). Die Karte füllt den Rest.
- Abstände nur aus der Skala: `space-1`, `space-2`, `space-3`, `space-4`, `space-6`, `space-8`.

### Ablauf

| Ansicht | Überschrift | Haupt-Button |
| --- | --- | --- |
| Start | Wo fehlt Ihnen eine Ladesäule? | Befragung starten |
| 1 Wohnort | Wo wohnen Sie? | Wohnort bestätigen |
| 2 Ihr Auto | Ihr Auto und Ihr Stellplatz | Weiter zu den Wunschorten |
| 3 Wunschorte | Wo fehlt Ihnen eine Ladesäule? | Antwort senden |
| Danke | Danke für Ihre Antwort | Karte ansehen |
| Schon teilgenommen (#11) | Sie haben schon teilgenommen | Karte ansehen |

- **Startansicht:** zwei, drei Sätze: wer fragt (Frankfurt UAS), was mit der Antwort passiert (geht an das ASE, keine Zusage), dass auch Menschen ohne E-Auto gefragt sind, und der Datenschutz-Kurzhinweis. Dazu eine harte Angabe: „3 Schritte, keine Anmeldung.“
- **Schrittanzeige** im Stil `title`: „Schritt 2 von 3“ über der Überschrift. Jeder Schritt hat einen Zurück-Link oben links. Man kann jeden Schritt verlassen, nichts sperrt.
- **Pro Ansicht ein Haupt-Button** (`brand`, volle Breite). Er ist erst aktiv, wenn der Schritt vollständig ist. Darunter steht in `caption`, was noch fehlt.
- **Schritt 3** zeigt die gewählten Orte als Liste (Nummer und „Entfernen“). Diese Liste ist zugleich die Zusammenfassung vor dem Senden. Ein extra Bestätigungsdialog entfällt. Unter jedem Ort steht das Auswahlfeld für den Standorttyp über die volle Breite, damit die längste Antwort nicht abgeschnitten wird. Die Antworten: „Am Straßenrand“, „Supermarkt- oder Geschäftsparkplatz“, „Quartiersgarage oder Parkhaus“, „Wohnanlage oder Hof“, „Bahnhof oder Park-and-Ride“. Das Auswahlfeld beginnt leer („Bitte wählen“), der Standorttyp ist Pflicht. Steht das Sheet auf „klein“, ist die Liste ausgeblendet; dann steht im Fuß der Textlink „Liste öffnen“, der das Sheet auf „groß“ stellt (wie Mockup 06).
- **Kommentar:** freiwillig, Zähler „Noch … von 280 Zeichen“, darunter: „Bitte keine persönlichen Angaben wie Namen oder Adressen. Ihr Kommentar wird nicht veröffentlicht.“
- **Danke** sagt zusätzlich: „Aus diesem Browser ist keine zweite Antwort möglich.“ (#11)
- **Schon teilgenommen** (#11) erscheint, wenn der Browser schon geantwortet hat, und erklärt die Sperre in einem Satz: Pro Browser nehmen wir eine Antwort an, damit niemand allein das Ergebnis verschiebt; der Browser merkt sich das selbst, der Server speichert dazu nichts.

### Bottom-Sheet: Rastpunkte und Bewegung

Das Sheet hat drei Rastpunkte:

| Rastpunkt | Höhe | Wann |
| --- | --- | --- |
| Klein | Griff, Überschrift und Haupt-Button sichtbar (ca. 160px + sicherer Bereich) | Schritte 1 und 3, damit die Karte frei ist |
| Mittel | 50 % der Höhe, aber mindestens 160px Inhalt zwischen Kopf und Fuß | Startansicht, Danke |
| Groß | bis 24px unter den oberen Rand | Schritt 2 (Formular) |

- **Griff:** 36 × 5px, `line`, oben mittig. Die Antippfläche um den Griff ist 44px hoch. Tippen auf den Griff wechselt zum nächsten Rastpunkt (für alle, die nicht ziehen wollen oder können).
- **Ziehen folgt dem Finger 1:1** (Version 1) und merkt sich, wo gegriffen wurde. Ziehflächen sind Griff und Kopf des Sheets (`touch-action: none` nur dort); im Inhalt wird normal gescrollt, Buttons im Kopf bleiben Buttons. Die Karte bleibt währenddessen bedienbar. Das Sheet lässt sich nicht kleiner als „klein“ und nicht größer als „groß“ ziehen.
- **Loslassen (Version 1):** Das Sheet rastet am nächstgelegenen Rastpunkt ein, mit dem CSS-Übergang von 250 ms (bei „Bewegung reduzieren“ ohne Übergang).
- **Loslassen mit Schwung (nach dem Go-Live):** Aus der Geschwindigkeit wird der Endpunkt hochgerechnet (`Endpunkt = Position + (v / 1000) · 0,998 / (1 − 0,998)`). Das Sheet rastet am Punkt, der dem hochgerechneten Endpunkt am nächsten liegt. Ein kurzer Wisch nach oben reicht dann, um das Sheet ganz zu öffnen.
- **Formularfelder:** Wird ein Auswahlfeld oder das Kommentarfeld angetippt, während das Sheet auf „klein“ oder „mittel“ steht, geht es auf „groß“, damit die Tastatur von iOS nichts verdeckt.
- **Feder statt fester Dauer (nach dem Go-Live):** Das Sheet läuft mit der Geschwindigkeit des Fingers weiter (Dämpfung 0,8, Ansprechzeit 0,3 s). Ohne vorangegangenen Wisch, etwa beim Schrittwechsel, ohne Überschwingen (Dämpfung 1,0, Ansprechzeit 0,35 s).
- **Unterbrechbar:** Wer das Sheet während der Bewegung greift, hält es an der aktuellen Stelle fest. Jede neue Bewegung startet am aktuellen Wert, nie am Ziel.
- **Weicher Anschlag (nach dem Go-Live):** Über den obersten Rastpunkt hinaus folgt das Sheet nur noch gebremst und federt zurück. In Version 1 hält es am Rastpunkt fest an.
- **Gleicher Weg hin und zurück:** Das Sheet kommt von unten und geht nach unten. Der nächste Schritt schiebt sich von rechts herein, „Zurück“ schiebt ihn nach rechts hinaus.
- **Umsetzung ohne neue Abhängigkeit:** Version 1 ändert die Höhe des Sheets mit einem CSS-Übergang von 250 ms; einfaches Ziehen gehört dazu. Nach dem Go-Live: eine kleine, selbst geschriebene Federfunktion mit `requestAnimationFrame` (etwa 30 Zeilen) für Schwung und Feder. Tippen auf den Griff (fester Rastpunkt ohne Ziehen) ist die Rückfallebene und muss immer funktionieren.

### Rückmeldung bei Berührung

- Buttons und Chips reagieren beim Aufsetzen: `transform: scale(0.97)` in 100 ms. Beim Loslassen zurück.
- Mit Maus (`@media (hover: hover)`): Buttons werden auf Hover etwas dunkler (`brand-strong`), Links bekommen eine Unterstreichung.
- Kein Einblenden beim Scrollen, kein Parallax, keine Dauerschleifen, keine Konfetti-Animation nach dem Senden.

## Mockups

![Alle Ansichten im Überblick](mockups/00-uebersicht.png)

Die Bilder zeigen jede Ansicht am Handy (390 × 844 Punkte) mit der echten Hintergrundkarte, dem echten Raster und den echten Ladesäulen. Sie entstehen aus dem Prototyp [mockups/prototyp.html](mockups/prototyp.html); im Browser geöffnet ist er bedienbar und enthält rechts eine Kurzfassung dieses Konzepts. Die Wohn- und Wunschzellen in den Bildern sind Beispiele.

| Bild | Ansicht | Was es zeigt |
| --- | --- | --- |
| [01](mockups/01-start.png) | Start | Ganz Sossenheim, Zoom-Hinweis oben, Sheet auf mittlerer Höhe |
| [02](mockups/02-wohnort.png) | 1 Wohnort | Zoomstufe 15, Button gesperrt, „Es fehlt noch: Ihr Wohnort.“ |
| [03](mockups/03-wohnort-gewaehlt.png) | 1 Wohnort gewählt | Wohnzelle mit dickem Rand, Button aktiv |
| [04](mockups/04-auto.png) | 2 Ihr Auto | Sheet groß, eine Frage beantwortet, die andere fehlt noch |
| [05](mockups/05-wunschorte.png) | 3 Wunschorte, Karte | Alle Zellzustände auf einmal: Ladesäule, angetippt, Wohnort, Wunsch, Wunsch + Ladesäule |
| [06](mockups/06-wunschorte-liste.png) | 3 Wunschorte, Liste | Sheet groß: Orte mit Standorttyp, Kommentar mit Zähler |
| [07](mockups/07-wunschorte-hinweis.png) | 3 Hinweis | Viertes Antippen: Hinweis in der Hinweiszeile oben |
| [08](mockups/08-senden.png) | Wird gesendet | Button gesperrt mit „Wird gesendet …“ |
| [09](mockups/09-senden-fehler.png) | Fehler beim Senden | Fehlermeldung in `danger` unter dem Button |
| [10](mockups/10-danke.png) | Danke | Bestätigung, Hinweis auf keine zweite Antwort |
| [11](mockups/11-schon-teilgenommen.png) | Schon teilgenommen | Sperre aus #11 mit Begründung |

**Neu erzeugen** (macOS mit Google Chrome, aus dem Projektordner): `sh docs/mockups/render.sh`. Das Übersichtsbild `00-uebersicht.png` ist von Hand zusammengestellt und muss danach neu gemacht werden. Die Kacheln lädt Chrome dabei von basemap.de; Quellenangabe: © GeoBasis-DE / BKG (2026), CC BY 4.0. Die Geodaten stehen fest im Prototyp. Ändern sich `data/*.geojson`, muss der Prototyp neu aufgebaut werden.

**Entschieden nach den Mockups (#28, 09.12.2026):** Bei mittlerer Sheet-Höhe verdeckte die Legende rund ein Drittel der freien Karte. Sie ist am Handy jetzt immer eingeklappt, unabhängig von der Sheet-Höhe (siehe „Legende und Quellen“).

## Schrift

Systemschrift, ohne eingebettete Schriftdateien und ohne CDN. Sie lädt sofort, sieht auf jedem Handy vertraut aus und braucht keinen Fremdserver wie Google Fonts. Das hält den Datenschutzhinweis kurz. Auf Apple-Geräten liefert `system-ui` automatisch San Francisco samt optischer Größen; SF-Pro-Dateien werden aus Lizenzgründen nicht eingebunden.

Größen und Gewichte nur aus den Textstilen unten. Eingabefelder nie unter 16px.

- **Hierarchie aus Größe, Gewicht und Zeilenhöhe zusammen,** nicht aus Größe allein. Betonung über Gewicht (600), nicht über Farbe.
- **Laufweite passt zur Größe:** große Schrift leicht enger, kleine leicht weiter, Fließtext neutral. Nie ein Wert für alle.
- **Zeilenhöhe umgekehrt zur Größe:** eng bei Überschriften, luftig im Fließtext.
- **Größen in `rem`**, damit die Seite mitwächst, wenn jemand im Browser eine größere Schrift eingestellt hat. Das Layout darf dabei nicht brechen.
- **Zahlen in Tabellenziffern** (`font-variant-numeric: tabular-nums`) für Zeichenzähler („120 / 280“) und die Nummern der Wunschzellen, damit nichts springt.
- Zeilen im Fließtext höchstens etwa 60 Zeichen breit.

## Formen und Bildsprache

- **Eckig = Raster, rund = Aktion.** Zellen und Felder haben kleine Radien (`radius-sm`), Buttons sind Pillen (`radius-pill`). Sheet und Popups: `radius-lg` bzw. `radius-md`. Keine weiteren Radien.
- **Ein Button-Stil:** Haupt-Button gefüllt in `brand`, Neben-Aktionen als Textlink in `brand`. Kein dritter Stil.
- **Kein Icon-Set.** Text-Labels statt Symbole. Einzige Bildzeichen: der runde Ladesäulen-Marker und die Nummern der Wunschzellen.
- **Keine Fotos von Personen**, keine Stockbilder, keine Verläufe, keine Effekte. Für Flyer und Plakat trägt ein Ausschnitt des Rasters das Motiv: Wunschzellen orange mit Nummer, Ladesäulen-Zellen graublau.

## Material und Tiefe

Was über der Karte liegt, ist eine eigene Ebene. Wie stark sie sich abhebt, zeigt ihre Rolle:

| Ebene | Material | Schatten |
| --- | --- | --- |
| Bottom-Sheet, Seitenleiste | `surface-raised`, deckend (Formular braucht volle Lesbarkeit) | `shadow-lg` |
| Popups | `surface-raised`, deckend | `shadow-md` |
| Legende, Kartenknöpfe (Zoom) | `surface-glass`: Weiß zu 92 % + `backdrop-filter: blur(16px) saturate(160%)` | `shadow-sm` |

- **Keine zwei durchscheinenden Flächen übereinander.** Wird das Sheet groß, rutscht die Legende nicht darunter, sondern wird ausgeblendet.
- **92 % Deckkraft:** Damit bleibt `ink-muted` auch über schwarzen Kartenstellen bei mindestens 5,8:1. Weniger Deckkraft nur nach neuer Messung.
- Ohne `backdrop-filter`-Unterstützung (`@supports`) und bei „Transparenz reduzieren“ wird `surface-glass` deckend weiß.
- Statt einer harten Linie unter fest stehenden Elementen: ein weicher Schatten, nur dort, wo wirklich etwas überlappt.

## Wortmarke und Print

Es gibt noch kein Logo. Bis dahin ist die Wortmarke der Name in Systemschrift: „Ladewunsch“ fett, „Sossenheim“ normal, in `ink` auf hellem Grund oder weiß auf `brand`.

Für Flyer, Plakat und QR-Anhänger:
- Große Fläche in `brand`, darauf der Titel in Weiß, groß gesetzt (der Titel ist das Bild).
- Der QR-Code steht auf Weiß in einem Rahmen in `accent`. Das ist der eine Aufruf.
- Darunter in einer Zeile: wer fragt (Frankfurt UAS), wohin die Ergebnisse gehen (ASE) und bis wann teilgenommen werden kann.
- Auf Druck gelten dieselben Formregeln: Wunschzellen im Motiv tragen Nummern, damit es auch schwarz-weiß kopiert lesbar bleibt.

## Barrierefreiheit

- **Text** erreicht mindestens 4,5:1 auf seinem Grund. Die Werte stehen in den Token-Notizen.
- **Bedienbare Flächen und Kartenkanten** erreichen mindestens 3:1 zur Umgebung. Deshalb ist die Rasterkante jetzt `grid` statt `line` (`line` erreicht auf der grauen Karte nur 1,0:1). `grid` erreicht 3,4:1 zu den grauen Siedlungsflächen und 4,6:1 zu Weiß.
- **Antippflächen mindestens 44 × 44px** (`touch-min`). Das gilt auch für Chips, Radio-Zeilen, den Sheet-Griff und „Entfernen“-Links. Zwischen zwei Antippflächen mindestens 8px.
- **Nie Farbe allein:** Wunschzellen tragen Nummern, die Wohnzelle hat einen dicken Rand, Ladesäulen-Zellen einen Punkt, angetippte Zellen einen gestrichelten Rand. Die Legende benennt jeden Zustand.
- **Fokusrahmen:** 2px in `brand` mit 2px Abstand (`outline-offset`), sichtbar für alle bedienbaren Elemente, auch auf dem marineblauen Button.
- **Fehlermeldungen** stehen als Text beim betroffenen Feld, nicht nur als roter Rand. Sie erscheinen beim Verlassen des Felds bzw. beim Tippen auf den Haupt-Button, nicht schon beim ersten Tastendruck.
- **Tastatur und Screenreader (nach dem Go-Live):** Die Karte bekommt einen Tastaturmodus: Pfeiltasten bewegen einen Fokusrahmen von Zelle zu Zelle, Enter wählt. Die Zelle wird mit ihrem Zustand angesagt („Ladesäule vorhanden“, „Wunsch 2“). Ohne diesen Modus wäre die Befragung für Menschen ohne Maus oder Touch nicht nutzbar. *(Offen: wie man eine Zelle ohne Kartenbild verständlich benennt, z. B. über eine nahe Straße aus den Rasterdaten.)*
- **Weniger Bewegung** (`prefers-reduced-motion: reduce`): Sheet und Schrittwechsel blenden in 150 ms über statt zu schieben. Kein Federn, kein Überschwingen. Die Rückmeldung beim Antippen bleibt, als Farbwechsel ohne Skalierung.
- **Transparenz reduzieren** (`prefers-reduced-transparency: reduce`): `surface-glass` wird deckend, kein Weichzeichner.
- **Mehr Kontrast** (`prefers-contrast: more`): `ink-muted` wird `ink`, `line` wird `grid`, Sheet und Legende bekommen einen 1px-Rand in `ink`.

## Für die Umsetzung

Die Tokens werden als CSS-Variablen unter `:root` angelegt (`--surface`, `--brand`, `--space-4`, `--radius-pill` …). Im Code werden keine Farbwerte direkt geschrieben, nur Variablen. Für die Karte (Leaflet) liest JavaScript die Werte mit `getComputedStyle(document.documentElement).getPropertyValue("--accent")`, damit auch die Zellfarben nur an einer Stelle stehen.

## Tokens als CSS

```css
:root {
  color-scheme: light;

  /* Farben */
  /* Palette: #021024 · #052659 · #5483B3 · #7DA0CA · #C1E8FF, dazu Orange für den Wunsch */
  --surface: #f3f6fa;
  --surface-raised: #ffffff;
  --surface-glass: rgb(255 255 255 / 0.92);
  --ink: #021024;
  --ink-muted: #3e5c80;      /* abgeleitet: #5483B3 schafft als Text nur 4,0:1 */
  --line: #d3deeb;           /* abgeleitet, nur Trennlinien */
  --grid: #4a78a8;           /* abgeleitet: #5483B3 schafft auf der grauen Karte nur 2,9:1 */
  --brand: #052659;
  --brand-strong: #021024;
  --brand-tint: #c1e8ff;
  --station-fill: #7da0ca;   /* Graublau: Zellen mit Ladesäule */
  --accent: #b4500a;
  --accent-tint: #f6c49b;
  --disabled: #e1e8f0;       /* abgeleitet, gesperrter Button */
  --danger: #b42318;

  /* Abstände */
  --space-1: 4px;
  --space-2: 8px;
  --space-3: 12px;
  --space-4: 16px;
  --space-6: 24px;
  --space-8: 32px;

  /* Formen */
  --radius-sm: 6px;
  --radius-md: 12px;
  --radius-lg: 20px;
  --radius-pill: 999px;
  --touch-min: 44px;

  /* Tiefe */
  --shadow-sm: 0 1px 2px rgb(29 43 48 / 0.12);
  --shadow-md: 0 4px 12px rgb(29 43 48 / 0.14);
  --shadow-lg: 0 -2px 24px rgb(29 43 48 / 0.16);

  /* Bewegung (Federwerte für das Sheet stehen im JavaScript, siehe Layout) */
  --dur-press: 100ms;
  --dur-fade: 150ms;
  --ease-out: cubic-bezier(0.2, 0.8, 0.2, 1);

  /* Schrift */
  --font-sans: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
}

@media (prefers-reduced-transparency: reduce) {
  :root { --surface-glass: #ffffff; }
}

@media (prefers-contrast: more) {
  :root { --ink-muted: var(--ink); --line: var(--grid); }
}
```

**Breakpoint `wide`: 768px.** Ab dieser Breite wird das Sheet zur Seitenleiste, die Legende ist immer offen und die Quellen stehen in der langen Fassung. Der Wert ist bewusst keine CSS-Variable: `var()` funktioniert in `@media` nicht. Er steht deshalb in `style.css` direkt in den Abfragen `@media (min-width: 768px)` und im JavaScript als `WIDE_QUERY` in `static/js/state.js`. Ein Test prüft, dass beide übereinstimmen.

### Farben im Detail

Alle Kontraste nach WCAG 2.2 berechnet. „Karte“ meint die häufigste Fläche der basemap.de-Kacheln (Web Raster Grau) über Sossenheim, die Siedlungsfläche `#dddddd`. Straßen und Freiflächen sind weiß. Gemessen am 02.12.2026 an Kacheln der Zoomstufen 13, 15 und 17.

| Variable | Wert | Verwendung |
| --- | --- | --- |
| `--surface` | `#f3f6fa` | Seitenhintergrund, ruhige Infokästen. Weiß mit leichtem Blaustich, abgeleitet aus der Palette. |
| `--surface-raised` | `#ffffff` | Bottom-Sheet mit dem Formular, Popups. |
| `--surface-glass` | Weiß, 92 % | Legende und Kartenknöpfe. `ink-muted` darauf mindestens 5,8:1, auch über schwarzen Kartenstellen. |
| `--ink` | `#021024` | Nachtblau. Fließtext und Überschriften (17,6:1 auf surface). Auf der Karte: Rand der Wohnzelle (3px, ohne Füllung, 14,0:1 zur Karte). |
| `--ink-muted` | `#3e5c80` | Hilfstexte, Zeichenzähler, Legende, Quellenangaben. 6,4:1 auf surface, 6,9:1 auf surface-raised. Abgeleitet, weil Mittelblau als Text zu hell ist. |
| `--line` | `#d3deeb` | Nur Trennlinien. Nie für Text, nicht auf der Karte, nicht als Feldrahmen (unter 3:1). |
| `--grid` | `#4a78a8` | Abgedunkeltes Mittelblau (`#5483B3` erreicht auf der grauen Karte nur 2,9:1). Rasterkanten (1,5px), Rahmen von Eingabefeldern. 3,4:1 zur Karte, 4,6:1 zu Weiß, 1,7:1 zu station-fill. |
| `--brand` | `#052659` | Marineblau: Haupt-Button, Links, Fokusrahmen, Ladesäulen-Marker. Weißer Text darauf 14,7:1. Als Link auf surface 13,6:1. |
| `--brand-strong` | `#021024` | Nur Hover-Zustand des Haupt-Buttons (mit Maus), gleich `ink`. Weißer Text darauf 19,1:1. |
| `--brand-tint` | `#c1e8ff` | Hellblau: Hinweise, gewählte Radio-Zeile. `ink` darauf 14,7:1. Nicht auf der Karte: Auf den grauen Siedlungsflächen wäre es kaum zu sehen (1,05:1). |
| `--station-fill` | `#7da0ca` | Graublau aus der Palette: Füllung der Zellen mit Ladesäule. 2,0:1 zur Karte, 2,7:1 zu Weiß. Ladesäulen-Punkt `brand` darauf 5,4:1, `ink` (Rand der Wohnzelle) 7,0:1. Leuchtdichte 34 %: zwischen angetippt (61 %) und Wunsch (16 %). |
| `--accent` | `#b4500a` | Orange, die einzige warme Farbe. Wunschzellen: volle Füllung mit weißer Nummer 1–3 (5,1:1). Sonst sparsam für den einen Aufruf, z. B. den QR-Rahmen auf dem Flyer. 3,8:1 zur Karte, 5,1:1 zu Weiß. |
| `--accent-tint` | `#f6c49b` | Hellorange: angetippte Zelle vor der Auswahl, immer mit gestricheltem Rand in `accent` (3,3:1). Hintergrund des Hinweises zu den Wunschorten (`ink` darauf 12,1:1). |
| `--disabled` | `#e1e8f0` | Gesperrter Haupt-Button. `ink-muted` darauf 5,6:1. |
| `--danger` | `#b42318` | Nur Fehlermeldungen: Text und Rahmen des betroffenen Felds (6,6:1 auf Weiß). Nie als große Fläche. |

### Textstile

| Stil | Größe / Zeilenhöhe | Gewicht | Laufweite | Verwendung |
| --- | --- | --- | --- | --- |
| `display` | 1,75rem (28px) / 1,2 | 700 | −0,01em | Titel der Startansicht und des Flyers. Einmal pro Ansicht. |
| `title` | 1,25rem (20px) / 1,3 | 600 | −0,005em | Überschrift im Bottom-Sheet, Schrittanzeige. |
| `body` | 1rem (16px) / 1,5 | 400 | 0 | Fließtext und Eingabefelder. Nie kleiner als 16px in Formularen, sonst zoomt iOS beim Antippen. |
| `label` | 0,875rem (14px) / 1,43 | 600 | 0 | Feldbeschriftungen, Chips für den Standorttyp, Legende. |
| `button` | 1rem (16px) / 1,25 | 600 | 0 | Beschriftung von Buttons. |
| `caption` | 0,8125rem (13px) / 1,4 | 400 | +0,01em | Quellenangaben, Zeichenzähler, Datenschutz-Kurzhinweis. In ink-muted. |

## Was sich gegenüber der Fassung vom 02.12.2026 geändert hat

- **Rasterkante:** neues Token `grid`, weil `line` auf der Karte kaum sichtbar war (1,4:1 statt mindestens 3:1).
- **Farben:** Blau-Palette in fünf Stufen statt Petrol für alles Bestehende; Orange bleibt als einzige warme Farbe für den Wunsch. Vier Werte für Textkontrast abgeleitet, Rot nur für Fehler.
- **Zellzustände:** Von hell nach dunkel Quadrat, Ladesäule, angetippt, Wunsch. „Angetippt“ hat einen gestrichelten Rand, weil es fast so hell ist wie die Ladesäulen-Zelle. Neu sind die Regeln für Zellen mit zwei Rollen.
- **Antippen:** Rückmeldung beim Aufsetzen, Auswahl beim Loslassen, Abgrenzung zum Verschieben der Karte.
- **Bottom-Sheet:** drei Rastpunkte, Ziehen mit Schwung, unterbrechbar, Rückfallebene ohne Ziehen.
- **Material:** Legende halbtransparent mit gemessener Mindestdeckkraft, Sheet bleibt deckend.
- **Schrift:** Laufweite je Stil, Größen in `rem`, Tabellenziffern.
- **Barrierefreiheit:** 3:1 für Kanten, Tastaturmodus für die Karte, Regeln für weniger Bewegung, weniger Transparenz und mehr Kontrast.
- **Sprache:** Regeln für Button- und Überschriftentexte, Tabelle der vier Rückmeldungsarten.
- **Layout:** Ablauf mit allen Ansichten, sicherer Bereich am iPhone, Seitenleiste ab 768px.
- **Neue Tokens:** `surface-glass`, `grid`, `brand-strong`, `disabled`, `space-3`, `space-8`, `radius-lg`, Schatten und Bewegung.
- **Hintergrundkarte (nach dem Handy-Test, 02.12.2026):** basemap.de Web Raster Grau (BKG) statt OpenStreetMap, Kontraste zur Karte neu gemessen. Rasterkante 1,5px. Die Karte reicht bis unter die Statusleiste. Quellenangabe am Handy in Kurzform. Rasterkante `grid` auf `#4a78a8` abgedunkelt (3,4:1). Neues Token `station-fill` (Graublau) für Ladesäulen-Zellen; `brand-tint` nur noch für Hinweise und Radio-Zeilen.
- **Mockups (03.12.2026):** Bilder aller Ansichten in `docs/mockups/`, erzeugt aus dem Prototyp. Dabei festgelegt: Ansicht „Schon teilgenommen“ (#11), der Hinweis „schon 3 Orte“ steht in der Hinweiszeile auf der Karte, Sendefehler unter dem Button, kürzere Standorttyp-Texte, Kommentar-Hinweis und Danke-Text.
- **Umsetzung #10/#11 (05.–07.12.2026, nach Handy-Test):** Einfaches Ziehen des Sheets gehört zu Version 1, Schwung und Feder kommen nach dem Go-Live. „Mittel“ zeigt mindestens 160px Inhalt. Formularfeld angetippt → Sheet „groß“. Link „Liste öffnen“ (Sheet „groß“) in Schritt 3 bei kleinem Sheet, weil die Standorttypen sonst nicht zu sehen sind. Standorttyp ohne Vorauswahl. Admin-Weg über `#admin` mit Passwortfeld (docs/schutzkonzept.md).
- **Datenschutz, Impressum, Quellen #12 (09.12.2026):** Drei Textseiten (`/datenschutz`, `/impressum`, `/quellen`) mit demselben Stylesheet, eine Spalte von höchstens 40rem, Link „Zurück zur Karte“. Die Links dazu stehen in der Quellenangabe auf der Karte (eigene Zeile, halbfett) und im Sheet nur in der Start- und der Danke-Ansicht. Über „Antwort senden“ steht in Schritt 3 der Kurzhinweis „Wir speichern nur Rasterzellen, keine Adresse und keine IP.“ mit Link. Kommentar-Hinweis jetzt: „Bitte keine Namen oder Adressen eintragen.“
- **Quellenangabe am Handy (09.12.2026, #12):** Neben der Legende brauchte die Quellenangabe 5 Zeilen. Jetzt steht sie unten links unter der Legende in voller Breite: Linkzeile nicht mehr fett, Leaflet am Ende der Kurzform.
- **Legende einklappbar (09.12.2026, #28):** Am Handy eingeklappt mit Knopf „Legende“, ab 768px offen. Breakpoint `wide` als benannter Wert dokumentiert und im JavaScript als `WIDE_QUERY` geteilt. Umgesetzt mit `<button>` und `state.legendOpen` statt `<details>`: Desktop offen und Handy zu bräuchte bei `<details>` ohnehin JavaScript, und `aria-controls` braucht eine eigene Liste mit `id`.
