"""Adapter: ein Klon auf der Platte als Ablage."""

from pathlib import Path

from .fehler import DateiNichtGeschrieben, DateiUnlesbar


class Klon:
    """Die Dateien unter einem Ordner."""

    def __init__(self, ordner: Path) -> None:
        self._ordner = ordner

    def lesen(self, datei: str) -> str:
        """Der Text der Datei."""
        try:
            return (self._ordner / datei).read_text(encoding="utf-8")
        except (OSError, UnicodeError) as ursache:
            raise DateiUnlesbar(datei, str(ursache)) from ursache

    def schreiben(self, datei: str, text: str) -> None:
        """Ersetzt den Text der Datei."""
        try:
            (self._ordner / datei).write_text(text, encoding="utf-8")
        except OSError as ursache:
            raise DateiNichtGeschrieben(datei, str(ursache)) from ursache
