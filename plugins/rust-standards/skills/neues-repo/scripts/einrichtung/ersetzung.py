"""Was an die Stelle eines Platzhalters kommt."""

from dataclasses import dataclass
from typing import Self

from .platzhalter import Platzhalter
from .textstueck import Textstueck


@dataclass(frozen=True)
class Ersetzung:
    """Ein Platzhalter und sein Wert."""

    platzhalter: Platzhalter
    wert: Textstueck

    @classmethod
    def new(cls, platzhalter: Platzhalter, wert: Textstueck) -> Self:
        """Der Wert ersetzt den Platzhalter."""
        return cls(platzhalter, wert)
