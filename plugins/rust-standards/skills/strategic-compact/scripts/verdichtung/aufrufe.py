"""Eine Anzahl Werkzeugaufrufe."""

from dataclasses import dataclass
from typing import Self, assert_never

from .grenzen import Aus, ZahlFehler

_HOECHSTENS = 1_000_000


@dataclass(frozen=True, order=True)
class Aufrufe:
    """Mindestens ein Aufruf."""

    anzahl: int

    @classmethod
    def new(cls, anzahl: int) -> Self | ZahlFehler:
        """Prüft die Grenzen; mehr als die Obergrenze kann nur eine kaputte Datei nennen."""
        if anzahl < 1:
            return ZahlFehler.ZU_KLEIN
        if anzahl > _HOECHSTENS:
            return ZahlFehler.ZU_GROSS
        return cls(anzahl)

    @classmethod
    def erster(cls) -> Self:
        """Der erste Aufruf einer Sitzung."""
        return cls(1)

    @classmethod
    def schwelle(cls) -> Self:
        """Vorgabe: Aufrufe bis zum ersten Hinweis."""
        return cls(50)

    @classmethod
    def abstand(cls) -> Self:
        """Vorgabe: Aufrufe zwischen zwei Hinweisen danach."""
        return cls(25)

    def naechster(self) -> Self:
        """Einer mehr; an der Obergrenze beginnt die Zählung neu."""
        mehr = type(self).new(self.anzahl + 1)
        match mehr:
            case Aufrufe():
                return mehr
            case ZahlFehler():
                return self.erster()
            case _:
                assert_never(mehr)


type Aufrufgrenze = Aufrufe | Aus
