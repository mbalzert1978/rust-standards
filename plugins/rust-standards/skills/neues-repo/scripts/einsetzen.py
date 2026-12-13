# /// script
# requires-python = ">=3.13"
# dependencies = []
# ///
"""Nur Klebstoff: liest die Argumente, ruft den Anwendungsfall, macht daraus den Exit-Code."""

import sys
from argparse import ArgumentParser
from dataclasses import dataclass
from enum import IntEnum
from pathlib import Path
from typing import Self

from einrichtung import (
    Eingabe,
    Eingerichtet,
    Fehler,
    Klon,
    Meldung,
    NameUngueltig,
    Projekt,
    RepoName,
    Ziel,
    ZielLeer,
    einrichten,
)


class Ende(IntEnum):
    """Der Exit-Code."""

    FERTIG = 0
    FEHLGESCHLAGEN = 1


@dataclass(frozen=True)
class Argumente:
    """Die Argumente der Befehlszeile."""

    name: Eingabe
    ziel: Eingabe
    klon: Klon

    @classmethod
    def new(cls) -> Self:
        """Liest sie mit argparse."""
        parser = ArgumentParser(
            description="Setzt Name und Ziel in einen frischen Klon von rust-vorlage ein."
        )
        parser.add_argument("--name", type=Eingabe.new, required=True, help="Name in snake_case")
        parser.add_argument("--ziel", type=Eingabe.new, required=True, help="was und für wen")
        parser.add_argument("--repo", type=Path, default=Path(), help="Ordner des Klons")
        werte = parser.parse_args()
        return cls(werte.name, werte.ziel, Klon(werte.repo))


def ausfuehren(argumente: Argumente) -> Eingerichtet | Fehler:
    """Baut das Projekt und richtet den Klon ein."""
    match RepoName.new(argumente.name):
        case NameUngueltig() as fehler:
            return fehler
        case name:
            pass
    match Ziel.new(argumente.ziel):
        case ZielLeer() as fehler_im_ziel:
            return fehler_im_ziel
        case ziel:
            return einrichten(Projekt.new(name, ziel), argumente.klon)


def main() -> Ende:
    """Zeigt das Ergebnis."""
    ergebnis = ausfuehren(Argumente.new())
    satz = Meldung.zu(ergebnis).text
    match ergebnis:
        case Eingerichtet():
            print(satz)
            return Ende.FERTIG
        case _:
            print(f"Fehler: {satz}", file=sys.stderr)
            return Ende.FEHLGESCHLAGEN


if __name__ == "__main__":
    sys.exit(main())
