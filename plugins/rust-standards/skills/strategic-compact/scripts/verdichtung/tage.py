"""Eine Dauer in Tagen."""

from dataclasses import dataclass
from typing import Self

from .grenzen import ZahlFehler

_HOECHSTENS = 36_500


@dataclass(frozen=True)
class Tage:
    """Mindestens ein Tag."""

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
    def aufbewahrung(cls) -> Self:
        """Vorgabe: so lange bleiben Zustandsdateien alter Sitzungen liegen."""
        return cls(14)
