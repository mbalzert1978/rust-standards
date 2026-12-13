# /// script
# requires-python = ">=3.13"
# dependencies = []
# ///
"""Nur Klebstoff für den PreToolUse-Hook: baut die Adapter und ruft den Anwendungsfall.

Der Hook endet immer mit Exit-Code 0, damit er nie einen Werkzeugaufruf blockiert.
"""

import os
import sys
import tempfile
from pathlib import Path

from verdichtung.ausgabe import ausgeben
from verdichtung.einstellungen_format import einstellungen_lesen
from verdichtung.erinnern import erinnern
from verdichtung.hookaufruf import Hookaufruf, nutzlast_lesen
from verdichtung.konfigurationsdatei import konfiguration_lesen
from verdichtung.transkript import Transkript
from verdichtung.zustandsdateien import Zustandsdateien

_KONFIGURATION = Path(__file__).resolve().parent.parent / "config.json"


def main() -> None:
    """Ein Lauf des Hooks."""
    aufruf = Hookaufruf.new(nutzlast_lesen(), os.environ)
    bilanz = erinnern(
        Transkript(aufruf.transkript),
        Zustandsdateien(Path(tempfile.gettempdir()), aufruf.sitzung),
        einstellungen_lesen(os.environ, konfiguration_lesen(_KONFIGURATION)),
    )
    ausgeben(bilanz)


if __name__ == "__main__":
    # Letztes Netz, kein Kontrollfluss: Auch ein Programmfehler darf kein Werkzeug blockieren.
    try:
        main()
    except Exception as fehler:
        print(f"[StrategicCompact] Error: {fehler}", file=sys.stderr)
