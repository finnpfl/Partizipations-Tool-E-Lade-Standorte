/* Ladewunsch Sossenheim – Ansichten, Bottom-Sheet und Senden (Issue #10/#11)
 *
 * Ablauf: Ein Ereignis (Tippen, Eingabe) ändert state (aus state.js) und
 * ruft danach render() auf. render() liest nur state und bringt die Seite
 * auf denselben Stand: richtige Ansicht, Button-Text, Wunschliste usw.
 *
 * Texte und Ablauf nach docs/design.md („Ablauf“, „Texte für die Zustände“).
 */
"use strict";

// === 1. Konstanten =========================================================

// Reihenfolge der Schritte für „Weiter“ und „Zurück“.
const STEP_ORDER = ["start", "home", "car", "wishes"];

// Rastpunkt je Ansicht (design.md, „Bottom-Sheet: Rastpunkte“).
const DETENT_FOR_VIEW = {
  start: "medium",
  home: "small",
  car: "large",
  wishes: "small",
  thanks: "medium",
  "done-before": "medium",
};

// Reihenfolge beim Tippen auf den Griff.
const DETENT_CYCLE = ["small", "medium", "large"];

// Rastpunkt „groß“ reicht bis 24px unter den oberen Rand.
const LARGE_DETENT_GAP = 24;

// „Mittel“ ist die halbe Fensterhöhe, zeigt aber mindestens so viel Inhalt
// zwischen Kopf und Fuß. Sonst bleiben auf kleinen Handys (oder mit den
// Leisten von Safari) nur wenige Pixel für die Wunschliste übrig.
const MEDIUM_MIN_CONTENT = 160;

// Bewegt sich der Finger am Griff weniger als das (in Pixeln), war es ein
// Tipp und kein Ziehen (wie TAP_MOVE_TOLERANCE in map.js).
const DRAG_TOLERANCE = 10;

const BUTTON_TEXT = {
  start: "Befragung starten",
  home: "Wohnort bestätigen",
  car: "Weiter zu den Wunschorten",
  wishes: "Antwort senden",
  thanks: "Karte ansehen",
  "done-before": "Karte ansehen",
};

const TEXT_SENDING = "Wird gesendet …";
const TEXT_BEFORE_SEND = "Nach dem Senden können Sie die Antwort nicht mehr ändern.";
const TEXT_MAX_WISHES = "Sie haben schon 3 Orte gewählt. Tippen Sie auf einen davon, um ihn zu entfernen.";
const TEXT_START_FIRST = "Tippen Sie zuerst auf „Befragung starten“.";

// Fehler beim Senden (design.md: „Das hat nicht geklappt …“ für 429).
const TEXT_RATE_LIMIT = "Das hat nicht geklappt. Bitte versuchen Sie es in ein paar Minuten erneut.";
const TEXT_OFFLINE = "Keine Verbindung zum Server. Bitte prüfen Sie Ihre Internetverbindung und tippen Sie dann erneut auf „Antwort senden“.";
const TEXT_GENERIC = "Das hat nicht geklappt. Bitte versuchen Sie es später erneut.";

const API_URL = "/api/responses";
const ADMIN_HEADER = "X-Admin-Key";   // wie ADMIN_HEADER in app.py

// Ab dieser Breite ist das Sheet eine feste Seitenleiste (wie in style.css).
const sidebarQuery = window.matchMedia("(min-width: 768px)");

// === 2. Elemente der Seite =================================================

const root = document.documentElement;
const sheet = document.getElementById("sheet");
const grip = document.getElementById("sheet-grip");
const foot = sheet.querySelector(".sheet-foot");
const viewSections = sheet.querySelectorAll(".view");

const homeSummary = document.getElementById("home-summary");
const wishList = document.getElementById("wish-list");
const wishEmpty = document.getElementById("wish-empty");
const wishTemplate = document.getElementById("wish-template");
const commentField = document.getElementById("comment");
const commentCount = document.getElementById("comment-count");

const primaryButton = document.getElementById("primary-button");
const sendHint = document.getElementById("send-hint");
const footStatus = document.getElementById("foot-status");
const footError = document.getElementById("foot-error");
const openListLink = document.getElementById("open-list");

const adminForm = document.getElementById("admin-form");
const adminKeyField = document.getElementById("admin-key");
const adminBadge = document.getElementById("admin-badge");
const thanksLock = document.getElementById("thanks-lock");
const adminAgain = document.getElementById("admin-again");

function currentSection() {
  return sheet.querySelector(`.view[data-view="${state.view}"]`);
}

// === 3. render(): Zustand → Seite ==========================================

function render() {
  // Genau eine Ansicht ist sichtbar.
  for (const section of viewSections) {
    section.hidden = section.dataset.view !== state.view;
  }

  renderHome();
  renderCar();
  renderWishList();
  renderComment();
  renderFoot();
  renderAdmin();
  renderMap();   // map.js: Zellen, Wohnring, Nummern, Hinweiszeile
}

function renderHome() {
  homeSummary.hidden = !state.homeCell;
  homeSummary.textContent = "Ihr Wohnort ist auf der Karte markiert.";
}

function renderCar() {
  for (const input of sheet.querySelectorAll('input[name="ev_status"]')) {
    input.checked = input.value === state.evStatus;
  }
  for (const input of sheet.querySelectorAll('input[name="parking"]')) {
    input.checked = input.value === state.parking;
  }
}

// Die Liste wird nur neu gebaut, wenn sich die gewählten Zellen geändert
// haben. Sonst würde ein offenes Auswahlfeld bei jeder Eingabe ersetzt und
// verlöre den Fokus.
let renderedWishKey = null;

function renderWishList() {
  const key = state.wishes.map((wish) => wish.cellId).join(",");
  if (key !== renderedWishKey) {
    wishList.replaceChildren(...state.wishes.map(createWishItem));
    renderedWishKey = key;
  }
  // Gewählten Standorttyp in jedes Auswahlfeld übertragen.
  wishList.querySelectorAll("select").forEach((select, index) => {
    select.value = state.wishes[index].siteType;
  });
  wishList.hidden = state.wishes.length === 0;
  wishEmpty.hidden = state.wishes.length > 0;
}

// Ein Listeneintrag aus der Vorlage <template id="wish-template">.
function createWishItem(wish, index) {
  const number = index + 1;
  // content ist der (unsichtbare) Inhalt der Vorlage; cloneNode(true)
  // kopiert das Element samt allem, was darin steht.
  const item = wishTemplate.content.firstElementChild.cloneNode(true);
  item.dataset.index = String(index);
  item.querySelector(".wish-badge").textContent = String(number);
  item.querySelector(".wish-name").textContent =
    cellHasStation(wish.cellId) ? `Ort ${number} · hat schon eine Ladesäule` : `Ort ${number}`;
  item.querySelector('[data-action="remove-wish"]').setAttribute("aria-label", `Ort ${number} entfernen`);

  const select = item.querySelector("select");
  const label = item.querySelector("label");
  select.id = `site-type-${number}`;
  label.htmlFor = select.id;
  label.textContent = `Art von Ort ${number}`;
  return item;
}

function renderComment() {
  // Nur setzen, wenn es abweicht – sonst springt die Schreibmarke ans Ende.
  if (commentField.value !== state.comment) commentField.value = state.comment;

  const length = commentLength();
  const tooLong = length > MAX_COMMENT_LENGTH;
  commentField.classList.toggle("field-input--error", tooLong);
  commentCount.classList.toggle("error-text", tooLong);
  commentCount.textContent = tooLong
    ? `Der Text ist ${length - MAX_COMMENT_LENGTH} Zeichen zu lang.`
    : `Noch ${MAX_COMMENT_LENGTH - length} von ${MAX_COMMENT_LENGTH} Zeichen`;
}

function renderFoot() {
  const missing = missingItems();

  primaryButton.textContent = state.sending ? TEXT_SENDING : BUTTON_TEXT[state.view];
  // Gesperrt, solange etwas fehlt oder gerade gesendet wird.
  primaryButton.disabled = missing.length > 0 || state.sending;

  if (state.sendError) {
    footStatus.textContent = "";          // statt des Hinweises steht der Fehler da
  } else if (missing.length > 0) {
    footStatus.textContent = `Es fehlt noch: ${missing.join(", ")}.`;
  } else if (state.view === "wishes") {
    footStatus.textContent = TEXT_BEFORE_SEND;
  } else {
    footStatus.textContent = "";
  }

  // Datenschutz-Kurzhinweis nur direkt vor dem Senden (#12).
  sendHint.hidden = state.view !== "wishes";

  openListLink.hidden = !(state.view === "wishes" && state.sheetDetent === "small" && state.wishes.length > 0);

  footError.hidden = !state.sendError;
  footError.textContent = state.sendError ?? "";
}

function renderAdmin() {
  const isAdmin = Boolean(state.adminKey);
  adminForm.hidden = !state.adminFormOpen;
  adminBadge.hidden = !isAdmin;
  // Im Admin-Modus gibt es keine Sperre, also auch keinen Hinweis darauf.
  thanksLock.hidden = isAdmin;
  adminAgain.hidden = !isAdmin;
}

// === 4. Ansichtswechsel ====================================================

// direction: "next" schiebt von rechts herein, "back" von links.
function showView(view, direction = "next") {
  state.view = view;
  state.sendError = null;
  state.mapHint = null;
  state.sheetDetent = DETENT_FOR_VIEW[view];
  render();
  applyDetent();
  animateView(direction);
  // Fokus auf die neue Überschrift: Screenreader sagen den neuen Schritt an.
  // preventScroll: Der Browser soll dafür nichts verschieben.
  currentSection().querySelector("h2").focus({ preventScroll: true });
  if (canSelectCells()) zoomForSelection();   // map.js
}

function animateView(direction) {
  const section = currentSection();
  const className = direction === "back" ? "view--enter-back" : "view--enter-next";
  section.classList.add(className);
  // Klasse nach der Animation wieder entfernen, damit sie beim nächsten
  // Mal erneut abläuft.
  section.addEventListener("animationend", () => section.classList.remove(className), { once: true });
}

function goNext() {
  const index = STEP_ORDER.indexOf(state.view);
  showView(STEP_ORDER[index + 1], "next");
}

function goBack() {
  const index = STEP_ORDER.indexOf(state.view);
  if (index > 0) showView(STEP_ORDER[index - 1], "back");
}

// === 5. Bottom-Sheet: Rastpunkte ===========================================

function detentHeight(name) {
  const windowHeight = window.innerHeight;
  const large = windowHeight - LARGE_DETENT_GAP;
  // „klein“: Griff + Kopf der Ansicht + Fuß, also gerade Überschrift und Button.
  const head = currentSection().querySelector(".view-head");
  const small = Math.min(grip.offsetHeight + head.offsetHeight + foot.offsetHeight, large);
  if (name === "large") return large;
  if (name === "medium") {
    const half = Math.round(windowHeight * 0.5);
    return Math.min(large, Math.max(half, small + MEDIUM_MIN_CONTENT));
  }
  return small;
}

// Setzt die Höhe des Sheets und schiebt Legende und Quellen der Karte
// darüber (--map-inset-bottom wird in style.css für die Leaflet-Ecken benutzt).
function applyDetent() {
  if (sidebarQuery.matches) {
    // Seitenleiste: keine Rastpunkte, Karte unten wieder frei.
    sheet.removeAttribute("data-detent");
    sheet.style.removeProperty("--sheet-height");
    root.style.removeProperty("--map-inset-bottom");
    document.body.classList.remove("sheet-is-large");
    return;
  }
  // data-detent nutzt style.css, z. B. um bei „klein“ den Inhalt auszublenden.
  sheet.dataset.detent = state.sheetDetent;
  setSheetHeight(detentHeight(state.sheetDetent));
  document.body.classList.toggle("sheet-is-large", state.sheetDetent === "large");
}

// Höhe des Sheets setzen; Legende und Quellen der Karte rücken mit.
function setSheetHeight(height) {
  sheet.style.setProperty("--sheet-height", `${height}px`);
  root.style.setProperty("--map-inset-bottom", `calc(${height}px + var(--space-3))`);
}

// Der Rastpunkt, dessen Höhe am nächsten an height liegt.
function nearestDetent(height) {
  let nearest = DETENT_CYCLE[0];
  for (const name of DETENT_CYCLE) {
    if (Math.abs(detentHeight(name) - height) < Math.abs(detentHeight(nearest) - height)) {
      nearest = name;
    }
  }
  return nearest;
}

// Wie viele Pixel der Karte deckt das Sheet unten ab? (für map.js)
function sheetOverlap() {
  return sidebarQuery.matches ? 0 : detentHeight(state.sheetDetent);
}

function setDetent(name) {
  state.sheetDetent = name;
  render();        // z. B. Link „Liste öffnen“ ein- oder ausblenden
  applyDetent();
}

function cycleDetent() {
  const index = DETENT_CYCLE.indexOf(state.sheetDetent);
  setDetent(DETENT_CYCLE[(index + 1) % DETENT_CYCLE.length]);
}

// --- Ziehen am Griff und am Kopf (Version 1: ohne Schwung) -----------------
// Das Sheet folgt dem Finger 1:1 und rastet beim Loslassen am nächsten
// Rastpunkt ein. drag ist wie tap in map.js nur der Zustand einer laufenden
// Geste, keine Antwort – deshalb steht er hier und nicht in state.
let drag = null;              // { pointerId, startY, startHeight, moved, onGrip }
let suppressGripClick = false;

function onDragStart(event) {
  if (sidebarQuery.matches || drag) return;
  if (!event.target.closest(".sheet-grip, .view-head")) return;
  if (event.pointerType === "mouse" && event.button !== 0) return;
  // Buttons im Kopf (z. B. „Zurück“) bleiben Buttons; nur der Griff zieht.
  const control = event.target.closest("button, a, input, select, textarea");
  if (control && control !== grip) return;
  suppressGripClick = false;
  drag = {
    pointerId: event.pointerId,
    startY: event.clientY,
    // aktuelle Höhe, auch mitten im Übergang: Greifen hält das Sheet an
    startHeight: sheet.getBoundingClientRect().height,
    moved: false,
    onGrip: event.target.closest(".sheet-grip") !== null,
  };
}

function onDragMove(event) {
  if (!drag || event.pointerId !== drag.pointerId) return;
  const distance = drag.startY - event.clientY;   // nach oben positiv
  if (!drag.moved) {
    if (Math.abs(distance) < DRAG_TOLERANCE) return;
    drag.moved = true;
    sheet.classList.add("sheet--dragging");        // kein CSS-Übergang beim Ziehen
    sheet.dataset.detent = "dragging";             // Inhalt sichtbar, auch von „klein“ aus
  }
  // Nicht kleiner als „klein“ und nicht größer als „groß“.
  const height = drag.startHeight + distance;
  setSheetHeight(Math.min(detentHeight("large"), Math.max(detentHeight("small"), height)));
}

function onDragEnd(event) {
  if (!drag || event.pointerId !== drag.pointerId) return;
  const { moved, onGrip } = drag;
  drag = null;
  if (!moved) return;                              // ein Tipp: click macht den Rest
  // Nach dem Ziehen am Griff folgt noch ein click – der soll nicht
  // zusätzlich zum nächsten Rastpunkt springen.
  suppressGripClick = onGrip;
  sheet.classList.remove("sheet--dragging");      // ab hier wieder 250-ms-Übergang
  setDetent(nearestDetent(sheet.getBoundingClientRect().height));
}

function onGripClick() {
  if (suppressGripClick) {
    suppressGripClick = false;
    return;
  }
  cycleDetent();
}

// === 6. Aktionen ===========================================================

function onPrimary() {
  if (state.view === "wishes") {
    submitResponse();
  } else if (state.view === "thanks" || state.view === "done-before") {
    setDetent("small");   // „Karte ansehen“
  } else {
    goNext();
  }
}

// Ein Tipp auf eine Zelle (aus map.js, ab Zoomstufe 15).
function onCellSelected(cellId) {
  if (state.view === "home") {
    state.homeCell = cellId;            // erneutes Tippen wählt einfach neu
    state.mapHint = null;
  } else if (state.view === "wishes") {
    const index = wishIndex(cellId);
    if (index >= 0) {
      state.wishes.splice(index, 1);    // schon gewählt → abwählen
      state.mapHint = null;
    } else if (state.wishes.length >= MAX_WISHES) {
      state.mapHint = TEXT_MAX_WISHES;  // nichts ändern, nur erklären
    } else {
      state.wishes.push({ cellId, siteType: "" });
      state.mapHint = null;
    }
  } else if (state.view === "start") {
    state.mapHint = TEXT_START_FIRST;
  } else {
    return;                             // in den übrigen Ansichten passiert nichts
  }
  render();
}

function removeWish(index) {
  state.wishes.splice(index, 1);   // Nummern rücken automatisch nach
  state.mapHint = null;
  render();
}

// === 7. Senden =============================================================
// async/await: fetch() liefert ein Promise – ein Versprechen auf ein
// Ergebnis, das erst später kommt. „await“ wartet darauf, ohne die Seite
// einzufrieren; bis die Antwort da ist, bleibt die Oberfläche bedienbar.

async function submitResponse() {
  if (state.sending) return;            // zweites Tippen während des Sendens
  state.sending = true;                 // Button: „Wird gesendet …“, gesperrt
  state.sendError = null;
  render();

  const headers = { "Content-Type": "application/json" };
  if (state.adminKey) headers[ADMIN_HEADER] = state.adminKey;

  let response;
  try {
    response = await fetch(API_URL, {
      method: "POST",
      headers,
      body: JSON.stringify(buildPayload()),
    });
  } catch (error) {
    // fetch scheitert nur, wenn gar keine Antwort ankommt: kein Netz,
    // Server nicht erreichbar. Eingaben bleiben erhalten.
    state.sending = false;
    state.sendError = TEXT_OFFLINE;
    render();
    return;
  }

  // Ab hier hat der Server geantwortet – mit Erfolg oder mit einem Fehler.
  // Wichtig: fetch wirft bei 400 oder 429 KEINEN Fehler, das müssen wir
  // am Statuscode selbst erkennen.
  state.sending = false;

  if (response.status === 201) {
    // Erst jetzt ist die Antwort wirklich gespeichert.
    if (!state.adminKey) markParticipated();   // #11, im Admin-Modus nicht
    showView("thanks");
    return;
  }

  if (response.status === 429) {
    state.sendError = TEXT_RATE_LIMIT;   // eigener, verständlicher Text
  } else {
    // 400 (Eingabe ungültig), 403 (falscher Admin-Schlüssel), 413 …:
    // app.py schickt eine deutsche Meldung im Feld "error".
    state.sendError = (await readError(response)) || TEXT_GENERIC;
  }
  if (response.status === 403) {
    // Falscher Schlüssel: neu eingeben lassen, statt ihn weiter zu senden.
    state.adminKey = null;
    state.adminFormOpen = true;
  }
  render();
}

// Liest {"error": "..."} aus der Antwort. Kommt kein JSON (z. B. eine
// Fehlerseite eines Proxys), gibt es null statt eines Absturzes.
async function readError(response) {
  try {
    const data = await response.json();
    return typeof data.error === "string" ? data.error : null;
  } catch (error) {
    return null;
  }
}

// === 8. Admin-Weg (#11) ====================================================

function startAdminMode(key) {
  state.adminKey = key;                 // nur hier, nur im Arbeitsspeicher
  state.adminFormOpen = false;
  if (state.view === "done-before") {
    showView("start");                  // Sperre umgehen: Befragung beginnen
  } else {
    // z. B. nach einem falschen Schlüssel in Schritt 3: dort bleiben und
    // mit dem neuen Schlüssel erneut senden.
    state.sendError = null;
    render();
  }
}

// „Weitere Testantwort“: Antworten leeren, Admin-Modus bleibt.
function resetForNextTest() {
  state.homeCell = null;
  state.evStatus = null;
  state.parking = null;
  state.wishes = [];
  state.comment = "";
  showView("start");
}

// === 9. Ereignisse =========================================================
// Event-Delegation: Ein Listener am Sheet statt einer an jedem Button.
// event.target ist das angetippte Element, closest() sucht von dort nach
// oben das nächste Element mit data-action.

sheet.addEventListener("click", (event) => {
  const target = event.target.closest("[data-action]");
  if (!target) return;
  const action = target.dataset.action;
  if (action === "primary") onPrimary();
  else if (action === "back") goBack();
  else if (action === "remove-wish") removeWish(Number(target.closest(".wish-item").dataset.index));
  else if (action === "admin-again") resetForNextTest();
  else if (action === "open-list") setDetent("large");   // wie Mockup 06
});

adminForm.addEventListener("submit", (event) => {
  event.preventDefault();               // Formular nicht an den Server schicken
  const key = adminKeyField.value.trim();
  adminKeyField.value = "";             // Feld sofort leeren
  if (key) startAdminMode(key);
});

// #admin an die Adresse einer schon offenen Seite angehängt: Der Browser
// lädt dann nicht neu, sondern meldet nur „hashchange“.
window.addEventListener("hashchange", () => {
  if (!consumeAdminHash()) return;
  state.adminFormOpen = true;
  render();
});

// change: Radio gewählt oder Auswahlfeld geändert.
sheet.addEventListener("change", (event) => {
  const field = event.target;
  if (field.name === "ev_status") {
    state.evStatus = field.value;
  } else if (field.name === "parking") {
    state.parking = field.value;
  } else if (field.name === "site_type") {
    const index = Number(field.closest(".wish-item").dataset.index);
    state.wishes[index].siteType = field.value;
  } else {
    return;
  }
  render();
});

// input: läuft bei jedem Tastendruck im Kommentarfeld.
commentField.addEventListener("input", () => {
  state.comment = commentField.value;
  render();
});

grip.addEventListener("click", onGripClick);

// Ziehen: Beginn am Sheet, Bewegen und Loslassen am ganzen Fenster, weil
// der Finger das Sheet beim Ziehen verlassen kann.
sheet.addEventListener("pointerdown", onDragStart);
window.addEventListener("pointermove", onDragMove);
window.addEventListener("pointerup", onDragEnd);
window.addEventListener("pointercancel", onDragEnd);

// Formularfeld im Sheet angetippt: Sheet auf „groß“, damit die Tastatur
// bzw. die Auswahlliste von iOS das Feld nicht verdeckt.
sheet.addEventListener("focusin", (event) => {
  if (sidebarQuery.matches) return;
  if (!event.target.matches("select, textarea")) return;
  if (state.sheetDetent !== "large") setDetent("large");
});

// Berührungen im Sheet gehören nicht zur Karte. Leaflet hängt für einige
// Gesten (Zoomen mit zwei Fingern, langes Drücken in Safari) Listener an
// das ganze document, die Standardaktionen verhindern können. Damit sie
// Gesten im Sheet nicht sehen, endet die Weitergabe hier. passive: true –
// wir verhindern selbst nichts, Scrollen bleibt erlaubt.
for (const type of ["touchstart", "touchmove", "touchend", "touchcancel"]) {
  sheet.addEventListener(type, (event) => event.stopPropagation(), { passive: true });
}

// Drehen des Handys, Größe des Fensters: Rastpunkte neu berechnen.
window.addEventListener("resize", applyDetent);

// === 10. Start =============================================================

// #11: Hat dieser Browser schon geantwortet? Dann gleich „Schon teilgenommen“.
// Mit #admin in der Adresse erscheint zusätzlich das Feld für den Schlüssel.
state.view = hasParticipated() ? "done-before" : "start";
state.sheetDetent = DETENT_FOR_VIEW[state.view];
state.adminFormOpen = consumeAdminHash();

// Erstes Zeichnen ohne showView(): Beim Laden der Seite bleibt der Fokus,
// wo er ist (kein Sprung zur Überschrift).
render();
applyDetent();
