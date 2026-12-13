"""Format: eine Zeile des Transkripts als Kontextstand."""

from typing import assert_never

from .grenzen import ZahlFehler
from .json_format import Json, KeinJson, json_lesen
from .kontextstand import Kontextstand, Modellart, OhneStand
from .tokens import Tokens

_MARKE_GROSSES_FENSTER = "[1m]"
_SUMMANDEN = ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")


def stand_aus_zeile(zeile: str) -> Kontextstand | OhneStand:
    """Der Stand, den ein Eintrag mit `usage` nennt."""
    eintrag = json_lesen(zeile)
    match eintrag:
        case dict():
            return _stand(eintrag)
        case list() | str() | int() | float() | None | KeinJson.KEIN_JSON:
            return OhneStand.OHNE_STAND
        case _:
            assert_never(eintrag)


def _stand(eintrag: dict[str, Json]) -> Kontextstand | OhneStand:
    """Verbrauch und Modell stehen in der Nachricht, sonst direkt im Eintrag."""
    nachricht = _objekt(eintrag.get("message"))
    verbrauch = _objekt(nachricht.get("usage")) or _objekt(eintrag.get("usage"))
    modell = nachricht.get("model") or eintrag.get("model")
    tokens = Tokens.new(sum(_zahl(verbrauch.get(name)) for name in _SUMMANDEN))
    match tokens:
        case Tokens():
            return Kontextstand.new(tokens, _modellart(modell))
        case ZahlFehler():
            return OhneStand.OHNE_STAND
        case _:
            assert_never(tokens)


def _objekt(wert: Json) -> dict[str, Json]:
    return wert if isinstance(wert, dict) else {}


def _zahl(wert: Json) -> int:
    return wert if isinstance(wert, int) else 0


def _modellart(modell: Json) -> Modellart:
    if isinstance(modell, str) and _MARKE_GROSSES_FENSTER in modell.lower():
        return Modellart.MIT_GROSSEM_FENSTER
    return Modellart.OHNE_ANGABE
