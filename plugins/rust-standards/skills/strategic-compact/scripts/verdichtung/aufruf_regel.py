"""Regel: was die Zahl der Aufrufe auslöst."""

from typing import assert_never

from .aufrufe import Aufrufe
from .einstellungen import Aufrufeinstellungen
from .grenzen import Aus
from .hinweis import Aufrufhinweis, SchwelleErreicht, Stille, Zwischenstand


def aufrufhinweis(aufrufe: Aufrufe, einstellungen: Aufrufeinstellungen) -> Aufrufhinweis | Stille:
    """Ein Hinweis an der Schwelle, danach einer je Abstand."""
    ueber = aufrufe.anzahl - einstellungen.schwelle.anzahl
    if ueber == 0:
        return SchwelleErreicht.new(aufrufe)
    abstand = einstellungen.abstand
    match abstand:
        case Aus.AUS:
            return Stille.STILLE
        case Aufrufe():
            faellig = ueber > 0 and ueber % abstand.anzahl == 0
            return Zwischenstand.new(aufrufe) if faellig else Stille.STILLE
        case _:
            assert_never(abstand)
