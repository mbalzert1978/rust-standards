"""Welche Platzhalter die Dokumente und Manifeste der Vorlage tragen."""

from .ersetzung import Ersetzung
from .platzhalter import GanzeZeile, Zeilenanfang
from .projekt import Projekt
from .textstueck import Textstueck
from .zeile import Zeile

_TITEL = GanzeZeile.new(Zeile.new("# <Projekt>"))
_ZIEL = Zeilenanfang.new(Textstueck.new("<Ein bis drei Sätze: "), Textstueck.new(">"))
_CRATE = GanzeZeile.new(Zeile.new('name = "rust-vorlage"'))


def im_dokument(projekt: Projekt) -> tuple[Ersetzung, ...]:
    """Titel und Ziel in `CLAUDE.md` und `CONTEXT.md`."""
    return (
        Ersetzung.new(_TITEL, Textstueck.new(f"# {projekt.name.text}")),
        Ersetzung.new(_ZIEL, Textstueck.new(projekt.ziel.text)),
    )


def im_manifest(projekt: Projekt) -> tuple[Ersetzung, ...]:
    """Name der Crate in `Cargo.toml` und `Cargo.lock`."""
    return (Ersetzung.new(_CRATE, Textstueck.new(f'name = "{projekt.name.text}"')),)
