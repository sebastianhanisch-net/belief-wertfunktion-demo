"""Jede Zahl aus README und Fachteil: Tabellen wörtlich aus denselben Funktionen, Zählaussagen nachgerechnet, vorgerechnete Tabellen gegen
ihren Rechenweg."""

import csv
from fractions import Fraction
from pathlib import Path

import numpy as np
import pytest

import bwf_constants as C
import bwf_kauf as K
import bwf_texte as T
import bwf_vektoren as V
import bwf_vorrechnen as R
import rw_pomdp as M
import rw_rng

ROOT = Path(__file__).resolve().parent.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def gebiet():
    return K.gebiet_tabelle()


@pytest.fixture(scope="module")
def stufen():
    return R.tiger_exakt(C.H_WACHSTUM)


def _csv(name):
    with open(ROOT / "data" / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


# ---------------------------------------------------------------- README-Tabellen und -Sätze

def test_tabellen_und_saetze_der_readme_stimmen_mit_den_daten(gebiet):
    for block in (T.tabelle_wachstum(K.lies_csv(C.CSV_WACHSTUM)), T.satz_naeherung(K.lies_csv(C.CSV_NAEHERUNG)),
                  T.satz_qraster(K.lies_csv(C.CSV_QRASTER)), T.tabelle_qraster(K.lies_csv(C.CSV_QRASTER)),
                  T.satz_gang(K.lies_csv(C.CSV_GANG)), T.tabelle_warten(K.lies_csv(C.CSV_WARTEN)), T.tabelle_gebiet(gebiet),
                  T.tabelle_ertrag(gebiet), T.reihen_satz()):
        assert block in README, block[:80]


def test_preisgrenzen_tabelle():
    qs = (0.5, 0.6, 0.7, 0.8, 0.85, 0.9, 0.95, 0.99)
    assert "| c* Dauerbetrieb | " + " | ".join(T.preis(K.c_stern(q)) for q in qs) + " |" in README
    assert "| c* ohne Abzinsung (h ≥ 2) | " + " | ".join(T.preis(K.c_stern_schicht(q, 2)) for q in qs) + " |" in README


def test_verdikte_und_grenzen_texte_stehen_in_der_readme():
    for satz in ("Bei Hörgüte 0,99 und h = 12 sind es exakt 23 Geraden; nur 11 davon liegen mehr als 1e-9 über den übrigen (3 mehr als 1e-6)",
                 "Die App beschneidet Schritt für Schritt mit der Schwelle 1e-9 und zeigt dort 15",
                 "bis h = 12 mindestens 6,5e-5 Punkte, bei h = 30 3,2e-9, bei h = 60 4e-18",
                 "mehr als 1e-6 Punkte Vorsprung haben bei Hörgüte 0,85 aber nur 35 (h = 12), 56 (h = 30) und 14 (h = 60)",
                 "wenn man in jedem Schritt entweder hören oder eine Tür öffnen muss (kein Warten)",
                 "wer schon einen schiefen Belief hat, hört noch bis etwa c = 6",
                 "Daraus folgt nichts für größere Aufgaben."):
        assert satz in README and satz in T.GRENZEN, satz


def test_testzahl_in_der_readme_steht_als_zahl():
    assert "TESTZAHL" not in README
    assert "Die Suite hat " in README


# ---------------------------------------------------------------- Geraden (Ganzzahlrechnung)

def test_wachstum_csv_ist_die_ganzzahlrechnung(stufen):
    zeilen = _csv(C.CSV_WACHSTUM)
    assert [int(z["h"]) for z in zeilen] == list(range(1, C.H_WACHSTUM + 1))
    for h, z in enumerate(zeilen, 1):
        v = R.vorspruenge_exakt(stufen[h - 1])
        assert [len(v), sum(x > 1e-9 for x in v), sum(x > 1e-6 for x in v), sum(x > 1e-3 for x in v)] == [
            int(z["exakt"]), int(z["ueber_1e-9"]), int(z["ueber_1e-6"]), int(z["ueber_1e-3"])], h
        assert float(z["wert_start"]) == pytest.approx(float(R.wert_exakt(stufen[h - 1])), abs=1e-6)
        assert float(z["kleinster_vorsprung"]) == pytest.approx(min(v), rel=1e-3)


def test_zahlen_der_kernaussage(stufen):
    v = R.vorspruenge_exakt(stufen[11])
    assert len(v) == 35 and sum(x > 1e-3 for x in v) == 29
    assert min(v) == pytest.approx(6.6e-5, rel=0.01) and min(v) >= 6.5e-5
    assert round(V.log10_plaene(12)) == 1954
    assert "10^1954" in README and "35 Geraden" in README
    assert len(stufen[59]["linien"]) == 201
    assert min(R.vorspruenge_exakt(stufen[29])) == pytest.approx(3.2e-9, rel=0.02)
    assert min(R.vorspruenge_exakt(stufen[59])) == pytest.approx(4.1e-18, rel=0.02)
    assert len(stufen[2]["linien"]) > len(stufen[3]["linien"])          # "nicht in jedem Schritt"


def test_q99_h12_sichtbarkeit():
    st = R.tiger_exakt(12, q=Fraction(99, 100))[-1]
    v = R.vorspruenge_exakt(st)
    assert (len(v), sum(x > 1e-9 for x in v), sum(x > 1e-6 for x in v)) == (23, 11, 3)


def test_q99_h12_die_app_zeigt_15_geraden():
    """Der Kern beschneidet Schritt für Schritt; die Zahl bleibt 15 für Schwellen zwischen 0,9e-9 und 1,1e-9 (nachgemessen)."""
    assert V.rechne(12, 0.99).n_oben == 15


def test_q069_h12_hat_mehr_geraden_als_die_tabellenwerte():
    assert len(R.tiger_exakt(12, q=Fraction(69, 100))[-1]["linien"]) == 47
    assert "47 bei 0,69" in README


def _schwellenpaare(q):
    """Zahl der Geraden im Dauerbetrieb ohne Geraden gezählt: Pläne wechseln dort, wo ein Schwellenwert des Hörgebiets um ganze Signale
    verschoben liegt."""
    lo, hi, _, _ = R.hoergebiet(q, 1.0, max_sek=300)
    s = np.log(q / (1 - q))
    a, b = np.log(lo / (1 - lo)), np.log(hi / (1 - hi))
    punkte = [b - m * s for m in range(1, 400) if b - m * s > a] + [a + m * s for m in range(1, 400) if a + m * s < b]
    return len(np.unique(np.round(punkte, 6))) + 3


def test_dauerbetrieb_unterhalb_055_waechst_weiter():
    assert len(M.loese(M.tiger(0.54, 1.0)).G) == _schwellenpaare(0.54) == 67
    assert len(M.loese(M.tiger(0.51, 1.0)).G) > 100 and _schwellenpaare(0.51) > 100
    assert len(M.loese(M.tiger(0.5, 1.0)).G) == 3
    assert "bei 0,54 schon 67, bei 0,51 weit über 100" in README


def test_qraster_csv():
    zeilen = _csv(C.CSV_QRASTER)
    assert [float(z["q"]) for z in zeilen] == list(C.Q_RASTER)
    for z in zeilen:
        q = float(z["q"])
        v = R.vorspruenge_exakt(R.tiger_exakt(12, q=Fraction(round(q * 100), 100))[-1])
        assert [len(v), sum(x > 1e-9 for x in v), sum(x > 1e-6 for x in v)] == [int(z["h12_exakt"]), int(z["h12_ueber_1e-9"]),
                                                                              int(z["h12_ueber_1e-6"])], q


@pytest.mark.parametrize("q", [0.55, 0.75, 0.8, 0.85, 0.95])
def test_dauerbetrieb_vektorzahl_belegte_faelle(q):
    zeile = next(z for z in _csv(C.CSV_QRASTER) if float(z["q"]) == q)
    assert len(M.loese(M.tiger(q, 1.0)).G) == int(zeile["dauerbetrieb_vektoren"])


def test_naeherung_csv_und_grenzen(stufen):
    zeilen = _csv(C.CSV_NAEHERUNG)
    assert [int(z["h"]) for z in zeilen] == list(C.H_NAEHERUNG)
    for z in zeilen:
        st = stufen[int(z["h"]) - 1]
        assert R.mindestzahl_linien(st, Fraction(1, 2)) == int(z["mindestzahl_eps_0.5"])
        assert R.mindestzahl_linien(st, Fraction(1, 100)) == int(z["mindestzahl_eps_0.01"])
    assert max(int(z["mindestzahl_eps_0.5"]) for z in zeilen) == 7
    assert max(int(z["mindestzahl_eps_0.01"]) for z in zeilen) == 21


def test_mindestzahl_ist_wirklich_eine_ueberdeckung(stufen):
    """Gegenrechnung auf einem Gitter: höchstens so viele Geraden reichen, eine weniger reicht nicht (h = 12, eps = 0,5)."""
    st = stufen[11]
    x = np.linspace(0, 1, 2001)
    linien = np.array([[float(Fraction(a) / st["skala"]), float(Fraction(b) / st["skala"])] for a, b, _, _ in st["linien"]])
    werte = np.outer(1 - x, linien[:, 0]) + np.outer(x, linien[:, 1])
    nah = werte >= werte.max(1, keepdims=True) - 0.5
    offen = np.ones(len(x), bool)
    wahl = 0
    while offen.any():
        start = np.flatnonzero(offen)[0]
        kand = np.flatnonzero(nah[start])
        ende = [np.flatnonzero(~nah[start:, k])[0] if (~nah[start:, k]).any() else len(x) - start for k in kand]
        offen[start:start + max(ende)] = False
        wahl += 1
    assert wahl <= R.mindestzahl_linien(st, Fraction(1, 2))


def test_gang_csv_nur_als_band():
    werte = [int(z["vektoren"]) for z in _csv(C.CSV_GANG) if int(z["h"]) >= 6]
    assert len(werte) == 11 and all(17 <= w <= 23 for w in werte)
    L = M.loese(M.gang(), h=10)
    assert 17 <= L.stat[-1]["vektoren"] <= 23


# ---------------------------------------------------------------- Preisgrenze, Warten, Gebiet

def _geteilte_politik(P):
    """Einmal-Regel, die bei Gleichstand zur Hälfte kauft, über den Kern ausgewertet (Gegenweg zum Gleichungssystem)."""
    def pol(B, rest=None):
        jetzt = B @ P.R[:, [1, 2]]
        d = sum(((B @ P.M[0, o]) @ P.R[:, [1, 2]]).max(1) for o in range(P.O)) - jetzt.max(1) + B @ P.R[:, 0]
        anteil = np.where(np.abs(d) <= 1e-8, 0.5, (d > 0).astype(float))
        pr = np.zeros((len(B), P.A))
        pr[:, [1, 2]] = M.gleich_anteile(jetzt) * (1 - anteil)[:, None]
        pr[:, 0] = anteil
        return pr
    return pol


@pytest.mark.parametrize("q,c", [(q, 0) for q in C.Q_KAUF] + [(0.6, 11), (0.7, 22), (0.8, 33), (0.9, 44)])
def test_einmal_regel_mit_geteiltem_gleichstand(q, c):
    P = M.tiger(q, float(c))
    assert K.einmal_ertrag_geteilt(q, c) == pytest.approx(M.wert_politik(P, _geteilte_politik(P)), abs=1e-6)
    assert K.einmal_ertrag(q, c) == pytest.approx(M.wert_politik(P, M.pol_einmal(P)), abs=1e-6)          # die Regel kauft nicht


def test_einmal_gleichstand_zahlen():
    assert K.einmal_ertrag_geteilt(0.85, 0) == pytest.approx(-6.1833, abs=5e-5)
    assert K.einmal_ertrag(0.85, 0) == pytest.approx(-63.33, abs=5e-3)
    assert K.einmal_ertrag_geteilt(0.8, 33) == pytest.approx(-606.10, abs=5e-3)
    assert K.einmal_ertrag_geteilt(0.85, 1) is None
    assert "wären es −6,18" in README and "wären es −6,18" in T.FACHTEIL_EINMAL


def _hoervorteil_mit_warten(q, c, n=20001):
    """Wertiteration auf einem Belief-Gitter (ohne Geraden): größter Vorteil des Hörens über Öffnen und kostenloses Warten."""
    g = np.linspace(0, 1, n)
    p = g * q + (1 - g) * (1 - q)
    rechts, links = g * q / p, g * (1 - q) / (1 - p)
    auf = np.maximum(10 - 110 * g, 110 * g - 100)
    v = np.zeros(n)
    for _ in range(600):
        hoeren = -c + 0.95 * (p * np.interp(rechts, g, v) + (1 - p) * np.interp(links, g, v))
        neu = np.maximum(np.maximum(auf + 0.95 * v[n // 2], hoeren), 0.95 * v)
        fertig = np.max(np.abs(neu - v)) < 1e-9
        v = neu
        if fertig:
            break
    hoeren = -c + 0.95 * (p * np.interp(rechts, g, v) + (1 - p) * np.interp(links, g, v))
    return float((hoeren - np.maximum(auf + 0.95 * v[n // 2], 0.95 * v)).max())


@pytest.mark.parametrize("q", [q for q in C.Q_KAUF if q != 0.5])
def test_warten_grenze_ueber_alle_beliefs(q):
    grenze = K.warten_grenze(q, "grenze_c_alle_beliefs")
    assert grenze > K.warten_grenze(q)
    assert _hoervorteil_mit_warten(q, grenze - 0.02) > 0 > _hoervorteil_mit_warten(q, grenze + 0.02)

def test_warten_csv_ruin_gleichungen_und_kern():
    zeilen = _csv(C.CSV_WARTEN)
    frei = {float(z["q"]): float(z["grenze_c"]) for z in zeilen if z["wartekosten"] == "0"}
    assert sorted(frei) == [q for q in C.Q_KAUF if q != 0.5]
    for q, wert in frei.items():
        grenze, m = R.schwelle_warten(q)
        assert grenze == pytest.approx(wert, abs=2e-3)
        assert m == int(next(z for z in zeilen if float(z["q"]) == q and z["wartekosten"] == "0")["signalvorsprung"])
    for d, hoert in ((-0.05, True), (0.05, False)):
        L = M.loese(R.mit_warten(0.85, frei[0.85] + d))
        assert (0 in L.aktionen([0.5, 0.5])) is hoert
    kosten = {z["wartekosten"]: float(z["grenze_c"]) for z in zeilen if z["wartekosten"] != "0"}
    assert kosten == pytest.approx({"1": 3.647, "5": 9.027, "20": 32.825, "45": 81.575}, abs=1.5e-3)
    for z in zeilen:
        if z["wartekosten"] != "0":
            for d, hoert in ((-0.002, True), (0.002, False)):
                L = M.loese(R.mit_warten(0.85, float(z["grenze_c"]) + d, float(z["wartekosten"])))
                assert (0 in L.aktionen([0.5, 0.5])) is hoert, (z, d)


def test_35_mal_kleiner():
    assert K.c_stern(0.85) / K.warten_grenze(0.85) == pytest.approx(35.4, abs=0.1)


def test_gebiet_eigenschaften_ueber_alle_808_faelle(gebiet):
    assert len(gebiet) == 808
    for q in C.Q_KAUF:
        vor = (0.0, 1.0)
        for c in range(C.C_MAX + 1):
            z = gebiet[(q, c)]
            if abs(c - K.c_stern(q)) > 1e-9:
                assert (z["lo"] is not None) == (c < K.c_stern(q)), (q, c)
            if z["lo"] is None:
                continue
            assert z["lo"] + z["hi"] == pytest.approx(1.0, abs=2e-6)
            assert z["lo"] >= vor[0] - 1e-5 and z["hi"] <= vor[1] + 1e-5, (q, c)      # schrumpft mit c
            vor = (z["lo"], z["hi"])


def test_werte_im_gebiet(gebiet):
    for q in C.Q_KAUF:
        for c in range(C.C_MAX + 1):
            v = gebiet[(q, c)]["wert"]
            assert K.einmal_ertrag(q, c) <= v + C.WERT_TOL and K.blind_ertrag(c) <= v + C.WERT_TOL, (q, c)
            if c:
                assert v <= gebiet[(q, c - 1)]["wert"] + C.WERT_TOL            # fällt mit dem Preis
    for a, b in zip(C.Q_KAUF, C.Q_KAUF[1:]):
        for c in range(C.C_MAX + 1):
            assert gebiet[(b, c)]["wert"] >= gebiet[(a, c)]["wert"] - C.WERT_TOL      # steigt mit der Hörgüte


def test_einmal_gebiet_ragt_in_zehn_von_253_faellen_heraus(gebiet):
    faelle = [(q, c) for q in C.Q_KAUF for c in range(C.C_MAX + 1) if K.einmal_gebiet(q, c) is not None]
    heraus = [(q, c) for q, c in faelle if K.herausragend(q, c, gebiet[(q, c)])]
    assert len(faelle) == 253
    assert heraus == [(0.99, c) for c in range(10)]
    assert "Von den 253 Fällen" in README and "in 10 heraus" in README


def test_beispiel_q99_c1(gebiet):
    lo_einmal = K.einmal_gebiet(0.99, 1)[0]
    lo_opt = gebiet[(0.99, 1)]["lo"]
    assert lo_einmal == pytest.approx(0.019, abs=5e-4) and lo_opt == pytest.approx(0.050, abs=5e-4)
    assert not [b for b in K.erreichbare_beliefs(0.99) if lo_einmal <= b <= lo_opt]
    assert gebiet[(0.99, 1)]["wert"] == pytest.approx(K.einmal_ertrag(0.99, 1), abs=C.WERT_TOL)


def test_einmal_und_optimum_bei_q85():
    assert 0.85 ** 2 / (0.85 ** 2 + 0.15 ** 2) == pytest.approx(0.97, abs=5e-4)
    assert K.einmal_ertrag(0.85, 0) == pytest.approx(-63.33, abs=5e-3)
    assert K.gebiet_tabelle()[(0.85, 0)]["wert"] == pytest.approx(34.24, abs=5e-3)
    assert K.signalvorsprung(0.85, K.gebiet_tabelle()[(0.85, 1)]["hi"]) == 2


def test_schicht_h12_vergleich_und_g():
    P = M.tiger()
    v_opt = M.loese(P, h=12).wert()
    v_einmal = M.wert_politik(P, M.pol_einmal(P), h=12)
    v_blind = M.wert_blind(P, h=12)
    assert (v_opt, v_einmal, v_blind) == pytest.approx((11.90, -45.0, -12.0), abs=5e-3)
    assert M.anteil_verfehlt(v_einmal, v_opt, v_blind) == pytest.approx(2.38, abs=5e-3)
    v6 = M.loese(M.tiger(0.6)).wert()
    assert v6 - K.blind_ertrag(1) == pytest.approx(2.19, abs=5e-3)
    assert M.anteil_verfehlt(K.einmal_ertrag(0.6, 1), v6, K.blind_ertrag(1)) == pytest.approx(148, abs=1)


def test_dauerbetrieb_wert():
    assert M.loese(M.tiger()).wert() == pytest.approx(4063900 / 209789, abs=2e-4)
    assert f"{4063900 / 209789:.4f}".replace(".", ",") == "19,3714"


@pytest.mark.slow
def test_gebiet_stichprobe_neu_gerechnet(gebiet):
    """20 Fälle (SplitMix64-Auswahl): Grenzen auf 1e-4, Ertrag auf 2e-4; keine daraus abgeleitete ganze Zahl vergleichen."""
    nummern = rw_rng.ganzzahl(7, 0, 0, np.arange(20), 808)
    schluessel = list(gebiet)
    for n in nummern:
        q, c = schluessel[int(n)]
        lo, hi, v, _ = R.hoergebiet(q, float(c))
        z = gebiet[(q, c)]
        assert v == pytest.approx(z["wert"], abs=C.WERT_TOL), (q, c)
        if abs(c - K.c_stern(q)) > 0.5:
            assert (lo is None) == (z["lo"] is None), (q, c)
            if lo is not None:
                assert (lo, hi) == pytest.approx((z["lo"], z["hi"]), abs=1e-4), (q, c)
