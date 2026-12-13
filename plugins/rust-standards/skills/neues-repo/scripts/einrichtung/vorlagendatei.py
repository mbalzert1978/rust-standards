"""Die Dateien der Vorlage, die ein neues Repo anpasst."""

from enum import Enum
from pathlib import PurePosixPath


class Vorlagendatei(Enum):
    """Eine Datei; der Wert ist ihr Pfad im Repo."""

    CLAUDE = PurePosixPath("CLAUDE.md")
    CONTEXT = PurePosixPath("CONTEXT.md")
    CARGO_TOML = PurePosixPath("Cargo.toml")
    CARGO_LOCK = PurePosixPath("Cargo.lock")
    README = PurePosixPath("README.md")
