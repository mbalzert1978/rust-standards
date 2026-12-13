"""Die Größe des Kontextfensters."""

from enum import Enum
from typing import Self

from .kontextstand import Kontextstand, Modellart


class Kontextfenster(Enum):
    """Der Wert ist die Größe in Tokens."""

    KLEIN = 200_000
    GROSS = 1_000_000

    @classmethod
    def new(cls, stand: Kontextstand) -> Self:
        """Groß, wenn das Modell es sagt oder der Stand nicht mehr ins kleine passt."""
        passt_ins_kleine = stand.tokens.anzahl <= cls.KLEIN.value
        match stand.modellart:
            case Modellart.OHNE_ANGABE if passt_ins_kleine:
                return cls.KLEIN
            case _:
                return cls.GROSS
