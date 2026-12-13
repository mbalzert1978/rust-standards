"""Tests des Anwendungsfalls mit einer Ablage im Speicher."""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from einrichtung import (
    DateiUnlesbar,
    Klon,
    NameUngueltig,
    PlatzhalterUnklar,
    Projekt,
    RepoName,
    Ziel,
    ZielLeer,
    einrichten,
)

DOKUMENT = "# <Projekt>\n\n<Ein bis drei Sätze: was und für wen.> Sei knapp.\n\n## Regeln\n"
MANIFEST = '[package]\nname = "rust-vorlage"\nversion = "0.1.0"\n'
VORLAGE = {
    "CLAUDE.md": DOKUMENT,
    "CONTEXT.md": DOKUMENT,
    "Cargo.toml": MANIFEST,
    "Cargo.lock": MANIFEST,
    "README.md": "# rust-vorlage\n",
}


class Speicher:
    """Ablage im Speicher."""

    def __init__(self, dateien: dict[str, str]) -> None:
        self.dateien = dict(dateien)

    def lesen(self, datei: str) -> str:
        """Der Text der Datei."""
        if datei not in self.dateien:
            raise DateiUnlesbar(datei, "fehlt")
        return self.dateien[datei]

    def schreiben(self, datei: str, text: str) -> None:
        """Merkt sich den Text."""
        self.dateien[datei] = text


def projekt(ziel: str = "Zählt Äpfel.") -> Projekt:
    """Ein gültiges Projekt."""
    return Projekt(RepoName("obst-zaehler"), Ziel(ziel))


class Einrichten(unittest.TestCase):
    """Der Anwendungsfall."""

    def test_name_und_ziel_stehen_in_allen_dateien(self) -> None:
        speicher = Speicher(VORLAGE)
        geschrieben = einrichten(projekt(), speicher)
        dokument = "# obst-zaehler\n\nZählt Äpfel. Sei knapp.\n\n## Regeln\n"
        self.assertEqual(set(geschrieben), set(VORLAGE))
        self.assertEqual(speicher.dateien["CLAUDE.md"], dokument)
        self.assertEqual(speicher.dateien["CONTEXT.md"], dokument)
        for datei in ("Cargo.toml", "Cargo.lock"):
            self.assertIn('name = "obst-zaehler"\n', speicher.dateien[datei])
        self.assertTrue(
            speicher.dateien["README.md"].startswith("# obst-zaehler\n\nZählt Äpfel.\n")
        )

    def test_sonderzeichen_im_ziel_bleiben_wie_sie_sind(self) -> None:
        speicher = Speicher(VORLAGE)
        ziel = r'Zählt "A" & \1 {name} <b> $HOME'
        einrichten(projekt(ziel), speicher)
        for datei in ("CLAUDE.md", "CONTEXT.md", "README.md"):
            self.assertIn(ziel, speicher.dateien[datei])

    def test_geaenderte_vorlage_laesst_alles_unveraendert(self) -> None:
        faelle = {"fehlt": "name = 'anders'\n", "doppelt": MANIFEST * 2}
        for fall, manifest in faelle.items():
            with self.subTest(fall):
                vorher = {**VORLAGE, "Cargo.lock": manifest}
                speicher = Speicher(vorher)
                with self.assertRaises(PlatzhalterUnklar):
                    einrichten(projekt(), speicher)
                self.assertEqual(speicher.dateien, vorher)

    def test_zweiter_lauf_scheitert(self) -> None:
        speicher = Speicher(VORLAGE)
        einrichten(projekt(), speicher)
        with self.assertRaises(PlatzhalterUnklar):
            einrichten(projekt(), speicher)


class Werte(unittest.TestCase):
    """Name und Ziel."""

    def test_gueltige_namen(self) -> None:
        for name in ("a", "proxy-rs", "v2-api"):
            with self.subTest(name):
                self.assertEqual(RepoName(name).text, name)

    def test_ungueltige_namen(self) -> None:
        for name in ("", "Foo", "-x", "x-", "a--b", "2x", "a_b", "x\n", "kern", "io", "test", "fn"):
            with self.subTest(name), self.assertRaises(NameUngueltig):
                RepoName(name)

    def test_ziel_wird_ein_absatz(self) -> None:
        self.assertEqual(Ziel("  Zählt\n  Äpfel. ").text, "Zählt Äpfel.")

    def test_leeres_ziel(self) -> None:
        with self.assertRaises(ZielLeer):
            Ziel(" \n ")


class KlonAufDerPlatte(unittest.TestCase):
    """Der Adapter."""

    def test_schreiben_und_lesen(self) -> None:
        with tempfile.TemporaryDirectory() as ordner:
            klon = Klon(Path(ordner))
            klon.schreiben("a.md", "Äpfel\n")
            self.assertEqual(klon.lesen("a.md"), "Äpfel\n")

    def test_fehlende_datei(self) -> None:
        with tempfile.TemporaryDirectory() as ordner, self.assertRaises(DateiUnlesbar):
            Klon(Path(ordner)).lesen("fehlt.md")


if __name__ == "__main__":
    unittest.main()
