"""Port: wo die Dateien des neuen Repos liegen."""

from typing import Protocol

from .dateitext import Dateitext
from .ergebnis import Geschrieben
from .fehler import DateiNichtGeschrieben, DateiUnlesbar
from .vorlagendatei import Vorlagendatei


class Ablage(Protocol):
    """Liest und schreibt die Dateien der Vorlage."""

    def lesen(self, datei: Vorlagendatei) -> Dateitext | DateiUnlesbar:
        """Der Text der Datei."""

    def schreiben(
        self, datei: Vorlagendatei, text: Dateitext
    ) -> Geschrieben | DateiNichtGeschrieben:
        """Ersetzt den Text der Datei."""
