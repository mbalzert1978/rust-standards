"""Was beim Einrichten gelingt."""

from enum import Enum, auto


class Geschrieben(Enum):
    """Eine Datei ist geschrieben."""

    GESCHRIEBEN = auto()


class Eingerichtet(Enum):
    """Jede Vorlagendatei ist gefüllt und geschrieben."""

    EINGERICHTET = auto()
