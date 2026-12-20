# /1333 — 1 + 3 + 3 + 3 adversarial review fan-out

*The successor of [`133`](../133/): a third model family (Sonnet), a dedicated bolt-on auditor,
and an optional visual reviewer.*

**English summary.** Same idea as `133` — self-review and fix first (the "1"), then independent
reviewers on an identical prompt who never see each other, a finding × reviewer cross-table, and
a re-review of the fixes. What changed after months of use:

- **Three families, not two.** Default 3 Codex + 3 Opus + 3 Sonnet. Unique true finds kept coming
  from *different* families; Sonnet's were concrete test-coverage and user-flow gaps.
- **Sizing is a guideline.** Pick the count by blast radius before launching; cut copies per
  family before cutting a family; keep a unique-find tally so the table is tuned by data.
- **One bolt-on auditor.** When "is this new machinery necessary?" is a footnote in everyone's
  prompt, everyone does it shallowly. One reviewer gets the original problem in the user's words
  and does only that — and proposes subtractive fixes.
- **Optional visual reviewer.** For designs, thresholds, state machines and protocols, one reviewer
  draws three scenes (time axis from real data, one-scale budget bar, every entry path) into an
  HTML file; its findings, not the page, are adjudicated.
- **Design gate before implementing** (three lines: minimal surface, subtractive candidates, can
  the new machinery observe its event?).

The essay behind the pattern is in [`133/README.md`](../133/README.md).

## Prerequisites
OpenAI Codex CLI (`codex exec`) for the Codex column; without it, run Opus + Sonnet only and label
the review "no Codex — reduced independence".

## Install
> Install this skill into ~/.claude/skills:
> https://github.com/beingcognitive/skills/tree/main/1333
