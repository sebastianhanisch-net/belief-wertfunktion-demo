"""Feste Werte der Demo: Aufgabe, Regler, Presets, Messraster und Farben."""

APP_TITLE = "Was ist ein Belief wert?"
KURZ_TITEL = "Was ist ein Belief wert?"

# Aufgabe: der Tiger (hören kostet c, die richtige Tür bringt +10, die falsche -100)
GAMMA = 0.95                              # Dauerbetrieb
C_SCHICHT = 1.0                           # Hörkosten im ersten Reiter
GEWINN, STRAFE = 10.0, -100.0

# Regler
H_MIN, H_MAX, H_DEFAULT = 1, 12, 2
Q1_MIN, Q1_MAX, Q1_STEP, Q1_DEFAULT = 0.50, 0.99, 0.01, 0.85
Q_KAUF = (0.5, 0.6, 0.7, 0.8, 0.85, 0.9, 0.95, 0.99)
Q2_DEFAULT = 0.85
C_MIN, C_MAX, C_DEFAULT = 0, 100, 1

PRESETS = {
    "Von Hand nachrechnen": {"h": 2, "q1": 0.85, "q2": 0.85, "c": 1},
    "Zwölf Schritte": {"h": 12, "q1": 0.85, "q2": 0.85, "c": 1},
    "Schwaches Gehör": {"h": 6, "q1": 0.6, "q2": 0.6, "c": 1},
    "Teures Hören": {"h": 2, "q1": 0.85, "q2": 0.85, "c": 50},
    "Zu teuer": {"h": 2, "q1": 0.85, "q2": 0.85, "c": 90},
    "Fast perfektes Gehör": {"h": 12, "q1": 0.99, "q2": 0.99, "c": 1},
}
PRESET_HELP = {
    "Von Hand nachrechnen": "Zwei Schritte, Hörgüte 0,85: fünf Geraden liegen oben, die Zahlen lassen sich auf Papier nachrechnen.",
    "Zwölf Schritte": "Zwölf Schritte: rund 10^1954 Pläne, aber nur 35 Geraden liegen oben.",
    "Schwaches Gehör": "Hörgüte 0,6: die Antworten sagen wenig.",
    "Teures Hören": "Hören kostet 50: das Optimum hört noch, die Einmal-Regel nicht mehr.",
    "Zu teuer": "Hören kostet 90: über der Grenze c* wird nie gehört.",
    "Fast perfektes Gehör": "Hörgüte 0,99: die Einmal-Regel hört an Stellen, an denen das Optimum öffnet.",
}

# Messraster der vorgerechneten Tabellen (Verzeichnis data/)
H_WACHSTUM = 60
H_NAEHERUNG = tuple(range(1, 17)) + (20, 30)
Q_RASTER = (0.5, 0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 0.99)
WARTEKOSTEN = (1, 5, 20, 45)
CSV_GEBIET = "bwf_gebiet.csv"
CSV_WACHSTUM = "bwf_wachstum.csv"
CSV_QRASTER = "bwf_qraster.csv"
CSV_NAEHERUNG = "bwf_naeherung.csv"
CSV_WARTEN = "bwf_warten.csv"
CSV_GANG = "bwf_gang.csv"

# Farben (auch bei Rot-Grün-Sehschwäche unterscheidbar)
AKTION_NAMEN = ("hören", "links öffnen", "rechts öffnen")
AKTION_FARBE = ("#0072B2", "#D55E00", "#009E73")
AKTION_STRICH = ("solid", "dash", "dot")
FARBE_KANDIDAT = "rgba(128,128,128,0.18)"
FARBE_OPTIMAL = "rgba(0,114,178,0.35)"
FARBE_EINMAL = "#D55E00"
FARBE_NUR_EINMAL = "#CC0000"

# Schwellen der Anzeige
SICHTBAR = 1e-3                           # "davon mit Vorsprung über 0,001"
RAND_TOL = 1e-6                           # Gebietsgrenze: Einmal-Regel ragt heraus
WERT_TOL = 2e-4                           # Erträge gelten als gleich (Fehlerschranke der Lösung 1e-4)
