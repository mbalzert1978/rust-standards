# /// script
# requires-python = ">=3.13"
# dependencies = []
# ///
"""Nur Klebstoff: liest die Argumente, ruft den Anwendungsfall, macht daraus den Exit-Code."""

import sys
from argparse import ArgumentParser, Namespace
from enum import IntEnum
from pathlib import Path
from typing import assert_never

from einrichtung import (
    AufrufFehler,
    DateiLeer,
    Eingerichtet,
    Klon,
    LeseFehler,
    Meldung,
    NameFehler,
    PlatzhalterFehler,
    Projekt,
    RepoName,
    SchreibFehler,
    Ziel,
    ZielFehler,
    einrichten,
)


class Ende(IntEnum):
    """Der Exit-Code."""

    FERTIG = 0
    FEHLGESCHLAGEN = 1


def argumente() -> Namespace:
    """Die Argumente der Befehlszeile, roh; `new` der Fachwerte prüft sie."""
    parser = ArgumentParser(
        description="Setzt Name und Ziel in einen frischen Klon von rust-vorlage ein."
    )
    parser.add_argument("--name", required=True, help="Name des Repos in snake_case")
    parser.add_argument("--ziel", required=True, help="was das Programm tut und für wen")
    parser.add_argument("--repo", type=Path, default=Path(), help="Ordner des Klons")
    return parser.parse_args()


def ausfuehren(roh: Namespace) -> Eingerichtet | AufrufFehler:
    """Baut das Projekt und richtet den Klon ein."""
    name = RepoName.new(roh.name)
    ziel = Ziel.new(roh.ziel)
    match name:
        case NameFehler():
            return name
        case RepoName():
            pass
        case _:
            assert_never(name)
    match ziel:
        case ZielFehler():
            return ziel
        case Ziel():
            return einrichten(Projekt.new(name, ziel), Klon(roh.repo))
        case _:
            assert_never(ziel)


def main() -> Ende:
    """Zeigt das Ergebnis."""
    ergebnis = ausfuehren(argumente())
    meldung = Meldung.new(ergebnis)
    match ergebnis:
        case Eingerichtet.EINGERICHTET:
            print(meldung.text)
            return Ende.FERTIG
        case (
            NameFehler()
            | ZielFehler()
            | PlatzhalterFehler()
            | DateiLeer()
            | LeseFehler()
            | SchreibFehler()
        ):
            print(f"Fehler: {meldung.text}", file=sys.stderr)
            return Ende.FEHLGESCHLAGEN
        case _:
            assert_never(ergebnis)


if __name__ == "__main__":
    sys.exit(main())
