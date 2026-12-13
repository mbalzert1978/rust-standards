"""Das Projekt, für das ein Klon eingerichtet wird."""

from dataclasses import dataclass

from .repo_name import RepoName
from .ziel import Ziel


@dataclass(frozen=True)
class Projekt:
    """Name und Ziel."""

    name: RepoName
    ziel: Ziel
