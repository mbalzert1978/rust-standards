"""Anwendungsfall: ein Projekt in den Klon der Vorlage eintragen."""

from .ablage import Ablage
from .liesmich import DATEI, liesmich
from .projekt import Projekt
from .vorlage import FUELLUNGEN


def einrichten(projekt: Projekt, ablage: Ablage) -> tuple[str, ...]:
    """Füllt alle Dateien und nennt sie.

    Geschrieben wird erst, wenn jeder Platzhalter gefunden ist.
    """
    texte = {
        datei: fuellen(datei, ablage.lesen(datei), projekt) for datei, fuellen in FUELLUNGEN.items()
    }
    texte[DATEI] = liesmich(projekt)
    for datei, text in texte.items():
        ablage.schreiben(datei, text)
    return tuple(texte)
