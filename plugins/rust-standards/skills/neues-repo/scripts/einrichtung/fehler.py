"""Was beim Einrichten scheitern kann, eine Klasse je Fall."""


class EinrichtungFehler(Exception):
    """Gemeinsame Basis aller Fälle."""


class NameUngueltig(EinrichtungFehler):
    """Der Name taugt nicht als Name eines Repos und einer Crate."""

    def __init__(self, name: str, grund: str) -> None:
        super().__init__(f"Name {name!r} geht nicht: {grund}")


class ZielLeer(EinrichtungFehler):
    """Das Ziel enthält keinen Text."""

    def __init__(self) -> None:
        super().__init__("Das Ziel ist leer")


class PlatzhalterUnklar(EinrichtungFehler):
    """Ein Platzhalter steht nicht genau einmal in seiner Datei."""

    def __init__(self, datei: str, platzhalter: str, treffer: int) -> None:
        super().__init__(
            f"{datei}: Platzhalter für {platzhalter} {treffer}-mal gefunden, erwartet genau einmal"
        )


class DateiUnlesbar(EinrichtungFehler):
    """Eine Datei der Vorlage fehlt oder lässt sich nicht lesen."""

    def __init__(self, datei: str, ursache: str) -> None:
        super().__init__(f"{datei} ist nicht lesbar: {ursache}")


class DateiNichtGeschrieben(EinrichtungFehler):
    """Eine Datei ließ sich nicht schreiben."""

    def __init__(self, datei: str, ursache: str) -> None:
        super().__init__(f"{datei} wurde nicht geschrieben: {ursache}")
