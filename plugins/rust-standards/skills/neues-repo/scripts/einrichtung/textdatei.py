"""Eine Datei der Vorlage mit ihrem Text."""

from dataclasses import dataclass
from typing import Self

from .fehler import DateiLeer
from .vorlagendatei import Vorlagendatei


@dataclass(frozen=True)
class Textdatei:
    """Welche Datei und was darin steht; leer ist sie nie."""

    datei: Vorlagendatei
    text: str

    @classmethod
    def new(cls, datei: Vorlagendatei, text: str) -> Self | DateiLeer:
        """Lehnt einen Text ohne sichtbares Zeichen ab."""
        return cls(datei, text) if text.strip() else DateiLeer.new(datei)
