"""Adapter: was Claude Code dem Hook über stdin mitgibt."""

import os
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from threading import Thread
from typing import Self, assert_never

from .json_format import Json, KeinJson, json_lesen
from .sitzung import Sitzung, SitzungFehler

_STDIN = 0
_BLOCK = 65_536
_WARTEZEIT_SEKUNDEN = 1.0
_KODIERUNG = "utf-8"


@dataclass(frozen=True)
class Hookaufruf:
    """Die Sitzung und wo ihr Transkript liegt."""

    sitzung: Sitzung
    transkript: Path

    @classmethod
    def new(cls, nutzlast: Json | KeinJson, umgebung: Mapping[str, str]) -> Self:
        """Nimmt die Sitzung aus der Nutzlast, sonst aus der Umgebung."""
        felder = nutzlast if isinstance(nutzlast, dict) else {}
        pfad = felder.get("transcript_path")
        return cls(
            _sitzung(felder.get("session_id"), umgebung.get("CLAUDE_SESSION_ID")),
            Path(pfad) if isinstance(pfad, str) else Path(),
        )


def _sitzung(*kandidaten: Json) -> Sitzung:
    for text in (kandidat for kandidat in kandidaten if isinstance(kandidat, str)):
        sitzung = Sitzung.new(text)
        match sitzung:
            case Sitzung():
                return sitzung
            case SitzungFehler.OHNE_KENNUNG:
                continue
            case _:
                assert_never(sitzung)
    return Sitzung.unbenannt()


def nutzlast_lesen() -> Json | KeinJson:
    """Liest stdin, wartet aber nur kurz: Eine hängende Pipe hält den Hook nicht auf."""
    if os.isatty(_STDIN):
        return KeinJson.KEIN_JSON
    bloecke: list[bytes] = []
    leser = Thread(target=_bloecke_lesen, args=(bloecke,), daemon=True)
    leser.start()
    leser.join(_WARTEZEIT_SEKUNDEN)
    if leser.is_alive():
        return KeinJson.KEIN_JSON
    return json_lesen(b"".join(bloecke).decode(_KODIERUNG, errors="replace"))


def _bloecke_lesen(bloecke: list[bytes]) -> None:
    # os.read statt sys.stdin: Ein Thread, der in dessen Puffer hängt, bricht das Programmende ab.
    try:
        while block := os.read(_STDIN, _BLOCK):
            bloecke.append(block)
    except OSError:
        bloecke.clear()
