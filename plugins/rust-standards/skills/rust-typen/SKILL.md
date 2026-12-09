---
name: rust-typen
description: Hausregeln für den Aufbau von Rust-Typen, Dateien, Kommentaren und Lints. Unveränderliche Records mit privaten Feldern und Fabrik `new`, ein Typ je Datei, `enum` für Alternativen, Verhalten in eigener Datei. Nutze diese Skill, bevor du einen Rust-Typ (struct, enum, Fehlertyp, Trait) anlegst, änderst oder prüfst, und bei jedem Review von Rust-Code. Wo rust-best-practices, rust-review oder rust-port etwas anderes sagen, gilt diese Skill.
---

# Rust-Typen

Gilt für jeden neuen Typ und für jeden bestehenden, dessen Aufbau ein Ticket ändert; der Rest bleibt,
wie er ist. Wo diese Skill und `rust-best-practices`, `rust-review` oder `rust-port` sich
widersprechen, gilt diese Skill. Wo der Schnitt in Crates und Fachteile gemeint ist: Skill
`rust-architektur`.

**Record** heißt hier ein `struct`, das einen Wert trägt. Adapter, Attrappen und Bündel von Ports
sind keine Records.

## Unveränderlichkeit

- Ein Typ ist unveränderlich, außer der Auftrag verlangt Veränderlichkeit: Felder privat, Methoden
  nehmen `&self` oder `self`. Eine Änderung gibt einen neuen Wert zurück.
- Ein unveränderlicher Wert ist ein Record oder ein `enum`, mit
  `#[derive(Debug, Clone, PartialEq, Eq)]` (dazu `Copy`, `Hash`, `Ord`, wo sinnvoll).

## Dateien

- Ein Typ je Datei, die Datei heißt wie der Typ (`mitglied/mitgliedsnummer.rs`). `mod.rs` deklariert
  nur Module und exportiert weiter. Auch ein Fehlertyp hat seine eigene Datei.
- Ausnahme: ein `enum` samt den Records seiner Varianten steht in einer Datei.

## Records

- Die Fabrik ist `new` im `impl` derselben Datei. Sie prüft die Argumente und gibt `Self` oder
  `Result<Self, …Fehler>` zurück. Weitere benannte Fabriken (`Leihfrist::standard()`) sind erlaubt
  und rufen `new` oder bauen nur gültige Werte.
- Nur die Fabrik schreibt das Struct-Literal, auch innerhalb der Datei.
- Sammlungen sind `Box<[T]>`, gemeinsam genutzt `Arc<[T]>`. Eine Map bleibt ein privates Feld, das
  nur gelesen wird.
- Bei Typ und Fabrik stehen nur Lesezugriffe und Traits wie `Display`. Verhalten steht in einem
  weiteren `impl` in einer eigenen Datei, benannt nach dem Verhalten (`ausleihe_verlaengern.rs`), und
  nutzt die Lesezugriffe.

```rust
//! Eine Ausleihe: welches Buch welches Mitglied bis wann hat.

/// Eine Ausleihe mit mindestens einem Buch.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Ausleihe {
    mitglied: Mitgliedsnummer,
    buecher: Box<[Signatur]>,
}

impl Ausleihe {
    /// Baut eine Ausleihe; ohne Buch gibt es keine.
    pub fn new(
        mitglied: Mitgliedsnummer,
        buecher: impl Into<Box<[Signatur]>>,
    ) -> Result<Self, AusleiheFehler> {
        let buecher = buecher.into();
        if buecher.is_empty() {
            return Err(AusleiheFehler::KeinBuch);
        }
        Ok(Ausleihe { mitglied, buecher })
    }

    /// Wer ausleiht.
    pub fn mitglied(&self) -> &Mitgliedsnummer {
        &self.mitglied
    }

    /// Was ausgeliehen ist.
    pub fn buecher(&self) -> &[Signatur] {
        &self.buecher
    }
}
```

## Alternativen (`enum`)

- Eine Auswahl unter Alternativen ist ein `enum`, nie ein `bool`, eine Zahl oder ein String.
- Trägt eine Variante Daten, trägt sie genau einen Wert: einen Record mit privaten Feldern oder einen
  Fachwert. So gelten die Regeln für Records auch für sie.
- Je Variante mit Daten gibt es eine Fabrik am `enum` (`Pruefung::gelb(…)`). Aufrufer bauen über sie
  und nennen Varianten nur im `match`. Eine Variante ohne Daten braucht keine.

## Fehler

- Ein Fehlertyp je Fehlerquelle, in eigener Datei: ein `enum` mit einer Variante je Fall, oder ein
  Record mit `new(Ursache)` und `ursache()` (Fehler eines Ports, Skill `rust-architektur`).
- `Display` mit einem Satz ohne Punkt am Ende, `std::error::Error` umgesetzt.
- Kein `unwrap()` außerhalb von Tests. `expect("…")` nur, wo der Satz begründet, warum es nicht
  scheitern kann.

## Kommentare

- Auf Deutsch (oder in der Sprache, die das `CLAUDE.md` des Repos festlegt).
- `//!` am Anfang jeder Datei: was sie enthält, in einem Satz.
- `///` an jedem öffentlichen Teil.
- Ein Warum, das der Code nicht ausdrücken kann, steht als `// ADR-NNNN: <ein Satz>` mit vorhandener
  ADR (Skill `adr`). Sonst sagt der Code es selbst: Name, Typ, benannte `const`.
- Jeder `unsafe`-Block hat sein `// SAFETY:`, je Block nur eine unsichere Operation.

## Lints

Die Lints stehen zentral in `[workspace.lints]` der Wurzel (Vorlage: `rust-vorlage`), `clippy::all`
und `clippy::pedantic` auf `deny`, dazu u. a. `unwrap_used`, `allow_attributes`,
`allow_attributes_without_reason`, `undocumented_unsafe_blocks`, `as_conversions`,
`fn_params_excessive_bools`. In `clippy.toml` steht `max-fn-params-bools = 0`.

- **Kein Lint wegdrücken, um einen Befund loszuwerden.** Ein `#[expect(…)]` ist die Ausnahme, mit
  `reason = "…"`, und nur, wo die Lösung, die der Lint verlangt, den Code schlechter macht. Meist
  zeigt der Lint ein Fehlbild im Entwurf: zu viele Parameter → Bündel; `bool` → `enum`;
  `as` → `From`/`TryFrom`.
- Was im Review als Geruch auffällt, wird behoben, auch wenn kein Lint es meldet.

## Prüfliste

- [ ] Felder privat, Fabrik `new`, nur sie schreibt das Literal.
- [ ] Ein Typ je Datei, Dateiname = Typname in `snake_case`; Verhalten in eigener Datei.
- [ ] Keine `bool`- oder `String`-Felder mit Bedeutung; `enum` oder Fachwert.
- [ ] Sammlungen als `Box<[T]>` / `Arc<[T]>`.
- [ ] `//!` je Datei, `///` je öffentlichem Teil, `// SAFETY:` je `unsafe`-Block.
- [ ] Keine neuen `#[allow]`; `#[expect]` nur mit `reason`.
