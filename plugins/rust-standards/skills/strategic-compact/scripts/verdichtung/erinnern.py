"""Anwendungsfall: einen Werkzeugaufruf zählen und bei Bedarf an `/compact` erinnern."""

from dataclasses import dataclass
from typing import Self

from .aufruf_regel import aufrufhinweis
from .aufrufe import Aufrufe
from .einstellungen import Einstellungen, Kontexteinstellungen
from .gedaechtnis import Gedaechtnis
from .hinweis import Hinweis, KontextVoll, SchwelleErreicht, Stille, Zwischenstand
from .kontext_regel import Erinnern, Schaerfen, kontextschritt
from .kontextstand import OhneStand
from .protokoll import Protokoll
from .stoerung import AufraeumFehler, Gemerkt, SchreibFehler, Stoerung
from .stufe import Scharf


@dataclass(frozen=True)
class Bilanz:
    """Was der Hook zu sagen hat und was dabei scheiterte."""

    hinweise: tuple[Hinweis, ...]
    stoerungen: tuple[Stoerung, ...]

    @classmethod
    def new(cls, ergebnisse: tuple[Hinweis | Stoerung | Gemerkt | Stille, ...]) -> Self:
        """Sortiert die Ergebnisse der Schritte."""
        return cls(
            tuple(
                ergebnis
                for ergebnis in ergebnisse
                if isinstance(ergebnis, KontextVoll | SchwelleErreicht | Zwischenstand)
            ),
            tuple(
                ergebnis
                for ergebnis in ergebnisse
                if isinstance(ergebnis, SchreibFehler | AufraeumFehler)
            ),
        )


def erinnern(
    protokoll: Protokoll, gedaechtnis: Gedaechtnis, einstellungen: Einstellungen
) -> Bilanz:
    """Zählt, räumt beim ersten Aufruf auf und prüft Kontext und Aufrufe."""
    aufrufe = gedaechtnis.naechster_aufruf()
    gezaehlt = gedaechtnis.aufrufe_merken(aufrufe)
    aufgeraeumt = (
        gedaechtnis.aufraeumen(einstellungen.aufbewahrung) if aufrufe == Aufrufe.erster() else ()
    )
    return Bilanz.new(
        (
            gezaehlt,
            *aufgeraeumt,
            _kontext_pruefen(protokoll, gedaechtnis, einstellungen.kontext),
            aufrufhinweis(aufrufe, einstellungen.aufrufe),
        )
    )


def _kontext_pruefen(
    protokoll: Protokoll, gedaechtnis: Gedaechtnis, einstellungen: Kontexteinstellungen
) -> KontextVoll | Stille | Gemerkt | SchreibFehler:
    """Ein Hinweis kommt nur, wenn die Stufe gemerkt ist; sonst käme er bei jedem Aufruf."""
    match protokoll.letzter_stand():
        case OhneStand.OHNE_STAND:
            return Stille.STILLE
        case stand:
            schritt = kontextschritt(stand, einstellungen, gedaechtnis.letzte_erinnerung())
    match schritt:
        case Stille.STILLE:
            return Stille.STILLE
        case Schaerfen.SCHAERFEN:
            return gedaechtnis.erinnerung_merken(Scharf.SCHARF)
        case Erinnern(stufe=stufe, hinweis=hinweis):
            match gedaechtnis.erinnerung_merken(stufe):
                case Gemerkt.GEMERKT:
                    return hinweis
                case fehler:
                    return fehler
