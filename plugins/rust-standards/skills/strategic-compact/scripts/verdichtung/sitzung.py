"""Die Kennung einer Sitzung."""

from dataclasses import dataclass
from enum import Enum, auto
from string import ascii_letters, digits
from typing import Self

_ERLAUBT = frozenset(ascii_letters + digits + "_-")


class SitzungFehler(Enum):
    """Warum ein Text keine Sitzung benennt."""

    OHNE_KENNUNG = auto()


@dataclass(frozen=True)
class Sitzung:
    """Nur Buchstaben, Ziffern, `_` und `-`: sicher als Teil eines Dateinamens."""

    kennung: str

    @classmethod
    def new(cls, text: str) -> Self | SitzungFehler:
        """Streicht alles andere aus dem Text; bleibt nichts, ist es keine Sitzung."""
        kennung = "".join(zeichen for zeichen in text if zeichen in _ERLAUBT)
        return cls(kennung) if kennung else SitzungFehler.OHNE_KENNUNG

    @classmethod
    def unbenannt(cls) -> Self:
        """Wenn niemand die Sitzung nennt."""
        return cls("default")
