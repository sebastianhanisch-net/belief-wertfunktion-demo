"""Zahlenformat, Verdikte (reine Funktionen: (Art, Text)) und feste Texte der App."""

import bwf_constants as C
import bwf_kauf as K

REIHE = "Teilbeobachtbare Entscheidungen"
GITHUB = "https://github.com/sebastianhanisch-net"
GESCHWISTER = (
    ("Reicht die letzte Meldung?", "verdeckter-zustand-demo"),
    ("Wie sicher muss man sein?", "belief-demo"),
    ("Abkürzungen beim Entscheiden unter Unsicherheit", "punktbasiert-demo"),
    ("Wie weit zurück?", "gedaechtnis-fenster-demo"),
    ("Lernen, ohne alles zu sehen", "pomdp-lernen-demo"),
    ("Welches Verfahren wann?", "pomdp-verfahrenswahl-demo"),
)
HMM_DEMO = "https://github.com/sebastian-hanisch/hmm-decode-demo"
ENTSCHEIDUNG_DEMO = "https://sebastianhanisch-entscheidung-verfahrenswahl-demo.streamlit.app/"
NEWSVENDOR_DEMO = "https://github.com/sebastian-hanisch/newsvendor-evpi-demo"
QMDP_DEMO = f"{GITHUB}/punktbasiert-demo"


def zahl(x: float, stellen: int = 2) -> str:
    """Komma, echtes Minuszeichen, Tausender mit Leerzeichen; -0,00 wird 0,00."""
    if round(x, stellen) == 0:
        x = 0.0
    text = f"{x:,.{stellen}f}".replace(",", " ").replace(".", ",")
    return text.replace("-", "−")


def ganz(n: int) -> str:
    return zahl(float(n), 0)


def preis(x: float) -> str:
    """Preisgrenzen ohne Rundung an der Kante: bis zu drei Stellen, mindestens eine (81,575; 55,45; 45,0)."""
    text = zahl(x, 3).rstrip("0")
    return text + "0" if text.endswith(",") else text


def reihen_satz() -> str:
    links = [f"[{titel}]({GITHUB}/{repo})" for titel, repo in GESCHWISTER]
    return f"Teil der Reihe „{REIHE}“: " + ", ".join(links[:-1]) + f" und {links[-1]}."


# ---------------------------------------------------------------- Verdikte

def verdict_geraden(h: int, q: float, n_oben: int, n_sichtbar: int, wert_start: float):
    """Reiter 1. Bei q = 0,99 und h >= 11 hängt die Zahl an der Schwelle 1e-9."""
    anzahl = f"liegt {n_oben} Gerade" if n_oben == 1 else f"liegen {n_oben} Geraden"
    text = (f"Von allen Plänen für {h} {'Schritt' if h == 1 else 'Schritte'} mit Hörgüte {zahl(q)} {anzahl} irgendwo oben; "
            f"{n_sichtbar} davon heben den Wert um mehr als 0,001 Punkte. Beim Start-Belief 0,5 ist die Lage {zahl(wert_start)} Punkte wert.")
    if q >= 0.985 and h >= 11:
        return "warning", text + (" Achtung: Die Zahl ist hier schwellenabhängig (Vorsprung über 1e-9). Exakt gerechnet gibt es mehr Geraden, "
                                  "die aber fast nichts heben.")
    return "info", text


def verdict_kauf(q: float, c: float, v_optimal: float, v_einmal: float, grenze: float):
    """Reiter 2 am Start-Belief 0,5. Vier Fälle (nie hören; nur das Optimum hört; beide hören, Einmal verliert; beide gleich gut) und der
    Gleichstand genau bei c = c*."""
    art, text = _verdict_kauf(q, c, v_optimal, v_einmal, grenze)
    geteilt = K.einmal_ertrag_geteilt(q, c)
    if geteilt is not None and c < grenze:
        text += (f" Bei Gleichstand (Zuwachs gleich Preis) kauft die Einmal-Regel nicht; kaufte sie dann in der Hälfte der Fälle, wäre ihr "
                 f"Ertrag {zahl(geteilt)}.")
    return art, text


def _verdict_kauf(q: float, c: float, v_optimal: float, v_einmal: float, grenze: float):
    if abs(c - grenze) <= 1e-9:
        return "info", (f"Genau an der Grenze c* = {preis(grenze)}: Hören und blind öffnen sind am Start-Belief gleich gut; "
                        "man kann beides tun.")
    if c > grenze:
        return "info", (f"Bei Hörkosten {zahl(c, 0)} wird nie gehört: Die Grenze liegt bei c* = {preis(grenze)}. "
                        "Man öffnet blind, auch das Optimum verliert dabei 45 Punkte je Schritt.")
    if c >= K.einmal_preisgrenze(q) - 1e-9:
        if q == 0.5:
            return "warning", (f"Nur das Optimum hört, die Einmal-Regel nicht. Bei Hörgüte 0,5 sagt das Signal nichts: Hören ist nur eine "
                               f"Pause, um nicht blind zu öffnen (Grenze {preis(grenze)}).")
        return "warning", (f"Nur das Optimum hört: Die Einmal-Regel kauft erst ab einem Preis unter {preis(K.einmal_preisgrenze(q))} "
                           f"und öffnet deshalb blind (Ertrag {zahl(v_einmal)} gegen {zahl(v_optimal)}).")
    if v_optimal - v_einmal <= C.WERT_TOL:
        return "success", (f"Beide hören, und die Einmal-Regel ist hier so gut wie das Optimum (Ertrag {zahl(v_optimal)}).")
    return "warning", (f"Beide hören, aber die Einmal-Regel verliert: Ertrag {zahl(v_einmal)} gegen {zahl(v_optimal)} beim Optimum, "
                       f"ein Abstand von {zahl(v_optimal - v_einmal)} Punkten.")


def satz_warten(q: float, grenze: float):
    """Warten-Satz zum Verdikt; None, wenn für diese Hörgüte nichts gemessen ist (q = 0,5)."""
    mit = K.warten_grenze(q)
    if mit is None:
        return None
    alle = K.warten_grenze(q, "grenze_c_alle_beliefs")
    return (f"Die Grenze gilt nur, weil man nicht warten kann. Mit einer kostenlosen Warten-Aktion ohne Auskunft lohnt Hören bei Hörgüte "
            f"{zahl(q)} am Start-Belief 0,5 nur noch bis c = {zahl(mit, 3)} statt {preis(grenze)} (darüber wird von dort aus nie gehört). "
            f"Wer schon einen schiefen Belief hat, hört noch bis c = {zahl(alle, 3)}.")


# ---------------------------------------------------------------- feste Texte

INTRO = (
    "Hinter einer von zwei Türen sitzt ein Tiger. In jedem Schritt darf man **hören** (kostet c, die Antwort stimmt mit Wahrscheinlichkeit q, "
    "der Hörgüte) oder **eine Tür öffnen** (richtige Tür +10, Tiger −100; danach wird neu gemischt). Wo der Tiger ist, weiß man nie sicher: "
    "Man hat nur den **Belief**, die Wahrscheinlichkeit „Tiger rechts“, die sich aus den Antworten ausrechnen lässt (wie man ihn ausrechnet, "
    f"zeigt die Demo [HMM-Dekodieren]({HMM_DEMO})). Hier geht es darum, was ein Belief **wert** ist und wann sich noch eine Antwort lohnt. "
    "Unten erklären die Expander **Fachteil**, **Wo die Annahmen enden** und **Mathematische Formulierung** die Rechnung."
)

SO_FUNKTIONIERT = (
    "**Reiter 1, „Jeder Plan ist eine Gerade“:** Ein Plan sagt, was man nach welchen Antworten tut. Sein erwarteter Ertrag ist in jedem Belief "
    "eine Gerade (er ist linear im Belief). Der Wert der Lage ist die jeweils oberste Gerade. Gerechnet wird für h Schritte ohne Abzinsung, "
    "Hörkosten 1.\n\n"
    "**Reiter 2, „Information kaufen“:** im Dauerbetrieb (unendlich viele Schritte, Abzinsung 0,95) sieht man, bei welchen Beliefs und bis zu "
    "welchem Preis das beste Verhalten noch hört, und daneben eine kurzsichtige **Einmal-Regel**: Sie kauft eine Antwort nur, wenn **eine** "
    "weitere Antwort den erwarteten Sofortertrag um mehr als den Preis hebt (bei Gleichstand kauft sie nicht)."
)


def fachteil_geraden() -> str:
    return (
        "**Was eine Gerade ist.** Ein Plan hat zwei Werte: den Ertrag, wenn der Tiger links ist, und den, wenn er rechts ist. Beim Belief x "
        "(Tiger rechts) ist der Ertrag (1 − x) · links + x · rechts, also eine Gerade. In der Literatur heißt sie α-Vektor.\n\n"
        "**Beschneiden.** Eine Gerade, die nirgends oben liegt, hilft nie und fällt weg. Die App zählt Geraden, die die übrigen irgendwo um "
        "mehr als 1e-9 Punkte heben. Bei zwei Schritten gibt es 27 Politikbäume, aber nur 13 verschiedene Wertpaare und 5 Geraden oben: "
        "Viele Pläne haben dieselben Werte (hören, dann rechts öffnen ergibt dasselbe wie umgekehrt), die übrigen liegen überall unter einer "
        "anderen Geraden.\n\n"
        "**Wachstum im Horizont** (Hörgüte 0,85, Hörkosten 1, ohne Abzinsung). „Exakt“ heißt: in ganzen Zahlen gerechnet, jedes Stück der "
        "Länge über null zählt. Viele dieser Geraden heben den Wert kaum:"
    )


def tabelle_wachstum(zeilen_csv) -> str:
    wahl = ("1", "2", "3", "4", "5", "6", "8", "12", "20", "30", "40", "60")
    zeile = {z["h"]: z for z in zeilen_csv}
    kopf = "| h | " + " | ".join(wahl) + " |\n|---|" + "---|" * len(wahl)
    reihen = [("Geraden, exakt", "exakt"), ("davon Vorsprung über 1e-6", "ueber_1e-6"), ("davon Vorsprung über 0,001", "ueber_1e-3")]
    out = [kopf]
    for name, spalte in reihen:
        out.append(f"| {name} | " + " | ".join(zeile[h][spalte] for h in wahl) + " |")
    out.append("| Wert beim Start | " + " | ".join(zahl(float(zeile[h]["wert_start"])) for h in wahl) + " |")
    return "\n".join(out)


def satz_naeherung(zeilen_csv) -> str:
    grob = max(int(z["mindestzahl_eps_0.5"]) for z in zeilen_csv)
    fein = max(int(z["mindestzahl_eps_0.01"]) for z in zeilen_csv)
    return (f"**Bei längerem Horizont genügt fürs Auge viel weniger.** Für jedes h von 1 bis 16 sowie h = 20 und h = 30 genügen höchstens {grob} der Geraden oben, "
            f"damit der Wert in jedem Belief höchstens 0,5 Punkte zu niedrig ist, und höchstens {fein} für 0,01 Punkte "
            "(kleinstmögliche Auswahl aus diesen Geraden). Darauf setzen Näherungen, die nur wenige Geraden behalten.")


def tabelle_qraster(zeilen_csv) -> str:
    kopf = "| Hörgüte | " + " | ".join(zahl(float(z["q"])) for z in zeilen_csv) + " |\n|---|" + "---|" * len(zeilen_csv)
    a = "| h = 12, exakt | " + " | ".join(z["h12_exakt"] for z in zeilen_csv) + " |"
    b = "| h = 12, Vorsprung über 1e-6 | " + " | ".join(z["h12_ueber_1e-6"] for z in zeilen_csv) + " |"
    c = "| Dauerbetrieb | " + " | ".join(z["dauerbetrieb_vektoren"] for z in zeilen_csv) + " |"
    return "\n".join([kopf, a, b, c])


def satz_qraster(zeilen_csv) -> str:
    dauer = {float(z["q"]): int(z["dauerbetrieb_vektoren"]) for z in zeilen_csv}
    schicht = {float(z["q"]): int(z["h12_exakt"]) for z in zeilen_csv}
    q_max = max(schicht, key=schicht.get)
    return (f"**Kleine Hörgüte** (Hörkosten 1). Bei 12 Schritten hängt die Zahl der Geraden nicht gleichmäßig an der Hörgüte; unter den elf "
            f"Tabellenwerten ist sie bei {zahl(q_max)} am größten ({schicht[q_max]}), dazwischen liegen auch höhere (47 bei 0,69). Im "
            f"Dauerbetrieb wächst sie in der Tabelle mit sinkender Hörgüte bis {zahl(0.55)} ({dauer[0.55]} Vektoren). Unterhalb davon wächst "
            f"sie weiter (bei 0,54 schon 67, bei 0,51 weit über 100); erst bei genau 0,50, wo das Signal nichts sagt, sind es {dauer[0.5]}.")


def satz_gang(zeilen_csv) -> str:
    werte = [int(z["vektoren"]) for z in zeilen_csv if 6 <= int(z["h"]) <= 16]
    return (f"**Mehr Zustände.** Für den Lagerroboter im Gang (vier Zellen, Ortung mit Güte 0,9) sind es bei 6 bis 16 Schritten "
            f"{min(werte)} bis {max(werte)} Geraden; dort mit Toleranz gezählt und nicht in ganzen Zahlen gegengerechnet.")


FACHTEIL_GRENZE = (
    "**Die Nie-Grenze c\\*.** Im Dauerbetrieb lohnt Hören genau für c < c\\* = 45 + γ · 110 · (q − ½); ohne Abzinsung über h Schritte ist es "
    "c\\* = 110 q − 10 ab h = 2 und 45 bei h = 1. Der erste Summand ist der Wert der **Pause**: Hören ist die einzige Art, nicht zu öffnen, "
    "und ein blindes Öffnen verliert im Mittel 45 Punkte (die 45 hängen an den Auszahlungen +10 und −100). Der zweite ist der Wert **einer** "
    "Antwort. Die Grenze gilt für q ≥ 0,5, ohne Warten-Aktion und mit Neustart nach dem Öffnen. Die Herleitung steht unter "
    "„Mathematische Formulierung“."
)


def tabelle_warten(zeilen_csv) -> str:
    frei = [z for z in zeilen_csv if z["wartekosten"] == "0"]
    kopf = "| Hörgüte | " + " | ".join(zahl(float(z["q"])) for z in frei) + " |\n|---|" + "---|" * len(frei)
    ohne = "| c* ohne Warten | " + " | ".join(preis(K.c_stern(float(z["q"]))) for z in frei) + " |"
    mit = "| mit kostenlosem Warten, am Start-Belief 0,5 | " + " | ".join(zahl(float(z["grenze_c"]), 3) for z in frei) + " |"
    alle = "| mit kostenlosem Warten, in irgendeinem Belief | " + " | ".join(zahl(float(z["grenze_c_alle_beliefs"]), 3) for z in frei) + " |"
    kosten = [z for z in zeilen_csv if z["wartekosten"] != "0"]
    satz = "Kostet das Warten w Punkte, ist die Grenze am Start-Belief bei Hörgüte 0,85: " + "; ".join(
        f"w = {z['wartekosten']}: {zahl(float(z['grenze_c']), 3)}" for z in kosten) + (
        " (bei w = 45 ist Warten nie besser als blindes Öffnen, es bleibt c*).")
    return "\n".join([kopf, ohne, mit, alle]) + "\n\n" + satz


def tabelle_gebiet(gebiet) -> str:
    kosten = (0, 1, 5, 20, 30, 50, 80, 82)
    kopf = "| c | " + " | ".join(str(c) for c in kosten) + " |\n|---|" + "---|" * len(kosten)
    hoeren, wert, vorsprung = [], [], []
    for c in kosten:
        z = gebiet[(0.85, c)]
        if z["lo"] is None:
            hoeren.append("nie")
            vorsprung.append("–")
        else:
            hoeren.append(f"{zahl(z['lo'], 3)} bis {zahl(z['hi'], 3)}")
            vorsprung.append(str(K.signalvorsprung(0.85, z["hi"])))
        wert.append(zahl(z["wert"]))
    return "\n".join([kopf, "| hören für x von … bis | " + " | ".join(hoeren) + " |", "| Ertrag des Optimums | " + " | ".join(wert) + " |",
                      "| öffnen ab Signalvorsprung | " + " | ".join(vorsprung) + " |"])


def tabelle_ertrag(gebiet, c: int = 1) -> str:
    qs = (0.6, 0.7, 0.8, 0.85, 0.9, 0.95, 0.99)
    kopf = "| Hörgüte | " + " | ".join(zahl(q) for q in qs) + " |\n|---|" + "---|" * len(qs)
    opt = "| Optimum | " + " | ".join(zahl(gebiet[(q, c)]["wert"]) for q in qs) + " |"
    einmal = "| Einmal-Regel | " + " | ".join(zahl(K.einmal_ertrag(q, c)) for q in qs) + " |"
    blind = "| blind | " + " | ".join(zahl(K.blind_ertrag(c)) for q in qs) + " |"
    return "\n".join([kopf, opt, einmal, blind])


FACHTEIL_EINMAL = (
    "**Warum die Einmal-Regel zu früh öffnet.** Nach einer Antwort (Belief q) kann **eine** weitere Antwort die Wahl der Tür nicht ändern: "
    "Ihr Wert für den Sofortertrag ist genau 0. Zwei Antworten zusammen wären etwas wert. Bei Hörkosten 1 und Hörgüte 0,85 öffnet die Regel "
    "deshalb bei 0,85, das Optimum erst bei 0,97 (Signalvorsprung 2). Sie kauft nur, wenn der Zuwachs den Preis übersteigt, bei Gleichstand "
    "nicht. Deshalb öffnet sie auch, wenn Hören nichts kostet: Bei c = 0 ist jeder Belief ab q ein Gleichstand, und sie bleibt bei −63,33 "
    "gegen 34,24 beim Optimum (Hörgüte 0,85); kaufte sie bei Gleichstand in der Hälfte der Fälle, wären es −6,18. Sie ist eine "
    "kurzsichtige Regel (eine Beobachtung voraus, nur der Sofortertrag); gegen den Erwartungswert von Information an sich sagt das nichts.\n\n"
    "**g, der verfehlte Anteil des Beobachtungswerts** = (Optimum − Politik) / (Optimum − blind). Ohne Signal ist bei q = 0,6 nur 2,19 Punkte "
    "weniger zu holen als mit: g der Einmal-Regel ist dort 148. Eine solche Zahl ist richtig und trotzdem irreführend, deshalb zeigt das "
    "Bild Erträge."
)

LITERATUR = (
    "**Literatur.** [Kaelbling, Littman, Cassandra (1998)](https://people.csail.mit.edu/lpk/papers/aij98-pomdp.pdf), Artificial Intelligence 101: "
    "der Wert einer endlichen Aufgabe ist stückweise linear und konvex im Belief (Abschnitt 4.1), das Tiger-Problem mit Hörgüte 0,85, Hörkosten 1, "
    "Gewinn 10 und Strafe −100 (Abschnitt 5.1). Das erste exakte Verfahren für endliche Horizonte stammt von Sondik (dort Abschnitt 4.5). "
    "Neu in diesem Portfolio sind die Geraden selbst, ihr Wachstum, der Dauerbetrieb mit Neustart und die Preisgrenze."
)

ABGRENZUNG = (
    f"**Verwandtes.** [Verfahrenswahl: Baum, Szenario-LP oder Zustandsrechnung]({ENTSCHEIDUNG_DEMO}) rechnet mit einem Belief und stoppt nach endlich "
    f"vielen Tests; hier sind es alle Beliefs, ein Neustart und eine geschlossene Preisgrenze. In [Wert der Information: EVPI und VSS]"
    f"({NEWSVENDOR_DEMO}) wird nur einmal entschieden."
)

GRENZEN = (
    "* Die Zahlen gelten für den Tiger: zwei Zustände, bekanntes Modell, Neustart nach dem Öffnen, Start-Belief 0,5, +10 / −100. Daraus "
    "folgt nichts für größere Aufgaben.\n"
    "* Die 35 Geraden sind an Hörgüte, Hörkosten und h gebunden. Dass es wenige sind, ist keine Regel: Exakt gezählt wächst die Zahl weiter "
    "(201 bei h = 60), mehr als 1e-6 Punkte Vorsprung haben bei Hörgüte 0,85 aber nur 35 (h = 12), 56 (h = 30) und 14 (h = 60). "
    "Bei Hörgüte 0,99 und h = 12 sind es exakt 23 Geraden; nur 11 davon liegen mehr als 1e-9 über den übrigen (3 mehr als 1e-6). Die App "
    "beschneidet Schritt für Schritt mit der Schwelle 1e-9 und zeigt dort 15 (mit Hinweis).\n"
    "* „Exakt“ heißt: Kein Belief hat einen anderen Wert. Manche der gezählten Geraden liegen nur um Bruchteile vorn (Hörgüte 0,85: bis h = 12 "
    "mindestens 6,5e-5 Punkte, bei h = 30 3,2e-9, bei h = 60 4e-18).\n"
    "* c\\* gilt, wenn man in jedem Schritt entweder hören oder eine Tür öffnen muss (kein Warten), mit Neustart, gleich hohen Auszahlungen an "
    "beiden Türen und q ≥ 0,5. Mit kostenlosem Warten ist die Grenze am Start-Belief bei q = 0,85 rund 35-mal kleiner (2,303 statt "
    "81,575); wer schon einen schiefen Belief hat, hört noch bis etwa c = 6.\n"
    "* Die Einmal-Regel ist **eine** kurzsichtige Regel. Das Gebiet, in dem sie hört, liegt nicht immer im Gebiet des Optimums (bei q = 0,99 "
    "und c bis 9).\n"
    "* Bei c = c\\* oder genau auf einer Gebietsgrenze sind zwei Aktionen gleich gut."
)

MATHE = r"""
**Lesehilfe.** Gegeben sind drei Aktionen $a$ (hören, links öffnen, rechts öffnen), der Belief $x$ (Wahrscheinlichkeit „Tiger rechts“), die Hörgüte $q$
und die Hörkosten $c$. Gesucht ist der Wert $V_h(x)$ bei $h$ verbleibenden Schritten (im Dauerbetrieb $V(x)$).

| Symbol | Bedeutung |
|---|---|
| $x$ | Belief, $P(\text{Tiger rechts})$ |
| $r(x,a)$ | erwarteter Sofortertrag |
| $o$ | Signal nach dem Hören („links“ oder „rechts“) |
| $\tau(x,o)$ | Belief nach dem Signal $o$ (Satz von Bayes) |
| $\Gamma_h$ | Menge der Geraden bei $h$ Schritten |
| $\gamma$ | Abzinsung: 1 bei $h$ Schritten, 0,95 im Dauerbetrieb |

$$V_h(x)=\max\Big\{-c+\gamma\sum_o P(o\mid x)\,V_{h-1}(\tau(x,o)),\;\; r(x,\text{links})+\gamma V_{h-1}(\tfrac12),\;\; r(x,\text{rechts})+\gamma V_{h-1}(\tfrac12)\Big\},\qquad V_0=0$$

mit $r(x,\text{links})=110x-100$ und $r(x,\text{rechts})=10-110x$. Jeder Ausdruck ist stückweise linear und konvex in $x$, deshalb gilt
$V_h(x)=\max_{\alpha\in\Gamma_h}\big[(1-x)\,\alpha_{\text{links}}+x\,\alpha_{\text{rechts}}\big]$.

**Nie-Grenze (Dauerbetrieb).** Mit $p=\max(x,1-x)$ bringt die bessere Tür $m=110p-100$. Wer nie hört, verliert bei $x=\tfrac12$ je Schritt 45:
$\bar V=-45/(1-\gamma)=-900$. Einmal hören und dann die bessere Tür ist besser als das genau für $c<45+\gamma\cdot110\,(q-\tfrac12)$.
Für größere $c$ lohnt auch mehrfaches Hören nicht: Mit $W(x)=m(x)+\gamma \bar V$ (sofort die bessere Tür, danach nie mehr hören) gilt
$-c+\gamma\,\mathbb E[W(x')]\le W(x)$ in jedem Belief, weil nach einem Hören $\mathbb E[\max(x',1-x')]=\max(p,q)$ ist und die linke Seite
der Ungleichung $\gamma\,\mathbb E[m(x')]-m(x)\le c-45\gamma$ bei $p=\tfrac12$ am größten ist.

**Einmal-Regel.** Der Zugewinn **einer** Beobachtung an Sofortertrag ist $110\max(q-p,0)$. Sie kauft also genau für $p<q-c/110$ (bei Gleichstand nicht), hört vom Start
aus für $c<110\,(q-\tfrac12)$ und kommt dann auf den Ertrag $(-c+\gamma(110q-100))/(1-\gamma^2)$, sonst auf $-900$. Ohne jedes Signal
ist der Ertrag $-20\min(c,45)$.
"""
