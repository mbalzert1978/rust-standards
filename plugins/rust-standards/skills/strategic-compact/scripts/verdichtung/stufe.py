"""Bis zu welcher Stufe schon erinnert wurde."""

from dataclasses import dataclass
from enum import Enum, auto
from typing import Self

from .grenzen import Aus, ZahlFehler
from .tokens import Tokens

_HOECHSTENS = 1_000_000


class Scharf(Enum):
    """Der Kontext liegt unter der Schwelle; die nächste Überschreitung erinnert."""

    SCHARF = auto()


@dataclass(frozen=True, order=True)
class Stufe:
    """0 an der Schwelle, dann eine mehr je Abstand Wachstum."""

    nummer: int

    @classmethod
    def new(cls, nummer: int) -> Self | ZahlFehler:
        """Prüft die Grenzen."""
        if nummer < 0:
            return ZahlFehler.ZU_KLEIN
        if nummer > _HOECHSTENS:
            return ZahlFehler.ZU_GROSS
        return cls(nummer)

    @classmethod
    def erreicht(cls, tokens: Tokens, schwelle: Tokens, abstand: Tokens | Aus) -> Self | Scharf:
        """Die Stufe zu dieser Menge; ohne Abstand gibt es nur Stufe 0."""
        if tokens < schwelle:
            return Scharf.SCHARF
        match abstand:
            case Aus.AUS:
                return cls(0)
            case Tokens():
                ueber = tokens.anzahl - schwelle.anzahl
                return cls(min(ueber // abstand.anzahl, _HOECHSTENS))


type Erinnerungsstand = Stufe | Scharf
