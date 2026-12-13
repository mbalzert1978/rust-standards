"""Das Projekt, für das ein Klon eingerichtet wird."""

from dataclasses import dataclass
from typing import Self

from .repo_name import RepoName
from .ziel import Ziel


@dataclass(frozen=True)
class Projekt:
    """Name und Ziel."""

    name: RepoName
    ziel: Ziel

    @classmethod
    def new(cls, name: RepoName, ziel: Ziel) -> Self:
        """Beide Werte sind schon geprüft."""
        return cls(name, ziel)
