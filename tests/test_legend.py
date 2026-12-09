"""Tests für die einklappbare Legende (Issue #28).

Das JavaScript läuft in pytest nicht. Die Tests prüfen darum die
ausgelieferten Dateien: ob der Knopf mit den richtigen Attributen gebaut
wird, groß genug ist und ob CSS und JavaScript dieselbe Breakpoint-Grenze
benutzen.
"""

import re
from pathlib import Path

import pytest

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"


def read_static(*parts):
    return STATIC_DIR.joinpath(*parts).read_text(encoding="utf-8")


@pytest.fixture
def legend_js():
    """Nur der Abschnitt „8. Legende“ aus map.js."""
    js = read_static("js", "map.js")
    start = js.index("// === 8. Legende")
    end = js.index("// === 9.", start)
    return js[start:end]


@pytest.fixture
def css():
    return read_static("css", "style.css")


def css_rule(css, selector):
    """Inhalt des ersten CSS-Blocks, der genau mit selector beginnt."""
    match = re.search(rf"^{re.escape(selector)}\s*\{{(.*?)\}}", css, re.MULTILINE | re.DOTALL)
    assert match, f"keine Regel für {selector}"
    return match.group(1)


# --- Knopf -----------------------------------------------------------------------

def test_legend_has_toggle_button(legend_js):
    assert 'L.DomUtil.create("button"' in legend_js
    assert '"Legende"' in legend_js


def test_toggle_button_has_aria_controls(legend_js):
    # aria-controls zeigt auf die Liste, die der Knopf auf- und zuklappt.
    assert 'setAttribute("aria-controls", "legend-list")' in legend_js
    assert 'list.id = "legend-list"' in legend_js


def test_toggle_button_is_collapsed_on_load(legend_js):
    # Schon beim Erzeugen „zugeklappt“ – nicht erst nach dem ersten Tippen.
    assert 'setAttribute("aria-expanded", "false")' in legend_js


def test_toggle_button_updates_aria_expanded(legend_js):
    # renderLegend() schreibt den Zustand aus state in das Attribut.
    assert 'setAttribute("aria-expanded", String(state.legendOpen))' in legend_js


def test_toggle_button_touch_size(css):
    rule = css_rule(css, ".legend-toggle")
    assert "min-height: var(--touch-min)" in rule
    assert "min-width: var(--touch-min)" in rule


# --- Breakpoint ------------------------------------------------------------------

def test_css_and_js_use_same_breakpoint(css):
    js_query = re.search(r'const WIDE_QUERY = "(.+?)";', read_static("js", "state.js"))
    assert js_query, "WIDE_QUERY fehlt in state.js"
    css_queries = re.findall(r"@media \((min-width: [^)]+)\)", css)
    assert css_queries, "keine min-width-Abfrage in style.css"
    for query in css_queries:
        assert f"({query})" == js_query.group(1)
