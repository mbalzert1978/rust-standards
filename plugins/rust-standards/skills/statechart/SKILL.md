---
name: statechart
description: "Check a Mermaid state diagram (stateDiagram-v2) for deadlocks, forbidden states, and runs that cannot finish, and draw the findings back into the diagram with the shortest bug path. Use for /statechart, or to model how a system, UI, or piece of code moves between states."
disable-model-invocation: true
argument-hint: "<DIAGRAM.mmd | NOTES.md | description of the system to model>"
---

# Statechart

Model how a system moves between states as a Mermaid state diagram, check it, and show the user where it breaks, in their words.

Idea adapted from `cursor/plugins` (pstack, MIT, see `LICENSE-pstack`). The checker is the std-only Rust binary `statechart` from https://github.com/mbalzert1978/mermaid-statechart (specs in `docs/specs/`). It needs no Node, Java, or network.

Request: $ARGUMENTS

If the request names a `.mmd` or `.md` file, check it. If it describes a system or points at code, write the diagram first, agree the rules with the user, then check it. If it is empty, ask what to model.

Write new diagrams and `--out` folders in the session scratchpad, never in the user's repo, unless the user asks for the diagram there.

## Run

```sh
statechart DIAGRAM.mmd|NOTES.md [--out DIR] [--check]
```

- In a `.md` file, the first ```` ```mermaid ```` block that starts with `stateDiagram` counts.
- Writes `chart.mmd` and `report.md` to `DIR` (default `<file>-chart` beside the file). `DIR` must be new or empty. `--check` prints the report and writes nothing.
- Exit `0`: every rule holds. `1`: a rule breaks. `2`: wrong call or a diagram the tool cannot read; stderr names the line.
- If `statechart` is missing: clone the repo and run `make install` there (puts the binary in `~/.cargo/bin`).

## Write the diagram

Use plain Mermaid `stateDiagram-v2` syntax (https://mermaid.js.org/syntax/stateDiagram.html). The checker reads it as a statechart:

- `[*] --> X` at the top level is the start. Each composite state needs its own `[*] --> X` inside.
- `A --> B : label` is a step. Label arrows with what the user sees happen, such as `you press play`, not code names. Give two arrows the same label only when they mean the same event.
- `state "Paying now" as Paying` or `Paying : Paying now` sets the label the user reads. Ids use letters, digits, `_ - .`.
- `state X { ... }` is a composite state. `--` inside splits it into regions that run at the same time.
- A labelled arrow out of a composite state can fire from any inner state (an interrupt such as `cancel`). An unlabelled arrow out of it waits until every region has reached its inner `--> [*]`.
- `state c <<choice>>` branches: `A --> c : submit`, `c --> Ok : if ok`, `c --> Bad : if declined`. The report shows `submit [if ok]`. `<<fork>>` and `<<join>>` pass control on the same way.
- Arrows stay inside one composite state; Mermaid cannot draw arrows across composite borders, so the checker refuses them.
- Notes, `classDef`, `direction`, `%%` comments, `accTitle`, `accDescr` are fine and do not change the run.

## Rules

Rules are Mermaid, so the diagram is the whole spec:

| Rule | How to write it | Breaks when |
|---|---|---|
| `NoDeadlock` | always on; end a valid final state with `X --> [*]` | a reachable state has no way on and does not end |
| `Forbidden <id>` | `class X forbidden` or `X:::forbidden` | a run reaches X |
| `CanFinish` | on when the top level has some `--> [*]` | a run enters a loop with no way to the end |

The report also notes states no run reaches and labels that lead to more than one place from the same configuration (nondeterminism). Neither breaks a rule.

Agree each `forbidden` state and each end with the user. Never drop a rule, a state, or an arrow to make the check pass.

The checker explores every configuration (set of active states across regions), up to 100,000. Beyond that, split the diagram.

## Read the result

- `report.md` lists counts, unreached states, nondeterminism, one section per broken rule with the shortest numbered path from the start, and the rules that hold. `(no label)` marks an unlabelled step; `X (region k) done` means that region reached its end.
- `chart.mmd` is the input diagram unchanged, plus a Legend and `class` lines below `%% Marks added by statechart`: red `scBreaks` where a rule breaks, blue `scPath` on the shortest path, dashed purple `scTrap` for the loop that cannot finish, grey `scUnreached` for states no run reaches. Feeding `chart.mmd` back in replaces the marks.

## Hand off

Show `chart.mmd` as a `mermaid` code block, then one line per broken rule: the rule, what it means for the user, and the numbered path from `report.md`. Give the command to regenerate into a new `--out` folder, and state what the diagram leaves out.

When the diagram describes code, replay each bug path against the real code as a test or live repro, one step per arrow. If the bug does not occur, treat the diagram as wrong until you show otherwise.

When the user wants a page to view or share, offer in one line to publish the chart as a private artifact.
