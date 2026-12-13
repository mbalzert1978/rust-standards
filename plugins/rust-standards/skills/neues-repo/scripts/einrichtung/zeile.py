"""Eine Zeile einer Datei."""

from dataclasses import dataclass
from typing import Self


@dataclass(frozen=True)
class Zeile:
    """Eine Zeile ohne ihren Umbruch."""

    text: str

    @classmethod
    def new(cls, text: str) -> Self:
        """Übernimmt den Text unverändert."""
        return cls(text)
