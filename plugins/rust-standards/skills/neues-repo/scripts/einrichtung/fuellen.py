"""Regel: Platzhalter in einem Text ersetzen, jeder muss genau einmal da sein."""

from .dateitext import Dateitext
from .ersetzen import ersetzen
from .ersetzung import Ersetzung
from .fehler import Fundlage, PlatzhalterUnklar
from .vorlagendatei import Vorlagendatei
from .zeilenergebnis import Ersetzt


def fuellen(
    datei: Vorlagendatei, text: Dateitext, ersetzungen: tuple[Ersetzung, ...]
) -> Dateitext | PlatzhalterUnklar:
    """Der Text mit allen Werten an ihrer Stelle."""
    for ersetzung in ersetzungen:
        ergebnisse = [ersetzen(ersetzung, zeile) for zeile in text.zeilen]
        match [ergebnis for ergebnis in ergebnisse if isinstance(ergebnis, Ersetzt)]:
            case [_]:
                text = Dateitext.new(tuple(ergebnis.zeile for ergebnis in ergebnisse))
            case []:
                return PlatzhalterUnklar.new(datei, ersetzung.platzhalter, Fundlage.FEHLT)
            case _:
                return PlatzhalterUnklar.new(datei, ersetzung.platzhalter, Fundlage.MEHRFACH)
    return text
