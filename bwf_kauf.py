"""Reiter 2: Information kaufen. Geschlossene Formeln (Nie-Grenze, Einmal-Regel, blind) und die vorgerechnete Tabelle der Hörgebiete.

Dauerbetrieb, γ = 0,95, Start-Belief 0,5, Belief x = P(Tiger rechts)."""

import csv
from functools import lru_cache
from pathlib import Path

import numpy as np

import bwf_constants as C

DATEN = Path(__file__).resolve().parent / "data"


@lru_cache(maxsize=None)
def lies_csv(name: str):
    with open(DATEN / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def gebiet_tabelle():
    """{(q, c): {'lo': float|None, 'hi': float|None, 'wert': float}} aus data/bwf_gebiet.csv (q mit zwei Stellen als Zahl)."""
    aus = {}
    for z in lies_csv(C.CSV_GEBIET):
        lo = float(z["lo"]) if z["lo"] else None
        hi = float(z["hi"]) if z["hi"] else None
        aus[(float(z["q"]), int(z["c"]))] = dict(lo=lo, hi=hi, wert=float(z["wert_optimal"]))
    return aus


def c_stern(q: float, gamma: float = C.GAMMA) -> float:
    """Dauerbetrieb: Hören lohnt genau für c < c* = 45 + γ·110·(q - ½)."""
    return 45.0 + gamma * 110.0 * (q - 0.5)


def c_stern_schicht(q: float, h: int) -> float:
    """Schicht ohne Diskont: 45 bei einem Schritt, sonst 110 q - 10."""
    return 45.0 if h == 1 else 110.0 * q - 10.0


def einmal_preisgrenze(q: float) -> float:
    """Die Einmal-Regel hört am Start-Belief genau für c < 110 (q - ½)."""
    return 110.0 * (q - 0.5)


def einmal_gebiet(q: float, c: float):
    """(x_von, x_bis) mit 1 - q + c/110 < x < q - c/110 oder None, wenn das Gebiet leer ist."""
    if c >= einmal_preisgrenze(q) - 1e-9:
        return None
    return 1.0 - q + c / 110.0, q - c / 110.0


def einmal_ertrag(q: float, c: float, gamma: float = C.GAMMA) -> float:
    """Ertrag der Einmal-Regel vom Start: hören, die bessere Tür öffnen, von vorn; sonst -45 je Schritt."""
    if einmal_gebiet(q, c) is None:
        return -45.0 / (1.0 - gamma)
    return (-c + gamma * (110.0 * q - 100.0)) / (1.0 - gamma ** 2)


def einmal_ertrag_geteilt(q: float, c: float, gamma: float = C.GAMMA, vorsprung_max: int = 80):
    """Ertrag der Einmal-Regel, wenn sie bei Gleichstand (Zuwachs = Preis) zur Hälfte kauft; None, wenn vom Start aus kein Gleichstand
    vorkommt. Die Regel selbst kauft bei Gleichstand nicht. Gleichungssystem über den Signalvorsprung k (-80 bis 80)."""
    if abs(c) > 1e-8 and abs(c - einmal_preisgrenze(q)) > 1e-8:
        return None
    n = 2 * vorsprung_max + 1
    A, r = np.eye(n), np.zeros(n)
    mitte = vorsprung_max
    for i, k in enumerate(range(-vorsprung_max, vorsprung_max + 1)):
        a, b = q ** max(k, 0) * (1 - q) ** max(-k, 0), (1 - q) ** max(k, 0) * q ** max(-k, 0)
        x = a / (a + b)
        p = max(x, 1.0 - x)
        zuwachs = 110.0 * max(q - p, 0.0)
        kauf = 0.5 if abs(zuwachs - c) <= 1e-8 else float(zuwachs > c)
        rechts = x * q + (1 - x) * (1 - q)
        r[i] = kauf * -c + (1 - kauf) * (110.0 * p - 100.0)
        A[i, mitte] -= gamma * (1 - kauf)
        A[i, min(i + 1, n - 1)] -= gamma * kauf * rechts
        A[i, max(i - 1, 0)] -= gamma * kauf * (1 - rechts)
    return float(np.linalg.solve(A, r)[mitte])


def blind_ertrag(c: float) -> float:
    """Ohne jedes Signal: immer hören (-c je Schritt) oder immer blind öffnen (-45 je Schritt)."""
    return -20.0 * min(c, 45.0)


def herausragend(q: float, c: float, zeile: dict):
    """Stücke [(von, bis)], in denen die Einmal-Regel hört, das Optimum aber nicht."""
    gebiet = einmal_gebiet(q, c)
    if gebiet is None:
        return []
    lo, hi = gebiet
    if zeile["lo"] is None:
        return [(lo, hi)]
    aus = []
    if lo < zeile["lo"] - C.RAND_TOL:
        aus.append((lo, min(zeile["lo"], hi)))
    if hi > zeile["hi"] + C.RAND_TOL:
        aus.append((max(zeile["hi"], lo), hi))
    return aus


def signalvorsprung(q: float, hi: float):
    """Kleinster Signalvorsprung m, ab dem geöffnet wird: Belief r^m / (1 + r^m) > hi mit r = q/(1-q); None bei q = 0,5."""
    if q <= 0.5 or hi is None:
        return None
    r = q / (1.0 - q)
    for m in range(0, 200):
        if r ** m / (1.0 + r ** m) > hi:
            return m
    return None


def erreichbare_beliefs(q: float, m_max: int = 8):
    """Beliefs nach einem Signalstand von -m_max bis m_max, von 0,5 aus."""
    r = q / (1.0 - q)
    return sorted({r ** m / (1.0 + r ** m) for m in range(-m_max, m_max + 1)})


def warten_grenze(q: float, spalte: str = "grenze_c"):
    """Hörkostengrenze mit kostenloser Warten-Aktion aus data/bwf_warten.csv (None bei q = 0,5): am Start-Belief 0,5 (`grenze_c`) oder in
    irgendeinem Belief (`grenze_c_alle_beliefs`)."""
    for z in lies_csv(C.CSV_WARTEN):
        if float(z["q"]) == q and z["wartekosten"] == "0":
            return float(z[spalte])
    return None
