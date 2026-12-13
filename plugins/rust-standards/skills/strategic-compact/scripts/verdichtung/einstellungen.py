"""Wann der Hook erinnert."""

from dataclasses import dataclass
from typing import Self

from .aufrufe import Aufrufe
from .grenzen import Aus
from .kontextfenster import Kontextfenster
from .tage import Tage
from .tokens import Tokens


@dataclass(frozen=True)
class Kontexteinstellungen:
    """Schwelle je Fenster und Wachstum bis zur nächsten Erinnerung."""

    klein: Tokens | Aus
    gross: Tokens | Aus
    abstand: Tokens | Aus

    @classmethod
    def new(cls, klein: Tokens | Aus, gross: Tokens | Aus, abstand: Tokens | Aus) -> Self:
        """Alle Werte sind schon geprüft."""
        return cls(klein, gross, abstand)

    def schwelle(self, fenster: Kontextfenster) -> Tokens | Aus:
        """Die Schwelle für dieses Fenster."""
        match fenster:
            case Kontextfenster.KLEIN:
                return self.klein
            case Kontextfenster.GROSS:
                return self.gross


@dataclass(frozen=True)
class Aufrufeinstellungen:
    """Aufrufe bis zum ersten Hinweis und zwischen den folgenden."""

    schwelle: Aufrufe
    abstand: Aufrufe | Aus

    @classmethod
    def new(cls, schwelle: Aufrufe, abstand: Aufrufe | Aus) -> Self:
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
