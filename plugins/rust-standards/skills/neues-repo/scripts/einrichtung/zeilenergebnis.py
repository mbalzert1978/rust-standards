"""Was eine Ersetzung mit einer Zeile macht."""

from dataclasses import dataclass
from typing import Self

from .zeile import Zeile


@dataclass(frozen=True)
class Ersetzt:
    """Der Platzhalter stand in der Zeile; sie trägt jetzt den Wert."""

    zeile: Zeile

    @classmethod
    def new(cls, zeile: Zeile) -> Self:
        """Die neue Zeile."""
        return cls(zeile)


@dataclass(frozen=True)
class Unberuehrt:
    """Der Platzhalter stand nicht in der Zeile."""

    zeile: Zeile

    @classmethod
    def new(cls, zeile: Zeile) -> Self:
        """Die Zeile, wie sie war."""
        return cls(zeile)


type Zeilenergebnis = Ersetzt | Unberuehrt
