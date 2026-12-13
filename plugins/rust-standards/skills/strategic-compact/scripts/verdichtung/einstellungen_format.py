"""Format: Einstellungen aus Umgebung und `config.json`.

Je Wert gilt: Umgebung vor `config.json` vor Vorgabe. Was nicht passt, zählt als nicht gesetzt.
"""

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import assert_never

from .aufrufe import Aufrufe, Aufrufgrenze
from .einstellungen import Aufrufeinstellungen, Einstellungen, Kontexteinstellungen
from .grenzen import Aus, ZahlFehler
from .json_format import Json, KeinJson
from .tage import Tage
from .tokens import Tokengrenze, Tokens

_HOECHSTENS_ZIFFERN = 12
# In der Umgebung gilt als Schwelle nur, was eine Sitzung erreichen kann.
_HOECHSTE_SCHWELLE = 10_000


@dataclass(frozen=True)
class _Auswahl[T]:
    """Wählt den ersten gültigen Kandidaten, sonst die Vorgabe."""

    vorgabe: T

    def treffen(self, *kandidaten: tuple[Json, Callable[[int], T | ZahlFehler]]) -> T:
        """Jeder Kandidat nennt seinen rohen Wert und die Fabrik, die ihn prüft."""
        for roh, fabrik in kandidaten:
            zahl = _ganzzahl(roh)
            if zahl is None:
                continue
            wert = fabrik(zahl)
            if not isinstance(wert, ZahlFehler):
                return wert
        return self.vorgabe


def einstellungen_lesen(umgebung: Mapping[str, str], datei: Json | KeinJson) -> Einstellungen:
    """Baut die Einstellungen; fehlende und ungültige Werte ersetzt die Vorgabe."""
    werte = datei if isinstance(datei, dict) else {}
    return Einstellungen.new(
        _kontext(umgebung, werte),
        _aufrufe(umgebung, werte),
        _Auswahl[Tage](Tage.aufbewahrung()).treffen(
            (umgebung.get("COMPACT_STATE_TTL_DAYS"), Tage.new),
            (werte.get("compact_state_ttl_days"), Tage.new),
        ),
    )


def _kontext(umgebung: Mapping[str, str], werte: Mapping[str, Json]) -> Kontexteinstellungen:
    """Die Schwelle aus der Umgebung gilt für beide Fenster."""
    schwelle = umgebung.get("COMPACT_CONTEXT_THRESHOLD")
    klein = _Auswahl[Tokengrenze](Tokens.schwelle_klein()).treffen(
        (schwelle, _tokens_oder_aus),
        (werte.get("compact_context_threshold_200k"), _tokens_oder_aus),
    )
    gross = _Auswahl[Tokengrenze](Tokens.schwelle_gross()).treffen(
        (schwelle, _tokens_oder_aus),
        (werte.get("compact_context_threshold_1m"), _tokens_oder_aus),
    )
    abstand = _Auswahl[Tokengrenze](Tokens.abstand()).treffen(
        (umgebung.get("COMPACT_CONTEXT_INTERVAL"), Tokens.new),
        (werte.get("compact_context_interval"), _tokens_oder_aus),
    )
    return Kontexteinstellungen.new(klein, gross, abstand)


def _aufrufe(umgebung: Mapping[str, str], werte: Mapping[str, Json]) -> Aufrufeinstellungen:
    schwelle = _Auswahl[Aufrufe](Aufrufe.schwelle()).treffen(
        (umgebung.get("COMPACT_THRESHOLD"), _aufrufschwelle),
        (werte.get("compact_threshold"), _aufrufschwelle),
    )
    abstand = _Auswahl[Aufrufgrenze](Aufrufe.abstand()).treffen(
        (werte.get("compact_tool_repeat_interval"), _aufrufe_oder_aus),
    )
    return Aufrufeinstellungen.new(schwelle, abstand)


def _ganzzahl(roh: Json) -> int | None:
    match roh:
        case bool() | float() | list() | dict() | None:
            return None
        case int():
            return roh
        case str():
            lesbar = roh.strip().isdecimal() and len(roh) <= _HOECHSTENS_ZIFFERN
            return int(roh) if lesbar else None
        case _:
            assert_never(roh)


def _tokens_oder_aus(zahl: int) -> Tokengrenze | ZahlFehler:
    return Aus.AUS if zahl == 0 else Tokens.new(zahl)


def _aufrufe_oder_aus(zahl: int) -> Aufrufgrenze | ZahlFehler:
    return Aus.AUS if zahl == 0 else Aufrufe.new(zahl)


def _aufrufschwelle(zahl: int) -> Aufrufe | ZahlFehler:
    return ZahlFehler.ZU_GROSS if zahl > _HOECHSTE_SCHWELLE else Aufrufe.new(zahl)
