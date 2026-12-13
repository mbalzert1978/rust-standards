"""Adapter: ein Klon auf der Platte als Ablage.

Nur hier stehen `try` und `except`: `pathlib` meldet Fehler als Exception, der Adapter macht daraus
Werte.
"""

from pathlib import Path

from .erfolg import Geschrieben
from .fehler import DateiLeer, LeseFehler, SchreibFehler
from .textdatei import Textdatei
from .ursache import Ursache
from .vorlagendatei import Vorlagendatei

_KODIERUNG = "utf-8"


class Klon:
    """Die Dateien unter einem Ordner."""

    def __init__(self, ordner: Path) -> None:
        self._ordner = ordner

    def lesen(self, datei: Vorlagendatei) -> Textdatei | DateiLeer | LeseFehler:
        """Die Datei mit ihrem Text."""
        try:
            text = (self._ordner / datei.value).read_text(encoding=_KODIERUNG)
        except (OSError, UnicodeError) as fehler:
            return LeseFehler.new(datei, Ursache.new(fehler))
        return Textdatei.new(datei, text)

    def schreiben(self, textdatei: Textdatei) -> Geschrieben | SchreibFehler:
        """Ersetzt den Text der Datei."""
        pfad = self._ordner / textdatei.datei.value
        try:
            pfad.write_text(textdatei.text, encoding=_KODIERUNG)
        except (OSError, UnicodeError) as fehler:
            return SchreibFehler.new(textdatei.datei, Ursache.new(fehler))
        return Geschrieben.GESCHRIEBEN
