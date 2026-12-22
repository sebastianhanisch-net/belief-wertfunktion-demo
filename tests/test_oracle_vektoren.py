"""Zweite Rechenwege gegen den Kern: Ganzzahlrechnung ohne Toleranz, alle Politikbäume bis h = 3, exakter Fixpunkt in Brüchen."""

from fractions import Fraction as F
from itertools import product

import numpy as np
import pytest

import bwf_vektoren as V
import bwf_vorrechnen as R
import rw_pomdp as M

GITTER = np.linspace(0, 1, 101)


def _werte(linien, x):
    return (np.outer(1 - x, linien[:, 0]) + np.outer(x, linien[:, 1])).max(1)


def _exakt_linien(stufe):
    return np.array([[float(F(a) / stufe["skala"]), float(F(b) / stufe["skala"])] for a, b, _, _ in stufe["linien"]])


@pytest.mark.parametrize("q,h_max", [(F(17, 20), 30), (F(7, 10), 20), (F(19, 20), 12)])
def test_geradenzahl_und_werte_gleich_der_ganzzahlrechnung(q, h_max):
    L = M.loese(M.tiger(float(q), 1.0), h=h_max, max_sek=120)
    exakt = R.tiger_exakt(h_max, q=q)
    for h in range(1, h_max + 1):
        G = L.vektoren(h)[0]
        assert len(G) == len(exakt[h - 1]["linien"]), (q, h)
        assert np.abs(_werte(G, GITTER) - _werte(_exakt_linien(exakt[h - 1]), GITTER)).max() < 1e-10, (q, h)


def test_zahlen_der_ganzzahlrechnung_fuer_q85():
    st = R.tiger_exakt(30)
    anzahl = [len(st[h - 1]["linien"]) for h in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 20, 30)]
    assert anzahl == [3, 5, 7, 5, 9, 13, 15, 21, 25, 25, 33, 35, 65, 93]


def _baeume(h):
    """Alle Politikbäume als Liste (Wurzelaktion, [Unterbaum je Signal])."""
    if h == 1:
        return [(a, None) for a in range(3)]
    unter = _baeume(h - 1)
    return [(a, (u, w)) for a in range(3) for u, w in product(unter, unter)]


def _wert_baum(P, baum):
    a, unter = baum
    wert = P.R[:, a].copy()
    if unter is None:
        return wert
    kinder = np.stack([_wert_baum(P, unter[0]), _wert_baum(P, unter[1])], 1)
    return wert + P.T[a] @ (P.Z[a] * kinder).sum(1)


@pytest.mark.parametrize("h,q", [(1, 0.85), (2, 0.85), (3, 0.85), (2, 0.6), (3, 0.95)])
def test_alle_politikbaeume_ergeben_die_huelle_des_kerns(h, q):
    P = M.tiger(q, 1.0)
    baeume = _baeume(h)
    assert len(baeume) == 3 ** (2 ** h - 1)
    paare = np.array([_wert_baum(P, b) for b in baeume])
    L = M.loese(P, h=h)
    assert np.abs(_werte(paare, GITTER) - _werte(L.vektoren(h)[0], GITTER)).max() < 1e-10


def _loese_linear(A, b):
    """Gauß-Elimination in Brüchen."""
    n = len(b)
    m = [list(z) + [w] for z, w in zip(A, b)]
    for s in range(n):
        p = next(z for z in range(s, n) if m[z][s] != 0)
        m[s], m[p] = m[p], m[s]
        m[s] = [w / m[s][s] for w in m[s]]
        for z in range(n):
            if z != s and m[z][s] != 0:
                f = m[z][s]
                m[z] = [a - f * c for a, c in zip(m[z], m[s])]
    return [m[z][n] for z in range(n)]


def _exakte_uebergaenge(q):
    """M[a][o][s][s'] in Brüchen für den Tiger."""
    T = [[[F(int(s == t)) for t in range(2)] for s in range(2)], [[F(1, 2)] * 2] * 2, [[F(1, 2)] * 2] * 2]
    Z = [[[q, 1 - q], [1 - q, q]], [[F(1, 2)] * 2] * 2, [[F(1, 2)] * 2] * 2]
    return [[[[T[a][s][t] * Z[a][t][o] for t in range(2)] for s in range(2)] for o in range(2)] for a in range(3)]


def test_dauerbetrieb_neun_geraden_sind_ein_exakter_fixpunkt():
    """Die neun Geraden des Kerns in Brüchen nachgelöst: ein exakter Bellman-Schritt darauf ändert nichts, und bei gamma < 1 hat die
    Gleichung nur eine Lösung. Der Wert bei 0,5 ist 4063900/209789."""
    q, gamma = F(17, 20), F(19, 20)
    ueb = _exakte_uebergaenge(q)
    belohnung = [[F(-1), F(-1)], [F(-100), F(10)], [F(10), F(-100)]]
    L = M.loese(M.tiger(0.85, 1.0))
    teile = M.stuecke(L.G, L.marken)
    assert len(teile) == 9
    aktion, nach = [], []
    for x0, x1, a, _ in teile:
        b = np.array([1 - (x0 + x1) / 2, (x0 + x1) / 2])
        wahl = [int(np.argmax([(b @ np.array(ueb[a][o], float)) @ G for _, _, _, G in teile])) for o in range(2)]
        aktion.append(a)
        nach.append(wahl)
    n = len(teile)
    A = [[F(int(i == j)) for j in range(2 * n)] for i in range(2 * n)]
    b = []
    for i in range(n):
        a = aktion[i]
        for s in range(2):
            for o in range(2):
                for t in range(2):
                    A[2 * i + s][2 * nach[i][o] + t] -= gamma * ueb[a][o][s][t]
            b.append(belohnung[a][s])
    loesung = _loese_linear(A, b)
    linien = [(loesung[2 * i], loesung[2 * i + 1]) for i in range(n)]
    kandidaten = []
    for a in range(3):
        teil = []
        for o in range(2):
            projiziert = [tuple(belohnung[a][s] / 2 + gamma * sum(ueb[a][o][s][t] * g[t] for t in range(2)) for s in range(2)) for g in linien]
            teil.append([(v0, v1) for v0, v1, _, _ in R.huelle_exakt(projiziert)])
        kandidaten += [(u[0] + w[0], u[1] + w[1]) for u in teil[0] for w in teil[1]]
    neu = [(v0, v1) for v0, v1, _, _ in R.huelle_exakt(kandidaten)]
    assert sorted(neu) == sorted(linien)
    assert max((v0 + v1) / 2 for v0, v1 in neu) == F(4063900, 209789)


def test_kandidaten_enthalten_jede_gerade_oben():
    """Die blassgrau gezeichneten Kandidaten (aus den Geraden für h - 1 Schritte) enthalten alle Geraden oben."""
    for h in (1, 2, 5, 12):
        s = V.rechne(h, 0.85)
        hoeren, oeffnen = V.kandidaten(s)
        assert len(hoeren) == len(s.vorher) ** 2
        alle = np.vstack([hoeren, oeffnen])
        for v in s.linien:
            assert np.abs(alle - v).max(1).min() < 1e-9, (h, v)
        assert np.abs(_werte(alle, GITTER) - _werte(s.linien, GITTER)).max() < 1e-9
