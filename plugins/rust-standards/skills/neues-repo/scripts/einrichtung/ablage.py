"""Port: wo die Dateien des neuen Repos liegen."""

from typing import Protocol


class Ablage(Protocol):
    """Liest und schreibt Dateien, benannt nach ihrem Pfad im Repo."""

    def lesen(self, datei: str) -> str:
        """Der Text der Datei; sonst DateiUnlesbar."""

    def schreiben(self, datei: str, text: str) -> None:
        """Ersetzt den Text der Datei; sonst DateiNichtGeschrieben."""
