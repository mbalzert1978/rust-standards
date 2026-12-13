"""Ein Platzhalter der Vorlage: eine ganze Zeile oder der Anfang einer Zeile."""

from dataclasses import dataclass
from typing import Self

from .textstueck import Textstueck
from .zeile import Zeile


@dataclass(frozen=True)
class GanzeZeile:
    """Die Zeile besteht nur aus dem Platzhalter."""

    zeile: Zeile

    @classmethod
    def new(cls, zeile: Zeile) -> Self:
        """Platzhalter, der genau diese Zeile ist."""
        return cls(zeile)


@dataclass(frozen=True)
class Zeilenanfang:
    """Die Zeile beginnt mit dem Platzhalter; was nach `ende` folgt, bleibt stehen."""

    beginn: Textstueck
    ende: Textstueck

    @classmethod
    def new(cls, beginn: Textstueck, ende: Textstueck) -> Self:
        """Platzhalter von `beginn` bis zum ersten `ende`."""
        return cls(beginn, ende)


type Platzhalter = GanzeZeile | Zeilenanfang
