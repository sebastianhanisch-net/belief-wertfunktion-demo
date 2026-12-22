"""Handzahlen: h = 1 und 2, die drei Gleichungen des Dauerbetriebs, Nie-Grenze, Lemma und Einmal-Regel."""

from fractions import Fraction as F

import numpy as np
import pytest

import bwf_kauf as K
import bwf_vektoren as V
import rw_pomdp as M


def _paare(s):
    return [(round(float(a), 9), round(float(b), 9)) for a, b in s.linien]


def test_ein_schritt_drei_geraden_und_knicke():
    s = V.rechne(1, 0.85)
    assert _paare(s) == [(10, -100), (-1, -1), (-100, 10)]
    assert s.von[1] == pytest.approx(1 / 10) and s.bis[1] == pytest.approx(9 / 10)
    assert list(s.aktion) == [2, 0, 1]


def test_zwei_schritte_fuenf_geraden_mit_den_handknicken():
    s = V.rechne(2, 0.85)
    erwartet = [(9, -101), (7.35, -16.85), (-2, -2), (-16.85, 7.35), (-101, 9)]
    assert np.allclose(s.linien, erwartet, atol=1e-9, rtol=0)
    knicke = [F(1, 52), F(17, 44), F(27, 44), F(51, 52)]
    assert s.von[1:] == pytest.approx([float(k) for k in knicke])
    assert s.wert_start == pytest.approx(-2.0)
    # "hören; bei links rechts öffnen, sonst hören" von Hand
    assert -1 + 0.85 * 10 + 0.15 * (-1) == pytest.approx(7.35)
    assert -1 + 0.15 * (-100) + 0.85 * (-1) == pytest.approx(-16.85)
    assert F(165, 100) / F(858, 10) == F(1, 52)


def test_plaene_in_worten_fuer_zwei_schritte():
    s = V.rechne(2, 0.85)
    texte = V.plan_je_linie(s)
    assert "hören, dann rechts öffnen" in texte[0] and "rechts öffnen, dann hören" in texte[0]
    assert texte[1] == ["hören; bei Signal „links“ rechts öffnen, bei „rechts“ hören"]
    assert texte[2] == ["zweimal hören"]
    assert len(V.plaene(2, 0.85)) == 27 == V.plaene_zahl(2)
    assert V.n_wertpaare(2, 0.85) == 13


def test_dauerbetrieb_drei_gleichungen():
    q, g = F(17, 20), F(19, 20)
    s = q * q + (1 - q) * (1 - q)
    p2 = q * q / s
    r2 = 110 * p2 - 100
    v0 = (-(1 + g) + g ** 2 * s * r2) / (1 - g ** 3 * s - g ** 2 * (1 - s))
    assert s == F(149, 200) and s * r2 == F(199, 40)
    assert v0 == F(4063900, 209789)
    assert float(v0) == pytest.approx(19.3714, abs=1e-4)
    assert M.loese(M.tiger()).wert() == pytest.approx(float(v0), abs=2e-4)


@pytest.mark.parametrize("q", [0.5, 0.6, 0.85, 0.99])
def test_nie_grenze_dauerbetrieb(q):
    grenze = K.c_stern(q)
    for d, erwartet in ((-0.01, True), (0.01, False)):
        L = M.loese(M.tiger(q, grenze + d))
        assert L.ok
        assert (0 in L.aktionen([0.5, 0.5])) is erwartet


@pytest.mark.parametrize("q", [0.6, 0.85, 0.95, 0.99])
def test_nie_grenze_schicht(q):
    for h in (1, 2, 5, 30):
        grenze = K.c_stern_schicht(q, h)
        for d, erwartet in ((-0.01, True), (0.01, False)):
            L = M.loese(M.tiger(q, grenze + d), h=h)
            assert (0 in L.aktionen([0.5, 0.5])) is erwartet, (q, h, d)


def test_nie_hoeren_kostet_900():
    assert K.blind_ertrag(90) == -900
    assert M.loese(M.tiger(0.85, 90.0)).wert() == pytest.approx(-900, abs=2e-4)


def test_lemma_erwarteter_maximalbelief_nach_einem_signal():
    rng = np.arange(0, 1.0001, 0.05)
    for q in (0.5, 0.6, 0.85, 0.99):
        for x in rng:
            po = [x * q + (1 - x) * (1 - q), x * (1 - q) + (1 - x) * q]          # P(Signal rechts), P(Signal links)
            nach = [x * q / po[0], x * (1 - q) / po[1]]
            erwartet = sum(p * max(b, 1 - b) for p, b in zip(po, nach))
            assert erwartet == pytest.approx(max(max(x, 1 - x), q), abs=1e-12)


@pytest.mark.parametrize("q,c", [(0.6, 1.0), (0.85, 1.0), (0.85, 0.0), (0.85, 30.0), (0.85, 40.0), (0.99, 1.0), (0.8, 33.0)])
def test_einmal_formel_gleich_bewertung_im_kern(q, c):
    P = M.tiger(q, c)
    v = M.wert_politik(P, M.pol_einmal(P))
    assert v == pytest.approx(K.einmal_ertrag(q, c), abs=2e-4)


def test_einmal_handzahl():
    assert K.einmal_ertrag(0.85, 1) == pytest.approx((-1 - 6.175) / 0.0975)
    assert K.einmal_ertrag(0.85, 1) == pytest.approx(-73.59, abs=5e-3)
    assert K.einmal_ertrag(0.85, 39) == pytest.approx(-900)
    assert K.einmal_gebiet(0.85, 39) is None
    assert K.einmal_gebiet(0.85, 38) == pytest.approx((0.15 + 38 / 110, 0.85 - 38 / 110))


@pytest.mark.parametrize("c", [0.0, 1.0, 45.0, 70.0])
def test_blind_formel_gleich_kern(c):
    assert M.wert_blind(M.tiger(0.85, c)) == pytest.approx(K.blind_ertrag(c), abs=2e-4)


def test_start_belief_einmal_hoert_nur_wenn_optimum_hoert():
    for q in np.linspace(0.5, 1.0, 101):
        assert K.c_stern(q) - K.einmal_preisgrenze(q) >= 42.25 - 1e-9
