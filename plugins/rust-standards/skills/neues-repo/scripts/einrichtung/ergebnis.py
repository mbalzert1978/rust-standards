"""Was beim Einrichten gelingt."""

from dataclasses import dataclass
from typing import Self

from .vorlagendatei import Vorlagendatei


@dataclass(frozen=True)
class Geschrieben:
    """Eine Datei ist geschrieben."""

    datei: Vorlagendatei

    @classmethod
    def new(cls, datei: Vorlagendatei) -> Self:
        """Welche Datei."""
        return cls(datei)


@dataclass(frozen=True)
class Eingerichtet:
    """Der Klon ist eingerichtet."""

    dateien: tuple[Vorlagendatei, ...]

    @classmethod
    def new(cls, dateien: tuple[Vorlagendatei, ...]) -> Self:
        """Die geschriebenen Dateien."""
        return cls(dateien)
