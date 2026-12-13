"""Adapter: das Transkript von Claude Code als Protokoll."""

import os
from pathlib import Path
from typing import assert_never

from .kontextstand import Kontextstand, OhneStand
from .transkript_format import stand_aus_zeile

_KODIERUNG = "utf-8"
_HOECHSTENS_BYTES = 256_000


class Transkript:
    """Eine JSONL-Datei, die die ganze Sitzung lang wächst."""

    def __init__(self, pfad: Path) -> None:
        self._pfad = pfad

    def letzter_stand(self) -> Kontextstand | OhneStand:
        """Sucht vom Ende her; ein unlesbares Transkript nennt keinen Stand."""
        for zeile in reversed(self._letzte_zeilen()):
            stand = stand_aus_zeile(zeile)
            match stand:
                case Kontextstand():
                    return stand
                case OhneStand.OHNE_STAND:
                    continue
                case _:
                    assert_never(stand)
        return OhneStand.OHNE_STAND

    def _letzte_zeilen(self) -> list[str]:
        """Liest nur das Ende; eine dort angeschnittene erste Zeile fällt weg."""
        try:
            with self._pfad.open("rb") as datei:
                beginn = max(0, datei.seek(0, os.SEEK_END) - _HOECHSTENS_BYTES)
                datei.seek(beginn)
                zeilen = datei.read().decode(_KODIERUNG, errors="ignore").splitlines()
        except (OSError, ValueError):
            return []
        return zeilen[1:] if beginn else zeilen
