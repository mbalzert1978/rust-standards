"""Tests des Anwendungsfalls mit einer Ablage im Speicher."""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from einrichtung import (
    DateiLeer,
    Eingerichtet,
    Fundlage,
    Geschrieben,
    Klon,
    LadeFehler,
    LeseFehler,
    Meldung,
    NameFehler,
    Platzhalter,
    PlatzhalterFehler,
    Projekt,
    RepoName,
    SchreibFehler,
    Textdatei,
    Ursache,
    Vorlagendatei,
    Ziel,
    ZielFehler,
    einrichten,
)

DOKUMENT = "# <Projekt>\n\n<Ein bis drei Sätze: was und für wen.> Sei knapp.\n\n## Regeln\n"
MANIFEST = '[package]\nname = "rust-vorlage"\nversion = "0.1.0"\n'
VORLAGE = {
    Vorlagendatei.CLAUDE: DOKUMENT,
    Vorlagendatei.CONTEXT: DOKUMENT,
    Vorlagendatei.CARGO_TOML: MANIFEST,
    Vorlagendatei.CARGO_LOCK: MANIFEST,
    Vorlagendatei.README: "# rust-vorlage\n",
}
URSACHE = Ursache.new(OSError("gesperrt"))


class Speicher:
    """Ablage im Speicher; Dateien in `gesperrt` lassen sich nicht schreiben."""

    def __init__(
        self, dateien: dict[Vorlagendatei, str], gesperrt: frozenset[Vorlagendatei] = frozenset()
    ) -> None:
        self.dateien = dict(dateien)
        self._gesperrt = gesperrt

    def lesen(self, datei: Vorlagendatei) -> Textdatei | LadeFehler:
        """Die Datei mit ihrem Text."""
        if datei not in self.dateien:
            return LeseFehler.new(datei, URSACHE)
        return Textdatei.new(datei, self.dateien[datei])

    def schreiben(self, textdatei: Textdatei) -> Geschrieben | SchreibFehler:
        """Merkt sich den Text."""
        if textdatei.datei in self._gesperrt:
            return SchreibFehler.new(textdatei.datei, URSACHE)
        self.dateien[textdatei.datei] = textdatei.text
        return Geschrieben.GESCHRIEBEN


def projekt(ziel: str = "Zählt Äpfel.") -> Projekt:
    """Ein gültiges Projekt."""
    name, geprueft = RepoName.new("obst_zaehler"), Ziel.new(ziel)
    assert isinstance(name, RepoName)
    assert isinstance(geprueft, Ziel)
    return Projekt.new(name, geprueft)


class Einrichten(unittest.TestCase):
    """Der Anwendungsfall."""

    def test_name_und_ziel_stehen_in_allen_dateien(self) -> None:
        speicher = Speicher(VORLAGE)
        self.assertIs(einrichten(projekt(), speicher), Eingerichtet.EINGERICHTET)
        dokument = "# obst_zaehler\n\nZählt Äpfel. Sei knapp.\n\n## Regeln\n"
        manifest = '[package]\nname = "obst_zaehler"\nversion = "0.1.0"\n'
        self.assertEqual(speicher.dateien[Vorlagendatei.CLAUDE], dokument)
        self.assertEqual(speicher.dateien[Vorlagendatei.CONTEXT], dokument)
        self.assertEqual(speicher.dateien[Vorlagendatei.CARGO_TOML], manifest)
        self.assertEqual(speicher.dateien[Vorlagendatei.CARGO_LOCK], manifest)
        self.assertIn("# obst_zaehler\n\nZählt Äpfel.\n", speicher.dateien[Vorlagendatei.README])

    def test_sonderzeichen_im_ziel_bleiben_wie_sie_sind(self) -> None:
        speicher = Speicher(VORLAGE)
        ziel = r'Zählt "A" & \1 {name} <b> $HOME'
        einrichten(projekt(ziel), speicher)
        for datei in (Vorlagendatei.CLAUDE, Vorlagendatei.CONTEXT, Vorlagendatei.README):
            self.assertIn(ziel, speicher.dateien[datei])

    def test_geaenderte_vorlage_laesst_alles_unveraendert(self) -> None:
        lock, context = Vorlagendatei.CARGO_LOCK, Vorlagendatei.CONTEXT
        crate, ziel = Platzhalter.CRATE, Platzhalter.ZIEL
        ohne_ende = "# <Projekt>\n<Ein bis drei Sätze: offen\n"
        faelle = (
            ('name = "rust-vorlage-neu"\n', PlatzhalterFehler.new(lock, crate, Fundlage.FEHLT)),
            (MANIFEST * 2, PlatzhalterFehler.new(lock, crate, Fundlage.MEHRFACH)),
            (ohne_ende, PlatzhalterFehler.new(context, ziel, Fundlage.FEHLT)),
            (" \n", DateiLeer.new(context)),
        )
        for text, erwartet in faelle:
            with self.subTest(erwartet):
                vorher = {**VORLAGE, erwartet.datei: text}
                speicher = Speicher(vorher)
                self.assertEqual(einrichten(projekt(), speicher), erwartet)
                self.assertEqual(speicher.dateien, vorher)

    def test_zweiter_lauf_scheitert(self) -> None:
        speicher = Speicher(VORLAGE)
        einrichten(projekt(), speicher)
        self.assertIsInstance(einrichten(projekt(), speicher), PlatzhalterFehler)

    def test_fehler_der_ablage_kommen_zurueck(self) -> None:
        self.assertEqual(
            einrichten(projekt(), Speicher({})), LeseFehler.new(Vorlagendatei.CLAUDE, URSACHE)
        )
        self.assertEqual(
            einrichten(projekt(), Speicher(VORLAGE, frozenset({Vorlagendatei.README}))),
            SchreibFehler.new(Vorlagendatei.README, URSACHE),
        )


class Invarianten(unittest.TestCase):
    """Was `new` zulässt."""

    def test_gueltige_namen(self) -> None:
        for name in ("a", "proxy_rs", "v2_api", "x_1"):
            with self.subTest(name):
                self.assertIsInstance(RepoName.new(name), RepoName)

    def test_kein_snake_case(self) -> None:
        for name in ("", "Foo", "proxy-rs", "_x", "x_", "a__b", "2x", "x\n", "äpfel", "a b"):
            with self.subTest(name):
                self.assertIs(RepoName.new(name), NameFehler.KEIN_SNAKE_CASE)

    def test_vergebene_namen(self) -> None:
        for name in ("kern", "io", "test", "proc_macro", "fn"):
            with self.subTest(name):
                self.assertIs(RepoName.new(name), NameFehler.VERGEBEN)

    def test_ziel_wird_ein_absatz(self) -> None:
        ziel = Ziel.new("  Zählt\n  Äpfel \U0001f469‍\U0001f33e. ")
        assert isinstance(ziel, Ziel)
        self.assertEqual(ziel.text, "Zählt Äpfel \U0001f469‍\U0001f33e.")

    def test_ungueltige_ziele(self) -> None:
        self.assertIs(Ziel.new(" \n "), ZielFehler.LEER)
        for text in ("a\x00b", "a\x1b[0m", "a\udcff"):
            with self.subTest(repr(text)):
                self.assertIs(Ziel.new(text), ZielFehler.STEUERZEICHEN)

    def test_ursache_ist_nie_leer(self) -> None:
        self.assertEqual(Ursache.new(OSError()).text, "OSError: ")


class KlonAufDerPlatte(unittest.TestCase):
    """Der Adapter."""

    def test_schreiben_und_lesen(self) -> None:
        with tempfile.TemporaryDirectory() as ordner:
            klon, textdatei = Klon(Path(ordner)), Textdatei.new(Vorlagendatei.README, "Äpfel\n")
            assert isinstance(textdatei, Textdatei)
            self.assertIs(klon.schreiben(textdatei), Geschrieben.GESCHRIEBEN)
            self.assertEqual(klon.lesen(Vorlagendatei.README), textdatei)

    def test_fehler_der_platte_werden_werte(self) -> None:
        with tempfile.TemporaryDirectory() as ordner:
            klon, textdatei = Klon(Path(ordner) / "x"), Textdatei.new(Vorlagendatei.README, "A")
            assert isinstance(textdatei, Textdatei)
            self.assertIsInstance(klon.lesen(Vorlagendatei.README), LeseFehler)
            self.assertIsInstance(klon.schreiben(textdatei), SchreibFehler)

    def test_kein_utf8_ist_ein_lesefehler(self) -> None:
        with tempfile.TemporaryDirectory() as ordner:
            (Path(ordner) / "README.md").write_bytes(b"\xff\xfe")
            self.assertIsInstance(Klon(Path(ordner)).lesen(Vorlagendatei.README), LeseFehler)


class Wortlaut(unittest.TestCase):
    """Die Meldungen."""

    def test_jeder_fehler_hat_einen_wortlaut(self) -> None:
        datei = Vorlagendatei.CLAUDE
        lagen = [PlatzhalterFehler.new(datei, Platzhalter.TITEL, lage) for lage in Fundlage]
        for fehler in (*NameFehler, *ZielFehler, *lagen, DateiLeer.new(datei)):
            with self.subTest(fehler):
                self.assertTrue(Meldung.new(fehler).text)
        self.assertEqual(Meldung.new(lagen[0]).text, "CLAUDE.md: Platzhalter '# <Projekt>' fehlt")


if __name__ == "__main__":
    unittest.main()
