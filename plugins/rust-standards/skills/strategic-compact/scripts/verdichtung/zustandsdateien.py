"""Adapter: das Gedächtnis als kleine Dateien im temporären Ordner."""

import time
from pathlib import Path
from typing import assert_never

from .aufrufe import Aufrufe
from .grenzen import ZahlFehler
from .sitzung import Sitzung
from .stoerung import AufraeumFehler, Gemerkt, SchreibFehler, Ursache
from .stufe import Erinnerungsstand, Scharf, Stufe
from .tage import Tage

_KODIERUNG = "utf-8"
_PRAEFIX_AUFRUFE = "claude-tool-count-"
_PRAEFIX_STUFE = "claude-context-bucket-"
_SCHARF = "-1"
_KEINE_ZAHL = -1
_HOECHSTENS_ZIFFERN = 12
_SEKUNDEN_JE_TAG = 24 * 60 * 60


class Zustandsdateien:
    """Je Sitzung eine Datei für die Aufrufe und eine für die Stufe."""

    def __init__(self, ordner: Path, sitzung: Sitzung) -> None:
        self._ordner = ordner
        self._aufrufe = ordner / f"{_PRAEFIX_AUFRUFE}{sitzung.kennung}"
        self._stufe = ordner / f"{_PRAEFIX_STUFE}{sitzung.kennung}"

    def naechster_aufruf(self) -> Aufrufe:
        """Fehlt die Datei oder ist sie kaputt, beginnt die Zählung."""
        bisher = Aufrufe.new(_zahl_lesen(self._aufrufe))
        match bisher:
            case Aufrufe():
                return bisher.naechster()
            case ZahlFehler():
                return Aufrufe.erster()
            case _:
                assert_never(bisher)

    def aufrufe_merken(self, aufrufe: Aufrufe) -> Gemerkt | SchreibFehler:
        """Schreibt die Zahl der Aufrufe."""
        return _schreiben(self._aufrufe, str(aufrufe.anzahl))

    def letzte_erinnerung(self) -> Erinnerungsstand:
        """Fehlt die Datei oder ist sie kaputt, wurde noch nicht erinnert."""
        stufe = Stufe.new(_zahl_lesen(self._stufe))
        match stufe:
            case Stufe():
                return stufe
            case ZahlFehler():
                return Scharf.SCHARF
            case _:
                assert_never(stufe)

    def erinnerung_merken(self, stand: Erinnerungsstand) -> Gemerkt | SchreibFehler:
        """Schreibt die Stufe."""
        match stand:
            case Scharf.SCHARF:
                return _schreiben(self._stufe, _SCHARF)
            case Stufe(nummer=nummer):
                return _schreiben(self._stufe, str(nummer))
            case _:
                assert_never(stand)

    def aufraeumen(self, aufbewahrung: Tage) -> tuple[AufraeumFehler, ...]:
        """Löscht Zustandsdateien anderer Sitzungen, die älter sind als die Aufbewahrung."""
        grenze = time.time() - aufbewahrung.anzahl * _SEKUNDEN_JE_TAG
        eigene = {self._aufrufe, self._stufe}
        try:
            dateien = [
                pfad
                for pfad in self._ordner.iterdir()
                if pfad.name.startswith((_PRAEFIX_AUFRUFE, _PRAEFIX_STUFE)) and pfad not in eigene
            ]
        except OSError as fehler:
            return (AufraeumFehler.new(Ursache.new(fehler)),)
        ergebnisse = (_loeschen_wenn_aelter(pfad, grenze) for pfad in dateien)
        return tuple(e for e in ergebnisse if isinstance(e, AufraeumFehler))


def _zahl_lesen(pfad: Path) -> int:
    try:
        text = pfad.read_text(encoding=_KODIERUNG).strip()
    except (OSError, UnicodeError):
        return _KEINE_ZAHL
    return int(text) if text.isdecimal() and len(text) <= _HOECHSTENS_ZIFFERN else _KEINE_ZAHL


def _schreiben(pfad: Path, text: str) -> Gemerkt | SchreibFehler:
    try:
        pfad.write_text(text, encoding=_KODIERUNG)
    except OSError as fehler:
        return SchreibFehler.new(Ursache.new(fehler))
    return Gemerkt.GEMERKT


def _loeschen_wenn_aelter(pfad: Path, grenze: float) -> AufraeumFehler | None:
    try:
        if pfad.is_file() and pfad.stat().st_mtime < grenze:
            pfad.unlink(missing_ok=True)
    except OSError as fehler:
        return AufraeumFehler.new(Ursache.new(fehler))
    return None
