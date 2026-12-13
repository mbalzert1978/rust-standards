"""Ein Platzhalter der Vorlage."""

import re
from dataclasses import dataclass

from .fehler import PlatzhalterUnklar


@dataclass(frozen=True)
class Platzhalter:
    """Eine Stelle, die in ihrer Datei genau einmal vorkommt."""

    bezeichnung: str
    muster: re.Pattern[str]

    def ersetzen(self, datei: str, text: str, wert: str) -> str:
        """Der Text mit dem Wert an der Stelle des Platzhalters."""
        # Als Funktion übergeben, damit re im Wert keine Verweise wie \1 auswertet.
        neu, treffer = self.muster.subn(lambda _: wert, text)
        if treffer != 1:
            raise PlatzhalterUnklar(datei, self.bezeichnung, treffer)
        return neu
