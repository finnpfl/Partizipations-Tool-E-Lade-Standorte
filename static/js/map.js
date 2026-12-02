/* Ladewunsch Sossenheim – Karte (Issue #9)
 *
 * Zeigt Stadtteilgrenze, 250-m-Raster und Ladesäulen auf der
 * Hintergrundkarte basemap.de Web Raster Grau (BKG). Zellen lassen sich antippen; die eigentliche Auswahl
 * (Wohn- und Wunschzellen) kommt in #10 und ersetzt nur handleCellSelect().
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

// So lange bleibt eine angetippte Zelle in #9 hervorgehoben (Millisekunden).
const TAP_HIGHLIGHT_MS = 600;

// Hat jemand im System „Bewegung reduzieren“ eingestellt?
const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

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

// Quellenangabe unten rechts, als ein gemeinsamer Text: Am Handy steht die
// Kurzform, ab 768px die lange Fassung (Umschalten per CSS, .attr-short /
// .attr-long). Die vollständigen Angaben stehen später auf der Seite
// Impressum/Quellen (#12).
const LINKS = {
  leaflet: "https://leafletjs.com",
  basemap: "https://basemap.de",
  dlde: "https://www.govdata.de/dl-de/by-2-0",
  ccby: "https://creativecommons.org/licenses/by/4.0/deed.de",
};
const ATTRIBUTION_HTML =
  `<a class="attr-leaflet" href="${LINKS.leaflet}">Leaflet</a> · ` +
  `<span class="attr-short">` +
    `<a href="${LINKS.basemap}">© GeoBasis-DE/BKG</a> · ` +
    `<a href="${LINKS.dlde}">Stadt Frankfurt</a> · ` +
    `<a href="${LINKS.ccby}">BNetzA</a>` +
  `</span>` +
  `<span class="attr-long">` +
    `<a href="${LINKS.basemap}">© GeoBasis-DE / BKG (2026)</a> <a href="${LINKS.ccby}">CC BY 4.0</a> · ` +
    `Stadtteilgrenze/Raster: Stadt Frankfurt am Main, <a href="${LINKS.dlde}">DL-DE BY 2.0</a> · ` +
    `Ladesäulen: Bundesnetzagentur, <a href="${LINKS.ccby}">CC BY 4.0</a>` +
  `</span>`;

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
  // Für #10 vorbereitet, in #9 noch ungenutzt:
  home:    { color: token("--ink"), weight: 3, fillOpacity: 0, dashArray: null },
  wish:    { color: token("--surface-raised"), weight: 1, fillColor: token("--accent"), fillOpacity: 1, dashArray: null },
};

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
map.attributionControl.addAttribution(ATTRIBUTION_HTML);

L.control.zoom({
  position: "topright",
  zoomInTitle: "Hineinzoomen",
  zoomOutTitle: "Herauszoomen",
}).addTo(map);

// Tile-Layer: Die Hintergrundkarte besteht aus 256×256-px-Bildern („Kacheln“),
// die Leaflet je nach Ausschnitt und Zoomstufe vom BKG-Server nachlädt.
L.tileLayer(BASEMAP_URL, { maxZoom: BASEMAP_MAX_ZOOM }).addTo(map);

// Eigene Ebene für die Ladesäulen-Punkte, damit sie immer über dem Raster liegen.
map.createPane("stations").style.zIndex = 450;

// === 5. Hinweiszeile =======================================================

const hint = document.getElementById("zoom-hint");

function updateZoomHint() {
  hint.hidden = map.getZoom() >= SELECT_MIN_ZOOM;
}

function showError(message) {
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

// style-Funktion: Leaflet ruft sie für jedes Feature auf und nimmt das
// zurückgegebene Objekt als Aussehen. resetStyle() ruft sie erneut auf.
function cellStyle(feature) {
  return feature.properties.hasStation ? CELL_STYLES.station : CELL_STYLES.neutral;
}

// Wird bei einem echten Tipp ab SELECT_MIN_ZOOM aufgerufen.
// #9: nur kurz hervorheben. #10 ersetzt diese Funktion durch die Auswahl.
function handleCellSelect(cellId, layer) {
  layer.setStyle(CELL_STYLES.tapped);
  window.setTimeout(() => gridLayer.resetStyle(layer), TAP_HIGHLIGHT_MS);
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
  layer.setStyle(CELL_STYLES.tapped);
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
  if (map.getZoom() < SELECT_MIN_ZOOM) {
    gridLayer.resetStyle(layer);
    map.setView(layer.getBounds().getCenter(), SELECT_MIN_ZOOM, { animate: !reducedMotion });
  } else {
    handleCellSelect(layer.feature.properties.cell_id, layer);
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

const Legend = L.Control.extend({
  options: { position: "bottomleft" },
  onAdd() {
    const list = L.DomUtil.create("ul", "legend glass text-label");
    list.setAttribute("aria-label", "Legende");
    for (const item of LEGEND_ITEMS) {
      const row = L.DomUtil.create("li", "", list);
      const cellClass = item.modifier ? `legend-cell legend-cell--${item.modifier}` : "legend-cell";
      const cell = L.DomUtil.create("span", cellClass, row);
      cell.setAttribute("aria-hidden", "true");
      if (item.number) cell.textContent = item.number;
      row.append(item.text);
    }
    // Tipps auf die Legende sollen nicht die Karte darunter treffen.
    L.DomEvent.disableClickPropagation(list);
    return list;
  },
});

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
  map.setMaxBounds(bounds.pad(0.1));          // 10 % Rand um Sossenheim
  map.setMinZoom(map.getBoundsZoom(bounds));  // weiter heraus geht nicht
  map.fitBounds(bounds);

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
  map.on("zoomend", updateZoomHint);
  updateZoomHint();
}

init().catch((error) => {
  console.error(error);
  showError("Die Karte konnte nicht geladen werden. Bitte laden Sie die Seite neu.");
});
