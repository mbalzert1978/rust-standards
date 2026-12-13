"""Anwendungsfall: ein Projekt in den Klon der Vorlage eintragen."""

from typing import assert_never

from .ablage import Ablage
from .eintragen import eintragen
from .erfolg import Eingerichtet, Geschrieben
from .fehler import (
    DateiLeer,
    Fehler,
    FuellFehler,
    LeseFehler,
    PlatzhalterFehler,
    SchreibFehler,
)
from .liesmich import liesmich
from .platzhalter import Platzhalter
from .projekt import Projekt
from .textdatei import Textdatei
from .vorlagendatei import Vorlagendatei


def einrichten(projekt: Projekt, ablage: Ablage) -> Eingerichtet | Fehler:
    """Füllt alle Dateien; geschrieben wird erst, wenn jeder Platzhalter gefunden ist."""
    gefuellt: list[Textdatei] = []
    for datei in Vorlagendatei:
        ergebnis = _fuellen(datei, projekt, ablage)
        match ergebnis:
            case Textdatei():
                gefuellt.append(ergebnis)
            case PlatzhalterFehler() | DateiLeer() | LeseFehler():
                return ergebnis
            case _:
                assert_never(ergebnis)
    return _alle_schreiben(gefuellt, ablage)


def _alle_schreiben(gefuellt: list[Textdatei], ablage: Ablage) -> Eingerichtet | SchreibFehler:
    for textdatei in gefuellt:
        ergebnis = ablage.schreiben(textdatei)
        match ergebnis:
            case Geschrieben.GESCHRIEBEN:
                continue
            case SchreibFehler():
                return ergebnis
            case _:
                assert_never(ergebnis)
    return Eingerichtet.EINGERICHTET


def _fuellen(datei: Vorlagendatei, projekt: Projekt, ablage: Ablage) -> Textdatei | FuellFehler:
    match datei:
        case Vorlagendatei.README:
            return liesmich(projekt)
        case Vorlagendatei.CLAUDE | Vorlagendatei.CONTEXT:
            return _platzhalter_fuellen(
                (Platzhalter.TITEL, Platzhalter.ZIEL), datei, projekt, ablage
            )
        case Vorlagendatei.CARGO_TOML | Vorlagendatei.CARGO_LOCK:
            return _platzhalter_fuellen((Platzhalter.CRATE,), datei, projekt, ablage)
        case _:
            assert_never(datei)


def _platzhalter_fuellen(
    platzhalter: tuple[Platzhalter, ...], datei: Vorlagendatei, projekt: Projekt, ablage: Ablage
) -> Textdatei | FuellFehler:
    ergebnis: Textdatei | FuellFehler = ablage.lesen(datei)
    for stelle in platzhalter:
        match ergebnis:
            case Textdatei():
                ergebnis = eintragen(projekt, stelle, ergebnis)
            case PlatzhalterFehler() | DateiLeer() | LeseFehler():
                return ergebnis
            case _:
                assert_never(ergebnis)
    return ergebnis
