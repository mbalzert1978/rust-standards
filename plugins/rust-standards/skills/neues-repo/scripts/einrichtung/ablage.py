"""Port: wo die Dateien des neuen Repos liegen."""

from typing import Protocol

from .erfolg import Geschrieben
from .fehler import DateiLeer, LeseFehler, SchreibFehler
from .textdatei import Textdatei
from .vorlagendatei import Vorlagendatei


class Ablage(Protocol):
    """Liest und schreibt die Dateien der Vorlage."""

    def lesen(self, datei: Vorlagendatei) -> Textdatei | DateiLeer | LeseFehler:
        """Die Datei mit ihrem Text."""

    def schreiben(self, textdatei: Textdatei) -> Geschrieben | SchreibFehler:
        """Ersetzt den Text der Datei."""
