"""Das Ziel eines Projekts."""

from dataclasses import dataclass

from .fehler import ZielLeer


@dataclass(frozen=True)
class Ziel:
    """Was das Programm tut und für wen, als ein Absatz ohne Umbrüche."""

    text: str

    def __post_init__(self) -> None:
        absatz = " ".join(self.text.split())
        if not absatz:
            raise ZielLeer
        object.__setattr__(self, "text", absatz)
