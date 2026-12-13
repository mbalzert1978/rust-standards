"""Port: was sich der Hook von Aufruf zu Aufruf merkt."""

from typing import Protocol

from .aufrufe import Aufrufe
from .stoerung import AufraeumFehler, Gemerkt, SchreibFehler
from .stufe import Erinnerungsstand
from .tage import Tage


class Gedaechtnis(Protocol):
    """Was sich der Hook von Aufruf zu Aufruf merkt."""

    def naechster_aufruf(self) -> Aufrufe:
        """Der wievielte Aufruf dieser ist."""

    def aufrufe_merken(self, aufrufe: Aufrufe) -> Gemerkt | SchreibFehler:
        """Speichert die Zahl der Aufrufe."""

    def letzte_erinnerung(self) -> Erinnerungsstand:
        """Bis zu welcher Stufe schon erinnert wurde."""

    def erinnerung_merken(self, stand: Erinnerungsstand) -> Gemerkt | SchreibFehler:
        """Speichert die Stufe."""

    def aufraeumen(self, aufbewahrung: Tage) -> tuple[AufraeumFehler, ...]:
        """Entfernt den Zustand alter Sitzungen und nennt, was dabei scheiterte."""
