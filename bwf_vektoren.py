"""Reiter 1: die Geraden über dem Belief. Aufruf des Kerns (Schicht, ohne Diskont), Vorsprung je Gerade, Kandidaten zum Zeichnen und, bei
höchstens zwei Schritten, die Pläne in Worten.

Belief x = P(Tiger rechts). Eine Gerade ist ein Paar (Wert bei Tiger links, Wert bei Tiger rechts), also v0 (1 - x) + v1 x."""

from dataclasses import dataclass

import numpy as np

import bwf_constants as C
import rw_pomdp as M


@dataclass
class Schicht:
    """Ergebnis für h Schritte: die Geraden oben (nach x geordnet), Stücke, Aktion und Vorsprung je Gerade."""

    h: int
    q: float
    linien: np.ndarray          # (n, 2)
    von: np.ndarray             # (n,)
    bis: np.ndarray             # (n,)
    aktion: np.ndarray          # (n,) erste optimale Aktion in der Mitte des Stücks
    vorsprung: np.ndarray       # (n,) Höhe über der Hülle der übrigen
    vorher: np.ndarray          # Geraden für h - 1 Schritte (für die Kandidaten)
    wert_start: float

    @property
    def n_oben(self) -> int:
        return len(self.linien)

    def n_vorsprung(self, schwelle: float) -> int:
        return int((self.vorsprung > schwelle).sum())


def vorspruenge(linien, von, bis):
    """Vorsprung je Gerade einer Hülle: die Nachbarn genügen (am Schnitt der Nachbarn bzw. am Rand)."""
    n = len(linien)
    if n == 1:
        return np.array([np.inf])
    aus = np.empty(n)
    aus[0] = linien[0, 0] - linien[1, 0]
    aus[-1] = linien[-1, 1] - linien[-2, 1]
    for i in range(1, n - 1):
        l, r = linien[i - 1], linien[i + 1]
        ml, mr = l[1] - l[0], r[1] - r[0]
        x = min(max((l[0] - r[0]) / (mr - ml), 0.0), 1.0) if mr != ml else 0.0
        a = linien[i]
        aus[i] = a[0] + (a[1] - a[0]) * x - max(l[0] + ml * x, r[0] + mr * x)
    return aus


def rechne(h: int, q: float, c: float = C.C_SCHICHT) -> Schicht:
    """h Schritte Tiger ohne Diskont, exakt mit dem Kern."""
    P = M.tiger(q, c)
    L = M.loese(P, h=h, max_sek=120)
    if not L.ok:
        raise M.Grenze(f"h = {h} nicht erreicht")
    G, marken = L.vektoren(h)
    teile = M.stuecke(G, marken)
    linien = np.array([v for _, _, _, v in teile])
    von = np.array([t[0] for t in teile])
    bis = np.array([t[1] for t in teile])
    mitte = 0.5 * (von + bis)
    werte = L.q(np.stack([1 - mitte, mitte], 1), rest=h)
    aktion = np.argmax(werte >= werte.max(1, keepdims=True) - M.TOL_AKTION, axis=1)    # erste optimale: hören vor links vor rechts
    return Schicht(h=h, q=q, linien=linien, von=von, bis=bis, aktion=aktion, vorsprung=vorspruenge(linien, von, bis),
                   vorher=L.vektoren(h - 1)[0], wert_start=L.wert([0.5, 0.5]))


def kandidaten(s: Schicht, c: float = C.C_SCHICHT):
    """Alle Kandidaten des letzten Schritts, gebildet aus den Geraden für h - 1 Schritte: (Hören: n², Öffnen: je Tür eine)."""
    P = M.tiger(s.q, c)
    teil = [P.R[:, 0][None, :] / P.O + s.vorher @ P.M[0, o].T for o in range(P.O)]
    hoeren = (teil[0][:, None, :] + teil[1][None, :, :]).reshape(-1, 2)
    halb = float((s.vorher @ np.array([0.5, 0.5])).max())
    oeffnen = np.array([P.R[:, 1] + halb, P.R[:, 2] + halb])
    return hoeren, oeffnen


def log10_plaene(h: int) -> float:
    """Zehnerlogarithmus der Zahl der Politikbäume: 3 Aktionen in jedem der 2^h - 1 Knoten."""
    return (2 ** h - 1) * float(np.log10(3.0))


def plaene_zahl(h: int):
    """Zahl der Politikbäume als ganze Zahl (nur für kleine h)."""
    return 3 ** (2 ** h - 1)


# ---------------------------------------------------------------- Pläne in Worten (höchstens zwei Schritte)

SIGNAL = ("links", "rechts")


def plan_text(a0: int, a_links=None, a_rechts=None) -> str:
    n = C.AKTION_NAMEN
    if a_links is None:
        return n[a0]
    if a_links == a_rechts:
        return "zweimal hören" if a0 == a_links == 0 else f"{n[a0]}, dann {n[a_links]}"
    return f"{n[a0]}; bei Signal „{SIGNAL[0]}“ {n[a_links]}, bei „{SIGNAL[1]}“ {n[a_rechts]}"


def plaene(h: int, q: float, c: float = C.C_SCHICHT):
    """Alle Politikbäume für h = 1 oder 2 als Liste (Wertpaar (2,), Beschreibung)."""
    assert h in (1, 2)
    P = M.tiger(q, c)
    if h == 1:
        return [(P.R[:, a].copy(), plan_text(a)) for a in range(3)]
    aus = []
    for a0 in range(3):
        for al in range(3):
            for ar in range(3):
                folge = np.stack([P.R[:, al], P.R[:, ar]], 1)                   # (Zustand, Signal) -> Ertrag danach
                wert = P.R[:, a0] + (P.T[a0] * (P.Z[a0] * folge).sum(1)[None, :]).sum(1)
                aus.append((wert, plan_text(a0, al, ar)))
    return aus


def plan_je_linie(s: Schicht, c: float = C.C_SCHICHT):
    """Für h <= 2: je Gerade alle Pläne mit genau diesem Wertpaar (gleiche Beschreibung nur einmal)."""
    alle = plaene(s.h, s.q, c)
    aus = []
    for v in s.linien:
        texte = []
        for wert, text in alle:
            if np.abs(wert - v).max() <= 1e-9 and text not in texte:
                texte.append(text)
        aus.append(texte)
    return aus


def n_wertpaare(h: int, q: float, c: float = C.C_SCHICHT) -> int:
    """Zahl verschiedener Wertpaare unter allen Politikbäumen (h = 1 oder 2)."""
    paare = np.array([w for w, _ in plaene(h, q, c)])
    return len(np.unique(np.round(paare, 9), axis=0))
