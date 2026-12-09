---
name: rust-architektur
description: Architektur für Rust-Programme mit Kern, Ports und Adaptern in einem Cargo-Workspace, Abhängigkeiten nur nach innen, Kern nach Fachteilen geschnitten. Nutze diese Skill, bevor du in einem Rust-Repo eine Crate, ein Modul, einen Port, einen Adapter, einen Anwendungsfall oder eine Regel anlegst oder verschiebst, wenn du entscheidest, wohin neuer Code gehört, und wenn du eine Änderung auf Verstöße gegen den Schnitt prüfst, auch wenn niemand „Architektur“ sagt.
---

# Architektur: Kern, Ports, Adapter

Ein klar abgegrenzter **Kern** enthält alle Regeln. Er steuert die Außenwelt nur über **Ports**, die
er selbst vorgibt. **Adapter** in eigenen Crates setzen die Ports um. Das **Binary** ist nur Klebstoff.
Der Aufbau der einzelnen Typen steht in der Skill `rust-typen`, das Format der Specs in `specs`.

Die Beispiele stammen aus einer erfundenen Ausleihe für eine Bibliothek. Ersetze sie im Kopf durch
die Begriffe aus dem `CONTEXT.md` des Repos.

```
        ┌──────────────────── Binary (src/main.rs) ───────────────────────┐
        │ baut Adapter, ruft den Anwendungsfall, macht aus Ende den Exit-Code │
        └──────────────┬───────────────────────────────┬──────────────────┘
                       │                               │
             crates/oberflaeche (falls nötig)      crates/io
             UI-Bibliothek                         je Technik ein Modul
                       │                               │
                       └───────► crates/kern ◄─────────┘
                                keine Dependencies
```

Abhängigkeiten zeigen **nur nach innen**. Der Kern kennt keinen Adapter, kein Adapter kennt einen
anderen. Was eine Crate nicht in ihrem `Cargo.toml` hat, kann sie nicht importieren: Den Schnitt
erzwingt der Compiler, `tests/architektur.rs` hält die Manifeste fest.

## Der Workspace

| Crate | Rolle | darf abhängen von |
|---|---|---|
| `crates/kern` | Domäne, Anwendungsfälle, Ports | nichts |
| `crates/io` | jeder Zugriff nach draußen außer der Oberfläche, je Technik ein Modul (`io::sqlite`, `io::http`, `io::datei`) | `kern` + externe Crates seiner Module |
| `crates/oberflaeche` | nur wenn es eine Oberfläche gibt: alles Sichtbare, Wortlaut der Texte | `kern` + UI-Bibliothek |
| Wurzel (Binary) | `src/main.rs`: verdrahten | `kern` und allen Adaptern |

- **Neue Technik → neues Modul in `io`**, keine neue Crate. Eine neue Adapter-Crate gibt es nur für
  eine neue *Art* von Grenze (etwa die Oberfläche), nicht für eine neue Technik. Wer eine anlegt,
  trägt sie in `tests/architektur.rs` unter `ADAPTER` ein und im Wurzel-`Cargo.toml` unter
  `[workspace] members` und den Abhängigkeiten.
- Versionen externer Crates zentral in `[workspace.dependencies]` der Wurzel, benutzt nur im
  Manifest des Adapters, Features je Adapter. Lints zentral in `[workspace.lints]`, jede Crate mit
  `[lints] workspace = true`.

## Der Kern (`crates/kern`)

**Lackmustest:** Lässt sich eine Regel aus `docs/specs/` ohne Netz, Datei, Datenbank und Fenster
testen? Dann gehört sie in den Kern. Ein Adapter, der etwas *entscheidet* (wann ein Fehler gemeldet
wird, welcher Text erscheint, ob etwas erlaubt ist), ist ein Fehler im Schnitt.

- **Keine Dependencies.** `[dependencies]` in `crates/kern/Cargo.toml` bleibt leer, auch kein
  `serde`, „nur kurz“. Braucht der Kern etwas von draußen, bekommt er einen Port, keine Crate.
- **Keine Primitiven.** Werte mit Bedeutung sind Fachwerte (Newtypes) oder `enum`s: `Signatur`,
  `Mitgliedsnummer`, `Leihfrist`, `Ursache`. Kein `bool`, kein nacktes `String`/`u32` in Feldern,
  Parametern oder Rückgaben des Kerns. Ein Primitiv lebt nur *innerhalb* eines Fachwerts.
- **Fachwerte prüfen die Struktur, nicht den Inhalt.** `Signatur::new` lehnt Leeres ab, prüft aber
  kein Schema. Strenger wird es erst, wenn eine Spec es verlangt.
- **Keine Formate von draußen.** Bits, Trennzeichen-Listen, JSON, SQL-Zeilen, Dateiformate,
  Schlüssel einer Sprachdatei: Das alles übersetzt der Adapter. Der Kern sieht nur Domänentypen.
- **Texte als Kennung.** Der Kern sagt, *welcher* Text zu zeigen ist (`Text::BuchNichtGefunden`),
  nie den Wortlaut. Der Wortlaut steht in einer Sprachdatei des Adapters (Schlüssel englisch,
  Wortlaut in der Sprache der Endanwender). Ein Test `basis_…` prüft, dass jede Variante einen
  Wortlaut hat.
- **Anwendungsfälle an einem Typ.** Ein Typ wie `Programm<P, O>` hält die Ports generisch (kein
  `dyn`), gebündelt nach dem, was zusammengehört (`Bestandsports<B, A>`, `Oberflaeche<F, M>`). Ein
  neuer Anwendungsfall ist eine Methode an ihm, ein neuer Port ein Typparameter des Bündels, zu dem
  er gehört. Ein Bündel gibt seine Ports nicht heraus; nur seine eigenen Ablaufdateien lesen sie
  (`pub(super)`). Mehr als drei Ports an einer Stelle heißt: Bündel schneiden, nicht
  `#[expect(clippy::too_many_arguments)]`.
- **Entscheiden ohne Ports, Ablauf im Bündel.** Eine Regel ist eine Funktion, die nimmt, was gelesen
  wurde, und zurückgibt, was zu zeigen oder zu schreiben ist (`Ausleihschritt::waehlen`,
  `Mahnung::fuer`). Sie fasst keinen Port an und liegt im Fachteil. Das Bündel liest, lässt
  entscheiden, schreibt. Ein `match` über eine Regel im Bündel ist ein Fehlbild.
- **Rückweg von draußen.** Was ein Adapter von sich aus meldet (ein Klick, eine Nachricht), kommt als
  `Anliegen` (`enum`) über einen Trait des Kerns (`Ausleihbedienung::bedienen`) herein. Der Kern
  antwortet mit einem Domänentyp (`Ausleihanzeige`), den der Adapter nur zeigt. Ein neues Anliegen
  ist eine Variante und ein Zweig im Bündel.
- **Zeit und Warten gibt der Kern als Wert vor** (`Wartezeit`), der Adapter hält sie ein. Der Kern
  wartet nie, seine Tests auch nicht. Die aktuelle Zeit liest er über einen Port.

### Ordner im Kern: nach Fachteilen

Der Kern ist nach dem geschnitten, was das Programm *tut*, nicht nach Bausteinen (Screaming
Architecture). Eine Spec-ID führt in einen Ordner:

```
crates/kern/src/
  lib.rs              nur mod + pub use, flach: Adapter sehen den Schnitt nicht
  programmstart/      PRG: Programm, Start, Argumente, Ende, Bündel, Ports der Oberfläche
  ausleihe/           AUS: Ausleihe, Leihfrist, Anliegen, Regeln (Ausleihschritt::waehlen),
                      Port AusleiheZiel samt Fehler
  mitglied/           MIT: Mitglied, Mitgliedsnummer, Port MitgliedQuelle samt Fehler
  bestand/            gemeinsame Wertobjekte mehrerer Fachteile (Buch, Signatur)
  hinweis/            Hinweis, Ursache, Text, Portfehler
```

- **Neuer Typ** in den Fachteil, zu dessen Spec er gehört. Brauchen ihn mehrere, in den
  gemeinsamen darunter (`bestand/`, `hinweis/`). **Keine Ordner nach Art** (`ports/`, `fehler/`,
  `models/`, `anzeige/`, `utils/`).
- **Neuer Port** zum Fachteil, der ihn braucht, samt Fehlertyp.
- Unsere Daten und fremde Daten in getrennten Ordnern, wenn beides vorkommt (die eigene
  Konfiguration hier, der Zustand eines Fremdsystems dort).
- `mod.rs` deklariert nur und exportiert weiter; `lib.rs` exportiert alles, was Adapter und Binary
  brauchen, Kerninternes bleibt `pub(crate)`.

## Ports

Ein Port ist ein Trait, den der Kern vorgibt, benannt nach dem, was der Kern **braucht**, nicht nach
der Technik (`MitgliedQuelle`, nicht `SqliteLeser`; `AusleiheZiel`, nicht `HttpPoster`).

- **Domänentypen rein und raus.** Keine Primitiven, keine Typen externer Crates.
- **Eigener Fehlertyp je Port**, als Record in eigener Datei mit `new(Ursache)` und `ursache()`
  (`MitgliedUnlesbar`, `AusleiheNichtGespeichert`). Die `Ursache` trägt den Text der Quelle (die
  Fehlermeldung des Systems), damit Mensch und Log ihn sehen. Jeder Port-Fehler setzt den
  gemeinsamen Trait `Portfehler` um (`ursache()`), daraus wird ein `Hinweis` mit Ursache.
- **Blanket-Impl** in derselben Datei, damit Tests ihre Attrappe nach dem Lauf noch befragen können:
  für `&T`, und für `Rc<T>`/`Arc<T>`, wo ein Adapter den Port `'static` halten muss.

```rust
/// Liest Mitglieder, wo immer sie liegen.
pub trait MitgliedQuelle {
    /// Das Mitglied mit dieser Nummer.
    fn mitglied(&self, nummer: &Mitgliedsnummer) -> Result<Mitglied, MitgliedUnlesbar>;
}

impl<T: MitgliedQuelle + ?Sized> MitgliedQuelle for &T {
    fn mitglied(&self, nummer: &Mitgliedsnummer) -> Result<Mitglied, MitgliedUnlesbar> {
        (**self).mitglied(nummer)
    }
}
```

## Adapter (`crates/io`, `crates/oberflaeche`)

- **Übersetzen, nicht entscheiden.** Der Adapter wandelt sein Format in Domänentypen (über deren
  Fabriken) und seine Fehler in den Fehlertyp des Ports. Mehr nicht. Zeigt ein Adapter bei einem
  Fehler selbst eine Meldung, ist das eine Entscheidung: Er gibt den Fehler zurück, der Kern ruft
  den Port für Meldungen.
- **Je Technik ein Modul in `io`**, benannt nach der Technik. Die Module kennen sich nicht;
  `io/src/lib.rs` deklariert sie nur. Braucht ein Modul etwas aus einem anderen, gehört es in den
  Kern.
- **Formatübersetzung als reine Funktion** in eigener Datei (`sqlite_format.rs`) mit Unit-Tests.
- **`unsafe` und FFI** in eigenen Dateien, `// SAFETY:` an jedem Block.
- **Nur eine Plattform?** `#![cfg(windows)]` (o. ä.) in `lib.rs` oder am Modul, die Dependencies
  unter `[target.'cfg(windows)'.dependencies]`, sonst meldet Cargo auf anderen Plattformen
  Ungenutztes.
- **Aussehen als reine Funktion über Rollen** (`Signalfarbe::Erfolg`, nicht Grün), ohne Fenster
  testbar. *Was* angezeigt wird, entscheidet weiter der Kern.

## Binary (`src/main.rs`)

Nur Klebstoff, keine Regel:

```rust
fn main() -> ExitCode {
    let programm = Programm::new(
        Bestandsports::new(SqliteBestand::im_datenordner(), HttpVerbund::new()),
        Oberflaeche::new(Terminal, Meldungsfenster),
    );
    match programm.starten(&env::args_os().skip(1).collect::<Argumente>()) {
        Ende::Fertig | Ende::Abgebrochen => ExitCode::SUCCESS,
        Ende::Fehlgeschlagen => ExitCode::FAILURE,
    }
}
```

Ein `if` mit fachlicher Bedeutung in `main` gehört in den Kern.

## Tests

| Was | Wo | Womit |
|---|---|---|
| Regeln aus `docs/specs/` | `crates/kern/tests/` | Anwendungsfall mit Attrappen aus `crates/kern/tests/attrappen/` |
| Formatübersetzung eines Adapters | Unit-Tests im Adapter | reine Funktionen |
| Wortlaut und Aussehen | `crates/oberflaeche/tests/` | Sprachdatei, Rollen |
| Abhängigkeitsrichtung | `tests/architektur.rs` | Manifeste |

- Testnamen beginnen mit der Spec-ID (`aus_04_…`), Voraussetzungen mit `basis_` (Skill `specs`).
- Ein Szenario wird über den Anwendungsfall getestet (`programm.starten(…)`), nicht nur über
  Einzelfunktionen.
- Attrappen setzen Ports um und merken sich Aufrufe (`RefCell<Vec<_>>`); sie sind keine Records.

## Rezept: eine neue Funktion

1. **Spec** in `docs/specs/` mit Szenario-ID, falls noch nicht da (Skill `specs`).
2. **Domäne:** fehlende Fachwerte im Fachteil ihrer Spec, ein Typ je Datei, Fabrik `new`
   (Skill `rust-typen`).
3. **Port:** braucht der Kern Neues von draußen, Trait plus Fehlertyp plus Blanket-Impl im Fachteil,
   der ihn braucht; Export in dessen `mod.rs` und in `lib.rs`.
4. **Regel:** als Funktion ohne Ports im Fachteil.
5. **Anwendungsfall:** Methode am `Programm` oder Variante von `Anliegen`; der neue Port wird
   Typparameter seines Bündels.
6. **Kern-Tests** mit Attrappen: rot, dann grün.
7. **Adapter:** Port im passenden Modul von `io` umsetzen, Formatübersetzung mit Unit-Tests. Neue
   Technik: neues Modul `crates/io/src/<technik>/`, externe Crates ins Manifest von `io`.
8. **Oberfläche:** gibt das Anliegen über den Rückweg in den Kern und zeigt die Antwort; ruft nie
   den Adapter eines anderen Ports.
9. **Verdrahten** in `src/main.rs`.
10. **`make check`**; eine ADR anlegen, wenn eine Entscheidung fiel (Skill `adr`).

## Prüfliste vor dem Commit

- [ ] `crates/kern/Cargo.toml` ohne Dependencies; kein `use` auf eine Adapter-Crate im Kern.
- [ ] Neue Werte im Kern sind Fachwerte oder `enum`s, keine Primitiven.
- [ ] Ports nehmen und liefern Domänentypen; jeder Port hat seinen Fehlertyp mit `Ursache`.
- [ ] Adapter übersetzen nur; jede Entscheidung liegt im Kern und ist dort getestet.
- [ ] Neue Typen und Ports im Fachteil ihrer Spec; Entscheidungen fassen keinen Port an.
- [ ] `main.rs` enthält keine Regel.
- [ ] Typen nach Skill `rust-typen`.
- [ ] `make check` grün.

## Fehlbilder

| Fehlbild | Richtig |
|---|---|
| Die Oberfläche ruft die Datenbank direkt | Die Oberfläche bekommt eine Anzeige, gelesen hat der Kern über den Port |
| Die Oberfläche setzt nach dem Klick selbst den neuen Zustand | Sie zeigt, was der Rückweg des Kerns zurückgibt |
| `fn aus_json(&str)` im Kern | Das Format übersetzt `io::<technik>::<technik>_format` |
| `pub ursache: String` | `Ursache` als Fachwert, privates Feld, Lesezugriff |
| `erlaubt() -> bool` | `erlaubnis() -> Erlaubnis` (`enum`) |
| Adapter zeigt bei Fehler selbst eine Meldung | Adapter gibt den Fehler des Ports zurück, der Kern ruft `Meldungen` |
| `serde` oder eine andere Crate im Kern | Port im Kern, Crate im Adapter |
| Adapter A importiert Adapter B | Gemeinsames gehört in den Kern |
| Neue Crate für eine neue Technik | Neues Modul in `crates/io` |
| `buendel.port().tun()` aus einem anderen Typ | Das Verhalten steht beim Bündel, das den Port hält |
| `#[expect(clippy::too_many_arguments)]` für Ports | Ports zu Bündeln, die zusammengehören |
| Ordner nach Art im Kern (`ports/`, `fehler/`, `models/`) | Ordner nach Fachteil, der Port beim Fachteil, der ihn braucht |
| `match` über eine Regel im Bündel | Funktion ohne Ports im Fachteil; das Bündel liest, ruft sie, schreibt |
| Ports eines Bündels `pub(crate)`, damit ein Fachteil sie ruft | Der Fachteil entscheidet ohne Ports, das Bündel führt aus |
| Wortlaut eines Textes im Kern | `Text`-Variante im Kern, Wortlaut in der Sprachdatei |

## Verworfen, und warum

- **Module in einer Crate:** Nichts hält den Kern davon ab, Technik zu importieren; nur die Review
  schützt, nicht der Compiler.
- **Eine Crate je Technik:** viele kleine Crates mit je einem Port, jede mit Manifest und Eintrag.
  Die Grenze, die zählt, ist die zum Kern; die hält auch eine gemeinsame Crate `io`.
- **DTOs mit Primitiven, die der Kern beim Eintritt wandelt:** Dann wüsste der Kern wieder, wie die
  Außenwelt ihre Werte schreibt.
- **Schnitt nach Aggregaten (DDD) oder Schichten:** verteilt einen Fachteil über viele Ordner und
  schiebt Anwendungsfälle in eine technische Schublade. Übernommen ist daraus nur die Trennung von
  eigenen und fremden Daten.
