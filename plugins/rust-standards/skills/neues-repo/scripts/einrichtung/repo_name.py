"""Der Name eines Repos, der zugleich Name der Crate ist."""

from dataclasses import dataclass
from string import ascii_lowercase, digits
from typing import Self

from .fehler import NameFehler

_WORTTRENNER = "_"
_BUCHSTABEN = frozenset(ascii_lowercase)
_ZEICHEN = _BUCHSTABEN | frozenset(digits)

_CRATES_DER_VORLAGE = frozenset({"io", "kern"})
_CRATES_VON_RUST = frozenset({"alloc", "core", "proc_macro", "std", "test"})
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
    """Ein Name in snake_case, von Vorlage, Rust und Cargo nicht belegt."""

    text: str

    @classmethod
    def new(cls, text: str) -> Self | NameFehler:
        """Prüft Form und Belegung."""
        woerter = text.split(_WORTTRENNER)
        beginnt_mit_buchstabe = text[:1] in _BUCHSTABEN
        if not beginnt_mit_buchstabe or not all(w and _ZEICHEN.issuperset(w) for w in woerter):
            return NameFehler.KEIN_SNAKE_CASE
        if text in _VERGEBEN:
            return NameFehler.VERGEBEN
        return cls(text)
