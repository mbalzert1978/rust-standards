"""Tests des Hooks: Regeln und Formate einzeln, der Anwendungsfall mit echten Zustandsdateien."""

import json
import os
import sys
import tempfile
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from verdichtung.aufruf_regel import aufrufhinweis
from verdichtung.aufrufe import Aufrufe
from verdichtung.einstellungen import Aufrufeinstellungen
from verdichtung.einstellungen_format import einstellungen_lesen
from verdichtung.erinnern import Bilanz, erinnern
from verdichtung.grenzen import Aus, ZahlFehler
from verdichtung.hinweis import KontextVoll, SchwelleErreicht, Stille, Zwischenstand
from verdichtung.hookaufruf import Hookaufruf
from verdichtung.json_format import KeinJson, json_lesen
from verdichtung.kontextfenster import Kontextfenster
from verdichtung.kontextstand import Kontextstand, Modellart, OhneStand
from verdichtung.sitzung import Sitzung, SitzungFehler
from verdichtung.stoerung import SchreibFehler
from verdichtung.tage import Tage
from verdichtung.tokens import Tokens
from verdichtung.transkript import Transkript
from verdichtung.transkript_format import stand_aus_zeile
from verdichtung.zustandsdateien import Zustandsdateien


def tokens(anzahl: int) -> Tokens:
    """Eine gültige Menge."""
    wert = Tokens.new(anzahl)
    assert isinstance(wert, Tokens)
    return wert


def aufrufe(anzahl: int) -> Aufrufe:
    """Eine gültige Anzahl."""
    wert = Aufrufe.new(anzahl)
    assert isinstance(wert, Aufrufe)
    return wert


def antwort(menge: int, modell: str = "claude") -> str:
    """Eine Zeile des Transkripts."""
    return json.dumps({"message": {"model": modell, "usage": {"input_tokens": menge}}})


class Invarianten(unittest.TestCase):
    """Was `new` zulässt."""

    def test_zahlen_haben_grenzen(self) -> None:
        for fabrik in (Tokens.new, Aufrufe.new, Tage.new):
            self.assertIs(fabrik(0), ZahlFehler.ZU_KLEIN)
            self.assertIs(fabrik(10**10), ZahlFehler.ZU_GROSS)

    def test_aufrufe_beginnen_an_der_obergrenze_neu(self) -> None:
        self.assertEqual(aufrufe(1_000_000).naechster(), Aufrufe.erster())

    def test_sitzung_ist_sicher_im_dateinamen(self) -> None:
        sitzung = Sitzung.new("../a b/ä-1_x")
        assert isinstance(sitzung, Sitzung)
        self.assertEqual(sitzung.kennung, "ab-1_x")
        self.assertIs(Sitzung.new("../"), SitzungFehler.OHNE_KENNUNG)


class Formate(unittest.TestCase):
    """Was von draußen kommt."""

    def test_umgebung_vor_datei_vor_vorgabe(self) -> None:
        datei = json_lesen('{"compact_threshold": 7, "compact_state_ttl_days": "kaputt"}')
        self.assertEqual(einstellungen_lesen({}, datei).aufrufe.schwelle, aufrufe(7))
        self.assertEqual(einstellungen_lesen({}, datei).aufbewahrung, Tage.aufbewahrung())
        gesetzt = einstellungen_lesen({"COMPACT_THRESHOLD": "9"}, datei)
        self.assertEqual(gesetzt.aufrufe.schwelle, aufrufe(9))
        for ungueltig in ("", "0", "-1", "x", "10001", "9" * 5000):
            with self.subTest(ungueltig[:6]):
                gelesen = einstellungen_lesen({"COMPACT_THRESHOLD": ungueltig}, datei)
                self.assertEqual(gelesen.aufrufe.schwelle, aufrufe(7))

    def test_null_schaltet_die_kontextschwelle_ab(self) -> None:
        gelesen = einstellungen_lesen({"COMPACT_CONTEXT_THRESHOLD": "0"}, KeinJson.KEIN_JSON)
        for fenster in Kontextfenster:
            self.assertIs(gelesen.kontext.schwelle(fenster), Aus.AUS)

    def test_zeile_des_transkripts(self) -> None:
        verbrauch = {"input_tokens": 1, "cache_read_input_tokens": 2}
        ohne_angabe = Kontextstand.new(tokens(3), Modellart.OHNE_ANGABE)
        gross = Kontextstand.new(tokens(3), Modellart.MIT_GROSSEM_FENSTER)
        self.assertEqual(stand_aus_zeile(json.dumps({"usage": verbrauch})), ohne_angabe)
        self.assertEqual(
            stand_aus_zeile(json.dumps({"usage": verbrauch, "model": "opus[1M]"})), gross
        )
        for zeile in ("", "{", "[]", "null", '{"usage": 1}', '{"usage": {}}', "[" * 100_000):
            with self.subTest(zeile[:12]):
                self.assertIs(stand_aus_zeile(zeile), OhneStand.OHNE_STAND)

    def test_sitzung_aus_nutzlast_umgebung_oder_vorgabe(self) -> None:
        umgebung = {"CLAUDE_SESSION_ID": "umgebung"}
        faelle: tuple[tuple[str, dict[str, str], str], ...] = (
            ('{"session_id": "nutzlast"}', umgebung, "nutzlast"),
            ('{"session_id": 5}', umgebung, "umgebung"),
            ("kaputt", {}, "default"),
        )
        for nutzlast, gesetzt, erwartet in faelle:
            with self.subTest(erwartet):
                aufruf = Hookaufruf.new(json_lesen(nutzlast), gesetzt)
                self.assertEqual(aufruf.sitzung.kennung, erwartet)


class Aufrufregel(unittest.TestCase):
    """Hinweise nach Zahl der Aufrufe."""

    def test_schwelle_dann_je_abstand(self) -> None:
        einstellungen = Aufrufeinstellungen.new(aufrufe(3), aufrufe(2))
        self.assertIs(aufrufhinweis(aufrufe(1), einstellungen), Stille.STILLE)
        self.assertIsInstance(aufrufhinweis(aufrufe(3), einstellungen), SchwelleErreicht)
        self.assertIs(aufrufhinweis(aufrufe(4), einstellungen), Stille.STILLE)
        self.assertIsInstance(aufrufhinweis(aufrufe(5), einstellungen), Zwischenstand)

    def test_ohne_abstand_nur_ein_hinweis(self) -> None:
        einstellungen = Aufrufeinstellungen.new(aufrufe(3), Aus.AUS)
        self.assertIsInstance(aufrufhinweis(aufrufe(3), einstellungen), SchwelleErreicht)
        self.assertIs(aufrufhinweis(aufrufe(5), einstellungen), Stille.STILLE)


class Anwendungsfall(unittest.TestCase):
    """Ganze Läufe in einem eigenen Ordner."""

    def setUp(self) -> None:
        ordner = tempfile.TemporaryDirectory()
        self.addCleanup(ordner.cleanup)
        self.ordner = Path(ordner.name)
        self.transkript = self.ordner / "transkript.jsonl"

    def lauf(self, *zeilen: str, ordner: Path | None = None) -> Bilanz:
        """Ein Aufruf mit diesem Transkript und den Vorgaben."""
        self.transkript.write_text("\n".join(zeilen))
        sitzung = Sitzung.new("test")
        assert isinstance(sitzung, Sitzung)
        return erinnern(
            Transkript(self.transkript),
            Zustandsdateien(ordner or self.ordner, sitzung),
            einstellungen_lesen({}, KeinJson.KEIN_JSON),
        )

    def test_je_stufe_eine_erinnerung_und_nach_compact_wieder(self) -> None:
        verlauf = (
            (150_000, False),
            (160_000, True),
            (170_000, False),
            (20_000, False),
            (165_000, True),
        )
        for menge, erinnert in verlauf:
            with self.subTest(menge):
                hinweise = self.lauf(antwort(menge)).hinweise
                voll = KontextVoll.new(tokens(menge), Kontextfenster.KLEIN)
                self.assertEqual(hinweise, (voll,) if erinnert else ())

    def test_grosses_fenster(self) -> None:
        for modell, menge in (("opus[1m]", 180_000), ("opus", 210_000)):
            with self.subTest(modell):
                self.assertEqual(self.lauf(antwort(menge, modell)).hinweise, ())
        voll = KontextVoll.new(tokens(250_000), Kontextfenster.GROSS)
        self.assertEqual(self.lauf(antwort(250_000)).hinweise, (voll,))

    def test_die_letzte_antwort_zaehlt(self) -> None:
        self.assertEqual(self.lauf(antwort(190_000), antwort(5), '{"type": "user"}').hinweise, ())

    def test_ohne_gedaechtnis_kein_hinweis_aber_eine_stoerung(self) -> None:
        bilanz = self.lauf(antwort(190_000), ordner=self.ordner / "fehlt")
        self.assertEqual(bilanz.hinweise, ())
        self.assertIn(SchreibFehler, [type(stoerung) for stoerung in bilanz.stoerungen])

    def test_beim_ersten_aufruf_verschwinden_nur_alte_zustandsdateien(self) -> None:
        alt = time.time() - 15 * 24 * 60 * 60
        for name in ("claude-tool-count-alt", "claude-context-bucket-alt", "fremd"):
            (self.ordner / name).write_text("1")
            os.utime(self.ordner / name, (alt, alt))
        (self.ordner / "claude-tool-count-neu").write_text("1")
        self.lauf()
        self.assertEqual(
            {pfad.name for pfad in self.ordner.iterdir()},
            {"claude-tool-count-neu", "claude-tool-count-test", "fremd", "transkript.jsonl"},
        )


if __name__ == "__main__":
    unittest.main()
