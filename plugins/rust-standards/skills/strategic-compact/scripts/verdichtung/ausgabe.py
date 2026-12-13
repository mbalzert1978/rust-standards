"""Adapter: der Wortlaut der Hinweise und ihr Weg zum Modell.

Nur JSON auf stdout mit `additionalContext` erreicht das Modell; stderr landet im Debug-Log.
"""

import json
import sys
from typing import assert_never

from .erinnern import Bilanz
from .hinweis import Hinweis, KontextVoll, SchwelleErreicht, Zwischenstand
from .kontextfenster import Kontextfenster
from .stoerung import AufraeumFehler, SchreibFehler, Stoerung

_PRAEFIX = "[StrategicCompact]"
_UMBRUCH = "\n"
_TAUSEND = 1000
_FENSTER = {Kontextfenster.KLEIN: "200k", Kontextfenster.GROSS: "1M"}


def ausgeben(bilanz: Bilanz) -> None:
    """Hinweise an Modell und Log, Störungen nur ins Log."""
    for stoerung in bilanz.stoerungen:
        print(_stoerung(stoerung), file=sys.stderr)
    hinweise = [_hinweis(hinweis) for hinweis in bilanz.hinweise]
    if not hinweise:
        return
    print(_UMBRUCH.join(hinweise), file=sys.stderr)
    ausgabe = {
        "hookEventName": "PreToolUse",
        "additionalContext": _UMBRUCH.join(hinweise),
    }
    print(json.dumps({"hookSpecificOutput": ausgabe}))


def _hinweis(hinweis: Hinweis) -> str:
    match hinweis:
        case KontextVoll(tokens=tokens, fenster=fenster):
            anteil = round(tokens.anzahl / fenster.value * 100)
            return (
                f"{_PRAEFIX} Context ~{round(tokens.anzahl / _TAUSEND)}k tokens "
                f"({anteil}% of {_FENSTER[fenster]} window) - consider /compact "
                "at the next logical boundary"
            )
        case SchwelleErreicht(aufrufe=aufrufe):
            return (
                f"{_PRAEFIX} {aufrufe.anzahl} tool calls reached - "
                "consider /compact if transitioning phases"
            )
        case Zwischenstand(aufrufe=aufrufe):
            return (
                f"{_PRAEFIX} {aufrufe.anzahl} tool calls - "
                "good checkpoint for /compact if context is stale"
            )
        case _:
            assert_never(hinweis)


def _stoerung(stoerung: Stoerung) -> str:
    match stoerung:
        case SchreibFehler(ursache=ursache):
            return f"{_PRAEFIX} Could not save session state: {ursache.text}"
        case AufraeumFehler(ursache=ursache):
            return f"{_PRAEFIX} Could not prune old session state: {ursache.text}"
        case _:
            assert_never(stoerung)
