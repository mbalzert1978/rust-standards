"""Die README des neuen Repos; sie ersetzt die der Vorlage ganz."""

from .dateitext import Dateitext
from .projekt import Projekt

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


def liesmich(projekt: Projekt) -> Dateitext:
    """Der Text der README für dieses Projekt."""
    return Dateitext.aus_text(_TEXT.format(name=projekt.name.text, ziel=projekt.ziel.text))
