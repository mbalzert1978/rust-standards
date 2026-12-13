"""Adapter: ein Klon auf der Platte als Ablage.

Nur hier stehen `try` und `except`: `pathlib` meldet Fehler als Exception, der Adapter macht daraus
Werte.
"""

from pathlib import Path

from .dateitext import Dateitext
from .ergebnis import Geschrieben
from .fehler import DateiNichtGeschrieben, DateiUnlesbar, Ursache
from .vorlagendatei import Vorlagendatei


class Klon:
    """Die Dateien unter einem Ordner."""

    def __init__(self, ordner: Path) -> None:
        self._ordner = ordner

    def lesen(self, datei: Vorlagendatei) -> Dateitext | DateiUnlesbar:
        """Der Text der Datei."""
        try:
            return Dateitext.aus_text((self._ordner / datei.value).read_text(encoding="utf-8"))
        except (OSError, UnicodeError) as fehler:
            return DateiUnlesbar.new(datei, Ursache.new(str(fehler)))

    def schreiben(
        self, datei: Vorlagendatei, text: Dateitext
    ) -> Geschrieben | DateiNichtGeschrieben:
        """Ersetzt den Text der Datei."""
        try:
            (self._ordner / datei.value).write_text(str(text), encoding="utf-8")
        except (OSError, UnicodeError) as fehler:
            return DateiNichtGeschrieben.new(datei, Ursache.new(str(fehler)))
        return Geschrieben.new(datei)
