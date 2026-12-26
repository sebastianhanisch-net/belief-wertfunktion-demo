"""Was ist ein Belief wert? - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Teil der Reihe „Teilbeobachtbare Entscheidungen“. Jeder Plan ist eine Gerade über dem Belief, der Wert der Lage ist die oberste; dazu die
Frage, bis zu welchem Preis es lohnt, noch einmal zu hören.

Lauffähig mit: streamlit run app.py
"""
# ruff: noqa: E402  (die Hilfsimporte stehen absichtlich hinter dem ersten Aufruf von modul_frisch)

import os

# BLAS auf einen Thread: muss vor dem ersten numpy-Import stehen.
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"

import modul_frisch

modul_frisch.aktualisieren(__file__)      # vor den Hilfsimporten: nach einem Update neu laden, bevor einzelne Namen importiert werden

import streamlit as st

import bwf_bild as B
import bwf_constants as C
import bwf_kauf as K
import bwf_texte as T
import bwf_vektoren as V
from bwf_layout import dunkles_design, kopf_css
from bwf_presets import (
    init_session_state_defaults,
    load_permalink_settings,
    sidebar_presets,
    sync_query_params,
)

modul_frisch.aktualisieren(__file__)      # zweiter Aufruf: Stand der eben erst geladenen Hilfsmodule merken

st.set_page_config(page_title=f"{C.KURZ_TITEL} – Sebastian Hanisch", layout="wide")


@st.cache_data(show_spinner=False, max_entries=40)
def _schicht(h, q):
    s = V.rechne(h, q)
    return s, (V.plan_je_linie(s) if h <= 2 else None)


@st.cache_data(show_spinner=False)
def _gebiet():
    return K.gebiet_tabelle()


# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in bwf_layout.py).
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title(f"💡 {C.APP_TITLE}")
st.markdown(T.INTRO)

# erklaerseite:einfach:start (erzeugt von tools/set_demo_explainer.py (Website-Repo) aus tools/content/explainers/was-ist-eine-vermutung-wert-erklaert.json, nicht von Hand ändern)
with st.expander("💬 In einfachen Worten"):
    st.markdown(
        """
Man weiß nicht sicher, was wirklich ist, sondern hat nur eine Vermutung darüber (in der Fachsprache Belief). Was diese Vermutung wert ist, hängt davon ab, was man mit ihr Bestes tun kann.

Jeder Plan, was man nach welcher Meldung tut, ergibt über der Vermutung eine gerade Linie. Die oberste Linie zeigt den Wert. Eine einzelne weitere Meldung kann wertlos sein, weil sie die Entscheidung nicht umkehren kann, mehrere zusammen können trotzdem etwas wert sein. Die Demo zeigt das am Beispiel eines Tigers hinter einer von zwei Türen: Man darf hören oder eine Tür öffnen und sieht, wann sich eine weitere Antwort lohnt.

[Ausführlich und verständlich erklärt, mit Fachteil](https://sebastianhanisch.net/was-ist-eine-vermutung-wert-erklaert.html)
        """
    )
# erklaerseite:einfach:end

with st.expander("So funktioniert die Demo", expanded=True):
    st.markdown(T.SO_FUNKTIONIERT)

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Beispiel zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()
    st.header("⚙️ Jeder Plan ist eine Gerade")
    h = st.slider("Schritte h", C.H_MIN, C.H_MAX, key="h", help="Wie viele Entscheidungen noch bleiben (ohne Abzinsung).")
    q1 = st.slider("Hörgüte q (Reiter 1)", C.Q1_MIN, C.Q1_MAX, step=C.Q1_STEP, key="q1", format="%.2f",
                   help="Wahrscheinlichkeit, dass das Hören richtig liegt. Die Hörkosten sind hier fest 1.")
    st.header("⚙️ Information kaufen")
    q2 = st.select_slider("Hörgüte q (Reiter 2)", options=list(C.Q_KAUF), format_func=T.zahl, key="q2",
                          help="Hier nur die acht vorgerechneten Werte.")
    c = st.slider("Hörkosten c", C.C_MIN, C.C_MAX, key="c", help="Preis für einmal Hören. Die Tiger-Strafe ist 100.")

tab1, tab2 = st.tabs(["1 · Jeder Plan ist eine Gerade", "2 · Information kaufen"])

# --- Reiter 1 ---------------------------------------------------------------------------------------------------------------------------------
with tab1:
    st.subheader(f"Was ist ein Belief wert, wenn noch {h} {'Schritt' if h == 1 else 'Schritte'} bleiben?")
    s, plaene = _schicht(int(h), round(float(q1), 2))
    st.markdown("Die dicke Linie ist der Wert der Lage, gefärbt nach der **ersten** Aktion des obersten Plans (bei Gleichstand hören vor links "
                "vor rechts). Dünn darunter die Geraden, die irgendwo oben liegen, blassgrau die übrigen Kandidaten des letzten Schritts.")
    st.plotly_chart(B.geraden(s, plaene), width="stretch", key="bild_geraden", config={"displayModeBar": False})
    m1, m2, m3 = st.columns(3)
    m1.metric("Pläne insgesamt", T.ganz(V.plaene_zahl(h)) if h <= 4 else f"10^{V.log10_plaene(h):.0f}",
              help="Politikbäume: in jedem der 2^h − 1 Knoten eine von drei Aktionen. Auch Zweige nach Antworten, die nach dem Öffnen nichts verraten, zählen mit.")
    hoeren, oeffnen = V.kandidaten(s)
    m2.metric("Kandidaten im letzten Schritt", T.ganz(len(hoeren) + len(oeffnen)),
              help=f"{T.ganz(len(hoeren))} fürs Hören (je ein Paar von Geraden für {h - 1} Schritte) und {T.ganz(len(oeffnen))} fürs Öffnen.")
    m3.metric("Geraden oben", T.ganz(s.n_oben), help="Geraden, die die übrigen irgendwo um mehr als 1e-9 Punkte heben.")
    st.caption(f"Kandidaten: {T.ganz(len(hoeren))} fürs Hören und {T.ganz(len(oeffnen))} fürs Öffnen. Von den {s.n_oben} Geraden oben haben "
               f"{s.n_vorsprung(C.SICHTBAR)} einen Vorsprung über 0,001 Punkte.")
    art, text = T.verdict_geraden(int(h), round(float(q1), 2), s.n_oben, s.n_vorsprung(C.SICHTBAR), s.wert_start)
    getattr(st, art)(text)
    if plaene is not None:
        st.markdown("**Die Geraden mit ihren Plänen** (Werte: Ertrag bei Tiger links, bei Tiger rechts):")
        zeilen = ["| Ertrag (links, rechts) | oben für x | Plan |", "|---|---|---|"]
        for i in range(s.n_oben):
            zeilen.append(f"| ({T.zahl(s.linien[i, 0])}; {T.zahl(s.linien[i, 1])}) | {T.zahl(s.von[i], 3)} bis {T.zahl(s.bis[i], 3)} | "
                          f"{' oder '.join(plaene[i])} |")
        st.markdown("\n".join(zeilen))
        if h == 2:
            st.caption(f"Bei h = 2 gibt es {V.plaene_zahl(2)} Politikbäume, {V.n_wertpaare(2, round(float(q1), 2))} verschiedene Wertpaare "
                       f"und {s.n_oben} Geraden oben.")

# --- Reiter 2 ---------------------------------------------------------------------------------------------------------------------------------
with tab2:
    st.subheader("Bis zu welchem Preis lohnt es, noch einmal zu hören?")
    tabelle = _gebiet()
    st.markdown("Dauerbetrieb (Abzinsung 0,95). **Gefüllt:** Beliefs, in denen das Optimum hört. **Gestrichelter Umriss:** wo die "
                "Einmal-Regel hört. Die senkrechten Linien markieren die ersten Beliefs, die vom Start aus vorkommen: 0,5, nach einer Antwort "
                "q bzw. 1 − q, nach zwei gleichen Antworten noch weiter außen.")
    st.plotly_chart(B.gebiet(float(q2), int(c), tabelle), width="stretch", key="bild_gebiet", config={"displayModeBar": False})
    v_opt = tabelle[(float(q2), int(c))]["wert"]
    v_einmal = K.einmal_ertrag(float(q2), float(c))
    grenze = K.c_stern(float(q2))
    m1, m2, m3 = st.columns(3)
    m1.metric("Belief-optimal", T.zahl(v_opt), help="Erwarteter Ertrag ab Start-Belief 0,5, unendlich viele Schritte.")
    m2.metric("Einmal-Regel", T.zahl(v_einmal), help="Kauft eine Antwort nur, wenn sie allein den Sofortertrag um mehr als c hebt; bei Gleichstand kauft sie nicht.")
    m3.metric("blind", T.zahl(K.blind_ertrag(float(c))), help="Bestes Verhalten ohne jedes Signal: immer hören oder immer blind öffnen.")
    art, text = T.verdict_kauf(float(q2), float(c), v_opt, v_einmal, grenze)
    getattr(st, art)(text)
    warten = T.satz_warten(float(q2), grenze)
    if warten:
        st.info(warten)
    st.caption("Hörgebiet und Ertrag des Optimums sind vorgerechnet (808 Lösungen, acht Hörgüten, c von 0 bis 100); das Gebiet und der Ertrag "
               f"der Einmal-Regel sind Formeln. Wie die verwandte Näherung QMDP abschneidet, zeigt die Demo "
               f"[Abkürzungen beim Entscheiden unter Unsicherheit]({T.QMDP_DEMO}).")

sync_query_params({"h": int(h), "q1": round(float(q1), 2), "q2": float(q2), "c": int(c)})

with st.expander("🔬 Fachteil: Geraden, Wachstum, Preisgrenze, Literatur"):
    st.markdown(T.fachteil_geraden())
    st.markdown(T.tabelle_wachstum(K.lies_csv(C.CSV_WACHSTUM)))
    st.markdown(T.satz_qraster(K.lies_csv(C.CSV_QRASTER)))
    st.markdown(T.tabelle_qraster(K.lies_csv(C.CSV_QRASTER)))
    st.markdown(T.satz_naeherung(K.lies_csv(C.CSV_NAEHERUNG)))
    st.markdown(T.satz_gang(K.lies_csv(C.CSV_GANG)))
    st.markdown(T.FACHTEIL_GRENZE)
    st.markdown("**Mit Warten.** Eine vierte Aktion, die nichts kostet und nichts sagt, verschiebt die Grenze stark, vor allem am Start-Belief 0,5:")
    st.markdown(T.tabelle_warten(K.lies_csv(C.CSV_WARTEN)))
    st.markdown("**Hörgebiet bei Hörgüte 0,85** (x = Wahrscheinlichkeit „Tiger rechts“):")
    st.markdown(T.tabelle_gebiet(_gebiet()))
    st.markdown("**Ertrag bei Hörkosten 1, Dauerbetrieb:**")
    st.markdown(T.tabelle_ertrag(_gebiet()))
    st.markdown(T.FACHTEIL_EINMAL)
    st.markdown(T.ABGRENZUNG)
    st.markdown(T.LITERATUR)

with st.expander("🚧 Wo die Annahmen enden"):
    st.markdown(T.GRENZEN)

with st.expander("📐 Mathematische Formulierung"):
    # erklaerseite:lesehilfe:start (erzeugt von tools/set_demo_explainer.py (Website-Repo) aus tools/content/explainers/was-ist-eine-vermutung-wert-erklaert.json, nicht von Hand ändern)
    st.markdown(
        r"""
**Lesehilfe.** Gegeben sind drei Aktionen (hören, linke oder rechte Tür öffnen), der Belief, die Hörgüte und die Hörkosten. Gesucht ist, was die Lage bei einem Belief wert ist und bis zu welchem Preis sich Hören lohnt.

| Symbol | Bedeutung |
|---|---|
| $x$ | Belief: Wahrscheinlichkeit „Tiger rechts“ |
| $q$ | Hörgüte: Wahrscheinlichkeit, dass das Hören richtig liegt |
| $c$ | Hörkosten |
| $V_h(x)$ | Wert bei $h$ verbleibenden Schritten |
| $\alpha$ | Gerade eines Plans: Wert bei Tiger links und bei Tiger rechts |

[Schritt für Schritt erklärt, mit Herleitung und Literatur](https://sebastianhanisch.net/was-ist-eine-vermutung-wert-erklaert.html#fachleute)
        """
    )
    # erklaerseite:lesehilfe:end
    st.markdown(T.MATHE)

st.markdown("---")
st.markdown(T.reihen_satz())
st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html)."
)
