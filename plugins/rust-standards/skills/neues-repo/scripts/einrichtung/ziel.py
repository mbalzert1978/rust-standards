"""Das Ziel eines Projekts."""

import unicodedata
from dataclasses import dataclass
from typing import Self

from .fehler import ZielFehler

_LEERZEICHEN = " "
# Unicode-Kategorien: Steuerzeichen und halbe Zeichen, die sich nicht als UTF-8 schreiben lassen.
_VERBOTEN = frozenset({"Cc", "Cs"})


@dataclass(frozen=True)
class Ziel:
    """Was das Programm tut und für wen: ein Absatz mit Text, ohne Umbrüche und Steuerzeichen."""

    text: str

    @classmethod
    def new(cls, text: str) -> Self | ZielFehler:
        """Fasst den Text zu einem Absatz zusammen und prüft ihn."""
        absatz = _LEERZEICHEN.join(text.split())
        if not absatz:
            return ZielFehler.LEER
        if any(unicodedata.category(zeichen) in _VERBOTEN for zeichen in absatz):
            return ZielFehler.STEUERZEICHEN
        return cls(absatz)
