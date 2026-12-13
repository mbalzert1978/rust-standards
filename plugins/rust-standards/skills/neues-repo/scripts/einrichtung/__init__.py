"""Richtet einen frischen Klon von rust-vorlage für ein Projekt ein."""

from .ablage import Ablage
from .einrichten import einrichten
from .erfolg import Eingerichtet, Geschrieben
from .fehler import (
    AufrufFehler,
    DateiLeer,
    Fundlage,
    LadeFehler,
    LeseFehler,
    NameFehler,
    PlatzhalterFehler,
    SchreibFehler,
    ZielFehler,
)
from .klon import Klon
from .meldung import Meldung
from .platzhalter import Platzhalter
from .projekt import Projekt
from .repo_name import RepoName
from .textdatei import Textdatei
from .ursache import Ursache
from .vorlagendatei import Vorlagendatei
from .ziel import Ziel

__all__ = [
    "Ablage",
    "AufrufFehler",
    "DateiLeer",
    "Eingerichtet",
    "Fundlage",
    "Geschrieben",
    "Klon",
    "LadeFehler",
    "LeseFehler",
    "Meldung",
    "NameFehler",
    "Platzhalter",
    "PlatzhalterFehler",
    "Projekt",
    "RepoName",
    "SchreibFehler",
    "Textdatei",
    "Ursache",
    "Vorlagendatei",
    "Ziel",
    "ZielFehler",
    "einrichten",
]
