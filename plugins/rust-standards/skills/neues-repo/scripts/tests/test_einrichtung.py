"""Tests des Anwendungsfalls mit einer Ablage im Speicher."""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from einrichtung import (
    DateiNichtGeschrieben,
    Dateitext,
    DateiUnlesbar,
    Eingabe,
    Eingerichtet,
    Fundlage,
    Geschrieben,
    Klon,
    Meldung,
    Namensgrund,
    NameUngueltig,
    PlatzhalterUnklar,
    Projekt,
    RepoName,
    Ursache,
    Vorlagendatei,
    Ziel,
    ZielLeer,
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


class Speicher:
    """Ablage im Speicher; Dateien in `gesperrt` lassen sich nicht schreiben."""

    def __init__(
        self, dateien: dict[Vorlagendatei, str], gesperrt: frozenset[Vorlagendatei] = frozenset()
    ) -> None:
        self.dateien = dict(dateien)
        self._gesperrt = gesperrt

    def lesen(self, datei: Vorlagendatei) -> Dateitext | DateiUnlesbar:
        """Der Text der Datei."""
        if datei not in self.dateien:
            return DateiUnlesbar.new(datei, Ursache.new("fehlt"))
        return Dateitext.aus_text(self.dateien[datei])

    def schreiben(
        self, datei: Vorlagendatei, text: Dateitext
    ) -> Geschrieben | DateiNichtGeschrieben:
        """Merkt sich den Text."""
        if datei in self._gesperrt:
            return DateiNichtGeschrieben.new(datei, Ursache.new("gesperrt"))
        self.dateien[datei] = str(text)
        return Geschrieben.new(datei)


def projekt(ziel: str = "Zählt Äpfel.") -> Projekt:
    """Ein gültiges Projekt."""
    name, geprueft = RepoName.new(Eingabe.new("obst_zaehler")), Ziel.new(Eingabe.new(ziel))
    assert isinstance(name, RepoName)
    assert isinstance(geprueft, Ziel)
    return Projekt.new(name, geprueft)


class Einrichten(unittest.TestCase):
    """Der Anwendungsfall."""

    def test_name_und_ziel_stehen_in_allen_dateien(self) -> None:
        speicher = Speicher(VORLAGE)
        ergebnis = einrichten(projekt(), speicher)
        dokument = "# obst_zaehler\n\nZählt Äpfel. Sei knapp.\n\n## Regeln\n"
        manifest = '[package]\nname = "obst_zaehler"\nversion = "0.1.0"\n'
        self.assertEqual(ergebnis, Eingerichtet.new(tuple(Vorlagendatei)))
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
        faelle = (
            (Vorlagendatei.CARGO_LOCK, 'name = "rust-vorlage-neu"\n', Fundlage.FEHLT),
            (Vorlagendatei.CARGO_LOCK, MANIFEST * 2, Fundlage.MEHRFACH),
            (
                Vorlagendatei.CONTEXT,
                "# <Projekt>\n<Ein bis drei Sätze: offen\n",
                Fundlage.FEHLT,
            ),
        )
        for datei, text, lage in faelle:
            with self.subTest(datei=datei, lage=lage):
                vorher = {**VORLAGE, datei: text}
                speicher = Speicher(vorher)
                ergebnis = einrichten(projekt(), speicher)
                assert isinstance(ergebnis, PlatzhalterUnklar)
                self.assertEqual((ergebnis.datei, ergebnis.lage), (datei, lage))
                self.assertEqual(speicher.dateien, vorher)

    def test_zweiter_lauf_scheitert(self) -> None:
        speicher = Speicher(VORLAGE)
        einrichten(projekt(), speicher)
        self.assertIsInstance(einrichten(projekt(), speicher), PlatzhalterUnklar)

    def test_fehler_der_ablage_kommen_zurueck(self) -> None:
        self.assertEqual(
            einrichten(projekt(), Speicher({})),
            DateiUnlesbar.new(Vorlagendatei.CLAUDE, Ursache.new("fehlt")),
        )
        self.assertEqual(
            einrichten(projekt(), Speicher(VORLAGE, frozenset({Vorlagendatei.README}))),
            DateiNichtGeschrieben.new(Vorlagendatei.README, Ursache.new("gesperrt")),
        )


class Werte(unittest.TestCase):
    """Name und Ziel."""

    def test_gueltige_namen(self) -> None:
        for name in ("a", "proxy_rs", "v2_api", "x_1"):
            with self.subTest(name):
                self.assertIsInstance(RepoName.new(Eingabe.new(name)), RepoName)

    def test_ungueltige_namen(self) -> None:
        kein_snake_case = ("", "Foo", "proxy-rs", "_x", "x_", "a__b", "2x", "x\n", "äpfel", "a b")
        vergeben = ("kern", "io", "test", "proc_macro", "fn")
        faelle = {
            **dict.fromkeys(kein_snake_case, Namensgrund.KEIN_SNAKE_CASE),
            **dict.fromkeys(vergeben, Namensgrund.VERGEBEN),
        }
        for name, grund in faelle.items():
            with self.subTest(name):
                eingabe = Eingabe.new(name)
                self.assertEqual(RepoName.new(eingabe), NameUngueltig.new(eingabe, grund))

    def test_ziel_wird_ein_absatz(self) -> None:
        ziel = Ziel.new(Eingabe.new("  Zählt\n  Äpfel. "))
        assert isinstance(ziel, Ziel)
        self.assertEqual(ziel.text, "Zählt Äpfel.")

    def test_leeres_ziel(self) -> None:
        self.assertEqual(Ziel.new(Eingabe.new(" \n ")), ZielLeer.new())


class KlonAufDerPlatte(unittest.TestCase):
    """Der Adapter."""

    def test_schreiben_und_lesen(self) -> None:
        with tempfile.TemporaryDirectory() as ordner:
            klon, text = Klon(Path(ordner)), Dateitext.aus_text("Äpfel\n\nBirnen\n")
            geschrieben = klon.schreiben(Vorlagendatei.README, text)
            self.assertEqual(geschrieben, Geschrieben.new(Vorlagendatei.README))
            self.assertEqual(klon.lesen(Vorlagendatei.README), text)

    def test_fehler_der_platte_werden_werte(self) -> None:
        with tempfile.TemporaryDirectory() as ordner:
            klon = Klon(Path(ordner) / "fehlt")
            self.assertIsInstance(klon.lesen(Vorlagendatei.README), DateiUnlesbar)
            geschrieben = klon.schreiben(Vorlagendatei.README, Dateitext.aus_text(""))
            self.assertIsInstance(geschrieben, DateiNichtGeschrieben)


class Wortlaut(unittest.TestCase):
    """Die Meldungen."""

    def test_jeder_grund_und_jede_lage_hat_einen_wortlaut(self) -> None:
        for grund in Namensgrund:
            self.assertTrue(Meldung.zu(NameUngueltig.new(Eingabe.new("x"), grund)).text)
        ergebnis = einrichten(projekt(), Speicher({**VORLAGE, Vorlagendatei.CLAUDE: ""}))
        assert isinstance(ergebnis, PlatzhalterUnklar)
        self.assertEqual(Meldung.zu(ergebnis).text, "CLAUDE.md: Platzhalter '# <Projekt>' fehlt")
        for lage in Fundlage:
            unklar = PlatzhalterUnklar.new(ergebnis.datei, ergebnis.platzhalter, lage)
            self.assertTrue(Meldung.zu(unklar).text)


if __name__ == "__main__":
    unittest.main()
