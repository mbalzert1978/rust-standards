"""Regel: was die Zahl der Aufrufe auslöst."""

from .aufrufe import Aufrufe
from .einstellungen import Aufrufeinstellungen
from .grenzen import Aus
from .hinweis import SchwelleErreicht, Stille, Zwischenstand


def aufrufhinweis(
    aufrufe: Aufrufe, einstellungen: Aufrufeinstellungen
) -> SchwelleErreicht | Zwischenstand | Stille:
    """Ein Hinweis an der Schwelle, danach einer je Abstand."""
    ueber = aufrufe.anzahl - einstellungen.schwelle.anzahl
    match einstellungen.abstand:
        case _ if ueber == 0:
            return SchwelleErreicht.new(aufrufe)
        case Aufrufe(anzahl=abstand) if ueber > 0 and ueber % abstand == 0:
            return Zwischenstand.new(aufrufe)
        case Aufrufe() | Aus.AUS:
            return Stille.STILLE
