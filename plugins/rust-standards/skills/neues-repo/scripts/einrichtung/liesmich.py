"""Die README des neuen Repos; sie ersetzt die der Vorlage ganz."""

from .projekt import Projekt

DATEI = "README.md"

_TEXT = """\
# {name}

{ziel}

## Loslegen

```sh
make hooks   # einmal je Klon
make check   # Format, Clippy, Tests
```

Alle Befehle: `make help`. Regeln und Aufbau: `CLAUDE.md`. Begriffe: `CONTEXT.md`.
"""


def liesmich(projekt: Projekt) -> str:
    """Der Text der README für dieses Projekt."""
    return _TEXT.format(name=projekt.name.text, ziel=projekt.ziel.text)
