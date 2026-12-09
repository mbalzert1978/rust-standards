---
name: fachsprache
description: Die Fachsprache eines Repos in `CONTEXT.md` pflegen und überall genau diese Wörter benutzen, in Code, Tests, Specs, Texten und Commits, nie die Wörter unter _Avoid_. Nutze diese Skill, bevor du einen Typ, ein Modul, einen Test oder ein Szenario benennst, wenn ein neuer Begriff auftaucht, wenn zwei Wörter dasselbe meinen könnten, und beim Anlegen eines neuen `CONTEXT.md`.
---

# Fachsprache (`CONTEXT.md`)

`CONTEXT.md` im Wurzelordner ist das Wörterbuch des Repos: eine Sprache für Menschen, Specs, Code und
Tests. Wer ein Wort braucht, schlägt dort nach.

## Aufbau

```markdown
# <Projekt>

Ein bis drei Sätze: was das Programm tut und für wen.

## <Gruppe, z. B. Rollen>

**Mitglied**:
Eine Person mit Ausweis der Bibliothek, die Bücher ausleihen darf.
_Avoid_: Kunde, User, Nutzer

**Bibliothekar**:
...
```

- Je Begriff: **fett** mit Doppelpunkt, darunter die Definition in ganzen Sätzen, darunter
  `_Avoid_:` mit den Wörtern, die man stattdessen nicht benutzt.
- Gruppen nach dem, was zusammengehört (Rollen, Bedienung, Daten, Zustände), nicht alphabetisch.
- Die Definition sagt auch, was der Begriff **nicht** ist, wenn eine Verwechslung naheliegt.

## Regeln

- **Genau diese Wörter** in Code (Typen, Module, Funktionen), Tests, Specs, Texten der Oberfläche,
  Commits und Tickets. Nie ein Wort unter _Avoid_, auch nicht im Kommentar.
- **Code auf Deutsch, wo der Begriff deutsch ist** (`Mitgliedsnummer`, `ausleihe/`), Umlaute in
  Bezeichnern umschrieben (`Pruefung`, `oeffnen`). Technische Rust-Wörter bleiben, wie sie sind
  (`new`, `Error`, `iter`).
- **Neuer Begriff:** erst ins `CONTEXT.md`, dann benutzen. Ist unklar, ob zwei Wörter dasselbe
  meinen, frag den Menschen mit einem Vorschlag und trag die Antwort ein.
- **Umbenennen** heißt: `CONTEXT.md`, Specs, Code, Tests und Texte im selben Commit. Das alte Wort
  wandert unter _Avoid_.
- Fremde Begriffe (die Bezeichnung eines Fremdsystems) stehen in der Definition in Anführungszeichen,
  so wie das Fremdsystem sie zeigt.
