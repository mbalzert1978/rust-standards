"""Welche Dateien der Vorlage Platzhalter tragen und was an deren Stelle kommt."""

import re
from collections.abc import Callable, Mapping
from types import MappingProxyType

from .platzhalter import Platzhalter
from .projekt import Projekt

Fuellung = Callable[[str, str, Projekt], str]

_TITEL = Platzhalter("den Titel", re.compile(r"\A# <Projekt>$", re.MULTILINE))
_ZIEL = Platzhalter("das Ziel", re.compile(r"^<Ein bis drei Sätze: [^>]*>", re.MULTILINE))
_CRATE = Platzhalter("die Crate", re.compile(r'^name = "rust-vorlage"$', re.MULTILINE))


def _dokument(datei: str, text: str, projekt: Projekt) -> str:
    mit_titel = _TITEL.ersetzen(datei, text, f"# {projekt.name.text}")
    return _ZIEL.ersetzen(datei, mit_titel, projekt.ziel.text)


def _manifest(datei: str, text: str, projekt: Projekt) -> str:
    return _CRATE.ersetzen(datei, text, f'name = "{projekt.name.text}"')


FUELLUNGEN: Mapping[str, Fuellung] = MappingProxyType(
    {
        "CLAUDE.md": _dokument,
        "CONTEXT.md": _dokument,
        "Cargo.toml": _manifest,
        "Cargo.lock": _manifest,
    }
)
