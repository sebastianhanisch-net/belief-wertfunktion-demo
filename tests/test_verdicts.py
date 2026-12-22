"""Verdikte als reine Funktionen: Art, Schwellen und jede Zahl im Text."""

import bwf_kauf as K
import bwf_texte as T


def test_geraden_verdikt_nennt_die_zahlen():
    art, text = T.verdict_geraden(12, 0.85, 35, 29, 11.903343)
    assert art == "info"
    assert "Hörgüte 0,85 liegen 35 Geraden irgendwo oben" in text and "29 davon" in text and "11,90" in text and "12 Schritte" in text


def test_geraden_verdikt_einzahl_und_minuszahl():
    art, text = T.verdict_geraden(1, 0.85, 1, 1, -1.0)
    assert "liegt 1 Gerade irgendwo oben" in text and "1 Schritt " in text and "−1,00" in text


def test_geraden_verdikt_warnt_bei_q_099_ab_h_11():
    assert T.verdict_geraden(11, 0.99, 15, 3, 1.0)[0] == "warning"
    assert T.verdict_geraden(10, 0.99, 15, 3, 1.0)[0] == "info"
    assert T.verdict_geraden(12, 0.95, 25, 21, 1.0)[0] == "info"


def test_nie_hoeren():
    g = K.c_stern(0.85)
    art, text = T.verdict_kauf(0.85, 90.0, -900.0, -900.0, g)
    assert art == "info" and "nie gehört" in text and "81,575" in text


def test_nur_das_optimum_hoert():
    art, text = T.verdict_kauf(0.85, 50.0, -576.15, -900.0, K.c_stern(0.85))
    assert art == "warning" and "Nur das Optimum hört" in text and "38,5" in text and "−900,00" in text


def test_preisformat():
    assert [T.preis(x) for x in (45.0, 55.45, 81.575, 38.50000000000001, 33.000000000000014, 92.025)] == ["45,0", "55,45", "81,575", "38,5",
                                                                                                            "33,0", "92,025"]


def test_bei_q_05_ist_hoeren_nur_eine_pause():
    art, text = T.verdict_kauf(0.5, 1.0, -20.0, -900.0, K.c_stern(0.5))
    assert art == "warning" and "Pause" in text and "45,0" in text


def test_beide_hoeren_und_einmal_verliert():
    art, text = T.verdict_kauf(0.85, 1.0, 19.37, K.einmal_ertrag(0.85, 1), K.c_stern(0.85))
    assert art == "warning" and "−73,59" in text and "19,37" in text and "92,96" in text


def test_beide_gleich_gut():
    art, text = T.verdict_kauf(0.99, 1.0, 76.46, K.einmal_ertrag(0.99, 1), K.c_stern(0.99))
    assert art == "success" and "76,46" in text


def test_einmal_grenze_gehoert_nicht_mehr_zum_hoeren():
    art, text = T.verdict_kauf(0.8, 33.0, 0.0, -900.0, K.c_stern(0.8))
    assert "Nur das Optimum" in text


def test_gleichstand_der_einmal_regel_wird_genannt():
    g = K.c_stern(0.85)
    text = T.verdict_kauf(0.85, 0.0, 34.24, K.einmal_ertrag(0.85, 0), g)[1]
    assert "Bei Gleichstand" in text and "−6,18" in text
    text = T.verdict_kauf(0.8, 33.0, 0.0, -900.0, K.c_stern(0.8))[1]
    assert "−606,10" in text
    assert "Gleichstand (Zuwachs" not in T.verdict_kauf(0.85, 1.0, 19.37, K.einmal_ertrag(0.85, 1), g)[1]


def test_warten_satz():
    s = T.satz_warten(0.85, K.c_stern(0.85))
    assert "2,303" in s and "81,575" in s and "am Start-Belief 0,5" in s and "bis c = 6,045" in s
    assert T.satz_warten(0.5, 45.0) is None


def test_zahlformat():
    assert T.zahl(-0.0001) == "0,00"
    assert T.zahl(-900) == "−900,00"
    assert T.ganz(1089) == "1 089"
