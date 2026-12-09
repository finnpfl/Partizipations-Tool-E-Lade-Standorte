/* Ladewunsch Sossenheim – Zustand der Befragung (Issue #10/#11)
 *
 * Alles, was die Befragung sich merkt, steht in EINEM Objekt: state.
 * Regel für map.js und survey.js: Ereignisse (Tippen, Eingaben) ändern nur
 * state, danach zeichnet render() die Oberfläche neu. Das DOM ist nie die
 * Datenquelle – so gibt es keine zwei Stellen, die sich widersprechen können.
 *
 * Diese Datei wird als erste eigene Datei geladen. Weil es klassische
 * Skripte sind (keine Module), sehen map.js und survey.js alles, was hier
 * auf oberster Ebene steht.
 */
"use strict";

// Grenzen wie in app.py (MAX_WISHES, MAX_COMMENT_LENGTH).
const MAX_WISHES = 3;
const MAX_COMMENT_LENGTH = 280;

// Breakpoint „wide“ aus docs/design.md: ab dieser Breite wird das Sheet zur
// Seitenleiste und die Legende ist immer offen. In style.css steht derselbe
// Wert in den @media-Abfragen (CSS-Variablen funktionieren dort nicht).
const WIDE_QUERY = "(min-width: 768px)";

const state = {
  // Welche Ansicht ist sichtbar?
  // "start" | "home" | "car" | "wishes" | "thanks" | "done-before"
  view: "start",

  // --- Antworten (gehen an die API) ---
  homeCell: null,     // INSPIRE-ID der Wohnzelle oder null
  evStatus: null,     // ein Wert aus EV_STATUS (db.py) oder null
  parking: null,      // ein Wert aus PARKING (db.py) oder null
  wishes: [],         // [{ cellId, siteType }]; Position im Array = Nummer 1–3,
                      // siteType "" heißt: noch nicht gewählt
  comment: "",

  // --- Oberfläche ---
  sheetDetent: "medium",  // Rastpunkt des Sheets: "small" | "medium" | "large"
  sending: false,         // läuft gerade eine Anfrage an den Server?
  sendError: null,        // Fehlertext unter dem Haupt-Button oder null
  mapHint: null,          // Hinweis oben auf der Karte oder null
  legendOpen: false,      // Legende am Handy aufgeklappt? (#28; ab 768px immer offen)

  // --- Admin-Weg (#11) ---
  adminFormOpen: false,   // Feld „Admin-Schlüssel“ sichtbar?
  adminKey: null,         // nur im Arbeitsspeicher, wird nie gespeichert
};

// === Abfragen auf den Zustand ==============================================

// Position eines Wunschs in state.wishes, -1 wenn die Zelle kein Wunsch ist.
function wishIndex(cellId) {
  return state.wishes.findIndex((wish) => wish.cellId === cellId);
}

// Nur in Schritt 1 (Wohnort) und 3 (Wunschorte) wählt ein Tipp eine Zelle aus.
function canSelectCells() {
  return state.view === "home" || state.view === "wishes";
}

// Länge des Kommentars wie in Python gezählt. "😀".length ist in JavaScript
// 2 (zwei UTF-16-Einheiten), len("😀") in Python 1. Array.from() zerlegt
// den Text in Zeichen und zählt dadurch wie der Server.
function commentLength() {
  return Array.from(state.comment).length;
}

// Was fehlt in der aktuellen Ansicht noch? Leere Liste = Schritt vollständig.
// Daraus folgt, ob der Haupt-Button gesperrt ist und was darunter steht.
function missingItems() {
  const missing = [];
  if (state.view === "home") {
    if (!state.homeCell) missing.push("Ihr Wohnort");
  } else if (state.view === "car") {
    if (!state.evStatus) missing.push("Ihr Auto");
    if (!state.parking) missing.push("Ihr Stellplatz");
  } else if (state.view === "wishes") {
    if (state.wishes.length === 0) missing.push("mindestens ein Ort");
    if (state.wishes.some((wish) => !wish.siteType)) missing.push("die Art des Orts");
    if (commentLength() > MAX_COMMENT_LENGTH) missing.push("ein kürzerer Kommentar");
  }
  return missing;
}

// Die Daten für POST /api/responses – genau die Felder, die app.py erwartet.
function buildPayload() {
  return {
    home_cell: state.homeCell,
    ev_status: state.evStatus,
    parking: state.parking,
    comment: state.comment.trim(),
    wishes: state.wishes.map((wish) => ({ cell_id: wish.cellId, site_type: wish.siteType })),
  };
}

// === #11: Merkmarke im Browser =============================================
// localStorage ist ein kleiner Speicher im Browser, nur für diese Website.
// Wir legen dort nur "1" ab – kein Datum, keine Kennung, kein Cookie.
// Im privaten Modus oder bei gesperrtem Speicher wirft der Zugriff einen
// Fehler; dann gibt es eben keine Sperre (weiche Hürde, siehe
// docs/schutzkonzept.md).

const PARTICIPATED_KEY = "ladewunsch-teilgenommen";

function hasParticipated() {
  try {
    return window.localStorage.getItem(PARTICIPATED_KEY) === "1";
  } catch (error) {
    return false;
  }
}

function markParticipated() {
  try {
    window.localStorage.setItem(PARTICIPATED_KEY, "1");
  } catch (error) {
    // Nicht schlimm: Die Antwort ist trotzdem gespeichert.
  }
}

// === #11: Admin-Weg ========================================================
// Aufruf mit …/#admin öffnet das Feld für den Admin-Schlüssel. Der Teil
// nach # wird nie an den Server geschickt. Wir entfernen ihn sofort aus der
// Adresszeile, damit er nicht in Lesezeichen oder geteilten Links landet.

function consumeAdminHash() {
  if (window.location.hash !== "#admin") return false;
  // replaceState ersetzt den aktuellen Eintrag im Verlauf, ohne neu zu laden.
  window.history.replaceState(null, "", window.location.pathname + window.location.search);
  return true;
}
