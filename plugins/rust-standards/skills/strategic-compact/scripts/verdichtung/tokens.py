"""Eine Menge Tokens."""

from dataclasses import dataclass
from typing import Self

from .grenzen import Aus, ZahlFehler

_HOECHSTENS = 1_000_000_000


@dataclass(frozen=True, order=True)
class Tokens:
    """Mindestens ein Token."""

    anzahl: int

    @classmethod
    def new(cls, anzahl: int) -> Self | ZahlFehler:
        """Prüft die Grenzen."""
        if anzahl < 1:
            return ZahlFehler.ZU_KLEIN
        if anzahl > _HOECHSTENS:
            return ZahlFehler.ZU_GROSS
        return cls(anzahl)

    @classmethod
    def schwelle_klein(cls) -> Self:
        """Vorgabe: erste Erinnerung im kleinen Fenster."""
        return cls(160_000)

    @classmethod
    def schwelle_gross(cls) -> Self:
        """Vorgabe: erste Erinnerung im großen Fenster."""
        return cls(250_000)

    @classmethod
    def abstand(cls) -> Self:
        """Vorgabe: Wachstum bis zur nächsten Erinnerung."""
        return cls(60_000)


type Tokengrenze = Tokens | Aus
