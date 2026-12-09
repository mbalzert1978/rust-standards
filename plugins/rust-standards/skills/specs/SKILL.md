---
name: specs
description: Verhalten als Spec-Szenarien im Format Angenommen / Wenn / Dann mit stabiler ID je Szenario (z. B. AUS-04), und die Kette Spec → Test → Code. Nutze diese Skill, bevor du in einem Repo mit `docs/specs/` neues Verhalten baust, ein Szenario schreibst, änderst, streichst oder zurückstellst, einen Test für ein Szenario benennst oder prüfst, ob ein Verhalten abgedeckt ist, auch wenn niemand „Spec“ sagt.
---

# Specs

Fachliche Beispiele im Format **Angenommen / Wenn / Dann** (Given / When / Then), je Feature eine
Datei in `docs/specs/`. Eine Spec sagt, *was* das System tun soll, in der Sprache des Fachs
(`CONTEXT.md`, Skill `fachsprache`). Sie sagt nicht, *wie* es getestet oder gebaut wird.

## Die Kette

```text
Spec (Agent, aus den Vorgaben des Menschen)
  -> Test, Name beginnt mit der ID, rot
    -> Code, bis der Test grün ist
```

- **Jedes Verhalten steht zuerst als Szenario in `docs/specs/`**, dann kommt der Test, dann der Code.
- **Specs schreibt der Agent** aus den Vorgaben des Menschen (Ticket, Gespräch, `docs/design/`). Was
  diese Quellen nicht klar sagen, fragt er nach, mit einem Vorschlag. Der Mensch entscheidet.
- Je Szenario mindestens ein Test. Spec-Regeln testet man im Kern über den Anwendungsfall mit
  Attrappen der Ports (Skill `rust-architektur`).

## Format

````text
```text
AUS-04 Ausleihe verlängert die Leihfrist          <- ID, Titel

Angenommen: das Mitglied "M-17" hat "Der Prozess" bis zum 3. März ausgeliehen
Und:        niemand hat "Der Prozess" vorgemerkt
Wenn:       das Mitglied die Ausleihe verlängert
Dann:       läuft die Ausleihe bis zum 31. März
Und:        sieht das Mitglied die neue Leihfrist
```
````

- **ID** = Kürzel des Features (drei Großbuchstaben) + laufende Nummer, zweistellig. Stabil: nie
  neu vergeben, auch nicht nach dem Streichen.
- **Szenariogrundriss** + Tabelle, wenn nur Werte wechseln: Platzhalter `<name>` im Text, Tabelle
  darunter. Jede Tabellenzeile braucht einen eigenen Test (oder einen Test, der jede Zeile einzeln
  meldet).
- **Fehlercodes** englisch in Backticks, wie im Code (`member-unknown`).
- **Text ohne Quelle:** Sagt keine Quelle den Wortlaut, nennt die Spec den Schlüssel des Textes in
  Backticks (`loan-not-extendable`). Der Agent entwirft den Wortlaut in der Sprachdatei, der Mensch
  liest ihn später.
- **Kein Testname, kein Haken in der Spec.** Welche Tests ein Szenario belegen, sagt der Test selbst.

## Tests

- Der Name beginnt mit der ID in Kleinbuchstaben: `fn aus_04_verlaengern_setzt_neue_leihfrist()`.
- **Tests ohne Szenario** sichern eine Voraussetzung vieler Szenarien (Sprachdatei vollständig,
  Architektur der Manifeste). Ihr Name beginnt mit `basis_`.
- Ein Szenario kann mehrere Tests tragen (Kern und Oberfläche).
- Erst rot sehen: Ein neuer Test muss vor dem Code fehlschlagen, sonst prüft er nichts.

## Zustände eines Szenarios

- **Offen** ist, was noch keinen Test hat.
- **Gestrichen** steht am Ende der Spec unter „Gestrichen“, mit Grund. Die ID bleibt reserviert.
- **Zurückgestellt** steht am Ende der Spec unter „Zurückgestellt“, mit Datum und Grund. Das
  Szenario gilt weiter, wird aber jetzt nicht gebaut und nicht getestet. Die ID bleibt.

## `docs/specs/README.md`

Enthält Format und Konventionen kurz und eine Tabelle aller Features:

```markdown
| Feature | Kürzel | Datei |
|---|---|---|
| Ausleihe | AUS | [ausleihe.md](ausleihe.md) |
```

Ein neues Feature bekommt eine Zeile, eine Datei mit `# <Feature> (<KÜR>)`, einem Satz, was es
abdeckt, und dem Verweis auf `CONTEXT.md`. Die Kürzel spiegeln sich als Fachteile im Kern wider.

## Prüfliste

- [ ] Jedes neue Verhalten hat ein Szenario mit neuer ID, bevor Code entsteht.
- [ ] Begriffe genau wie im `CONTEXT.md`, keine Wörter unter _Avoid_.
- [ ] Je Szenario (und Tabellenzeile) ein Test, dessen Name mit der ID beginnt.
- [ ] Gestrichene und zurückgestellte IDs stehen noch in der Datei.
