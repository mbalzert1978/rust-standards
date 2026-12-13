"""Format: JSON-Text als Wert."""

import json
from enum import Enum, auto

type Json = dict[str, Json] | list[Json] | str | int | float | bool | None


class KeinJson(Enum):
    """Der Text ist kein JSON."""

    KEIN_JSON = auto()


def json_lesen(text: str) -> Json | KeinJson:
    """Übersetzt den Text; die Exceptions von `json` enden hier."""
    try:
        wert: Json = json.loads(text)
    except (ValueError, RecursionError):
        return KeinJson.KEIN_JSON
    return wert
