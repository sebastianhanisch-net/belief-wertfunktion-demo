"""Permalink (Begrenzen, Einrasten) und Presets."""

import pytest

import bwf_constants as C
import bwf_presets as P


@pytest.mark.parametrize("key,roh,soll", [("h", "99", 12), ("h", "-3", 1), ("h", "4.6", 5), ("q1", "0.123", 0.5), ("q1", "0.987654", 0.99),
                                          ("q1", "0.857", 0.86), ("q2", "0.83", 0.85), ("q2", "0.75", 0.7), ("q2", "2", 0.99),
                                          ("c", "250", 100), ("c", "-1", 0), ("c", "7.4", 7)])
def test_permalink_werte_werden_eingerastet(key, roh, soll):
    assert P.SETTING_SPECS[key].caster(roh) == soll


@pytest.mark.parametrize("key", list(P.SETTING_SPECS))
@pytest.mark.parametrize("roh", ["abc", "nan", "inf", ""])
def test_unlesbares_wird_ignoriert(key, roh):
    with pytest.raises((ValueError, TypeError)):
        P.SETTING_SPECS[key].caster(roh)


def test_jedes_preset_setzt_alle_regler_mit_gueltigen_werten():
    for name, preset in C.PRESETS.items():
        assert set(preset) == set(P.SETTING_SPECS), name
        for key, wert in preset.items():
            assert P.SETTING_SPECS[key].caster(str(wert)) == wert, (name, key)
        assert C.PRESET_HELP[name]


def test_presets_sind_verschieden_und_das_erste_ist_der_standard():
    assert len({tuple(sorted(p.items())) for p in C.PRESETS.values()}) == len(C.PRESETS)
    erstes = next(iter(C.PRESETS.values()))
    assert all(erstes[k] == spec.default for k, spec in P.SETTING_SPECS.items())
