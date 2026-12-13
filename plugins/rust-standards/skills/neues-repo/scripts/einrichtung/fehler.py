"""Was beim Einrichten scheitern kann, als Union mit einem Typ je Fall."""

from dataclasses import dataclass
from enum import Enum, auto
from typing import Self

from .platzhalter import Platzhalter
from .ursache import Ursache
from .vorlagendatei import Vorlagendatei


class NameFehler(Enum):
    """Warum ein Text nicht als Name eines Repos und einer Crate taugt."""

    KEIN_SNAKE_CASE = auto()
    VERGEBEN = auto()


class ZielFehler(Enum):
    """Warum ein Text nicht als Ziel taugt."""

    LEER = auto()
    STEUERZEICHEN = auto()


class Fundlage(Enum):
    """Wie ein Platzhalter vorliegt, der genau einmal da sein müsste."""

    FEHLT = auto()
    MEHRFACH = auto()


@dataclass(frozen=True)
class PlatzhalterFehler:
    """Ein Platzhalter steht nicht genau einmal in seiner Datei."""

    datei: Vorlagendatei
    platzhalter: Platzhalter
    lage: Fundlage

    @classmethod
    def new(cls, datei: Vorlagendatei, platzhalter: Platzhalter, lage: Fundlage) -> Self:
        """Welcher Platzhalter wo und wie."""
        return cls(datei, platzhalter, lage)


@dataclass(frozen=True)
class DateiLeer:
    """Eine Datei enthält keinen Text."""

    datei: Vorlagendatei

    @classmethod
    def new(cls, datei: Vorlagendatei) -> Self:
        """Welche Datei."""
        return cls(datei)


@dataclass(frozen=True)
class LeseFehler:
    """Eine Datei fehlt oder lässt sich nicht lesen."""

    datei: Vorlagendatei
    ursache: Ursache

    @classmethod
    def new(cls, datei: Vorlagendatei, ursache: Ursache) -> Self:
        """Welche Datei und warum."""
        return cls(datei, ursache)


@dataclass(frozen=True)
class SchreibFehler:
    """Eine Datei ließ sich nicht schreiben."""

    datei: Vorlagendatei
    ursache: Ursache

    @classmethod
    def new(cls, datei: Vorlagendatei, ursache: Ursache) -> Self:
        """Welche Datei und warum."""
        return cls(datei, ursache)


type EingabeFehler = NameFehler | ZielFehler
type LadeFehler = DateiLeer | LeseFehler
type EintragFehler = PlatzhalterFehler | DateiLeer
type FuellFehler = EintragFehler | LadeFehler
type Fehler = FuellFehler | SchreibFehler
type AufrufFehler = EingabeFehler | Fehler
