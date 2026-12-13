"""Der Name eines Repos, der zugleich Name der Crate ist."""

import re
from dataclasses import dataclass

from .fehler import NameUngueltig

_FORM = re.compile(r"[a-z][a-z0-9]*(-[a-z0-9]+)*")

_CRATES_DER_VORLAGE = frozenset({"io", "kern", "rust-vorlage"})
_CRATES_VON_RUST = frozenset({"alloc", "core", "proc-macro", "std", "test"})
_ORDNER_VON_CARGO = frozenset({"build", "deps", "examples", "incremental"})
# fmt: off
_SCHLUESSELWOERTER = frozenset(
    {
        "abstract", "as", "async", "await", "become", "box", "break", "const", "continue",
        "crate", "do", "dyn", "else", "enum", "extern", "false", "final", "fn", "for", "gen",
        "if", "impl", "in", "let", "loop", "macro", "match", "mod", "move", "mut", "override",
        "priv", "pub", "ref", "return", "self", "static", "struct", "super", "trait", "true",
        "try", "type", "typeof", "unsafe", "unsized", "use", "virtual", "where", "while", "yield",
    }
)
# fmt: on
_VERGEBEN = _CRATES_DER_VORLAGE | _CRATES_VON_RUST | _ORDNER_VON_CARGO | _SCHLUESSELWOERTER


@dataclass(frozen=True)
class RepoName:
    """Kleinbuchstaben, Ziffern und Bindestriche, von Vorlage und Rust nicht belegt."""

    text: str

    def __post_init__(self) -> None:
        if not _FORM.fullmatch(self.text):
            raise NameUngueltig(
                self.text,
                "nur Kleinbuchstaben, Ziffern und einzelne Bindestriche, Buchstabe zuerst",
            )
        if self.text in _VERGEBEN:
            raise NameUngueltig(self.text, "Vorlage, Rust oder Cargo benutzen ihn schon")
