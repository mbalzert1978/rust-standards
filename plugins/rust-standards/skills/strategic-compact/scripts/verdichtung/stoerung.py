"""Was beim Merken scheitern kann; es hält den Hook nie auf."""

from dataclasses import dataclass
from enum import Enum, auto
from typing import Self


class Gemerkt(Enum):
    """Der Zustand ist gespeichert."""

    GEMERKT = auto()


@dataclass(frozen=True)
class Ursache:
    """Art und Meldung eines Systemfehlers; durch die Art nie leer."""

    text: str

    @classmethod
    def new(cls, fehler: OSError) -> Self:
        """Nur ein echter Systemfehler wird zur Ursache, kein freier Text."""
        return cls(f"{type(fehler).__name__}: {fehler}")


@dataclass(frozen=True)
class SchreibFehler:
    """Der Zustand der Sitzung ließ sich nicht speichern."""

    ursache: Ursache

    @classmethod
    def new(cls, ursache: Ursache) -> Self:
        """Warum."""
        return cls(ursache)


@dataclass(frozen=True)
class AufraeumFehler:
    """Eine alte Zustandsdatei ließ sich nicht entfernen."""

    ursache: Ursache

    @classmethod
    def new(cls, ursache: Ursache) -> Self:
        """Warum."""
        return cls(ursache)


type Stoerung = SchreibFehler | AufraeumFehler
