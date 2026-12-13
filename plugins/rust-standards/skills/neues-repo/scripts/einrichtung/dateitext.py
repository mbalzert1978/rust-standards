"""Der Text einer Datei."""

from dataclasses import dataclass
from typing import Self

from .zeile import Zeile


@dataclass(frozen=True)
class Dateitext:
    """Der ganze Inhalt einer Textdatei als Zeilen."""

    zeilen: tuple[Zeile, ...]

    @classmethod
    def new(cls, zeilen: tuple[Zeile, ...]) -> Self:
        """Ein Text aus diesen Zeilen."""
        return cls(zeilen)

    @classmethod
    def aus_text(cls, text: str) -> Self:
        """Zerlegt einen Text an seinen Umbrüchen."""
        return cls.new(tuple(Zeile.new(zeile) for zeile in text.split("\n")))

    def __str__(self) -> str:
        return "\n".join(zeile.text for zeile in self.zeilen)
