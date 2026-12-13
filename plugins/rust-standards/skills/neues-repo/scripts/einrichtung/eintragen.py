"""Regel: ein Projekt an der Stelle eines Platzhalters in eine Datei eintragen."""

from .fehler import DateiLeer, Fundlage, PlatzhalterFehler
from .platzhalter import Platzhalter
from .projekt import Projekt
from .textdatei import Textdatei

_UMBRUCH = "\n"
_ENDE_DES_ZIELS = ">"


def eintragen(
    projekt: Projekt, platzhalter: Platzhalter, vorher: Textdatei
) -> Textdatei | PlatzhalterFehler | DateiLeer:
    """Die Datei mit dem Wert des Projekts; was in der Zeile dahinter steht, bleibt."""
    zeilen = vorher.text.split(_UMBRUCH)
    match [nr for nr, zeile in enumerate(zeilen) if zeile.startswith(platzhalter.value)]:
        case [nr]:
            rest = zeilen[nr].removeprefix(platzhalter.value)
        case []:
            return PlatzhalterFehler.new(vorher.datei, platzhalter, Fundlage.FEHLT)
        case _:
            return PlatzhalterFehler.new(vorher.datei, platzhalter, Fundlage.MEHRFACH)

    match platzhalter:
        case Platzhalter.TITEL:
            zeilen[nr] = f"# {projekt.name.text}{rest}"
        case Platzhalter.CRATE:
            zeilen[nr] = f'name = "{projekt.name.text}"{rest}'
        case Platzhalter.ZIEL:
            _, ende, dahinter = rest.partition(_ENDE_DES_ZIELS)
            if not ende:
                return PlatzhalterFehler.new(vorher.datei, platzhalter, Fundlage.FEHLT)
            zeilen[nr] = f"{projekt.ziel.text}{dahinter}"
    return Textdatei.new(vorher.datei, _UMBRUCH.join(zeilen))
