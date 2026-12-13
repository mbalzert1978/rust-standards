"""Richtet einen frischen Klon von rust-vorlage für ein Projekt ein."""

from .ablage import Ablage
from .einrichten import einrichten
from .fehler import (
    DateiNichtGeschrieben,
    DateiUnlesbar,
    EinrichtungFehler,
    NameUngueltig,
    PlatzhalterUnklar,
    ZielLeer,
)
from .klon import Klon
from .projekt import Projekt
from .repo_name import RepoName
from .ziel import Ziel

__all__ = [
    "Ablage",
    "DateiNichtGeschrieben",
    "DateiUnlesbar",
    "EinrichtungFehler",
    "Klon",
    "NameUngueltig",
    "PlatzhalterUnklar",
    "Projekt",
    "RepoName",
    "Ziel",
    "ZielLeer",
    "einrichten",
]
