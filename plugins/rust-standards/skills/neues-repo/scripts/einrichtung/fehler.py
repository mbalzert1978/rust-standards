"""Was beim Einrichten scheitern kann, als Union mit einem Record je Fall."""

from dataclasses import dataclass
from enum import Enum, auto
from typing import Self

from .eingabe import Eingabe
from .platzhalter import Platzhalter
from .vorlagendatei import Vorlagendatei


class Namensgrund(Enum):
    """Warum ein Name nicht geht."""

    KEIN_SNAKE_CASE = auto()
    VERGEBEN = auto()


class Fundlage(Enum):
    """Wie ein Platzhalter vorliegt, der genau einmal da sein müsste."""

    FEHLT = auto()
    MEHRFACH = auto()


@dataclass(frozen=True)
class Ursache:
    """Die Meldung des Systems."""

    text: str

    @classmethod
    def new(cls, text: str) -> Self:
        """Übernimmt die Meldung unverändert."""
        return cls(text)


@dataclass(frozen=True)
class NameUngueltig:
    """Die Eingabe taugt nicht als Name eines Repos und einer Crate."""

    eingabe: Eingabe
    grund: Namensgrund

    @classmethod
    def new(cls, eingabe: Eingabe, grund: Namensgrund) -> Self:
        """Die abgelehnte Eingabe und der Grund."""
        return cls(eingabe, grund)


@dataclass(frozen=True)
class ZielLeer:
    """Das Ziel enthält keinen Text."""

    @classmethod
    def new(cls) -> Self:
        """Der Fall trägt keine Daten."""
        return cls()


@dataclass(frozen=True)
class PlatzhalterUnklar:
    """Ein Platzhalter steht nicht genau einmal in seiner Datei."""

    datei: Vorlagendatei
    platzhalter: Platzhalter
    lage: Fundlage

    @classmethod
    def new(cls, datei: Vorlagendatei, platzhalter: Platzhalter, lage: Fundlage) -> Self:
        """Welcher Platzhalter wo und wie."""
        return cls(datei, platzhalter, lage)


@dataclass(frozen=True)
class DateiUnlesbar:
    """Eine Datei fehlt oder lässt sich nicht lesen."""

    datei: Vorlagendatei
    ursache: Ursache

    @classmethod
    def new(cls, datei: Vorlagendatei, ursache: Ursache) -> Self:
        """Welche Datei und warum."""
        return cls(datei, ursache)


@dataclass(frozen=True)
class DateiNichtGeschrieben:
    """Eine Datei ließ sich nicht schreiben."""

    datei: Vorlagendatei
    ursache: Ursache

    @classmethod
    def new(cls, datei: Vorlagendatei, ursache: Ursache) -> Self:
        """Welche Datei und warum."""
        return cls(datei, ursache)


type Fehler = NameUngueltig | ZielLeer | PlatzhalterUnklar | DateiUnlesbar | DateiNichtGeschrieben
