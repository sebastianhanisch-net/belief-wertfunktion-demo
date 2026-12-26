# Was ist ein Belief wert?

Hinter einer von zwei Türen sitzt ein Tiger. Man darf hören (kostet etwas, die Antwort stimmt mit Wahrscheinlichkeit q, der Hörgüte) oder eine Tür öffnen (richtige Tür +10, Tiger −100; danach wird neu gemischt). Man kennt nur den Belief, die Wahrscheinlichkeit „Tiger rechts“. Was ist eine Lage wert, die man nur vermutet, und wann lohnt es, noch einmal nachzufragen?

**[→ Demo live ausprobieren](https://sebastianhanisch-belief-wertfunktion-demo.streamlit.app/)** · [GitHub](https://github.com/sebastianhanisch-net/belief-wertfunktion-demo)

Teil der Reihe „Teilbeobachtbare Entscheidungen“: [Reicht die letzte Meldung?](https://github.com/sebastianhanisch-net/verdeckter-zustand-demo), [Wie sicher muss man sein?](https://github.com/sebastianhanisch-net/belief-demo), [Abkürzungen beim Entscheiden unter Unsicherheit](https://github.com/sebastianhanisch-net/punktbasiert-demo), [Wie weit zurück?](https://github.com/sebastianhanisch-net/gedaechtnis-fenster-demo), [Lernen, ohne alles zu sehen](https://github.com/sebastianhanisch-net/pomdp-lernen-demo) und [Welches Verfahren wann?](https://github.com/sebastianhanisch-net/pomdp-verfahrenswahl-demo).

Wie man den Belief aus den Antworten ausrechnet, zeigt die Demo [HMM-Dekodieren](https://github.com/sebastian-hanisch/hmm-decode-demo). Hier geht es darum, was er wert ist.

## Was man sieht

1. **Jeder Plan ist eine Gerade** (h Schritte ohne Abzinsung, Hörkosten 1, Hörgüte frei): über dem Belief die oberste Gerade dick und nach der ersten Aktion gefärbt, darunter die übrigen Geraden oben und blassgrau die Kandidaten des letzten Schritts. Darunter die Zahl der Pläne, der Kandidaten und der Geraden oben, bei h ≤ 2 mit den Plänen in Worten.
2. **Information kaufen** (Dauerbetrieb, Abzinsung 0,95): über Belief und Hörkosten das Gebiet, in dem das Optimum hört, als Umriss das Gebiet einer kurzsichtigen Einmal-Regel, dazu die Erträge von Optimum, Einmal-Regel und blind.

## Kernaussage

Jeder Plan ist eine Gerade über dem Belief, und der Wert der Lage ist die jeweils oberste. Für zwölf Schritte Tiger gibt es rund 10^1954 Politikbäume; nur 35 Geraden liegen oben, und sie legen den Wert in jedem Belief fest.

Voraussetzungen: Tiger, Hörgüte 0,85, Hörkosten 1, 12 Entscheidungen ohne Abzinsung, bekanntes Modell. Jede der 35 hebt die Hülle der übrigen um mindestens 6,5e-5 Ertragspunkte, 29 um mehr als 0,001.

## Geraden

Ein Plan sagt, was man nach welchen Antworten tut. Er hat zwei Werte (Tiger links, Tiger rechts), und beim Belief x ist sein Ertrag (1 − x) · links + x · rechts: eine Gerade (in der Literatur: α-Vektor). Bei zwei Schritten gibt es 27 Politikbäume, 13 verschiedene Wertpaare und 5 Geraden oben.

Wachstum im Horizont (Hörgüte 0,85, Hörkosten 1, ohne Abzinsung). Die Zeile „exakt“ ist in ganzen Zahlen gerechnet: Jede Gerade, die auf irgendeinem Stück oben liegt, zählt, auch wenn sie den Wert kaum hebt.

| h | 1 | 2 | 3 | 4 | 5 | 6 | 8 | 12 | 20 | 30 | 40 | 60 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Geraden, exakt | 3 | 5 | 7 | 5 | 9 | 13 | 21 | 35 | 65 | 93 | 131 | 201 |
| davon Vorsprung über 1e-6 | 3 | 5 | 7 | 5 | 9 | 13 | 21 | 35 | 63 | 56 | 32 | 14 |
| davon Vorsprung über 0,001 | 3 | 5 | 7 | 5 | 9 | 13 | 21 | 29 | 20 | 4 | 2 | 2 |
| Wert beim Start | −1,00 | −2,00 | 2,72 | 2,42 | 3,61 | 5,62 | 7,10 | 11,90 | 20,39 | 31,21 | 42,05 | 63,73 |

Die Zahl wächst nicht in jedem Schritt (bei h = 4 sind es weniger als bei h = 3).

**Bei längerem Horizont genügt fürs Auge viel weniger.** Für jedes h von 1 bis 16 sowie h = 20 und h = 30 genügen höchstens 7 der Geraden oben, damit der Wert in jedem Belief höchstens 0,5 Punkte zu niedrig ist, und höchstens 21 für 0,01 Punkte (kleinstmögliche Auswahl aus diesen Geraden). Darauf setzen Näherungen, die nur wenige Geraden behalten.

**Kleine Hörgüte** (Hörkosten 1). Bei 12 Schritten hängt die Zahl der Geraden nicht gleichmäßig an der Hörgüte; unter den elf Tabellenwerten ist sie bei 0,70 am größten (45), dazwischen liegen auch höhere (47 bei 0,69). Im Dauerbetrieb wächst sie in der Tabelle mit sinkender Hörgüte bis 0,55 (55 Vektoren). Unterhalb davon wächst sie weiter (bei 0,54 schon 67, bei 0,51 weit über 100); erst bei genau 0,50, wo das Signal nichts sagt, sind es 3.

| Hörgüte | 0,50 | 0,55 | 0,60 | 0,65 | 0,70 | 0,75 | 0,80 | 0,85 | 0,90 | 0,95 | 0,99 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| h = 12, exakt | 3 | 25 | 29 | 39 | 45 | 27 | 39 | 35 | 22 | 25 | 23 |
| h = 12, Vorsprung über 1e-6 | 3 | 25 | 29 | 39 | 45 | 27 | 39 | 35 | 22 | 21 | 3 |
| Dauerbetrieb | 3 | 55 | 31 | 23 | 17 | 13 | 11 | 9 | 7 | 7 | 5 |

**Mehr Zustände.** Für den Lagerroboter im Gang (vier Zellen, Ortung mit Güte 0,9) sind es bei 6 bis 16 Schritten 18 bis 22 Geraden; dort mit Toleranz gezählt und nicht in ganzen Zahlen gegengerechnet.

Im Dauerbetrieb bei Hörgüte 0,85 sind es 9 Geraden, und der Wert beim Start ist exakt 4063900/209789 ≈ 19,3714.

## Preisgrenze

Im Dauerbetrieb lohnt Hören genau für c < c\* = 45 + 0,95 · 110 · (q − ½), über h Schritte ohne Abzinsung für c < 110 q − 10 (ab h = 2) und für c < 45 bei h = 1. Die 45 ist der Wert der Pause bei q = ½ (statt blind zu öffnen, was im Mittel 45 Punkte kostet), der zweite Summand der Wert einer Antwort.

| Hörgüte | 0,50 | 0,60 | 0,70 | 0,80 | 0,85 | 0,90 | 0,95 | 0,99 |
|---|---|---|---|---|---|---|---|---|
| c* Dauerbetrieb | 45,0 | 55,45 | 65,9 | 76,35 | 81,575 | 86,8 | 92,025 | 96,205 |
| c* ohne Abzinsung (h ≥ 2) | 45,0 | 56,0 | 67,0 | 78,0 | 83,5 | 89,0 | 94,5 | 98,9 |

**Mit Warten.** Eine vierte Aktion, die nichts kostet und nichts sagt, verschiebt die Grenze stark, vor allem am Start-Belief 0,5. Liegt die Grenze dort unter c, wird von dort aus nie gehört; bei einem schiefen Belief lohnt Hören noch etwas länger:

| Hörgüte | 0,60 | 0,70 | 0,80 | 0,85 | 0,90 | 0,95 | 0,99 |
|---|---|---|---|---|---|---|---|
| c* ohne Warten | 55,45 | 65,9 | 76,35 | 81,575 | 86,8 | 92,025 | 96,205 |
| mit kostenlosem Warten, am Start-Belief 0,5 | 0,095 | 0,581 | 1,531 | 2,303 | 3,286 | 4,275 | 8,455 |
| mit kostenlosem Warten, in irgendeinem Belief | 1,727 | 3,455 | 5,182 | 6,045 | 6,909 | 7,773 | 8,464 |

Kostet das Warten w Punkte, ist die Grenze am Start-Belief bei Hörgüte 0,85: w = 1: 3,647; w = 5: 9,027; w = 20: 32,825; w = 45: 81,575 (bei w = 45 ist Warten nie besser als blindes Öffnen, es bleibt c*).

## Hörgebiet und Einmal-Regel

Hörgebiet des Optimums bei Hörgüte 0,85 (Dauerbetrieb, x = Wahrscheinlichkeit „Tiger rechts“). Der Signalvorsprung ist die Zahl, um die eine Seite überwiegt.

| c | 0 | 1 | 5 | 20 | 30 | 50 | 80 | 82 |
|---|---|---|---|---|---|---|---|---|
| hören für x von … bis | 0,035 bis 0,965 | 0,040 bis 0,960 | 0,061 bis 0,939 | 0,143 bis 0,857 | 0,225 bis 0,775 | 0,353 bis 0,647 | 0,493 bis 0,507 | nie |
| Ertrag des Optimums | 34,24 | 19,37 | −40,12 | −263,20 | −371,03 | −576,15 | −883,85 | −900,00 |
| öffnen ab Signalvorsprung | 2 | 2 | 2 | 2 | 1 | 1 | 1 | – |

In allen 808 gerechneten Fällen (acht Hörgüten, c von 0 bis 100) ist das Hörgebiet höchstens ein Intervall, symmetrisch um 0,5, es schrumpft mit dem Preis und ist genau für c > c\* leer.

Die **Einmal-Regel** kauft eine Antwort nur, wenn **eine** weitere Antwort den erwarteten Sofortertrag um mehr als den Preis hebt (bei Gleichstand nicht). Nach einer Antwort (Belief q) kann eine weitere Antwort die Wahl der Tür nicht ändern; ihr Wert ist genau 0, obwohl zwei Antworten zusammen etwas wert wären. Bei Hörkosten 1 und Hörgüte 0,85 öffnet die Regel deshalb bei 0,85, das Optimum erst bei 0,97. Sie kauft nur, wenn der Zuwachs den Preis übersteigt, bei Gleichstand nicht. Deshalb öffnet sie auch, wenn Hören nichts kostet: Bei c = 0 ist jeder Belief ab q ein Gleichstand, und sie bleibt bei −63,33 gegen 34,24 beim Optimum (Dauerbetrieb, Hörgüte 0,85); kaufte sie bei Gleichstand in der Hälfte der Fälle, wären es −6,18.

Ertrag bei Hörkosten 1 (Dauerbetrieb, Start-Belief 0,5):

| Hörgüte | 0,60 | 0,70 | 0,80 | 0,85 | 0,90 | 0,95 | 0,99 |
|---|---|---|---|---|---|---|---|
| Optimum | −17,81 | −7,69 | 8,97 | 19,37 | 33,14 | 43,15 | 76,46 |
| Einmal-Regel | −341,54 | −234,36 | −127,18 | −73,59 | −20,00 | 33,59 | 76,46 |
| blind | −20,00 | −20,00 | −20,00 | −20,00 | −20,00 | −20,00 | −20,00 |

Ohne Abzinsung, über 12 Schritte bei Hörgüte 0,85: Die Einmal-Regel kommt auf −45,00, das Optimum auf 11,90, blind auf −12,00. Der verfehlte Anteil des Beobachtungswerts g = (Optimum − Politik) / (Optimum − blind) ist dort 2,38. Bei Hörgüte 0,6 im Dauerbetrieb ist g der Einmal-Regel 148: Ohne Signal ist dort nur 2,19 Punkte weniger zu holen als mit, die Zahl ist richtig und trotzdem irreführend.

**Das Gebiet der Einmal-Regel liegt nicht immer im Gebiet des Optimums.** Von den 253 Fällen im Raster, in denen die Einmal-Regel überhaupt irgendwo hört, ragt ihr Gebiet in 10 heraus, alle bei Hörgüte 0,99 und c von 0 bis 9. Bei Hörgüte 0,99 und c = 1 hört die Regel ab x = 0,019, das Optimum erst ab 0,050. Der Ertrag ist trotzdem derselbe (76,46), weil die Beliefs dazwischen vom Start aus nicht erreicht werden. Am Start-Belief 0,5 hört das Optimum immer, wenn die Einmal-Regel es tut: c\* − 110 (q − ½) ist für q ≤ 1 mindestens 42,25.

## Von Hand mitrechnen

Werte als Paar (bei Tiger links, bei Tiger rechts), Hörgüte 0,85, Hörkosten 1.

* **Ein Schritt:** rechts öffnen (10; −100), hören (−1; −1), links öffnen (−100; 10). Die Knicke liegen bei x = 1/10 und 9/10.
* **Zwei Schritte:** 27 Pläne. „hören; bei Signal links rechts öffnen, sonst hören“: links −1 + 0,85 · 10 + 0,15 · (−1) = 7,35, rechts −1 + 0,15 · (−100) + 0,85 · (−1) = −16,85. Oben liegen (9; −101), (7,35; −16,85), (−2; −2) und die beiden gespiegelten, mit Knicken bei 1/52, 17/44, 27/44 und 51/52. Der Wert beim Start ist −2.
* **Dauerbetrieb:** Optimal ist, zu hören, bis eine Antwort um 2 überwiegt. Mit s = q² + (1 − q)² = 0,745, p₂ = q²/s = 0,9698 und R₂ = 110 p₂ − 100 gilt V₀ = −1 + γV₁, V₁ = −1 + γ(s V₂ + (1 − s) V₀), V₂ = R₂ + γV₀ mit γ = 0,95. Daraus folgt V₀ = 4063900/209789.
* **Lemma:** Nach einem Hören ist der erwartete Wert von max(x, 1 − x) gleich max(p, q) mit p = max(x, 1 − x).

## Grenzen

* Die Zahlen gelten für den Tiger: zwei Zustände, bekanntes Modell, Neustart nach dem Öffnen, Start-Belief 0,5, +10 / −100. Daraus folgt nichts für größere Aufgaben.
* Die 35 Geraden sind an Hörgüte, Hörkosten und h gebunden. Exakt gezählt wächst die Zahl weiter (201 bei h = 60), mehr als 1e-6 Punkte Vorsprung haben bei Hörgüte 0,85 aber nur 35 (h = 12), 56 (h = 30) und 14 (h = 60). Bei Hörgüte 0,99 und h = 12 sind es exakt 23 Geraden; nur 11 davon liegen mehr als 1e-9 über den übrigen (3 mehr als 1e-6). Die App beschneidet Schritt für Schritt mit der Schwelle 1e-9 und zeigt dort 15 (mit Hinweis).
* „Exakt“ heißt: Kein Belief hat einen anderen Wert. Manche der gezählten Geraden liegen nur um Bruchteile vorn (Hörgüte 0,85: bis h = 12 mindestens 6,5e-5 Punkte, bei h = 30 3,2e-9, bei h = 60 4e-18).
* c\* gilt, wenn man in jedem Schritt entweder hören oder eine Tür öffnen muss (kein Warten), mit Neustart, gleich hohen Auszahlungen an beiden Türen und q ≥ 0,5. Mit kostenlosem Warten ist die Grenze am Start-Belief bei q = 0,85 rund 35-mal kleiner (2,303 statt 81,575); wer schon einen schiefen Belief hat, hört noch bis etwa c = 6.
* Die Einmal-Regel ist **eine** kurzsichtige Regel. Daraus folgt nichts gegen den Erwartungswert von Information an sich.
* Bei c = c\* oder genau auf einer Gebietsgrenze sind zwei Aktionen gleich gut.

## Quellen

Kaelbling, Littman, Cassandra, „Planning and acting in partially observable stochastic domains“, Artificial Intelligence 101, 1998, S. 99–134 ([PDF](https://people.csail.mit.edu/lpk/papers/aij98-pomdp.pdf)):

* Abschnitt 4.1: Der Wert einer endlichen Aufgabe ist stückweise linear und konvex im Belief; jede Gerade gehört zu einem Politikbaum.
* Abschnitt 4.2: Pläne, die nirgends die besten sind, fallen weg.
* Abschnitt 4.5: Das erste exakte Verfahren für endliche Horizonte stammt von Sondik (zitiert: Smallwood, Sondik, Operations Research 21, 1973, S. 1071–1088).
* Abschnitt 5.1: das Tiger-Problem mit Neustart nach dem Öffnen, Hörgüte 0,85, Hörkosten 1, Gewinn 10 und Strafe −100. Das sind die Standardwerte der Demo.

Alle gemessenen Zahlen dieser README sind eigene Rechnungen.

Verwandtes: [Verfahrenswahl: Baum, Szenario-LP oder Zustandsrechnung](https://sebastianhanisch-entscheidung-verfahrenswahl-demo.streamlit.app/) rechnet mit einem Belief und stoppt nach endlich vielen Tests; [Wert der Information: EVPI und VSS](https://github.com/sebastian-hanisch/newsvendor-evpi-demo) entscheidet nur einmal.

## Lokal starten

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Tests und Neurechnen

```bash
pip install -r requirements-dev.txt
pytest tests/ -q
```

Die Suite hat 212 Tests (Handrechnung, zweite Rechenwege in ganzen Zahlen und über alle Politikbäume, exakter Fixpunkt in Brüchen, App mit AppTest, Zahlen dieser README gegen die Tabellen in `data/`).

Vorgerechnete Tabellen neu erzeugen (die Gebiets-Tabelle braucht etwa 6 Minuten auf dem Entwicklungsrechner, die anderen zusammen rund 4 Minuten, fast alles davon die Warten-Tabelle):

```bash
python bwf_vorrechnen.py wachstum
python bwf_vorrechnen.py qraster
python bwf_vorrechnen.py naeherung
python bwf_vorrechnen.py warten
python bwf_vorrechnen.py gang
python bwf_vorrechnen.py gebiet
```

## Aufbau

| Datei | Inhalt |
|---|---|
| `app.py` | Streamlit-Oberfläche |
| `rw_pomdp.py`, `rw_rng.py` | gemeinsamer Kern der Reihe (Modelle, Belief-Filter, exakte Wertiteration, Zufall) |
| `bwf_vektoren.py`, `bwf_kauf.py` | Geraden und Pläne; Preisgrenzen, Einmal-Regel, Gebietsvergleich |
| `bwf_bild.py`, `bwf_texte.py` | Bilder; Verdikte und Texte |
| `bwf_vorrechnen.py`, `data/` | Vorrechner mit Ganzzahlrechnung und seine Tabellen (die App liest nur `data/`) |
| `bwf_presets.py`, `bwf_layout.py`, `bwf_constants.py`, `modul_frisch.py` | Schnellstart und Permalink, Kopf, feste Werte, Neuladen nach Updates |

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html).
