"""Permalink (Begrenzen, Einrasten) und Schnellstart. Ein Preset setzt alle vier Regler."""

import math
from dataclasses import dataclass
from typing import Callable

import streamlit as st

import bwf_constants as C


@dataclass(frozen=True)
class SettingSpec:
    url_param: str
    caster: Callable
    default: object
    lo: float | None = None
    hi: float | None = None


def _zahl(value) -> float:
    x = float(value)
    if not math.isfinite(x):
        raise ValueError(value)
    return x


def _ganz(lo, hi):
    def cast(value):
        return int(min(max(round(_zahl(value)), lo), hi))
    return cast


def _q_fein(value):
    """Auf zwei Stellen und in den Reglerbereich."""
    return float(min(max(round(_zahl(value), 2), C.Q1_MIN), C.Q1_MAX))


def _q_kauf(value):
    """Auf den nächsten gerechneten Wert (kleinerer Wert bei Gleichstand)."""
    x = _zahl(value)
    return min(C.Q_KAUF, key=lambda w: (abs(w - x), w))


SETTING_SPECS = {
    "h": SettingSpec("h", _ganz(C.H_MIN, C.H_MAX), C.H_DEFAULT, C.H_MIN, C.H_MAX),
    "q1": SettingSpec("q1", _q_fein, C.Q1_DEFAULT, C.Q1_MIN, C.Q1_MAX),
    "q2": SettingSpec("q2", _q_kauf, C.Q2_DEFAULT, C.Q_KAUF[0], C.Q_KAUF[-1]),
    "c": SettingSpec("c", _ganz(C.C_MIN, C.C_MAX), C.C_DEFAULT, C.C_MIN, C.C_MAX),
}
PRESET_KEYS = {k: k for k in SETTING_SPECS}


def init_session_state_defaults():
    for state_key, spec in SETTING_SPECS.items():
        if state_key not in st.session_state:
            st.session_state[state_key] = spec.default


def load_permalink_settings():
    """Einmal je Sitzung: Werte aus der Adresszeile übernehmen, eingerastet; Unlesbares wird ignoriert."""
    if "permalink_loaded" in st.session_state:
        return
    qp = st.query_params
    for state_key, spec in SETTING_SPECS.items():
        if spec.url_param in qp:
            try:
                st.session_state[state_key] = spec.caster(qp[spec.url_param])
            except (ValueError, TypeError):
                continue
    st.session_state["permalink_loaded"] = True


def sync_query_params(values):
    """`values`: {state_key: aktueller Wert}; die Adresszeile spiegelt die Konfiguration."""
    try:
        for state_key, value in values.items():
            st.query_params[SETTING_SPECS[state_key].url_param] = str(value)
    except Exception:
        pass


def preset_wert(preset, state_key):
    """Wert, den ein Preset für diesen Regler meint (ohne Eintrag: der Standardwert)."""
    return preset.get(state_key, SETTING_SPECS[state_key].default)


def apply_preset(name):
    for key, state_key in PRESET_KEYS.items():
        st.session_state[state_key] = preset_wert(C.PRESETS[name], key)


def aktives_preset():
    """Name des Presets, dessen Werte genau den aktuellen Einstellungen entsprechen, sonst None."""
    for name, preset in C.PRESETS.items():
        if all(st.session_state.get(sk, SETTING_SPECS[sk].default) == preset_wert(preset, k) for k, sk in PRESET_KEYS.items()):
            return name
    return None


def sidebar_presets():
    st.header("🎯 Schnellstart")
    st.caption("Ein Beispiel laden:")
    aktiv = aktives_preset()
    for name in C.PRESETS:
        st.button(name, width="stretch", on_click=apply_preset, args=(name,), help=C.PRESET_HELP.get(name, ""), key=f"preset_{name}",
                  type="primary" if aktiv == name else "secondary")
