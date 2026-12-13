"""Regel: was der Stand des Kontexts auslöst."""

from dataclasses import dataclass
from enum import Enum, auto
from typing import Self, assert_never

from .einstellungen import Kontexteinstellungen
from .grenzen import Aus
from .hinweis import KontextVoll, Stille
from .kontextfenster import Kontextfenster
from .kontextstand import Kontextstand
from .stufe import Erinnerungsstand, Scharf, Stufe
from .tokens import Tokens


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
    schwelle = einstellungen.schwelle(fenster)
    match schwelle:
        case Aus.AUS:
            return Stille.STILLE
        case Tokens():
            jetzt = Stufe.erreicht(stand.tokens, schwelle, einstellungen.abstand)
        case _:
            assert_never(schwelle)
    match jetzt:
        case Scharf.SCHARF:
            return Stille.STILLE if zuletzt is Scharf.SCHARF else Schaerfen.SCHAERFEN
        case Stufe():
            if isinstance(zuletzt, Stufe) and jetzt <= zuletzt:
                return Stille.STILLE
            return Erinnern.new(jetzt, KontextVoll.new(stand.tokens, fenster))
        case _:
            assert_never(jetzt)
