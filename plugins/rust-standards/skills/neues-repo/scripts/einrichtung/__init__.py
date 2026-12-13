"""Richtet einen frischen Klon von rust-vorlage für ein Projekt ein."""

from .ablage import Ablage
from .dateitext import Dateitext
from .eingabe import Eingabe
from .einrichten import einrichten
from .ergebnis import Eingerichtet, Geschrieben
from .fehler import (
    DateiNichtGeschrieben,
    DateiUnlesbar,
    Fehler,
    Fundlage,
    Namensgrund,
    NameUngueltig,
    PlatzhalterUnklar,
    Ursache,
    ZielLeer,
)
from .klon import Klon
from .meldung import Meldung
from .projekt import Projekt
from .repo_name import RepoName
from .vorlagendatei import Vorlagendatei
from .ziel import Ziel

__all__ = [
    "Ablage",
    "DateiNichtGeschrieben",
    "DateiUnlesbar",
    "Dateitext",
    "Eingabe",
    "Eingerichtet",
    "Fehler",
    "Fundlage",
    "Geschrieben",
    "Klon",
    "Meldung",
    "NameUngueltig",
    "Namensgrund",
    "PlatzhalterUnklar",
    "Projekt",
    "RepoName",
    "Ursache",
    "Vorlagendatei",
    "Ziel",
    "ZielLeer",
    "einrichten",
]
