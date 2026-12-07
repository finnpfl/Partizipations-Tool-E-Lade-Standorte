# Schutzkonzept: Mehrfachteilnahme

Wie verhindert das Tool, dass einzelne Personen das Ergebnis dominieren? (Issues #7 und #11)

## Zwei Stufen

1. **Weiche Hürde im Browser (#11).** Nach dem erfolgreichen Senden legt die Seite im Browser eine Merkmarke ab (`localStorage`, Schlüssel `ladewunsch-teilgenommen`, Wert `1`). Beim nächsten Besuch zeigt sie „Sie haben schon teilgenommen“ statt des Formulars. Die Marke enthält kein Datum und keine Kennung, ist kein Cookie und wird nie an den Server geschickt. Mehr als 3 Wunschzellen lassen sich im Formular nicht wählen; die API prüft das zusätzlich.
2. **Harte Grenze auf dem Server (#7).** Das Rate-Limit nimmt höchstens 20 Anfragen pro Stunde von derselben Verbindung an. Gezählt wird nur im Arbeitsspeicher und mit einem gesalzenen Hash statt der IP-Adresse. Nach einem Neustart ist der Zähler leer.

## Grenzen

Die Sperre im Browser lässt sich leicht umgehen: anderer Browser, privates Fenster, Browserdaten löschen. Das ist **gewollt**. Die Befragung soll ohne Anmeldung und ohne personenbezogene Daten funktionieren, und eine echte Prüfung „eine Person, eine Antwort“ ginge nur mit Anmeldung oder Speicherung von Merkmalen wie der IP. Die Hürde hält ehrliche Teilnehmende davon ab, versehentlich doppelt zu antworten. Gegen gezieltes Fluten schützt das Rate-Limit. Auch das ist keine vollständige Sperre: Mehrere Mobilfunknutzer:innen können sich eine IP teilen (deshalb 20 statt 10), und wechselnde IPs umgehen es. Auffällige Häufungen in einzelnen Zellen sind deshalb bei der Auswertung mit Augenmaß zu prüfen.

## Admin-Weg

Für Tests ruft das Projektteam die Seite mit `…/#admin` auf und gibt den Admin-Schlüssel in ein Passwortfeld ein. Der Teil nach `#` geht nie an den Server; die Seite entfernt ihn sofort aus der Adresszeile. Der Schlüssel bleibt nur im Arbeitsspeicher (nicht in der URL, nicht in `localStorage`) und ist nach dem Neuladen weg. Im Admin-Modus wird die Sperre übersprungen und keine Merkmarke gesetzt. Admin-Antworten sind in der Datenbank mit `is_admin = 1` markiert, vom Rate-Limit ausgenommen und aus allen öffentlichen Ausgaben und Exporten herausgefiltert.
