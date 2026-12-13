"""Woran der Hook erinnert; den Wortlaut kennt `ausgabe.py`."""

from dataclasses import dataclass
from enum import Enum, auto
from typing import Self

from .aufrufe import Aufrufe
from .kontextfenster import Kontextfenster
from .tokens import Tokens


class Stille(Enum):
    """Es gibt nichts zu sagen."""

    STILLE = auto()


@dataclass(frozen=True)
class KontextVoll:
    """Der Kontext hat eine neue Stufe erreicht."""

    tokens: Tokens
    fenster: Kontextfenster

    @classmethod
    def new(cls, tokens: Tokens, fenster: Kontextfenster) -> Self:
        """Wie viel in welchem Fenster."""
        return cls(tokens, fenster)


@dataclass(frozen=True)
class SchwelleErreicht:
    """Die Sitzung hat die Schwelle der Aufrufe erreicht."""

    aufrufe: Aufrufe

    @classmethod
    def new(cls, aufrufe: Aufrufe) -> Self:
        """Wie viele Aufrufe."""
        return cls(aufrufe)


@dataclass(frozen=True)
class Zwischenstand:
    """Seit dem letzten Hinweis kam wieder ein Abstand Aufrufe dazu."""

    aufrufe: Aufrufe

    @classmethod
    def new(cls, aufrufe: Aufrufe) -> Self:
        """Wie viele Aufrufe."""
        return cls(aufrufe)


type Aufrufhinweis = SchwelleErreicht | Zwischenstand
type Hinweis = KontextVoll | Aufrufhinweis
