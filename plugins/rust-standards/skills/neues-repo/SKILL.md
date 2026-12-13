---
name: neues-repo
description: Legt ein neues Rust-Repo aus der Vorlage `rust-vorlage` an, fragt kurz nach Name und Ziel, füllt damit `CLAUDE.md`, `CONTEXT.md`, `README.md` und `Cargo.toml` und prüft das Ergebnis mit `make check`. Nutze diese Skill, wenn ein neues Rust-Projekt oder Repo beginnt, etwa bei „neues Repo“, „neues Projekt starten“, „leg ein Repo aus der Vorlage an“. Nicht für Repos, die es schon gibt, und nicht zum Ausarbeiten der Anforderungen.
---

# Neues Repo

Ergebnis: ein Repo auf GitHub samt Klon, in dem Name und Ziel stehen und `make check` grün ist.
Was das Programm im Einzelnen können soll, klärt der Mensch danach im neuen Repo.

## 1. Fragen

Nimm, was der Mensch schon gesagt hat, und frag nur nach dem Rest, alles in einer Nachricht:

- **Name** des Repos in `snake_case`, etwa `mein_projekt`. Einen anders geschriebenen Namen schreibst du
  um und zeigst ihn so.
- **Ziel**: Was tut das Programm, und für wen?

Bleibt das Ziel grob, ist das in Ordnung. Frag nicht nach Technik, Umfang, Rollen oder Sonderfällen.

Fass das Ziel in ein bis drei Sätze, nur mit dem, was der Mensch gesagt hat. Zeig dann zusammen und
warte auf ein Ja:

- den Zieltext,
- Besitzer und Name auf GitHub (Besitzer: `gh api user --jq .login`),
- die Sichtbarkeit: `private`, wenn der Mensch nichts anderes sagt,
- den Ordner, in dem der Klon entsteht: das aktuelle Verzeichnis. Liegt es in einem Git-Repo, frag
  nach einem anderen Ordner.

## 2. Anlegen

Prüf zuerst, dass `gh auth status` klappt, dass `cargo`, `make` und `uv` da sind und dass es den
Ordner `<name>` noch nicht gibt. Fehlt etwas, sag es und halte an, bevor auf GitHub etwas entsteht.

```sh
gh repo create <name> --template mbalzert1978/rust-vorlage --private --clone
```

Für ein öffentliches Repo steht `--public` statt `--private`. Gibt es den Namen auf GitHub schon, frag
nach einem neuen.

GitHub füllt das Repo mit Verzögerung. Fehlt im Klon `Cargo.toml`, warte kurz und hol es mit
`git pull origin main` nach.

## 3. Füllen

Im neuen Klon:

```sh
git switch -c einrichtung
make hooks
uv run --script "${CLAUDE_SKILL_DIR}/scripts/einsetzen.py" --name <name> --ziel '<Zieltext>'
```

Die einfachen Anführungszeichen schützen `$` und Backticks im Zieltext vor der Shell; ein `'` darin
schreibst du als `'\''`.

Das Skript ersetzt nur die Platzhalter für Name und Ziel und schreibt eine kurze `README.md`. Die
Regeln in `CLAUDE.md` bleiben, wie sie in der Vorlage stehen. Die Platzhalter für Rollen und Begriffe
in `CONTEXT.md` bleiben offen; sie füllen sich, wenn die Anforderungen geklärt werden.

Meldet das Skript einen fehlenden Platzhalter, hat sich die Vorlage geändert. Zeig die Meldung und
halte an.

## 4. Prüfen und festhalten

1. `make check`. Wird es rot, zeig den Fehler und halte an.
2. Alles committen: `Repo aus rust-vorlage einrichten`.

Push und Pull Request macht diese Skill nicht von sich aus.

## 5. Übergeben

Nenn dem Menschen:

- den Link zum Repo und den Pfad zum Klon,
- ob `make check` grün ist,
- dass der Commit auf dem Branch `einrichtung` liegt und noch nicht gepusht ist; biete Push und Pull
  Request an,
- den nächsten Schritt: Claude Code im neuen Ordner öffnen und dort die Anforderungen klären.

Hier endet die Skill. Specs, ADRs und Code entstehen erst im neuen Repo.
