"""Was der Mensch eingibt, noch ungeprüft."""

from dataclasses import dataclass
from typing import Self


@dataclass(frozen=True)
class Eingabe:
    """Roher Text, aus dem erst eine Fabrik einen Fachwert macht."""

    text: str

    @classmethod
    def new(cls, text: str) -> Self:
        """Übernimmt den Text unverändert."""
        return cls(text)
