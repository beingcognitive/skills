# /13333 — 1 + 3 × 7 adversarial review fan-out

*Twenty-one reviewers — three copies each of seven models — plus a bolt-on auditor, for the
reviews where being wrong is expensive.*

**English summary.** `13333` runs the [`1333`](../1333/) procedure with a wider, provisional
roster: Claude Fable, Opus and Sonnet (Agent tool) and four Codex models (`codex exec`), three
copies each, all launched in one message. It also reviews **running or planned jobs** (a
multi-week training run, a migration in flight) from a self-contained dossier instead of a diff,
with "continue / continue + fix at next checkpoint / stop now" as the headline.

The roster is an experiment, so the skill keeps a **per-model tally** after every run: unique true
finds and false positives per model. What the tallies say so far (December 2026):

- Codex copies converge almost verbatim; one copy per Codex model is usually enough for
  strategy, creative and running-job reviews. Their strength is runnable reproductions of
  code-level bugs.
- Claude reviewers, Fable in particular, produced most of the decision-relevant unique finds
  (intent, confounds, what the director meant). Three per Claude model earned their keep.
- Answers on taste/strategy questions often split by family, not by model — the split itself is
  information.
- Practical gotchas are recorded inline (e.g. `--skip-git-repo-check` for dossier dirs, passing
  images as a zsh array, keeping Codex outputs outside the dossier).

Read `1333/SKILL.md` first — `13333` lists only the differences.

## Prerequisites
Claude Code with access to Fable/Opus/Sonnet subagents; OpenAI Codex CLI with the listed models
(the skill tells you to check slugs before launching and substitute the nearest listed model).

## Install
> Install these skills into ~/.claude/skills:
> https://github.com/beingcognitive/skills/tree/main/1333
> https://github.com/beingcognitive/skills/tree/main/13333
