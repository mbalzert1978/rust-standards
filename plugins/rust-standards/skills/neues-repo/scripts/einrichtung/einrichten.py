"""Anwendungsfall: ein Projekt in den Klon der Vorlage eintragen."""

from .ablage import Ablage
from .dateitext import Dateitext
from .ergebnis import Eingerichtet, Geschrieben
from .ersetzung import Ersetzung
from .fehler import DateiNichtGeschrieben, DateiUnlesbar, PlatzhalterUnklar
from .fuellen import fuellen
from .liesmich import liesmich
from .projekt import Projekt
from .vorlage import im_dokument, im_manifest
from .vorlagendatei import Vorlagendatei


def einrichten(
    projekt: Projekt, ablage: Ablage
) -> Eingerichtet | PlatzhalterUnklar | DateiUnlesbar | DateiNichtGeschrieben:
    """Füllt alle Dateien; geschrieben wird erst, wenn jeder Platzhalter gefunden ist."""
    texte: dict[Vorlagendatei, Dateitext] = {}
    for datei in Vorlagendatei:
        match _neuer_text(datei, projekt, ablage):
            case Dateitext() as text:
                texte[datei] = text
            case fehler:
                return fehler
    return _alle_schreiben(texte, ablage)


def _neuer_text(
    datei: Vorlagendatei, projekt: Projekt, ablage: Ablage
) -> Dateitext | PlatzhalterUnklar | DateiUnlesbar:
    match datei:
        case Vorlagendatei.CLAUDE | Vorlagendatei.CONTEXT:
            return _gefuellt(datei, im_dokument(projekt), ablage)
        case Vorlagendatei.CARGO_TOML | Vorlagendatei.CARGO_LOCK:
            return _gefuellt(datei, im_manifest(projekt), ablage)
        case Vorlagendatei.README:
            return liesmich(projekt)


def _gefuellt(
    datei: Vorlagendatei, ersetzungen: tuple[Ersetzung, ...], ablage: Ablage
) -> Dateitext | PlatzhalterUnklar | DateiUnlesbar:
    match ablage.lesen(datei):
        case Dateitext() as text:
            return fuellen(datei, text, ersetzungen)
        case fehler:
            return fehler


def _alle_schreiben(
    texte: dict[Vorlagendatei, Dateitext], ablage: Ablage
) -> Eingerichtet | DateiNichtGeschrieben:
    for datei, text in texte.items():
        match ablage.schreiben(datei, text):
            case Geschrieben():
                continue
            case fehler:
                return fehler
    return Eingerichtet.new(tuple(texte))
