"""Das Ziel eines Projekts."""

from dataclasses import dataclass
from typing import Self

from .eingabe import Eingabe
from .fehler import ZielLeer


@dataclass(frozen=True)
class Ziel:
    """Was das Programm tut und für wen, als ein Absatz ohne Umbrüche."""

    text: str

    @classmethod
    def new(cls, eingabe: Eingabe) -> Self | ZielLeer:
        """Fasst die Eingabe zu einem Absatz zusammen."""
        absatz = " ".join(eingabe.text.split())
        return cls(absatz) if absatz else ZielLeer.new()
