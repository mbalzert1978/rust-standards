"""Regel: was der Stand des Kontexts auslöst."""

from dataclasses import dataclass
from enum import Enum, auto
from typing import Self

from .einstellungen import Kontexteinstellungen
from .grenzen import Aus
from .hinweis import KontextVoll, Stille
from .kontextfenster import Kontextfenster
from .kontextstand import Kontextstand
from .stufe import Erinnerungsstand, Scharf, Stufe


class Schaerfen(Enum):
    """Der Kontext ist geschrumpft, etwa nach `/compact`; die nächste Schwelle zählt wieder."""

    SCHAERFEN = auto()


@dataclass(frozen=True)
class Erinnern:
    """Eine neue Stufe ist erreicht: merken und hinweisen."""

    stufe: Stufe
    hinweis: KontextVoll

    @classmethod
    def new(cls, stufe: Stufe, hinweis: KontextVoll) -> Self:
        """Die neue Stufe und ihr Hinweis."""
        return cls(stufe, hinweis)


type Kontextschritt = Erinnern | Schaerfen | Stille


def kontextschritt(
    stand: Kontextstand, einstellungen: Kontexteinstellungen, zuletzt: Erinnerungsstand
) -> Kontextschritt:
    """Erinnert je Stufe einmal und schärft neu, sobald der Kontext unter die Schwelle fällt."""
    fenster = Kontextfenster.new(stand)
    match einstellungen.schwelle(fenster):
        case Aus.AUS:
            return Stille.STILLE
        case schwelle:
            jetzt = Stufe.erreicht(stand.tokens, schwelle, einstellungen.abstand)
    match jetzt, zuletzt:
        case Scharf(), Stufe():
            return Schaerfen.SCHAERFEN
        case Stufe() as neu, Stufe() as alt if neu > alt:
            return Erinnern.new(neu, KontextVoll.new(stand.tokens, fenster))
        case Stufe() as neu, Scharf():
            return Erinnern.new(neu, KontextVoll.new(stand.tokens, fenster))
        case _:
            return Stille.STILLE
