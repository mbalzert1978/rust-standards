"""Der Wortlaut der Ergebnisse für den Menschen."""

from dataclasses import dataclass
from typing import Self

from .ergebnis import Eingerichtet
from .fehler import (
    DateiNichtGeschrieben,
    DateiUnlesbar,
    Fehler,
    Fundlage,
    Namensgrund,
    NameUngueltig,
    PlatzhalterUnklar,
    ZielLeer,
)
from .platzhalter import GanzeZeile, Platzhalter, Zeilenanfang


@dataclass(frozen=True)
class Meldung:
    """Ein Satz ohne Punkt am Ende."""

    text: str

    @classmethod
    def new(cls, text: str) -> Self:
        """Übernimmt den Satz unverändert."""
        return cls(text)

    @classmethod
    def zu(cls, ergebnis: Eingerichtet | Fehler) -> Self:
        """Der Satz zu diesem Ergebnis."""
        match ergebnis:
            case Eingerichtet(dateien=dateien):
                return cls.new("Geschrieben: " + ", ".join(str(datei.value) for datei in dateien))
            case NameUngueltig(eingabe=eingabe, grund=grund):
                return cls.new(f"Name {eingabe.text!r} geht nicht: {_NAMENSGRUND[grund]}")
            case ZielLeer():
                return cls.new("Das Ziel ist leer")
            case PlatzhalterUnklar(datei=datei, platzhalter=platzhalter, lage=lage):
                stelle = _stelle(platzhalter)
                return cls.new(f"{datei.value}: Platzhalter {stelle!r} {_FUNDLAGE[lage]}")
            case DateiUnlesbar(datei=datei, ursache=ursache):
                return cls.new(f"{datei.value} ist nicht lesbar: {ursache.text}")
            case DateiNichtGeschrieben(datei=datei, ursache=ursache):
                return cls.new(f"{datei.value} wurde nicht geschrieben: {ursache.text}")


_NAMENSGRUND = {
    Namensgrund.KEIN_SNAKE_CASE: "er muss snake_case sein, etwa mein_projekt",
    Namensgrund.VERGEBEN: "Vorlage, Rust oder Cargo benutzen ihn schon",
}

_FUNDLAGE = {
    Fundlage.FEHLT: "fehlt",
    Fundlage.MEHRFACH: "steht mehrfach da",
}


def _stelle(platzhalter: Platzhalter) -> str:
    match platzhalter:
        case GanzeZeile(zeile=zeile):
            return zeile.text
        case Zeilenanfang(beginn=beginn, ende=ende):
            return f"{beginn.text}…{ende.text}"
