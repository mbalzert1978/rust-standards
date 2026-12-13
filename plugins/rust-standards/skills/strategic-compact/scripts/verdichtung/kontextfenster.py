"""Die Größe des Kontextfensters."""

from enum import Enum
from typing import Self, assert_never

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
            case Modellart.MIT_GROSSEM_FENSTER:
                return cls.GROSS
            case Modellart.OHNE_ANGABE:
                return cls.KLEIN if passt_ins_kleine else cls.GROSS
            case _:
                assert_never(stand.modellart)
