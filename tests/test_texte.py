"""Sichtbare Texte: keine absoluten Pfade, echte Umlaute, gleiche Reihe in README und App; Kern-Kopien unverändert."""

import ast
import hashlib
import re
from pathlib import Path

import pytest

import bwf_constants as C
import bwf_texte as T

ROOT = Path(__file__).resolve().parent.parent
TEXTE = [ROOT / "README.md", *sorted(ROOT.glob("*.py"))]
VERBOTEN = re.compile(r"\bStück \d|C:[\\/]|/c/Users")
# SHA-256 der Kern-Dateien mit LF-Zeilenenden (byte-gleich zum gemeinsamen Kern der Reihe)
KERN = {"rw_pomdp.py": "bdd1473d51c15749f284d1149ed7736d1fb8a92dfae4839bfb84b3eeeea3239e",
        "rw_rng.py": "76eb2bca74ed0acf557f780937f4f2bf8b07178ec9a36f6b27da0f28e8cdd186"}


@pytest.mark.parametrize("pfad", TEXTE, ids=lambda p: p.name)
def test_keine_absoluten_pfade(pfad):
    if pfad.name in KERN or pfad.name == "modul_frisch.py":
        return
    treffer = VERBOTEN.findall(pfad.read_text(encoding="utf-8"))
    assert not treffer, (pfad.name, treffer)


def _texte(pfad):
    """README als Ganzes; bei Python-Dateien nur die Zeichenketten (Namen im Code wie `hoeren` sind keine sichtbaren Texte)."""
    inhalt = pfad.read_text(encoding="utf-8")
    if pfad.suffix != ".py":
        return [inhalt]
    return [k.value for k in ast.walk(ast.parse(inhalt)) if isinstance(k, ast.Constant) and isinstance(k.value, str)]


def test_echte_umlaute_in_den_texten():
    for pfad in (ROOT / "README.md", ROOT / "bwf_texte.py", ROOT / "app.py", ROOT / "bwf_constants.py"):
        for stueck in _texte(pfad):
            # Adressen wie .../ueber-mich.html und CSV-Spaltennamen (ueber_1e-6) sind keine Texte
            text = re.sub(r"https?://[^\s)\"']+|ueber_1e-\d", "", stueck)
            assert not re.search(r"\b(fuer|ueber|hoer|Oeffn|oeffn|groess|waehl|zaehl|Zufallsseed)\w*", text), (pfad.name, text[:80])


def test_reihenname_und_eigene_links():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "„Teilbeobachtbare Entscheidungen“" in readme and T.REIHE == "Teilbeobachtbare Entscheidungen"
    assert "https://sebastianhanisch-belief-wertfunktion-demo.streamlit.app/" in readme
    assert "https://github.com/sebastianhanisch-net/belief-wertfunktion-demo" in readme


def test_kein_server_port_in_der_konfiguration():
    assert "port" not in (ROOT / ".streamlit" / "config.toml").read_text(encoding="utf-8")


@pytest.mark.parametrize("name", list(KERN))
def test_kern_kopie_unveraendert(name):
    daten = (ROOT / name).read_bytes().replace(b"\r\n", b"\n")
    assert hashlib.sha256(daten).hexdigest() == KERN[name]


def test_requirements_enthalten_scipy():
    assert "scipy" in (ROOT / "requirements.txt").read_text(encoding="utf-8")
    assert C.H_MAX == 12
