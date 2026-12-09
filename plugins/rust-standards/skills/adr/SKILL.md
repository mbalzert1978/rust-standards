---
name: adr
description: Architecture Decision Records in `docs/adr/` anlegen, ändern und im Code zitieren, nach fester Vorlage mit Kontext, Warum-nicht-im-Code, Entscheidung, Folgen und betroffenen Symbolen. Nutze diese Skill, wenn eine Entscheidung über Architektur, Technikwahl, Ablauf oder Datenmodell fällt, wenn du eine ADR liest, bevor du so etwas änderst, und wenn ein Kommentar ein Warum erklären will, das der Code nicht ausdrücken kann.
---

# ADRs

Eine ADR hält eine Entscheidung fest, die man dem Code nicht ansieht. Sie liegt in
`docs/adr/NNNN-titel-in-kleinbuchstaben.md`, vierstellig nummeriert, die Vorlage ist
`docs/adr/0000-vorlage.md`.

## Wann

- **Lies die ADRs vor jeder Änderung an Architektur, Technikwahl oder Ablauf.** Widerspricht die
  Änderung einer ADR, frag den Menschen, statt sie still zu brechen.
- **Schreib eine ADR**, wenn eine Entscheidung fiel, die ein späterer Leser für Zufall halten könnte:
  eine Technik statt einer anderen, ein Schnitt, eine bewusst weggelassene Prüfung, ein Umweg wegen
  einer Fremdbibliothek.
- **Keine ADR**, wenn ein Name, ein Typ oder eine benannte `const` es schon sagt. Dafür gibt es den
  Abschnitt „Warum der Code es nicht selbst sagt“: Ist er leer, braucht es keine ADR.
- Grundsätze, die für alle Repos gelten (Skills `rust-architektur`, `rust-typen`), wiederholt keine
  ADR. Eine ADR im Repo verweist auf sie und hält nur fest, was dieses Repo abweichend oder
  zusätzlich entscheidet.

## Vorlage

```markdown
# ADR-NNNN: <Titel als Aussage>

Status: vorgeschlagen | gilt | ersetzt durch ADR-NNNN

## Kontext

Was liegt vor? Welche Kräfte wirken?

## Warum der Code es nicht selbst sagt

Welcher Typ, Name oder welche benannte `const` reicht nicht, und warum?

## Entscheidung

Was gilt ab jetzt? Ein Satz davon steht im Code als `// ADR-NNNN: <Satz>`.
Was wurde verworfen, und warum?

## Folgen

Was wird leichter, was schwerer? Was muss man beim Ändern beachten?

## Betroffene Symbole

- `pfad::zum::symbol`
```

## Regeln

- Titel als Aussage: „Der Kern hängt von nichts ab“, nicht „Abhängigkeiten“.
- **Verworfene Alternativen** gehören in die Entscheidung, mit Grund. Sie verhindern, dass jemand
  dieselbe Frage neu aufrollt.
- **Im Code zitiert** als `// ADR-NNNN: <ein Satz>` an der Stelle, die ohne das Warum seltsam
  aussähe. Nur vorhandene ADRs zitieren.
- **Nie umschreiben, was gilt, ohne den Status zu ändern.** Kippt eine Entscheidung, bekommt die alte
  „ersetzt durch ADR-NNNN“ und die neue erklärt, warum. Ergänzungen („Ergänzt ADR-0005“) sind
  erlaubt, wenn die alte Entscheidung bestehen bleibt.
- Neue Entscheidungen im Ticket stehen dort unter „Entscheidungen“; die ADR fasst sie zusammen, wenn
  sie über das Ticket hinaus gelten.
- Nach dem Anlegen: im `CLAUDE.md` des Repos oder in der Architektur-Doku verweisen, wo es hilft.
