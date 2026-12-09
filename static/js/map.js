/* Ladewunsch Sossenheim – Karte (Issue #9, Auswahl seit #10)
 *
 * Zeigt Stadtteilgrenze, 250-m-Raster und Ladesäulen auf der
 * Hintergrundkarte basemap.de Web Raster Grau (BKG). Ein Tipp auf eine Zelle
 * geht an onCellSelected() in survey.js; die Karte selbst merkt sich nichts.
 * Wie Zellen aussehen (Wohnort, Wunsch), liest sie aus state (state.js):
 * renderMap() zeichnet nach jeder Änderung neu.
 *
 * Gestaltung nach docs/design.md. Farben stehen nur in style.css als
 * CSS-Variablen und werden hier mit token() ausgelesen.
 */
"use strict";

// === 1. Konstanten =========================================================

// Ab dieser Zoomstufe wählt ein Tipp eine Zelle aus. Darunter zoomt ein Tipp
// erst auf die Zelle (Zelle ≈ 80px groß, gut mit dem Finger zu treffen).
const SELECT_MIN_ZOOM = 15;

// Bewegt sich der Finger weiter als diese Strecke (in Pixeln), ist es ein
// Verschieben der Karte und kein Tipp (design.md, „Antippen“).
const TAP_MOVE_TOLERANCE = 10;

// Hat jemand im System „Bewegung reduzieren“ eingestellt?
const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

const ZOOM_HINT_TEXT = "Zum Auswählen heranzoomen oder Quadrat antippen.";

// Die Karte darf so weit nach oben geschoben werden, dass auch die
// südlichsten Zellen über dem Sheet erscheinen (Anteil der Nord-Süd-Ausdehnung).
const SOUTH_EXTRA = 0.6;

const DATA_URLS = {
  boundary: "/data/area_boundary.geojson",
  grid: "/data/grid_250m.geojson",
  stations: "/data/stations.geojson",
};

// basemap.de Web Raster Grau vom Bundesamt für Kartographie und Geodäsie.
// {z}/{y}/{x}: Bei diesem WMTS kommt die Zeile (y) vor der Spalte (x).
// Das Kachelschema GLOBAL_WEBMERCATOR reicht laut WMTSCapabilities.xml
// von Zoomstufe 0 bis 19.
const BASEMAP_URL =
  "https://sgx.geodatenzentrum.de/wmts_basemapde/tile/1.0.0/de_basemapde_web_raster_grau/default/GLOBAL_WEBMERCATOR/{z}/{y}/{x}.png";
const BASEMAP_MAX_ZOOM = 19;

// Quellenangabe unten links unter der Legende, als ein gemeinsamer Text:
// Am Handy steht die Kurzform, ab 768px die lange Fassung (Umschalten per
// CSS, .attr-short / .attr-long). Darüber eine eigene Zeile mit den Links zu
// Datenschutz, Impressum und den vollständigen Quellen (#12). Am Handy
// ergibt das zwei Zeilen.
const LINKS = {
  leaflet: "https://leafletjs.com",
  basemap: "https://basemap.de",
  dlde: "https://www.govdata.de/dl-de/by-2-0",
  ccby: "https://creativecommons.org/licenses/by/4.0/deed.de",
};
const ATTRIBUTION_HTML =
  `<span class="attr-legal">` +
    `<a href="/datenschutz">Datenschutz</a> · ` +
    `<a href="/impressum">Impressum</a> · ` +
    `<a href="/quellen">Quellen</a>` +
  `</span>` +
  `<span class="attr-short">` +
    `<a href="${LINKS.basemap}">© GeoBasis-DE/BKG</a> · ` +
    `<a href="${LINKS.dlde}">Stadt Frankfurt</a> · ` +
    `<a href="${LINKS.ccby}">BNetzA</a> · ` +
  `</span>` +
  `<span class="attr-long">` +
    `<a href="${LINKS.basemap}">© GeoBasis-DE / BKG (2026)</a> <a href="${LINKS.ccby}">CC BY 4.0</a> · ` +
    `Stadtteilgrenze/Raster: Stadt Frankfurt am Main, <a href="${LINKS.dlde}">DL-DE BY 2.0</a> · ` +
    `Ladesäulen: Bundesnetzagentur, <a href="${LINKS.ccby}">CC BY 4.0</a> · ` +
  `</span>` +
  // Leaflet steht in beiden Fassungen am Ende.
  `<a class="attr-leaflet" href="${LINKS.leaflet}">Leaflet</a>`;

// === 2. Farben aus den CSS-Variablen =======================================

// Leaflet zeichnet Zellen als SVG und schreibt die Farbe als Attribut
// (stroke="…"). Dort funktioniert var(--grid) nicht, deshalb lesen wir den
// Wert einmal aus dem Stylesheet aus.
function token(name) {
  return getComputedStyle(document.documentElement).getPropertyValue(name).trim();
}

// === 3. Zellzustände (Tabelle „Zellzustände“ in design.md) =================

// fillOpacity: 0 statt fill: false – die Fläche ist unsichtbar, nimmt aber
// trotzdem Tipps entgegen. Mit fill: false wäre nur der 1px-Rand antippbar.
const CELL_STYLES = {
  neutral: { color: token("--grid"), weight: 1.5, fillOpacity: 0, dashArray: null },
  station: { color: token("--grid"), weight: 1.5, fillColor: token("--station-fill"), fillOpacity: 1, dashArray: null },
  tapped:  { color: token("--accent"), weight: 2, fillColor: token("--accent-tint"), fillOpacity: 1, dashArray: "4 4" },
  wish:    { color: token("--surface-raised"), weight: 1, fillColor: token("--accent"), fillOpacity: 1, dashArray: null },
};

// Wohnzelle: eigene Ebene über dem Raster (design.md, „Kombinationen“).
// Ist sie zugleich Wunsch, liegt unter dem 3px-Rand in ink ein 7px-Rand in
// Weiß. Leaflet zeichnet Ränder mittig auf die Kante, also bleiben innen
// 3,5px − 1,5px = 2px Weiß zwischen ink und der orangen Füllung sichtbar.
const HOME_STYLE = { color: token("--ink"), weight: 3, fill: false, interactive: false, pane: "home" };
const HOME_SEPARATOR_STYLE = { color: token("--surface-raised"), weight: 7, fill: false, interactive: false, pane: "home" };

const BOUNDARY_STYLE = { color: token("--ink-muted"), weight: 2, fill: false };

// === 4. Karte und Hintergrund ==============================================

const map = L.map("map", {
  zoomControl: false,          // eigene Zoom-Knöpfe rechts oben (siehe unten)
  maxZoom: BASEMAP_MAX_ZOOM,
  maxBoundsViscosity: 1,       // Rand von maxBounds ist hart, nichts federt hinaus
  zoomAnimation: !reducedMotion,
  fadeAnimation: !reducedMotion,
  markerZoomAnimation: !reducedMotion,
});

// Leaflet würde die Angaben der einzelnen Layer mit „,“ und „|“ verbinden
// und ein Flaggen-Symbol voranstellen. Wir schreiben den Text selbst.
map.attributionControl.setPrefix(false);
// Unten links statt rechts: Leaflet stapelt alle Elemente einer Ecke
// übereinander. Die Legende kommt später dazu und landet darüber. So haben
// die Quellen am Handy die volle Breite statt nur den Rest neben der Legende.
map.attributionControl.setPosition("bottomleft");
map.attributionControl.addAttribution(ATTRIBUTION_HTML);

L.control.zoom({
  position: "topright",
  zoomInTitle: "Hineinzoomen",
  zoomOutTitle: "Herauszoomen",
}).addTo(map);

// Tile-Layer: Die Hintergrundkarte besteht aus 256×256-px-Bildern („Kacheln“),
// die Leaflet je nach Ausschnitt und Zoomstufe vom BKG-Server nachlädt.
L.tileLayer(BASEMAP_URL, { maxZoom: BASEMAP_MAX_ZOOM }).addTo(map);

// Eigene Ebenen („Panes“), von unten nach oben: Raster (overlayPane, 400),
// Wohnzelle (420), Nummern der Wunschzellen (430), Ladesäulen-Punkte (450).
// So bleibt ein Ladesäulen-Punkt auch auf einer Wunschzelle sichtbar.
map.createPane("home").style.zIndex = 420;
map.createPane("wishNumbers").style.zIndex = 430;
map.createPane("stations").style.zIndex = 450;

// === 5. Hinweiszeile =======================================================

const hint = document.getElementById("zoom-hint");
let mapFailed = false;   // nach einem Ladefehler bleibt die Fehlermeldung stehen

// Vorrang hat ein Hinweis aus der Befragung (state.mapHint, z. B. „schon
// 3 Orte“), sonst der Zoom-Hinweis unter SELECT_MIN_ZOOM.
function renderMapHint() {
  if (mapFailed) return;
  if (state.mapHint) {
    hint.textContent = state.mapHint;
    hint.hidden = false;
  } else {
    hint.textContent = ZOOM_HINT_TEXT;
    hint.hidden = map.getZoom() >= SELECT_MIN_ZOOM;
  }
}

function showError(message) {
  mapFailed = true;
  hint.textContent = message;
  hint.classList.add("map-hint--error");
  hint.setAttribute("role", "alert");
  hint.hidden = false;
}

// === 6. Raster und Antippen ================================================

let gridLayer = null;
// cell_id → Leaflet-Layer der Zelle. #10 braucht das, um Zellen gezielt
// umzufärben (z. B. aus der Liste „Entfernen“).
const cellLayers = new Map();
// SVG-Element → Layer, um beim Antippen die Zelle unter dem Finger zu finden.
const layerByElement = new Map();

// Ebenen für Wohnring und Nummern; renderMap() füllt sie neu.
const homeLayer = L.layerGroup().addTo(map);
const wishNumberLayer = L.layerGroup().addTo(map);

// style-Funktion: Leaflet ruft sie für jedes Feature auf und nimmt das
// zurückgegebene Objekt als Aussehen. resetStyle() ruft sie erneut auf –
// darum fragt sie den Zustand, nicht nur die Ladesäulen-Daten.
function cellStyle(feature) {
  if (wishIndex(feature.properties.cell_id) >= 0) return CELL_STYLES.wish;
  return feature.properties.hasStation ? CELL_STYLES.station : CELL_STYLES.neutral;
}

// Hat diese Zelle eine Ladesäule? (für die Wunschliste in survey.js)
function cellHasStation(cellId) {
  const layer = cellLayers.get(cellId);
  return Boolean(layer && layer.feature.properties.hasStation);
}

// Zellen auf den Stand von state bringen. survey.js ruft das am Ende von
// render() auf. Vor dem Laden der Daten (gridLayer noch null) nur der Hinweis.
function renderMap() {
  renderMapHint();
  renderLegend();
  if (!gridLayer) return;

  gridLayer.setStyle(cellStyle);

  homeLayer.clearLayers();
  const homeCell = cellLayers.get(state.homeCell);
  if (homeCell) {
    const outline = homeCell.getLatLngs();
    if (wishIndex(state.homeCell) >= 0) {
      L.polygon(outline, HOME_SEPARATOR_STYLE).addTo(homeLayer);
    }
    L.polygon(outline, HOME_STYLE).addTo(homeLayer);
  }

  // Nummern 1–3 in der Mitte der Wunschzellen. divIcon: ein Marker aus
  // HTML statt aus einem Bild; der Text kommt aus der Position im Array.
  wishNumberLayer.clearLayers();
  state.wishes.forEach((wish, index) => {
    const layer = cellLayers.get(wish.cellId);
    if (!layer) return;
    L.marker(layer.getBounds().getCenter(), {
      pane: "wishNumbers",
      interactive: false,
      keyboard: false,
      icon: L.divIcon({ className: "wish-number tabular", html: String(index + 1), iconSize: [24, 24] }),
    }).addTo(wishNumberLayer);
  });
}

// Zeigt latlng in der Mitte des freien Kartenteils über dem Sheet.
// project() rechnet Koordinaten in Pixel der Zoomstufe um; wir legen die
// Kartenmitte um die halbe Sheet-Höhe tiefer, dann steht latlng darüber.
function showInVisibleArea(latlng, zoom) {
  const shifted = map.project(latlng, zoom).add([0, sheetOverlap() / 2]);
  map.setView(map.unproject(shifted, zoom), zoom, { animate: !reducedMotion });
}

// Beim Wechsel zu Schritt 1 oder 3: nah genug heranzoomen, dass ein Tipp
// direkt auswählt (Mockup 02). Mittelpunkt bleibt der freie Kartenteil.
function zoomForSelection() {
  if (!gridLayer || map.getZoom() >= SELECT_MIN_ZOOM) return;
  const size = map.getSize();
  const center = map.containerPointToLatLng([size.x / 2, (size.y - sheetOverlap()) / 2]);
  showInVisibleArea(center, SELECT_MIN_ZOOM);
}

// Wird bei einem echten Tipp ab SELECT_MIN_ZOOM aufgerufen.
function handleCellSelect(cellId) {
  onCellSelected(cellId);   // survey.js entscheidet, was der Tipp bedeutet
}

// Ablauf eines Tipps (design.md, „Antippen“):
//   Aufsetzen      → Zelle sofort „angetippt“
//   Bewegung > 10px oder zweiter Finger → war Verschieben/Zoomen, Markierung weg
//   Loslassen      → unter SELECT_MIN_ZOOM auf die Zelle zoomen, sonst auswählen
let tap = null;              // { layer, x, y } des laufenden Tipps
const activePointers = new Set();

function cancelTap() {
  if (tap) {
    gridLayer.resetStyle(tap.layer);
    tap = null;
  }
}

function onPointerDown(event) {
  activePointers.add(event.pointerId);
  if (activePointers.size > 1) {   // zweiter Finger: Kartenzoom, kein Tipp
    cancelTap();
    return;
  }
  if (event.button !== 0) return;  // nur linke Maustaste bzw. Finger
  const layer = layerByElement.get(event.target);
  if (!layer) return;              // nicht auf einer Zelle (z. B. Ladesäule)
  tap = { layer, x: event.clientX, y: event.clientY };
  // „Angetippt“ nur, wenn der Tipp etwas bewirkt: auswählen oder heranzoomen.
  if (canSelectCells() || map.getZoom() < SELECT_MIN_ZOOM) {
    layer.setStyle(CELL_STYLES.tapped);
  }
}

function onPointerMove(event) {
  if (!tap) return;
  const distance = Math.hypot(event.clientX - tap.x, event.clientY - tap.y);
  if (distance > TAP_MOVE_TOLERANCE) cancelTap();
}

function onPointerUp(event) {
  activePointers.delete(event.pointerId);
  if (!tap) return;
  const { layer } = tap;
  tap = null;
  gridLayer.resetStyle(layer);
  if (map.getZoom() < SELECT_MIN_ZOOM) {
    showInVisibleArea(layer.getBounds().getCenter(), SELECT_MIN_ZOOM);
  } else {
    handleCellSelect(layer.feature.properties.cell_id);
  }
}

function onPointerCancel(event) {
  activePointers.delete(event.pointerId);
  cancelTap();
}

function enableCellTaps() {
  const container = map.getContainer();
  // capture: true – wir hören mit, bevor Leaflet das Ereignis verarbeitet.
  container.addEventListener("pointerdown", onPointerDown, true);
  // Bewegen und Loslassen am ganzen Fenster: Der Finger kann die Zelle verlassen.
  window.addEventListener("pointermove", onPointerMove);
  window.addEventListener("pointerup", onPointerUp);
  window.addEventListener("pointercancel", onPointerCancel);
  map.on("zoomstart", cancelTap);
}

// === 7. Ladesäulen =========================================================

// Text aus den Daten nie direkt als HTML einsetzen.
function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = String(text ?? "");
  return div.innerHTML;
}

function stationPopup(properties) {
  const power = properties["Nennleistung Ladeeinrichtung [kW]"];
  const points = properties["Anzahl Ladepunkte"];
  const powerText = `${Number(power).toLocaleString("de-DE")} kW`;
  const pointsText = points === 1 ? "1 Ladepunkt" : `${points} Ladepunkte`;
  return `
    <p class="text-label">${escapeHtml(properties.Betreiber)}</p>
    <p>${escapeHtml(properties["Straße"])} ${escapeHtml(properties.Hausnummer)}</p>
    <p>${escapeHtml(powerText)}, ${escapeHtml(pointsText)}</p>`;
}

// pointToLayer: Leaflet würde Punkte sonst als blaue Pin-Grafik zeichnen.
// Wir zeichnen einen Kreis: 5px Radius + 2px weißer Ring ≈ 12px Durchmesser.
function stationMarker(feature, latlng) {
  return L.circleMarker(latlng, {
    pane: "stations",
    radius: 5,
    color: token("--surface-raised"),
    weight: 2,
    fillColor: token("--brand"),
    fillOpacity: 1,
  });
}

// === 8. Legende ============================================================

const LEGEND_ITEMS = [
  { modifier: "", text: "Quadrat (250 m)" },
  { modifier: "station", text: "Ladesäule vorhanden" },
  { modifier: "tapped", text: "Angetippt" },
  { modifier: "home", text: "Ihr Wohnort" },
  { modifier: "wish", text: "Wunschort", number: "1" },
];

// Am Handy ist die Legende eingeklappt; sichtbar ist nur der Knopf „Legende“
// (#28). Ab 768px blendet style.css den Knopf aus und zeigt die Liste immer.
// Ob sie offen ist, steht in state.legendOpen – renderLegend() überträgt das
// auf die Seite.
let legendBox = null;
let legendToggle = null;

const Legend = L.Control.extend({
  options: { position: "bottomleft" },
  onAdd() {
    const box = L.DomUtil.create("div", "legend glass text-label");

    const list = L.DomUtil.create("ul", "legend-list", box);
    list.id = "legend-list";
    list.setAttribute("aria-label", "Legende");
    for (const item of LEGEND_ITEMS) {
      const row = L.DomUtil.create("li", "", list);
      const cellClass = item.modifier ? `legend-cell legend-cell--${item.modifier}` : "legend-cell";
      const cell = L.DomUtil.create("span", cellClass, row);
      cell.setAttribute("aria-hidden", "true");
      if (item.number) cell.textContent = item.number;
      row.append(item.text);
    }

    // Der Knopf steht unter der Liste: Die Liste klappt nach oben auf, der
    // Knopf bleibt an seiner Stelle und klappt sie beim zweiten Tippen zu.
    const toggle = L.DomUtil.create("button", "legend-toggle link link--small", box);
    toggle.type = "button";
    toggle.textContent = "Legende";
    // aria-controls: welches Element der Knopf steuert. aria-expanded: ob es
    // gerade offen ist – ein Screenreader sagt dann „eingeklappt“ oder
    // „ausgeklappt“. Schon hier setzen, damit es ab dem Laden stimmt.
    toggle.setAttribute("aria-controls", "legend-list");
    toggle.setAttribute("aria-expanded", "false");
    toggle.addEventListener("click", () => {
      state.legendOpen = !state.legendOpen;
      render();
    });

    // Tipps auf die Legende sollen nicht die Karte darunter treffen.
    L.DomEvent.disableClickPropagation(box);
    legendBox = box;
    legendToggle = toggle;
    return box;
  },
});

// Zustand → Seite: Klasse für das CSS, Attribut für Screenreader.
function renderLegend() {
  if (!legendBox) return;   // Legende kommt erst nach dem Laden der Daten
  legendBox.classList.toggle("legend--open", state.legendOpen);
  legendToggle.setAttribute("aria-expanded", String(state.legendOpen));
}

// === 9. Daten laden und zusammensetzen =====================================

async function loadJson(url) {
  const response = await fetch(url);
  if (!response.ok) throw new Error(`${url}: ${response.status}`);
  return response.json();
}

async function init() {
  const [boundary, grid, stations] = await Promise.all([
    loadJson(DATA_URLS.boundary),
    loadJson(DATA_URLS.grid),
    loadJson(DATA_URLS.stations),
  ]);

  // Stadtteilgrenze als Linie. Ihre Ausdehnung bestimmt den Kartenausschnitt.
  const boundaryLayer = L.geoJSON(boundary, {
    style: BOUNDARY_STYLE,
    interactive: false,
  }).addTo(map);

  const bounds = boundaryLayer.getBounds();
  // 10 % Rand um Sossenheim, nach Süden mehr: Das Sheet verdeckt unten
  // einen Teil der Karte, auch die südlichsten Zellen müssen darüber passen.
  const padded = bounds.pad(0.1);
  const southExtra = (bounds.getNorth() - bounds.getSouth()) * SOUTH_EXTRA;
  map.setMaxBounds(L.latLngBounds(
    [padded.getSouth() - southExtra, padded.getWest()],
    padded.getNorthEast(),
  ));
  // Ganz Sossenheim im freien Teil über dem Sheet; weiter heraus geht nicht.
  const sheetPadding = L.point(0, sheetOverlap());
  map.setMinZoom(map.getBoundsZoom(bounds, false, sheetPadding));
  map.fitBounds(bounds, { paddingBottomRight: sheetPadding });

  // Welche Zellen haben eine Ladesäule? (cell_id steht in stations.geojson)
  const stationCells = new Set(stations.features.map((f) => f.properties.cell_id));
  for (const feature of grid.features) {
    feature.properties.hasStation = stationCells.has(feature.properties.cell_id);
  }

  // Raster über der Grenze. onEachFeature läuft einmal je Zelle, nachdem
  // Leaflet aus dem Feature einen Layer gemacht hat.
  gridLayer = L.geoJSON(grid, {
    style: cellStyle,
    onEachFeature(feature, layer) {
      cellLayers.set(feature.properties.cell_id, layer);
    },
  }).addTo(map);

  // Erst nach addTo() gibt es die SVG-Elemente der Zellen.
  gridLayer.eachLayer((layer) => layerByElement.set(layer.getElement(), layer));

  L.geoJSON(stations, {
    pointToLayer: stationMarker,
    onEachFeature(feature, layer) {
      layer.bindPopup(stationPopup(feature.properties));
    },
  }).addTo(map);

  new Legend().addTo(map);
  enableCellTaps();
  map.on("zoomend", renderMapHint);
  renderMap();   // falls schon vor dem Laden etwas gewählt wurde
}

init().catch((error) => {
  console.error(error);
  showError("Die Karte konnte nicht geladen werden. Bitte laden Sie die Seite neu.");
});
