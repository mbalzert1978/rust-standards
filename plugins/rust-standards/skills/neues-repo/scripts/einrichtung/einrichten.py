"""Anwendungsfall: ein Projekt in den Klon der Vorlage eintragen."""

from .ablage import Ablage
from .eintragen import eintragen
from .erfolg import Eingerichtet, Geschrieben
from .fehler import DateiLeer, LeseFehler, PlatzhalterFehler, SchreibFehler
from .liesmich import liesmich
from .platzhalter import Platzhalter
from .projekt import Projekt
from .textdatei import Textdatei
from .vorlagendatei import Vorlagendatei


def einrichten(
    projekt: Projekt, ablage: Ablage
) -> Eingerichtet | PlatzhalterFehler | DateiLeer | LeseFehler | SchreibFehler:
    """Füllt alle Dateien; geschrieben wird erst, wenn jeder Platzhalter gefunden ist."""
    gefuellt: list[Textdatei] = []
    for datei in Vorlagendatei:
        match _fuellen(datei, projekt, ablage):
            case Textdatei() as textdatei:
                gefuellt.append(textdatei)
            case fehler:
                return fehler
    for textdatei in gefuellt:
        match ablage.schreiben(textdatei):
            case Geschrieben.GESCHRIEBEN:
                continue
            case schreibfehler:
                return schreibfehler
    return Eingerichtet.EINGERICHTET


def _fuellen(
    datei: Vorlagendatei, projekt: Projekt, ablage: Ablage
) -> Textdatei | PlatzhalterFehler | DateiLeer | LeseFehler:
    platzhalter: tuple[Platzhalter, ...]
    match datei:
        case Vorlagendatei.README:
            return liesmich(projekt)
        case Vorlagendatei.CLAUDE | Vorlagendatei.CONTEXT:
            platzhalter = (Platzhalter.TITEL, Platzhalter.ZIEL)
        case Vorlagendatei.CARGO_TOML | Vorlagendatei.CARGO_LOCK:
            platzhalter = (Platzhalter.CRATE,)

    ergebnis: Textdatei | PlatzhalterFehler | DateiLeer | LeseFehler = ablage.lesen(datei)
    for stelle in platzhalter:
        match ergebnis:
            case Textdatei() as textdatei:
                ergebnis = eintragen(projekt, stelle, textdatei)
            case fehler:
                return fehler
    return ergebnis
