# rust-standards

Zentrale Standards für alle Rust-Repos: Architektur, Aufbau der Typen, Specs, ADRs, Fachsprache und
die Claude-Code-Skills dazu. Das Repo ist ein **Claude-Code-Plugin-Marketplace** mit einem Plugin,
`rust-standards`. Neue Repos legst du aus der Vorlage
[`rust-vorlage`](https://github.com/mbalzert1978/rust-vorlage) an, am einfachsten mit
`/rust-standards:neues-repo`; die Vorlage bindet dieses Plugin ein.

## Einbinden

Einmal je Rechner, in Claude Code:

```text
/plugin marketplace add mbalzert1978/rust-standards
/plugin install rust-standards@rust-standards
```

Repos aus `rust-vorlage` tragen das schon in `.claude/settings.json`. Claude Code bietet die
Installation dann beim ersten Öffnen selbst an.

## Aktualisieren

- **Hier ändern:** Skill bearbeiten, `version` in `plugins/rust-standards/.claude-plugin/plugin.json`
  erhöhen (SemVer), committen, pushen, mit `v<version>` taggen.
- **Auf jedem Rechner holen:** `/plugin marketplace update rust-standards`. Danach gilt der neue
  Stand in allen Repos, ohne Kopien.

## Inhalt

| Skill | Wofür |
|---|---|
| `neues-repo` | Neues Repo aus `rust-vorlage` anlegen, Name und Ziel eintragen, prüfen |
| `rust-architektur` | Kern mit Ports und Adaptern im Cargo-Workspace, Abhängigkeiten nach innen, Kern nach Fachteilen |
| `rust-typen` | Records, `enum`s, ein Typ je Datei, Fabrik `new`, Kommentare, Lints |
| `specs` | Angenommen / Wenn / Dann mit IDs, Spec → Test → Code |
| `adr` | Vorlage und Regeln für Entscheidungen |
| `fachsprache` | `CONTEXT.md` als Wörterbuch, _Avoid_ |
| `rust-best-practices` | Idiomatisches Rust (Morgan Linton, MIT) |
| `rust-review` | Review von Rust-Code mit Regel und Fix je Befund |
| `rust-port` | Code aus anderen Sprachen nach Rust portieren |
| `refine-prompt` | Prompts verbessern, ohne sie auszuführen |
| `strategic-compact` | Kontext zu sinnvollen Zeitpunkten verdichten (Herkunft: ECC) |
| `statechart` | Mermaid-Zustandsdiagramme prüfen (Lauren Tan, MIT) |

Wo sich die Skills widersprechen, gelten `rust-architektur` und `rust-typen` vor
`rust-best-practices`, `rust-review` und `rust-port`.

## Was hier steht und was ins Repo gehört

- **Hier:** was für alle Repos gleich gilt. Kein Projektname, keine Projektbegriffe.
- **Im Repo:** `CONTEXT.md`, `docs/specs/`, `docs/adr/` (nur eigene Entscheidungen) und das
  `CLAUDE.md`, das auf die Skills verweist.

Ändert sich ein Grundsatz, ändert er sich hier. Weicht ein Repo bewusst ab, steht das in einer ADR
dieses Repos.

## Aufbau

```
.claude-plugin/marketplace.json
plugins/rust-standards/
  .claude-plugin/plugin.json
  skills/<name>/SKILL.md
pytest.ini
```

Die Python-Skripte der Skills haben Tests (pytest, Aufbau Given / When / Then). Start im
Wurzelordner: `uvx --python 3.13 pytest`.
