"""Der Wortlaut der Ergebnisse für den Menschen."""

from dataclasses import dataclass
from typing import Self, assert_never

from .erfolg import Eingerichtet
from .fehler import (
    AufrufFehler,
    DateiLeer,
    EingabeFehler,
    Fundlage,
    LeseFehler,
    NameFehler,
    PlatzhalterFehler,
    SchreibFehler,
    ZielFehler,
)
from .vorlagendatei import Vorlagendatei

_TRENNER = ", "

_UNGUELTIG: dict[EingabeFehler, str] = {
    NameFehler.KEIN_SNAKE_CASE: "Der Name muss snake_case sein, etwa mein_projekt",
    NameFehler.VERGEBEN: "Der Name geht nicht: Vorlage, Rust oder Cargo benutzen ihn schon",
    ZielFehler.LEER: "Das Ziel ist leer",
    ZielFehler.STEUERZEICHEN: "Das Ziel enthält Steuerzeichen",
}
_FUNDLAGE = {
    Fundlage.FEHLT: "fehlt",
    Fundlage.MEHRFACH: "steht mehrfach da",
}


@dataclass(frozen=True)
class Meldung:
    """Ein Satz ohne Punkt am Ende; er entsteht nur aus einem Ergebnis, nie aus freiem Text."""

    text: str

    @classmethod
    def new(cls, ergebnis: Eingerichtet | AufrufFehler) -> Self:
        """Der Satz zu diesem Ergebnis."""
        match ergebnis:
            case Eingerichtet.EINGERICHTET:
                dateien = _TRENNER.join(str(datei.value) for datei in Vorlagendatei)
                return cls(f"Geschrieben: {dateien}")
            case NameFehler() | ZielFehler() as fehler:
                return cls(_UNGUELTIG[fehler])
            case PlatzhalterFehler(datei=datei, platzhalter=platzhalter, lage=lage):
                return cls(f"{datei.value}: Platzhalter {platzhalter.value!r} {_FUNDLAGE[lage]}")
            case DateiLeer(datei=datei):
                return cls(f"{datei.value} ist leer")
            case LeseFehler(datei=datei, ursache=ursache):
                return cls(f"{datei.value} ist nicht lesbar: {ursache.text}")
            case SchreibFehler(datei=datei, ursache=ursache):
                return cls(f"{datei.value} wurde nicht geschrieben: {ursache.text}")
            case _:
                assert_never(ergebnis)
