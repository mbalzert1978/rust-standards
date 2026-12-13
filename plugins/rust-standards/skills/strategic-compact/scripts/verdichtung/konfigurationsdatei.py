"""Adapter: die `config.json` der Skill."""

from pathlib import Path

from .json_format import Json, KeinJson, json_lesen

_KODIERUNG = "utf-8"


def konfiguration_lesen(pfad: Path) -> Json | KeinJson:
    """Eine fehlende oder unlesbare Datei ist wie eine ohne Inhalt."""
    try:
        text = pfad.read_text(encoding=_KODIERUNG)
    except (OSError, UnicodeError):
        return KeinJson.KEIN_JSON
    return json_lesen(text)
