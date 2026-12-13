"""Die README des neuen Repos; sie ersetzt die der Vorlage ganz."""

from .fehler import DateiLeer
from .projekt import Projekt
from .textdatei import Textdatei
from .vorlagendatei import Vorlagendatei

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


def liesmich(projekt: Projekt) -> Textdatei | DateiLeer:
    """Die README für dieses Projekt."""
    text = _TEXT.format(name=projekt.name.text, ziel=projekt.ziel.text)
    return Textdatei.new(Vorlagendatei.README, text)
