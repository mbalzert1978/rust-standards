"""Regel: ein Projekt an der Stelle eines Platzhalters in eine Datei eintragen."""

from typing import assert_never

from .fehler import EintragFehler, Fundlage, PlatzhalterFehler
from .platzhalter import Platzhalter
from .projekt import Projekt
from .textdatei import Textdatei

_UMBRUCH = "\n"
_ENDE_DES_ZIELS = ">"


def eintragen(
    projekt: Projekt, platzhalter: Platzhalter, vorher: Textdatei
) -> Textdatei | EintragFehler:
    """Die Datei mit dem Wert des Projekts; was in der Zeile dahinter steht, bleibt."""
    zeilen = vorher.text.split(_UMBRUCH)
    treffer = [nr for nr, zeile in enumerate(zeilen) if zeile.startswith(platzhalter.value)]
    match treffer:
        case [nr]:
            rest = zeilen[nr].removeprefix(platzhalter.value)
        case []:
            return PlatzhalterFehler.new(vorher.datei, platzhalter, Fundlage.FEHLT)
        case [_, _, *_]:
            return PlatzhalterFehler.new(vorher.datei, platzhalter, Fundlage.MEHRFACH)
        case _:
            # mypy rechnet bei Listen nicht mit der Länge, darum hier kein assert_never.
            raise AssertionError(f"unreachable: {treffer}")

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
        case _:
            assert_never(platzhalter)
    return Textdatei.new(vorher.datei, _UMBRUCH.join(zeilen))
