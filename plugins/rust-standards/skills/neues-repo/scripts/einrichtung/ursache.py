"""Warum das System eine Datei nicht liest oder schreibt."""

from dataclasses import dataclass
from typing import Self


@dataclass(frozen=True)
class Ursache:
    """Art und Meldung eines Systemfehlers; durch die Art nie leer."""

    text: str

    @classmethod
    def new(cls, fehler: OSError | UnicodeError) -> Self:
        """Nur ein echter Systemfehler wird zur Ursache, kein freier Text."""
        return cls(f"{type(fehler).__name__}: {fehler}")
