"""Plotly-Bilder: Geraden über dem Belief (Reiter 1) und Hörgebiete über Belief und Hörkosten (Reiter 2). Alle Achsen sind fest."""

import numpy as np
import plotly.graph_objects as go

import bwf_constants as C
import bwf_kauf as K
import bwf_texte as T
import bwf_vektoren as V


def _strecken(linien):
    """x- und y-Listen für viele Geraden in einer Spur (mit Lücken)."""
    n = len(linien)
    x = np.tile(np.array([0.0, 1.0, np.nan]), n)
    y = np.column_stack([linien, np.full(n, np.nan)]).reshape(-1)
    return x, y


def geraden(s: V.Schicht, plaene=None) -> go.Figure:
    """Oberste Linie dick und nach der ersten Aktion gefärbt, darunter dünn die benötigten Geraden, blassgrau die Kandidaten des letzten Schritts."""
    fig = go.Figure()
    hoeren, oeffnen = V.kandidaten(s)
    kx, ky = _strecken(np.vstack([hoeren, oeffnen]))
    fig.add_trace(go.Scatter(x=kx, y=ky, mode="lines", line=dict(color=C.FARBE_KANDIDAT, width=1), name="Kandidaten (letzter Schritt)",
                             hoverinfo="skip"))
    for a in range(3):
        wahl = np.flatnonzero(s.aktion == a)
        if not len(wahl):
            continue
        x, y = _strecken(s.linien[wahl])
        fig.add_trace(go.Scatter(x=x, y=y, mode="lines", line=dict(color=C.AKTION_FARBE[a], width=1, dash=C.AKTION_STRICH[a]),
                                 showlegend=False, hoverinfo="skip"))
        ox, oy, texte = [], [], []
        for i in wahl:
            stellen = np.linspace(s.von[i], s.bis[i], 9)
            ox += list(stellen) + [None]
            oy += list(s.linien[i, 0] * (1 - stellen) + s.linien[i, 1] * stellen) + [None]
            plan = f"<br>Plan: {' oder '.join(plaene[i])}" if plaene else ""
            info = (f"Gerade {i + 1}: bei Tiger links {T.zahl(s.linien[i, 0])}, bei Tiger rechts {T.zahl(s.linien[i, 1])}"
                    f"<br>oben für x von {T.zahl(s.von[i], 3)} bis {T.zahl(s.bis[i], 3)}{plan}")
            texte += [info] * len(stellen) + [None]
        fig.add_trace(go.Scatter(x=ox, y=oy, mode="lines", line=dict(color=C.AKTION_FARBE[a], width=5), name=f"zuerst {C.AKTION_NAMEN[a]}",
                                 text=texte, hoverinfo="text"))
    huelle = np.concatenate([s.linien[:, 0] * (1 - s.von) + s.linien[:, 1] * s.von, [s.linien[-1, 1]]])
    unten = float(min(s.linien.min(), -20.0)) - 8.0
    oben = float(huelle.max()) + 8.0
    fig.update_layout(height=470, margin=dict(l=10, r=10, t=10, b=10), legend=dict(orientation="h", y=-0.2), hovermode="closest")
    fig.update_xaxes(title="Belief x = Wahrscheinlichkeit „Tiger rechts“", range=[0, 1], fixedrange=True)
    fig.update_yaxes(title="erwarteter Ertrag", range=[unten, oben], fixedrange=True)
    return fig


def gebiet(q: float, c: int, tabelle) -> go.Figure:
    """Gefüllt: Hörgebiet des Optimums. Umriss: Gebiet der Einmal-Regel. Senkrecht die Beliefs, die vorkommen, waagerecht der gewählte Preis."""
    fig = go.Figure()
    zeilen = [(cc, tabelle[(q, cc)]) for cc in range(C.C_MAX + 1)]
    da = [(cc, z) for cc, z in zeilen if z["lo"] is not None]
    grenze = K.c_stern(q)
    links = [(z["lo"], cc) for cc, z in da]
    rechts = [(z["hi"], cc) for cc, z in da][::-1]
    punkte = links + [(0.5, grenze)] + rechts
    fig.add_trace(go.Scatter(x=[p[0] for p in punkte] + [punkte[0][0]], y=[p[1] for p in punkte] + [punkte[0][1]], mode="lines",
                             fill="toself", fillcolor=C.FARBE_OPTIMAL, line=dict(color="#0072B2", width=1), name="Optimum hört",
                             hoverinfo="skip"))
    spitze = K.einmal_preisgrenze(q)
    if spitze > 0:
        fig.add_trace(go.Scatter(x=[1 - q, 0.5, q, 1 - q], y=[0, spitze, 0, 0], mode="lines", line=dict(color=C.FARBE_EINMAL, width=3, dash="dash"),
                                 name="Einmal-Regel hört (Umriss)", hoverinfo="skip"))
        fig.add_annotation(x=0.5, y=spitze, text=T.preis(spitze), showarrow=False, yshift=10, bgcolor="rgba(255,255,255,0.88)",
                           font=dict(color="#000000"))
    fig.add_annotation(x=0.5, y=grenze, text=f"c* = {T.preis(grenze)}", showarrow=False, yshift=12, bgcolor="rgba(255,255,255,0.88)",
                       font=dict(color="#000000"))
    stellen = [0.5]
    if q > 0.5:
        zwei = q * q / (q * q + (1 - q) * (1 - q))
        stellen += [q, 1 - q, zwei, 1 - zwei]
    for x in stellen:
        fig.add_vline(x=x, line=dict(color="rgba(128,128,128,0.5)", width=1, dash="dot"))
    fig.add_hline(y=c, line=dict(color="rgba(0,0,0,0.6)", width=1.5), annotation_text=f"gewählter Preis {c}", annotation_position="top left")
    heraus = K.herausragend(q, c, tabelle[(q, c)])
    for i, (a, b) in enumerate(heraus):
        fig.add_trace(go.Scatter(x=[a, b], y=[c, c], mode="lines", line=dict(color=C.FARBE_NUR_EINMAL, width=8), name="nur die Einmal-Regel hört hier",
                                 showlegend=i == 0, hoverinfo="skip"))
    if heraus:
        fig.add_annotation(x=heraus[0][0], y=c, text="nur die Einmal-Regel hört hier", showarrow=True, ax=40, ay=-40,
                           bgcolor="rgba(255,255,255,0.88)", font=dict(color="#000000"))
    oben = min(C.C_MAX + 5, max(grenze + 10, c + 8, 50))
    fig.update_layout(height=470, margin=dict(l=10, r=10, t=10, b=10), legend=dict(orientation="h", y=-0.2))
    fig.update_xaxes(title="Belief x = Wahrscheinlichkeit „Tiger rechts“", range=[0, 1], fixedrange=True)
    fig.update_yaxes(title="Hörkosten c", range=[0, oben], fixedrange=True)
    return fig
