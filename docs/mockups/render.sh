#!/bin/sh
# Erzeugt die Mockup-Bilder in docs/mockups/ aus prototyp.html.
# Aufruf aus dem Projektordner:  sh docs/mockups/render.sh
#
# Jede Ansicht ist über einen Anker erreichbar, z. B. prototyp.html#mock-danke.
# Chrome läuft ohne Fenster (headless) und fotografiert sie in Handygröße
# (390 × 844 Punkte, doppelte Auflösung). Die Kacheln von basemap.de werden
# dabei aus dem Internet geladen; das passiert nur hier beim Erzeugen der
# Bilder, nicht in der App-Laufzeit des Servers.

set -e
CHROME="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
DIR="$(cd "$(dirname "$0")" && pwd)"

# Eigenes Chrome-Profil als Zwischenspeicher: Im ersten Durchgang laden die
# Kacheln, im zweiten kommen sie aus dem Speicher und sind sicher auf dem Bild.
PROFILE="${TMPDIR:-/tmp}/ladewunsch-mockups-chrome"

for pass in 1 2; do
n=0
for scene in start wohnort wohnort-gewaehlt auto wunschorte wunschorte-liste \
             wunschorte-hinweis senden senden-fehler danke schon-teilgenommen; do
  n=$((n + 1))
  out="$DIR/$(printf '%02d' "$n")-$scene.png"
  "$CHROME" --headless=new --disable-gpu --hide-scrollbars \
    --window-size=390,844 --force-device-scale-factor=2 \
    --virtual-time-budget=8000 --user-data-dir="$PROFILE" \
    --screenshot="$out" "file://$DIR/prototyp.html#mock-$scene" 2>/dev/null
  if [ "$pass" = 2 ]; then echo "$out"; fi
done
done
