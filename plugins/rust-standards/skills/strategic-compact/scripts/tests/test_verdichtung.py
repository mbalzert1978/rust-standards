"""Tests des Hooks: Regeln und Formate einzeln, der Anwendungsfall mit echten Zustandsdateien."""

import json
import os
import time
from collections.abc import Callable
from pathlib import Path

import pytest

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


def lauf(ordner: Path, *zeilen: str, zustand: Path | None = None) -> Bilanz:
    """Ein Aufruf mit diesem Transkript und den Vorgaben."""
    transkript = ordner / "transkript.jsonl"
    transkript.write_text("\n".join(zeilen))
    sitzung = Sitzung.new("test")
    assert isinstance(sitzung, Sitzung)
    return erinnern(
        Transkript(transkript),
        Zustandsdateien(zustand or ordner, sitzung),
        einstellungen_lesen({}, KeinJson.KEIN_JSON),
    )


@pytest.mark.parametrize(
    ("zahl", "erwartet"), [(0, ZahlFehler.ZU_KLEIN), (10**10, ZahlFehler.ZU_GROSS)]
)
@pytest.mark.parametrize("fabrik", [Tokens.new, Aufrufe.new, Tage.new])
def test_zahl_ausserhalb_der_grenzen_scheitert(
    fabrik: Callable[[int], object], zahl: int, erwartet: ZahlFehler
) -> None:
    # Given: fabrik, zahl

    # When
    ergebnis = fabrik(zahl)

    # Then
    assert ergebnis is erwartet


def test_aufrufe_beginnen_an_der_obergrenze_neu() -> None:
    # Given
    obergrenze = aufrufe(1_000_000)

    # When
    naechster = obergrenze.naechster()

    # Then
    assert naechster == Aufrufe.erster()


def test_sitzung_ist_sicher_im_dateinamen() -> None:
    # Given
    eingabe = "../a b/ä-1_x"

    # When
    sitzung = Sitzung.new(eingabe)

    # Then
    assert isinstance(sitzung, Sitzung)
    assert sitzung.kennung == "ab-1_x"


def test_sitzung_ohne_erlaubte_zeichen_scheitert() -> None:
    # Given
    eingabe = "../"

    # When
    sitzung = Sitzung.new(eingabe)

    # Then
    assert sitzung is SitzungFehler.OHNE_KENNUNG


def test_datei_gilt_vor_vorgabe() -> None:
    # Given
    datei = json_lesen('{"compact_threshold": 7}')

    # When
    gelesen = einstellungen_lesen({}, datei)

    # Then
    assert gelesen.aufrufe.schwelle == aufrufe(7)


def test_umgebung_gilt_vor_datei() -> None:
    # Given
    datei = json_lesen('{"compact_threshold": 7}')
    umgebung = {"COMPACT_THRESHOLD": "9"}

    # When
    gelesen = einstellungen_lesen(umgebung, datei)

    # Then
    assert gelesen.aufrufe.schwelle == aufrufe(9)


def test_ungueltiger_wert_der_datei_weicht_der_vorgabe() -> None:
    # Given
    datei = json_lesen('{"compact_state_ttl_days": "kaputt"}')

    # When
    gelesen = einstellungen_lesen({}, datei)

    # Then
    assert gelesen.aufbewahrung == Tage.aufbewahrung()


@pytest.mark.parametrize(
    "ungueltig", ["", "0", "-1", "x", "10001", pytest.param("9" * 5000, id="5000_ziffern")]
)
def test_ungueltiger_wert_der_umgebung_weicht_der_datei(ungueltig: str) -> None:
    # Given
    datei = json_lesen('{"compact_threshold": 7}')
    umgebung = {"COMPACT_THRESHOLD": ungueltig}

    # When
    gelesen = einstellungen_lesen(umgebung, datei)

    # Then
    assert gelesen.aufrufe.schwelle == aufrufe(7)


@pytest.mark.parametrize("fenster", Kontextfenster)
def test_null_schaltet_die_kontextschwelle_ab(fenster: Kontextfenster) -> None:
    # Given
    umgebung = {"COMPACT_CONTEXT_THRESHOLD": "0"}

    # When
    gelesen = einstellungen_lesen(umgebung, KeinJson.KEIN_JSON)

    # Then
    assert gelesen.kontext.schwelle(fenster) is Aus.AUS


@pytest.mark.parametrize(
    ("modell", "art"),
    [
        pytest.param({}, Modellart.OHNE_ANGABE, id="ohne_modell"),
        pytest.param({"model": "opus[1M]"}, Modellart.MIT_GROSSEM_FENSTER, id="grosses_fenster"),
    ],
)
def test_zeile_mit_verbrauch_ergibt_einen_stand(modell: dict[str, str], art: Modellart) -> None:
    # Given
    verbrauch = {"input_tokens": 1, "cache_read_input_tokens": 2}
    zeile = json.dumps({"usage": verbrauch, **modell})

    # When
    stand = stand_aus_zeile(zeile)

    # Then
    assert stand == Kontextstand.new(tokens(3), art)


@pytest.mark.parametrize(
    "zeile",
    [
        "",
        "{",
        "[]",
        "null",
        '{"usage": 1}',
        '{"usage": {}}',
        pytest.param("[" * 100_000, id="tief_verschachtelt"),
    ],
)
def test_zeile_ohne_verbrauch_ergibt_keinen_stand(zeile: str) -> None:
    # Given: zeile

    # When
    stand = stand_aus_zeile(zeile)

    # Then
    assert stand is OhneStand.OHNE_STAND


@pytest.mark.parametrize(
    ("nutzlast", "umgebung", "erwartet"),
    [
        ('{"session_id": "nutzlast"}', {"CLAUDE_SESSION_ID": "umgebung"}, "nutzlast"),
        ('{"session_id": 5}', {"CLAUDE_SESSION_ID": "umgebung"}, "umgebung"),
        ("kaputt", {}, "default"),
    ],
    ids=["nutzlast", "umgebung", "vorgabe"],
)
def test_sitzung_aus_nutzlast_umgebung_oder_vorgabe(
    nutzlast: str, umgebung: dict[str, str], erwartet: str
) -> None:
    # Given
    gelesen = json_lesen(nutzlast)

    # When
    aufruf = Hookaufruf.new(gelesen, umgebung)

    # Then
    assert aufruf.sitzung.kennung == erwartet


@pytest.mark.parametrize(
    ("anzahl", "erwartet"),
    [(1, Stille), (3, SchwelleErreicht), (4, Stille), (5, Zwischenstand)],
)
def test_hinweis_an_der_schwelle_und_dann_je_abstand(anzahl: int, erwartet: type) -> None:
    # Given
    einstellungen = Aufrufeinstellungen.new(aufrufe(3), aufrufe(2))

    # When
    hinweis = aufrufhinweis(aufrufe(anzahl), einstellungen)

    # Then
    assert isinstance(hinweis, erwartet)


@pytest.mark.parametrize(("anzahl", "erwartet"), [(3, SchwelleErreicht), (5, Stille)])
def test_ohne_abstand_nur_der_hinweis_an_der_schwelle(anzahl: int, erwartet: type) -> None:
    # Given
    einstellungen = Aufrufeinstellungen.new(aufrufe(3), Aus.AUS)

    # When
    hinweis = aufrufhinweis(aufrufe(anzahl), einstellungen)

    # Then
    assert isinstance(hinweis, erwartet)


@pytest.mark.parametrize(
    ("vorher", "menge"),
    [
        pytest.param((150_000,), 160_000, id="schwelle_erreicht"),
        pytest.param((160_000, 170_000, 20_000), 165_000, id="nach_compact_wieder"),
    ],
)
def test_neue_stufe_erinnert(tmp_path: Path, vorher: tuple[int, ...], menge: int) -> None:
    # Given
    for frueher in vorher:
        lauf(tmp_path, antwort(frueher))

    # When
    bilanz = lauf(tmp_path, antwort(menge))

    # Then
    assert bilanz.hinweise == (KontextVoll.new(tokens(menge), Kontextfenster.KLEIN),)


@pytest.mark.parametrize(
    ("vorher", "menge"),
    [
        pytest.param((), 150_000, id="unter_der_schwelle"),
        pytest.param((160_000,), 170_000, id="gleiche_stufe"),
        pytest.param((160_000,), 20_000, id="nach_compact"),
    ],
)
def test_ohne_neue_stufe_bleibt_es_still(
    tmp_path: Path, vorher: tuple[int, ...], menge: int
) -> None:
    # Given
    for frueher in vorher:
        lauf(tmp_path, antwort(frueher))

    # When
    bilanz = lauf(tmp_path, antwort(menge))

    # Then
    assert bilanz.hinweise == ()


@pytest.mark.parametrize(
    ("modell", "menge"),
    [
        pytest.param("opus[1m]", 180_000, id="am_modell_erkannt"),
        pytest.param("opus", 210_000, id="an_der_menge_erkannt"),
    ],
)
def test_grosses_fenster_erinnert_spaeter(tmp_path: Path, modell: str, menge: int) -> None:
    # Given
    zeile = antwort(menge, modell)

    # When
    bilanz = lauf(tmp_path, zeile)

    # Then
    assert bilanz.hinweise == ()


def test_grosses_fenster_erinnert_an_seiner_schwelle(tmp_path: Path) -> None:
    # Given
    zeile = antwort(250_000)

    # When
    bilanz = lauf(tmp_path, zeile)

    # Then
    assert bilanz.hinweise == (KontextVoll.new(tokens(250_000), Kontextfenster.GROSS),)


def test_die_letzte_antwort_zaehlt(tmp_path: Path) -> None:
    # Given
    zeilen = (antwort(190_000), antwort(5), '{"type": "user"}')

    # When
    bilanz = lauf(tmp_path, *zeilen)

    # Then
    assert bilanz.hinweise == ()


def test_ohne_gedaechtnis_kein_hinweis_aber_eine_stoerung(tmp_path: Path) -> None:
    # Given
    fehlt = tmp_path / "fehlt"

    # When
    bilanz = lauf(tmp_path, antwort(190_000), zustand=fehlt)

    # Then
    assert bilanz.hinweise == ()
    assert SchreibFehler in [type(stoerung) for stoerung in bilanz.stoerungen]


def test_beim_ersten_aufruf_verschwinden_nur_alte_zustandsdateien(tmp_path: Path) -> None:
    # Given
    alt = time.time() - 15 * 24 * 60 * 60
    for name in ("claude-tool-count-alt", "claude-context-bucket-alt", "fremd"):
        (tmp_path / name).write_text("1")
        os.utime(tmp_path / name, (alt, alt))
    (tmp_path / "claude-tool-count-neu").write_text("1")

    # When
    lauf(tmp_path)

    # Then
    assert {pfad.name for pfad in tmp_path.iterdir()} == {
        "claude-tool-count-neu",
        "claude-tool-count-test",
        "fremd",
        "transkript.jsonl",
    }
