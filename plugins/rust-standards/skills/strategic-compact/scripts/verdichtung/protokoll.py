"""Port: das Gespräch der Sitzung."""

from typing import Protocol

from .kontextstand import Kontextstand, OhneStand


class Protokoll(Protocol):
    """Das Gespräch der Sitzung."""

    def letzter_stand(self) -> Kontextstand | OhneStand:
        """Wie voll der Kontext bei der letzten Antwort war."""
