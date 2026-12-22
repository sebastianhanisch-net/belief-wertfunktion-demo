"""Vorrechnen der Tabellen unter data/ und die Ganzzahlrechnung ohne jede Toleranz (zweiter Rechenweg neben dem Kern).

Die App lädt dieses Modul nicht: Sie liest nur die CSV-Dateien. Die Tests nutzen die Ganzzahlrechnung als Vergleich.

Aufruf (je ein Teil):  python bwf_vorrechnen.py wachstum | qraster | naeherung | warten | gang | gebiet
"""

import os
import sys

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"

import csv  # noqa: E402
import time  # noqa: E402
from fractions import Fraction  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

import bwf_constants as C  # noqa: E402
import rw_pomdp as M  # noqa: E402

DATEN = Path(__file__).resolve().parent / "data"


# ================================================================ Ganzzahlrechnung (Schicht, ohne Toleranz)

def huelle_exakt(vektoren):
    """Obere Hülle über x in [0, 1] der Geraden v0 (1 - x) + v1 x (ganze Zahlen oder Brüche): Liste (v0, v1, x_von, x_bis) nach x geordnet.
    Eine Gerade bleibt genau dann, wenn sie auf einem Stück positiver Länge die oberste ist."""
    beste = {}
    for v0, v1 in vektoren:
        m = v1 - v0
        if m not in beste or v0 > beste[m]:
            beste[m] = v0
    stapel = []                                   # (Steigung, Achsenabschnitt, x_von als (Zähler, Nenner))
    for m in sorted(beste):
        a = beste[m]
        von = None
        while stapel:
            m0, a0, x0 = stapel[-1]
            zaehler, nenner = a0 - a, m - m0      # Schnittpunkt x = zaehler / nenner, nenner > 0
            if x0 is not None and zaehler * x0[1] <= x0[0] * nenner:
                stapel.pop()
                continue
            von = (zaehler, nenner)
            break
        stapel.append((m, a, von))
    out = []
    for i, (m, a, x0) in enumerate(stapel):
        lo = Fraction(0) if x0 is None else Fraction(x0[0], x0[1])
        hi = Fraction(1) if i + 1 == len(stapel) else Fraction(stapel[i + 1][2][0], stapel[i + 1][2][1])
        lo, hi = max(lo, Fraction(0)), min(hi, Fraction(1))
        if hi > lo:
            out.append((a, a + m, lo, hi))
    return out


def tiger_exakt(h, q=Fraction(17, 20), c=1, gewinn=10, strafe=-100):
    """Tiger, Schicht (ohne Diskont): je Stufe t = 1..h ein dict mit 'linien' = [(v0, v1, x_von, x_bis)] (ganze Zahlen) und 'skala' = (2 D)^t.
    Der Wert einer Linie in Ertragspunkten ist (v0, v1) / skala. q = n / D, c / gewinn / strafe ganzzahlig."""
    q = Fraction(q)
    n, d = q.numerator, q.denominator
    alt, skala = [(0, 0)], 1
    stufen = []
    for _ in range(h):
        neu_skala = skala * 2 * d
        teil_l = huelle_exakt([(2 * n * v0, 2 * (d - n) * v1) for v0, v1 in alt])      # Beobachtung "links"
        teil_r = huelle_exakt([(2 * (d - n) * v0, 2 * n * v1) for v0, v1 in alt])      # Beobachtung "rechts"
        hoeren = huelle_exakt([(-c * neu_skala + a[0] + b[0], -c * neu_skala + a[1] + b[1]) for a in teil_l for b in teil_r])
        halb = max(d * (v0 + v1) for v0, v1 in alt)                                    # neu_skala * V_{t-1}(0,5)
        links = (strafe * neu_skala + halb, gewinn * neu_skala + halb)
        rechts = (gewinn * neu_skala + halb, strafe * neu_skala + halb)
        ganz = huelle_exakt([(v0, v1) for v0, v1, _, _ in hoeren] + [links, rechts])
        stufen.append(dict(linien=ganz, skala=neu_skala))
        alt, skala = [(v0, v1) for v0, v1, _, _ in ganz], neu_skala
    return stufen


def vorspruenge_exakt(stufe):
    """Vorsprung je Gerade in Ertragspunkten: Höhe, um die sie die Hülle der übrigen hebt. In einer Hülle genügen die beiden Nachbarn."""
    z = stufe["linien"]
    sk = stufe["skala"]
    n = len(z)
    if n == 1:
        return [float("inf")]
    aus = []
    for i in range(n):
        a0, a1 = z[i][0], z[i][1]
        if i == 0:
            d = a0 - z[1][0]
        elif i == n - 1:
            d = a1 - z[n - 2][1]
        else:
            l, r = z[i - 1], z[i + 1]
            ml, mr = l[1] - l[0], r[1] - r[0]
            x = Fraction(l[0] - r[0], mr - ml) if mr != ml else Fraction(0)
            x = min(max(x, Fraction(0)), Fraction(1))
            d = (a0 + (a1 - a0) * x) - max(l[0] + ml * x, r[0] + mr * x)
        aus.append(float(Fraction(d) / sk))
    return aus


def wert_exakt(stufe, x=Fraction(1, 2)):
    """V(x) der Stufe in Ertragspunkten."""
    return max(Fraction(v0) * (1 - x) + Fraction(v1) * x for v0, v1, _, _ in stufe["linien"]) / stufe["skala"]


def mindestzahl_linien(stufe, eps):
    """Kleinste Zahl der Geraden aus der Hülle, mit denen der Wert in jedem Belief höchstens eps Punkte zu niedrig angegeben wird.
    Je Gerade ist die Menge {V - l <= eps} ein Intervall (V - l ist konvex); die gierige Überdeckung von [0, 1] ist dann optimal."""
    z, sk = stufe["linien"], stufe["skala"]
    schranke = Fraction(eps) * sk
    stuecke = []
    for a0, a1, _, _ in z:
        lo, hi = Fraction(0), Fraction(1)
        for b0, b1, _, _ in z:
            d0, d1 = b0 - a0, b1 - a1                     # l_b - l_a = d0 + (d1 - d0) x <= schranke
            s = d1 - d0
            if s == 0:
                if d0 > schranke:
                    lo, hi = Fraction(1), Fraction(0)
                continue
            x = Fraction(schranke - d0) / s
            if s > 0:
                hi = min(hi, x)
            else:
                lo = max(lo, x)
        if lo <= hi:
            stuecke.append((lo, hi))
    bis, zahl = Fraction(0), 0
    while bis < 1:
        weit = max(h for l, h in stuecke if l <= bis)
        assert weit > bis, "Lücke in der Überdeckung"
        bis, zahl = weit, zahl + 1
    return zahl


# ================================================================ Schreiben

def _schreibe(name, kopf, zeilen):
    DATEN.mkdir(exist_ok=True)
    with open(DATEN / name, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(kopf)
        w.writerows(zeilen)
    print(f"geschrieben: data/{name} ({len(zeilen)} Zeilen)")


def wachstum():
    stufen = tiger_exakt(C.H_WACHSTUM)
    zeilen = []
    for h, st in enumerate(stufen, 1):
        v = vorspruenge_exakt(st)
        zeilen.append([h, len(v), sum(x > 1e-9 for x in v), sum(x > 1e-6 for x in v), sum(x > 1e-3 for x in v), f"{min(v):.3e}",
                       f"{float(wert_exakt(st)):.6f}"])
    _schreibe(C.CSV_WACHSTUM, ["h", "exakt", "ueber_1e-9", "ueber_1e-6", "ueber_1e-3", "kleinster_vorsprung", "wert_start"], zeilen)


def qraster():
    zeilen = []
    for q in C.Q_RASTER:
        st = tiger_exakt(12, q=Fraction(round(q * 100), 100))[-1]
        v = vorspruenge_exakt(st)
        L = M.loese(M.tiger(q, 1.0), max_sek=600)
        assert L.ok
        zeilen.append([f"{q:.2f}", len(v), sum(x > 1e-9 for x in v), sum(x > 1e-6 for x in v), len(L.G)])
        print(zeilen[-1])
    _schreibe(C.CSV_QRASTER, ["q", "h12_exakt", "h12_ueber_1e-9", "h12_ueber_1e-6", "dauerbetrieb_vektoren"], zeilen)


def naeherung():
    stufen = tiger_exakt(30)
    zeilen = [[h, len(stufen[h - 1]["linien"]), mindestzahl_linien(stufen[h - 1], Fraction(1, 2)), mindestzahl_linien(stufen[h - 1], Fraction(1, 100))]
              for h in C.H_NAEHERUNG]
    _schreibe(C.CSV_NAEHERUNG, ["h", "geraden", "mindestzahl_eps_0.5", "mindestzahl_eps_0.01"], zeilen)


def mit_warten(q, c, kosten=0.0):
    """Tiger mit vierter Aktion Warten: kostet `kosten`, ändert nichts und sagt nichts."""
    P = M.tiger(q, c)
    T = np.concatenate([P.T, np.eye(2)[None]])
    Z = np.concatenate([P.Z, np.full((1, 2, 2), 0.5)])
    R = np.column_stack([P.R, [-kosten, -kosten]])
    return M.POMDP(T, Z, R, P.b0, name="tiger mit warten")


def schwelle_warten(q, gamma=C.GAMMA, m_max=40):
    """Höchstpreis, bei dem "hören bis Signalvorsprung m, dann öffnen, sonst warten" noch Wert 0 hat (Ruin-Gleichungen), bestes m."""
    beste, bm = -np.inf, 0
    r = q / (1 - q)
    for m in range(1, m_max + 1):
        d = np.arange(-(m - 1), m)
        x = r ** d.astype(float) / (1 + r ** d.astype(float))              # P(rechts) nach Signalstand d
        n = len(d)
        T = np.zeros((n, n))
        a = np.zeros(n)
        for i, di in enumerate(d):
            po = x[i] * q + (1 - x[i]) * (1 - q)                            # Wahrscheinlichkeit für das Signal "rechts"
            for dj, w in ((di + 1, po), (di - 1, 1 - po)):
                if abs(dj) == m:
                    p = r ** m / (1 + r ** m)
                    a[i] += gamma * w * (110 * p - 100)
                else:
                    T[i, int(dj) + m - 1] = w
        A = np.eye(n) - gamma * T
        ertrag = np.linalg.solve(A, a)[m - 1]
        preis = np.linalg.solve(A, np.ones(n))[m - 1]
        if ertrag / preis > beste:
            beste, bm = float(ertrag / preis), m
    return beste, bm


def grenze_alle_beliefs(q, punkte=200001):
    """Höchste Hörkosten, bei denen Hören mit kostenloser Warten-Aktion in irgendeinem Belief (nicht nur am Start) optimal ist."""
    x = np.linspace(0.0, 1.0, punkte)
    B = np.column_stack([1.0 - x, x])
    lo, hi = 0.0, 100.0
    while hi - lo > 1e-6:
        mi = 0.5 * (lo + hi)
        L = M.loese(mit_warten(q, mi), max_sek=600)
        assert L.ok
        Q = L.q(B)
        lo, hi = (mi, hi) if (Q[:, 0] >= Q.max(1) - M.TOL_AKTION).any() else (lo, mi)
    return lo


def warten():
    zeilen = []
    for q in C.Q_KAUF:
        if q == 0.5:
            continue
        cw, m = schwelle_warten(q)
        for d, erwartet in ((-0.05, True), (0.05, False)):               # Kontrolle mit dem Kern
            L = M.loese(mit_warten(q, cw + d), max_sek=600)
            assert L.ok and (0 in L.aktionen([0.5, 0.5])) is erwartet, (q, d)
        zeilen.append([f"{q:.2f}", "0", f"{cw:.3f}", m, f"{grenze_alle_beliefs(q):.3f}"])
        print(zeilen[-1])
    for kosten in C.WARTEKOSTEN:
        lo, hi = 0.0, 100.0
        while hi - lo > 1e-6:
            mi = 0.5 * (lo + hi)
            L = M.loese(mit_warten(0.85, mi, kosten), max_sek=600)
            assert L.ok
            lo, hi = (mi, hi) if 0 in L.aktionen([0.5, 0.5]) else (lo, mi)
        zeilen.append(["0.85", f"{kosten:g}", f"{lo:.3f}", "", ""])
        print(zeilen[-1])
    _schreibe(C.CSV_WARTEN, ["q", "wartekosten", "grenze_c", "signalvorsprung", "grenze_c_alle_beliefs"], zeilen)


def gang():
    L = M.loese(M.gang(), h=16, max_sek=600)
    assert L.ok
    _schreibe(C.CSV_GANG, ["h", "vektoren"], [[t + 1, s["vektoren"]] for t, s in enumerate(L.stat)])


def hoergebiet(q, c, max_sek=60):
    """Dauerbetrieb: (lo, hi, V*(0,5), Zahl der Intervalle); lo = hi = None, wenn nirgends gehört wird."""
    L = M.loese(M.tiger(q, c), max_sek=max_sek)
    assert L.ok, (q, c)
    teile = []
    for x0, x1, a, _ in M.stuecke(L.G, L.marken):
        if a != 0:
            continue
        if teile and x0 - teile[-1][1] < 1e-9:
            teile[-1][1] = x1
        else:
            teile.append([x0, x1])
    lo, hi = (teile[0][0], teile[-1][1]) if teile else (None, None)
    return lo, hi, L.wert(), len(teile)


def gebiet():
    zeilen = []
    t0 = time.time()
    for q in C.Q_KAUF:
        for c in range(0, C.C_MAX + 1):
            lo, hi, v, teile = hoergebiet(q, float(c))
            assert teile <= 1, (q, c, teile)
            zeilen.append([f"{q:.2f}", c, "" if lo is None else f"{lo:.6f}", "" if hi is None else f"{hi:.6f}", f"{v:.5f}"])
        print(f"q = {q}: fertig nach {time.time() - t0:.0f} s", flush=True)
    _schreibe(C.CSV_GEBIET, ["q", "c", "lo", "hi", "wert_optimal"], zeilen)


TEILE = dict(wachstum=wachstum, qraster=qraster, naeherung=naeherung, warten=warten, gang=gang, gebiet=gebiet)

if __name__ == "__main__":
    t0 = time.time()
    TEILE[sys.argv[1]]()
    print(f"{sys.argv[1]}: {time.time() - t0:.1f} s")
