"""Wie voll der Kontext ist."""

from dataclasses import dataclass
from enum import Enum, auto
from typing import Self

from .tokens import Tokens


class Modellart(Enum):
    """Was der Name des Modells über sein Fenster verrät."""

    MIT_GROSSEM_FENSTER = auto()
    OHNE_ANGABE = auto()


class OhneStand(Enum):
    """Das Protokoll nennt keinen Stand."""

    OHNE_STAND = auto()


@dataclass(frozen=True)
class Kontextstand:
    """Tokens der letzten Antwort und das Modell, das sie gab."""

    tokens: Tokens
    modellart: Modellart

    @classmethod
    def new(cls, tokens: Tokens, modellart: Modellart) -> Self:
        """Beide Werte sind schon geprüft."""
        return cls(tokens, modellart)
