"""Wann der Hook erinnert."""

from dataclasses import dataclass
from typing import Self, assert_never

from .aufrufe import Aufrufe, Aufrufgrenze
from .kontextfenster import Kontextfenster
from .tage import Tage
from .tokens import Tokengrenze


@dataclass(frozen=True)
class Kontexteinstellungen:
    """Schwelle je Fenster und Wachstum bis zur nächsten Erinnerung."""

    klein: Tokengrenze
    gross: Tokengrenze
    abstand: Tokengrenze

    @classmethod
    def new(cls, klein: Tokengrenze, gross: Tokengrenze, abstand: Tokengrenze) -> Self:
        """Alle Werte sind schon geprüft."""
        return cls(klein, gross, abstand)

    def schwelle(self, fenster: Kontextfenster) -> Tokengrenze:
        """Die Schwelle für dieses Fenster."""
        match fenster:
            case Kontextfenster.KLEIN:
                return self.klein
            case Kontextfenster.GROSS:
                return self.gross
            case _:
                assert_never(fenster)


@dataclass(frozen=True)
class Aufrufeinstellungen:
    """Aufrufe bis zum ersten Hinweis und zwischen den folgenden."""

    schwelle: Aufrufe
    abstand: Aufrufgrenze

    @classmethod
    def new(cls, schwelle: Aufrufe, abstand: Aufrufgrenze) -> Self:
        """Alle Werte sind schon geprüft."""
        return cls(schwelle, abstand)


@dataclass(frozen=True)
class Einstellungen:
    """Alles, was sich einstellen lässt."""

    kontext: Kontexteinstellungen
    aufrufe: Aufrufeinstellungen
    aufbewahrung: Tage

    @classmethod
    def new(
        cls, kontext: Kontexteinstellungen, aufrufe: Aufrufeinstellungen, aufbewahrung: Tage
    ) -> Self:
        """Alle Werte sind schon geprüft."""
        return cls(kontext, aufrufe, aufbewahrung)
