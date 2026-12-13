"""Format: eine Zeile des Transkripts als Kontextstand."""

from .json_format import Json, json_lesen
from .kontextstand import Kontextstand, Modellart, OhneStand
from .tokens import Tokens

_MARKE_GROSSES_FENSTER = "[1m]"
_SUMMANDEN = ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")


def stand_aus_zeile(zeile: str) -> Kontextstand | OhneStand:
    """Der Stand, den ein Eintrag mit `usage` nennt."""
    eintrag = json_lesen(zeile)
    match eintrag:
        case {"message": {"usage": dict() as verbrauch}} | {"usage": dict() as verbrauch}:
            tokens = Tokens.new(sum(_zahl(verbrauch.get(name)) for name in _SUMMANDEN))
        case _:
            return OhneStand.OHNE_STAND
    match tokens:
        case Tokens():
            return Kontextstand.new(tokens, _modellart(eintrag))
        case _:
            return OhneStand.OHNE_STAND


def _zahl(wert: Json) -> int:
    return wert if isinstance(wert, int) else 0


def _modellart(eintrag: object) -> Modellart:
    match eintrag:
        case {"message": {"model": str() as modell}} if modell:
            pass
        case {"model": str() as modell}:
            pass
        case _:
            return Modellart.OHNE_ANGABE
    if _MARKE_GROSSES_FENSTER in modell.lower():
        return Modellart.MIT_GROSSEM_FENSTER
    return Modellart.OHNE_ANGABE
