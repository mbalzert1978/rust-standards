"""Warum eine Zahl kein Fachwert wird, und das Abschalten als eigener Wert."""

from enum import Enum, auto


class ZahlFehler(Enum):
    """Die Zahl liegt außerhalb der Grenzen ihres Fachwerts."""

    ZU_KLEIN = auto()
    ZU_GROSS = auto()


class Aus(Enum):
    """Eine Einstellung ist abgeschaltet."""

    AUS = auto()
