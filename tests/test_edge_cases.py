"""Randfälle: h = 1, Hörgüte 0,5, Hörkosten 0 und c*, Reglerränder."""

import numpy as np
import pytest

import bwf_bild as B
import bwf_constants as C
import bwf_kauf as K
import bwf_texte as T
import bwf_vektoren as V
import rw_pomdp as M


def test_ein_schritt():
    s = V.rechne(1, 0.5)
    assert s.n_oben == 3
    hoeren, oeffnen = V.kandidaten(s)
    assert len(hoeren) == 1 and len(oeffnen) == 2
    assert V.plaene_zahl(1) == 3
    assert len(V.plan_je_linie(s)) == 3


def test_hoerguete_05_signal_wertlos():
    for c in (0.0, 1.0, 44.0):
        P = M.tiger(0.5, c)
        assert M.loese(P).wert() == pytest.approx(M.wert_blind(P), abs=2e-4)


def test_grenze_am_start_ist_gleichstand():
    assert K.c_stern(0.5) == 45.0
    L = M.loese(M.tiger(0.5, 45.0))
    assert L.wert() == pytest.approx(-900, abs=2e-4)
    art, text = T.verdict_kauf(0.5, 45.0, -900.0, -900.0, 45.0)
    assert art == "info" and "gleich gut" in text


def test_kosten_null():
    L = M.loese(M.tiger(0.85, 0.0))
    assert L.wert() == pytest.approx(34.24, abs=5e-2)
    assert K.einmal_ertrag(0.85, 0) == pytest.approx(-63.33, abs=5e-3)


@pytest.mark.parametrize("h,q", [(C.H_MIN, C.Q1_MIN), (C.H_MAX, C.Q1_MIN), (C.H_MAX, C.Q1_MAX), (C.H_MIN, C.Q1_MAX)])
def test_reglerraender_reiter_1(h, q):
    s = V.rechne(h, q)
    assert s.n_oben >= 3 and np.all(s.von <= s.bis)
    assert B.geraden(s, None).data


@pytest.mark.parametrize("q,c", [(0.5, 0), (0.5, 100), (0.99, 0), (0.99, 100), (0.85, 45), (0.85, 82)])
def test_reglerraender_reiter_2(q, c):
    fig = B.gebiet(q, c, K.gebiet_tabelle())
    assert fig.data
    assert K.gebiet_tabelle()[(q, c)]["wert"] <= 40 or q == 0.99


def test_alle_hoerguete_werte_des_schiebers_rechnen():
    for i in range(50):
        q = round(0.5 + i / 100, 2)
        s = V.rechne(C.H_DEFAULT, q)
        assert s.n_oben >= 3
