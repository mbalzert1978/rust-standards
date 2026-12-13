"""Die Platzhalter der Vorlage."""

from enum import Enum


class Platzhalter(Enum):
    """Eine Stelle am Anfang einer Zeile; der Wert ist der Text, mit dem sie beginnt."""

    TITEL = "# <Projekt>"
    ZIEL = "<Ein bis drei Sätze: "
    CRATE = 'name = "rust-vorlage"'
