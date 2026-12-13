"""Ein Stück Text aus einer Zeile."""

from dataclasses import dataclass
from typing import Self


@dataclass(frozen=True)
class Textstueck:
    """Teil einer Zeile: eine Marke der Vorlage oder der Wert, der sie ersetzt."""

    text: str

    @classmethod
    def new(cls, text: str) -> Self:
        """Übernimmt den Text unverändert."""
        return cls(text)
