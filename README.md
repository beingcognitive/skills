# skills

Claude Code skills I actually run, shared as-is. Each folder is one skill: a `SKILL.md` you can
drop into `~/.claude/skills/<name>/`, plus a `README.md` explaining the thinking behind it.

These are patterns extracted from real daily use — the anecdotes in each write-up happened.

## Skills

| Skill | One line | Language |
|---|---|---|
| [`dialectic`](./dialectic/) | Harden a plan/design/decision with independent AI reviewers that don't know what you want — an unprimed thesis→antithesis→synthesis (정반합) loop. | English |
| [`13333`](./13333/) | 1+3×7 adversarial review fan-out — self-review and fix first, then 21 reviewers (three copies of seven models) plus an auditor, and a dossier mode for running jobs; keeps a per-model tally. | English |
| [`kh-slide`](./kh-slide/) | Discussion Deck standard: the frame first, Executive Summary as table of contents, one yellow focal point, governing-message titles, real file captures, Korean line-break fix. | Korean (README in English) |

## Install

**Paste this to Claude Code** (swap in the skill you want):

> Install this skill into ~/.claude/skills:
> https://github.com/beingcognitive/skills/tree/main/dialectic

Claude Code picks it up as `/dialectic`, `/13333`, etc. Ask again to update — it overwrites in
place, so back up first if you've customized. Cloning the repo and copying folders into
`~/.claude/skills/` works too.

Some skills assume tools beyond Claude Code itself (e.g. `13333` fans out to the OpenAI Codex CLI
for cross-model independence). `13333`'s README lists its prerequisites;
`dialectic` names its optional second-model dependency inside `dialectic/SKILL.md`.

## History

`dialectic` first shipped as the standalone repo
[`unprimed-dialectic`](https://github.com/beingcognitive/unprimed-dialectic) (essay + skill);
it now lives here, essay included. The review fan-out went `133` → `1333` → `13333`; only the latest is kept (older versions are in git history).

## License

MIT — see [LICENSE](./LICENSE).
