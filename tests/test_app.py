"""AppTest: Standard, jedes Preset, Permalink, Verdikte und Inhalte."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import bwf_constants as C
import bwf_kauf as K
import bwf_texte as T

APP = str(Path(__file__).resolve().parent.parent / "app.py")


def _app(**query) -> AppTest:
    at = AppTest.from_file(APP, default_timeout=180)
    for k, v in query.items():
        at.query_params[k] = v
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _metriken(at):
    return {m.label: m.value for m in at.metric}


def _verdikte(at):
    return [e.value for e in list(at.info) + list(at.success) + list(at.warning)]


def test_standard():
    at = _app()
    m = _metriken(at)
    assert m["Pläne insgesamt"] == "27"
    assert m["Geraden oben"] == "5"
    assert m["Belief-optimal"] == "19,37"
    assert m["Einmal-Regel"] == "−73,59"
    assert m["blind"] == "−20,00"
    assert "Bei h = 2 gibt es 27 Politikbäume, 13 verschiedene Wertpaare und 5 Geraden oben." in [c.value for c in at.caption]


def test_zwoelf_schritte():
    at = _app()
    at.sidebar.button(key="preset_Zwölf Schritte").click().run()
    assert not at.exception
    m = _metriken(at)
    assert m["Pläne insgesamt"] == "10^1954"
    assert m["Kandidaten im letzten Schritt"] == "1 091"
    assert m["Geraden oben"] == "35"
    text = " ".join(c.value for c in at.caption)
    assert "1 089 fürs Hören und 2 fürs Öffnen" in text
    assert "29 einen Vorsprung über 0,001" in text


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_jedes_preset_ohne_fehler_mit_verdikten(name):
    at = _app()
    at.sidebar.button(key=f"preset_{name}").click().run()
    assert not at.exception
    preset = C.PRESETS[name]
    tabelle = K.gebiet_tabelle()
    v_opt = tabelle[(preset["q2"], preset["c"])]["wert"]
    art, text = T.verdict_kauf(preset["q2"], preset["c"], v_opt, K.einmal_ertrag(preset["q2"], preset["c"]), K.c_stern(preset["q2"]))
    assert text in [e.value for e in getattr(at, art)]


def test_verdikt_arten_der_presets():
    erwartet = {"Von Hand nachrechnen": "warning", "Zwölf Schritte": "warning", "Schwaches Gehör": "warning", "Teures Hören": "warning",
                "Zu teuer": "info", "Fast perfektes Gehör": "success"}
    tabelle = K.gebiet_tabelle()
    for name, p in C.PRESETS.items():
        art, _ = T.verdict_kauf(p["q2"], p["c"], tabelle[(p["q2"], p["c"])]["wert"], K.einmal_ertrag(p["q2"], p["c"]), K.c_stern(p["q2"]))
        assert art == erwartet[name], name


def test_permalink_setzt_die_regler():
    at = _app(h="7", q1="0.7", q2="0.93", c="12")
    assert at.slider(key="h").value == 7
    assert at.slider(key="q1").value == pytest.approx(0.7)
    assert at.select_slider(key="q2").value == pytest.approx(0.95)
    assert at.slider(key="c").value == 12


def test_permalink_begrenzt_und_ignoriert_unsinn():
    at = _app(h="500", c="x")
    assert at.slider(key="h").value == C.H_MAX
    assert at.slider(key="c").value == C.C_DEFAULT


def test_bei_h_ueber_2_keine_plantabelle():
    at = _app(h="3")
    assert not any("Die Geraden mit ihren Plänen" in m.value for m in at.markdown)
    at = _app(h="1")
    assert any("Die Geraden mit ihren Plänen" in m.value for m in at.markdown)


def test_warnung_bei_q_099_und_h_12():
    at = _app(h="12", q1="0.99")
    assert any("schwellenabhängig" in w.value for w in at.warning)


def test_expander_stehen_in_der_reihenfolge():
    titel = [e.label for e in _app().expander]
    assert titel.index("So funktioniert die Demo") < titel.index("🔬 Fachteil: Geraden, Wachstum, Preisgrenze, Literatur")
    assert titel.index("🚧 Wo die Annahmen enden") < titel.index("📐 Mathematische Formulierung")


def test_reihe_mit_sechs_geschwistern():
    text = " ".join(m.value for m in _app().markdown)
    assert "Teil der Reihe „Teilbeobachtbare Entscheidungen“" in text
    for _, repo in T.GESCHWISTER:
        assert f"https://github.com/sebastianhanisch-net/{repo}" in text
    assert len(T.GESCHWISTER) == 6
