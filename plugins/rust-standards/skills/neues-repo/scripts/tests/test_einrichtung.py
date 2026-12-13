"""Tests der Einrichtung: Regeln und Anwendungsfall im Speicher, der Adapter mit Dateien."""

from pathlib import Path

import pytest

from einrichtung import (
    AufrufFehler,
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


def liesmich(text: str) -> Textdatei:
    """Eine gültige README."""
    textdatei = Textdatei.new(Vorlagendatei.README, text)
    assert isinstance(textdatei, Textdatei)
    return textdatei


def projekt(ziel: str = "Zählt Äpfel.") -> Projekt:
    """Ein gültiges Projekt."""
    name, geprueft = RepoName.new("obst_zaehler"), Ziel.new(ziel)
    assert isinstance(name, RepoName)
    assert isinstance(geprueft, Ziel)
    return Projekt.new(name, geprueft)


def test_name_und_ziel_stehen_in_allen_dateien() -> None:
    # Given
    speicher = Speicher(VORLAGE)
    dokument = "# obst_zaehler\n\nZählt Äpfel. Sei knapp.\n\n## Regeln\n"
    manifest = '[package]\nname = "obst_zaehler"\nversion = "0.1.0"\n'

    # When
    ergebnis = einrichten(projekt("Zählt Äpfel."), speicher)

    # Then
    assert ergebnis is Eingerichtet.EINGERICHTET
    assert speicher.dateien[Vorlagendatei.CLAUDE] == dokument
    assert speicher.dateien[Vorlagendatei.CONTEXT] == dokument
    assert speicher.dateien[Vorlagendatei.CARGO_TOML] == manifest
    assert speicher.dateien[Vorlagendatei.CARGO_LOCK] == manifest
    assert "# obst_zaehler\n\nZählt Äpfel.\n" in speicher.dateien[Vorlagendatei.README]


@pytest.mark.parametrize(
    "datei", [Vorlagendatei.CLAUDE, Vorlagendatei.CONTEXT, Vorlagendatei.README]
)
def test_sonderzeichen_im_ziel_bleiben_wie_sie_sind(datei: Vorlagendatei) -> None:
    # Given
    speicher = Speicher(VORLAGE)
    ziel = r'Zählt "A" & \1 {name} <b> $HOME'

    # When
    einrichten(projekt(ziel), speicher)

    # Then
    assert ziel in speicher.dateien[datei]


@pytest.mark.parametrize(
    ("text", "erwartet"),
    [
        pytest.param(
            'name = "rust-vorlage-neu"\n',
            PlatzhalterFehler.new(Vorlagendatei.CARGO_LOCK, Platzhalter.CRATE, Fundlage.FEHLT),
            id="crate_fehlt",
        ),
        pytest.param(
            MANIFEST * 2,
            PlatzhalterFehler.new(Vorlagendatei.CARGO_LOCK, Platzhalter.CRATE, Fundlage.MEHRFACH),
            id="crate_mehrfach",
        ),
        pytest.param(
            "# <Projekt>\n<Ein bis drei Sätze: offen\n",
            PlatzhalterFehler.new(Vorlagendatei.CONTEXT, Platzhalter.ZIEL, Fundlage.FEHLT),
            id="ziel_ohne_ende",
        ),
        pytest.param(" \n", DateiLeer.new(Vorlagendatei.CONTEXT), id="datei_leer"),
    ],
)
def test_geaenderte_vorlage_laesst_alles_unveraendert(
    text: str, erwartet: PlatzhalterFehler | DateiLeer
) -> None:
    # Given
    vorher = {**VORLAGE, erwartet.datei: text}
    speicher = Speicher(vorher)

    # When
    ergebnis = einrichten(projekt(), speicher)

    # Then
    assert ergebnis == erwartet
    assert speicher.dateien == vorher


def test_zweiter_lauf_scheitert() -> None:
    # Given
    speicher = Speicher(VORLAGE)
    einrichten(projekt(), speicher)

    # When
    ergebnis = einrichten(projekt(), speicher)

    # Then
    assert isinstance(ergebnis, PlatzhalterFehler)


def test_lesefehler_der_ablage_kommt_zurueck() -> None:
    # Given
    speicher = Speicher({})

    # When
    ergebnis = einrichten(projekt(), speicher)

    # Then
    assert ergebnis == LeseFehler.new(Vorlagendatei.CLAUDE, URSACHE)


def test_schreibfehler_der_ablage_kommt_zurueck() -> None:
    # Given
    speicher = Speicher(VORLAGE, gesperrt=frozenset({Vorlagendatei.README}))

    # When
    ergebnis = einrichten(projekt(), speicher)

    # Then
    assert ergebnis == SchreibFehler.new(Vorlagendatei.README, URSACHE)


@pytest.mark.parametrize("eingabe", ["a", "proxy_rs", "v2_api", "x_1"])
def test_snake_case_ist_ein_gueltiger_name(eingabe: str) -> None:
    # Given: eingabe

    # When
    name = RepoName.new(eingabe)

    # Then
    assert isinstance(name, RepoName)


@pytest.mark.parametrize(
    "eingabe", ["", "Foo", "proxy-rs", "_x", "x_", "a__b", "2x", "x\n", "äpfel", "a b"]
)
def test_name_ohne_snake_case_scheitert(eingabe: str) -> None:
    # Given: eingabe

    # When
    name = RepoName.new(eingabe)

    # Then
    assert name is NameFehler.KEIN_SNAKE_CASE


@pytest.mark.parametrize("eingabe", ["kern", "io", "test", "proc_macro", "fn"])
def test_vergebener_name_scheitert(eingabe: str) -> None:
    # Given: eingabe

    # When
    name = RepoName.new(eingabe)

    # Then
    assert name is NameFehler.VERGEBEN


def test_ziel_wird_ein_absatz() -> None:
    # Given
    eingabe = "  Zählt\n  Äpfel \U0001f469‍\U0001f33e. "

    # When
    ziel = Ziel.new(eingabe)

    # Then
    assert isinstance(ziel, Ziel)
    assert ziel.text == "Zählt Äpfel \U0001f469‍\U0001f33e."


@pytest.mark.parametrize(
    ("eingabe", "erwartet"),
    [
        pytest.param(" \n ", ZielFehler.LEER, id="leer"),
        pytest.param("a\x00b", ZielFehler.STEUERZEICHEN, id="null"),
        pytest.param("a\x1b[0m", ZielFehler.STEUERZEICHEN, id="escape"),
        pytest.param("a\udcff", ZielFehler.STEUERZEICHEN, id="surrogat"),
    ],
)
def test_ungueltiges_ziel_scheitert(eingabe: str, erwartet: ZielFehler) -> None:
    # Given: eingabe

    # When
    ziel = Ziel.new(eingabe)

    # Then
    assert ziel is erwartet


def test_ursache_ist_nie_leer() -> None:
    # Given
    ohne_text = OSError()

    # When
    ursache = Ursache.new(ohne_text)

    # Then
    assert ursache.text == "OSError: "


def test_klon_liest_was_er_geschrieben_hat(tmp_path: Path) -> None:
    # Given
    klon, textdatei = Klon(tmp_path), liesmich("Äpfel\n")

    # When
    geschrieben = klon.schreiben(textdatei)

    # Then
    assert geschrieben is Geschrieben.GESCHRIEBEN
    assert klon.lesen(Vorlagendatei.README) == textdatei


def test_fehlende_datei_ist_ein_lesefehler(tmp_path: Path) -> None:
    # Given
    klon = Klon(tmp_path / "fehlt")

    # When
    ergebnis = klon.lesen(Vorlagendatei.README)

    # Then
    assert isinstance(ergebnis, LeseFehler)


def test_fehlender_ordner_ist_ein_schreibfehler(tmp_path: Path) -> None:
    # Given
    klon = Klon(tmp_path / "fehlt")

    # When
    ergebnis = klon.schreiben(liesmich("A"))

    # Then
    assert isinstance(ergebnis, SchreibFehler)


def test_kein_utf8_ist_ein_lesefehler(tmp_path: Path) -> None:
    # Given
    (tmp_path / "README.md").write_bytes(b"\xff\xfe")

    # When
    ergebnis = Klon(tmp_path).lesen(Vorlagendatei.README)

    # Then
    assert isinstance(ergebnis, LeseFehler)


@pytest.mark.parametrize(
    "fehler",
    [
        *NameFehler,
        *ZielFehler,
        *(
            PlatzhalterFehler.new(Vorlagendatei.CLAUDE, Platzhalter.TITEL, lage)
            for lage in Fundlage
        ),
        DateiLeer.new(Vorlagendatei.CLAUDE),
        LeseFehler.new(Vorlagendatei.CLAUDE, URSACHE),
        SchreibFehler.new(Vorlagendatei.CLAUDE, URSACHE),
    ],
    ids=repr,
)
def test_jeder_fehler_hat_einen_wortlaut(fehler: AufrufFehler) -> None:
    # Given: fehler

    # When
    meldung = Meldung.new(fehler)

    # Then
    assert meldung.text


def test_meldung_nennt_datei_und_platzhalter() -> None:
    # Given
    fehler = PlatzhalterFehler.new(Vorlagendatei.CLAUDE, Platzhalter.TITEL, Fundlage.FEHLT)

    # When
    meldung = Meldung.new(fehler)

    # Then
    assert meldung.text == "CLAUDE.md: Platzhalter '# <Projekt>' fehlt"
