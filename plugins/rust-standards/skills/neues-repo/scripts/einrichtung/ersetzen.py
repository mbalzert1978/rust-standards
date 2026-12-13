"""Regel: eine Ersetzung auf eine Zeile anwenden."""

from .ersetzung import Ersetzung
from .platzhalter import GanzeZeile, Zeilenanfang
from .zeile import Zeile
from .zeilenergebnis import Ersetzt, Unberuehrt, Zeilenergebnis


def ersetzen(ersetzung: Ersetzung, zeile: Zeile) -> Zeilenergebnis:
    """Setzt den Wert ein, wenn der Platzhalter in der Zeile steht."""
    wert = ersetzung.wert.text
    match ersetzung.platzhalter:
        case GanzeZeile(zeile=gesucht) if zeile == gesucht:
            return Ersetzt.new(Zeile.new(wert))
        case Zeilenanfang(beginn=beginn, ende=ende) if zeile.text.startswith(beginn.text):
            match zeile.text.removeprefix(beginn.text).split(ende.text, maxsplit=1):
                case [_, rest]:
                    return Ersetzt.new(Zeile.new(wert + rest))
    return Unberuehrt.new(zeile)
