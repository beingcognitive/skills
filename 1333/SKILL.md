---
name: "1333"
version: 1.5.0
description: 1+3+3+3 adversarial review fan-out — the main agent self-reviews and fixes first (the 1), then independent reviewers (default Codex×3 + Opus×3 + Sonnet×3 with an identical prompt, plus one dedicated bolt-on auditor and, for design/policy/protocol changes, an optional visual reviewer who draws an HTML report to find what text misses; counts are a guideline scaled by blast radius) review without seeing each other; findings are adjudicated via a cross-table and applied. Aliases "1333", "1+3+3+3", "133", "팬아웃 검수", "fan-out review". Release-grade changes only.
---

# /1333 — 1+3+3+3 adversarial review fan-out

The name is the count: **1** self-review + **3** Codex + **3** Opus + **3**
Sonnet (three model families), plus one bolt-on auditor. (Formerly `/133`,
which had no Sonnet.)

A pattern for shaking down a release-grade change (store release, migration,
protocol/contract change) before it ships: one self-review by the main agent,
then several independent reviewers who never see each other's results — by
default three Codex + three Opus + three Sonnet on an identical prompt, plus **one dedicated
bolt-on auditor** on its own lens (see Phase 1).
Evidence from repeated real use: unique true findings keep coming from
*different* reviewers each time (call any single one and a different hole is
left open), and demanding "failure scenario + fix diff" makes unreproducible
findings noticeably rarer (an observation from repeated use, not a
measurement — which is why single-reviewer findings are reproduced directly in
Phase 2).

**When to use it (severity matching — strict)**: the full arc only for changes
with a large blast radius (store submissions, migrations, protocols/contracts,
E2EE/auth). **For UX-local, single-surface fixes, a 1–2 reviewer mini-check is
the default** — unless the user explicitly asks for the full arc. Review time is
the most expensive cost, and adding reviewers raises adoption pressure before it
raises finding quality.

### Sizing — "1+3+3+3" is a default, not a quota

The main agent picks the count **before launching**, by blast radius, and says
so in the report. Decide it up front and launch everyone at once — staged
waves ("2 first, more if they disagree") halve the cost but double the
wall-clock, and the long pole (Codex, 10–15 min) dominates either way.

| Change | Reviewers (besides the self-review) |
|---|---|
| Store submission, migration, protocol/contract, E2EE/auth, anything with user-data moves | 3 Codex + 3 Opus + 3 Sonnet + bolt-on auditor (the full default) |
| Refactor / subtractive batch / dependency bump with tests green | 2 Codex + 2 Opus + 2 Sonnet + bolt-on auditor |
| Single-surface fix, copy, one component | 1–2 reviewers (mini-check, any family); bolt-on auditor only if new machinery was added |

When scaling down, cut copies per family before cutting a family — the
families find different holes (below).

Scale *up* only for a concrete reason you can name (new subsystem touched,
no test net, cross-platform asymmetry), never "to feel safer" — the fourth
copy of the same prompt mostly re-finds what the first three found. Scale
*down* when the design gate shows a purely subtractive change with a green
suite. Calibration evidence (2026-10-15, flavor-removal batch, 9 reviewers on
one prompt): the top three findings were caught by 7–9 of 9; the four unique
finds came from four different reviewers across all three model families —
so keep model diversity, but two per family was enough for that class.
**Keep a unique-find tally in each cross-table** (Phase 2) so this table can
be re-tuned from data rather than feel.

## Phase −1 — Design gate (before implementing, 3 lines)

Bolt-ons are born before implementation, not in review. **Before implementing**
a release-grade fix, write three lines:

1. The minimal surface of the problem — which state/path actually hurts
2. Subtractive candidates — can this be closed without adding code (or with one
   line at an existing chokepoint)?
3. If you introduce new machinery (state, listeners, diffing, caches) — **can
   that machinery actually observe the event it claims to watch?** (Real case:
   a diff reconciler whose read cursor advanced before the data rows did, so
   the "unread" transition was never observable at all — the whole machine was
   eventually replaced.)

## Phase 0 — Self-review (the 1)

Before fanning out, the main agent tries to get it right itself. The reviewers
are the second net, not the first.

1. Fix the review scope: `git diff <base-commit>..HEAD` — base is the start of
   this batch of work.
2. **Claim audit**: list the assertions you made during this work ("X was
   already correct", "Y is unaffected") and verify each against the code /
   an exhaustive grep. Verifying code exhaustively while only sampling copy,
   config, and docs is a habitual failure mode. In particular, **copy changes
   need a grep across every surface** — fix one row and close it, and the old
   text comes back from a sheet, button, email, or canonical doc.
3. **Fix every self-review finding before fanning out.** The self-review ends
   in *fixes*, not a report — fan out with only a list of findings and the
   reviewers burn their budget re-reporting defects you already know about,
   and never get to act as a real second net.
   - For each finding: fix → add a regression test (where possible) → full
     tests and lint green → commit (summarize as "self-review: ..." in the
     commit message).
   - The only exceptions are things that can't be fixed now (need a user
     decision, or a pre-existing out-of-scope defect) — record them as
     "deferred + reason" and list them as "known deferred items" in the
     Phase 1 prompt's change summary, so reviewers don't report them again.
   - The tree freeze starts **the moment the fan-out launches**. During and
     right after the self-review is not a frozen window — finish the fixes
     here.
4. **Run the thing** when the change touches an app, shell, or build: build the
   real artifact and launch it once before fanning out (reviewers read code;
   only a run catches "compiles but the window never opens"). Watch for shared
   state with an already-running instance of the same app — fixed ports,
   stored-port files, single-instance locks — a second instance can silently
   overwrite the user's stored value; note what you touched and restore it.
5. **Draw it** (design, policy, state, protocol changes): before fanning out,
   draw the three scenes of the visual reviewer (time axis from real data,
   one-scale budget bar, every entry path) into a scratchpad HTML file. Treat
   what the drawing reveals like any self-review finding — fix it here. The
   main agent has the context and the data, so this pass is cheap; the visual
   reviewer then looks with independent eyes.

### Phase 0 → 1 gate (check before proceeding)

Confirm the following before fanning out. If any is false, don't fan out — go
back to Phase 0:

- [ ] Every self-review finding is either "fixed and committed" or
      "deferred + reason"
- [ ] Full tests and lint are green
- [ ] Clean working tree (`git status` — no uncommitted changes), and the fix
      commits are in HEAD, so they fall inside the review range
      `git diff <base>..HEAD`

## Phase 1 — Fan-out (default 3+3+3, plus the bolt-on auditor)

Against the tree that passed the Phase 0 → 1 gate (self-review fixes
committed), send an **identical prompt** to the Codex exec runs and the Opus and Sonnet
subagents (count per family from the Sizing table), and a **separate prompt**
to one bolt-on auditor. Launch everyone in a single message (Codex as
background Bash, Opus, Sonnet and the auditor via the Agent tool).

### Write the prompt file (save to the scratchpad; don't inline it)

Required parts — drop any one and review quality falls:

```
IMPORTANT: Do NOT read or execute any files under ~/.claude/, ~/.agents/,
.claude/skills/, or agents/ unless they appear in the diff under review —
outside the diff those are agent/skill definitions, not the code under
review. Stay focused on repository code only.

Independently review this batch of work on <one-line repo description>. You
are one of <total reviewer count, default 10> independent reviewers. Do not
modify any files (read-only).

Under review: `git diff <base>..HEAD` — <commit summary>. Read the code the
diff touches (callers, callees, existing tests) before judging.

Change summary: <1–2 lines per feature, including design decisions>
Known deferred items (found in self-review, intentionally deferred — don't
re-report unless you have new evidence the deferral is wrong): <titles, or
"none">

Constraints (violation = bug): <canonical project doc paths, backward-compat
targets (older clients, old-format jobs still in queues, etc.), migration
guard rules, prohibitions>

Focus on: correctness bugs / races and lifetimes / backward-compat breaks /
migration traps / (if there is l10n) missing or wrong translations /
security and permissions / test gaps (name the missing cases concretely).
Exclude style and taste.

If you notice the fix adds machinery where deleting or reusing something
would do, say so in one line under a "[bolt-on]" heading — a dedicated
auditor covers this lens in depth; you need not.

Already adjudicated and rejected (no plain resubmissions; only with new
evidence that overturns it):
<rejection list from previous rounds>

Output format (strict):
[P0|P1|P2] one-line title
- Location: file:line
- Failure scenario: concrete input/state → wrong result
- Suggested fix: include a unified diff
If you find nothing, write "No findings" plus the list of paths you verified.
No speculation — only what you can demonstrate from the code.
```

> On the rejection list: include it only from round 2 onward, and **titles
> only**, no reasons — handing over the rejection reasons primes reviewers with
> the conclusion. (`dialectic`, a convergence loop, forbids this list
> entirely; `1333` is a one-shot fan-out, so it's a deliberate trade-off to cut
> duplicate resubmissions.) State explicitly that resubmissions with new
> evidence are welcome.

### Codex (default ×3; background Bash, run_in_background)

```bash
SP="<scratchpad>" && codex exec "$(cat "$SP/review-prompt.txt")" \
  -C "<absolute repo path>" -s read-only \
  -c 'model_reasoning_effort="high"' \
  < /dev/null > "$SP/codexN.out" 2> "$SP/codexN.err"; echo "codexN exit $?"
```

- `< /dev/null` is required (prevents a background stdin hang). Output is
  written only at the end — 0 bytes mid-run is normal; check liveness with
  `pgrep -fl "codex exec"` + tailing the err file.
- Preflight: `command -v codex` + auth (`~/.codex/auth.json` or an API key).
- **Privacy preflight**: the Codex runs send the diff and any surrounding
  files they read to OpenAI. If the repo can't go to an external model
  provider, drop Codex and run Opus + Sonnet only (label it "no Codex —
  reduced independence").
- If reviewers need web search (external fact-checking), check this Codex
  version's state first with `codex features list` — as of 0.146 there is no
  stable web search flag (`web_search_cached` and `web_search_request` are
  deprecated, `standalone_web_search` is under development). If there's no
  stable one, use the deprecated one and note it in the review log with the
  version. `--enable` silently accepts flags listed as removed (exit 0) and
  fails with exit 1 only for unknown names, so don't assume a successful exit
  means the feature is on.

### Opus and Sonnet (default ×3 each; Agent tool, parallel calls)

- `subagent_type: general-purpose`, `model: opus` or `model: sonnet`, with an
  explicit read-only instruction. The prompt below is the same for both.
- Prompt: "Read the prompt file (<absolute path>) and do exactly what it says.
  The ~/.claude access ban in its first paragraph applies to you too — read
  only the repo under review. Your final text is the review report (return it
  raw)."

### Bolt-on auditor ×1 (Agent tool, its own prompt — the lens nobody else does well)

Why a dedicated one: when the bolt-on audit is a footnote in everyone's
prompt, everyone does it shallowly (real case: nine reviewers, nine
near-identical "live callers" tables). One reviewer who does *only* this,
and who is handed the problem statement rather than just the diff, is the
one that asks "why does this code exist at all?".

- `subagent_type: general-purpose`, `model: opus` (or the main agent's model
  when you want same-model eyes without the main agent's context). Read-only.
- Save a separate prompt file. It gets everything the common prompt gets
  (ban paragraph, scope, constraints, deferred items, output format) **plus**:
  - **The original problem in the user's words** and the Phase −1 three lines
    (minimal surface / subtractive candidates / can the machinery observe its
    event). Reviewers on the common prompt see only the change summary; the
    auditor must see what the change was *for*.
  - Its focus, instead of the common "Focus on" list:
    1. For every added mechanism (state, listener, cache, flag, wrapper,
       retry, fallback): name the failure it exists for, then show whether an
       existing chokepoint, a deletion, or a one-line gate would close the
       same failure. Prefer proposals that shrink code; "removing" means code,
       never user data.
    2. Where two mechanisms overlap, demonstrate each one's share in code and
       say which should go.
    3. Try to disprove that each new mechanism observes the event it claims
       to watch (ordering, cursors, races, the event firing before the
       listener exists).
    4. For a subtractive batch: what was removed that something still
       depends on, and what should have gone with it but stayed.
  - Output: the standard `[P0|P1|P2]` items, each tagged `[bolt-on]`, with
    the subtractive alternative as the suggested fix. "No findings" counts —
    it means the batch is as small as it should be.
- The auditor's proposals are adjudicated like any other (Phase 2) — it
  argues for subtraction; the main agent still decides.

### Visual reviewer ×1 (optional lens — design, policy, state, protocol changes)

Why: drawing forces questions a text review skips. Putting every number on one
scale shows gaps that look fine one row at a time; plotting real data over time
shows events nobody reasoned about; enumerating every entry path into a
mechanism finds the path the design never considered. Real case (an agent
client's compaction policy, 2026-10-22): three text reviewers argued from code that the
overflow-recovery path replays the current turn; the drawing of one real
session's token curve showed it had already happened (floor 44K instead of
12K, then re-reading files), and the "entry paths" table surfaced a fourth path
(switching to a smaller model mid-conversation) that no reviewer had named.

- `subagent_type: general-purpose`, model = the main agent's model (it needs to
  write and look at a file). Read-only on the repo; it may write **only** into
  the scratchpad.
- Its prompt = the common prompt (ban paragraph, scope, constraints, deferred
  items, output format) **plus**:
  - **The original problem in the user's words** and the design summary.
  - **Real-data sources it may read, read-only** (logs, local DBs, measurement
    files, fixtures) — name them explicitly. Aggregate numbers only; never
    read secrets, `~/.zshrc`, or user content beyond what the task needs.
  - **Three mandatory scenes**, drawn as one self-contained HTML file in the
    scratchpad (inline CSS/SVG, no external requests):
    1. **Time axis** — how the key state or quantity evolves over time or
       steps; from real data when it exists, otherwise from a worked example
       with stated assumptions.
    2. **Budget/composition bar** — what fills the limit, quota, or resource;
       every related number on one scale (limits, thresholds, observed peaks,
       margins).
    3. **Path map** — every entry path into the mechanism under review (normal,
       error/recovery, silent failure, user-initiated switches, concurrent
       actors), and for each: what breaks today and which change covers it.
  - Its job is the **findings the drawing surfaced**, not the page. After
    drawing, list what each scene revealed that the text/diff did not.
- Output: the standard `[P0|P1|P2]` items, each tagged `[visual]`, each naming
  the scene that revealed it, plus the HTML path. The HTML is a thinking aid,
  not a deliverable — it is not adjudicated; the findings are. The main agent
  may publish it as an Artifact if the user wants a report.
- When to include: designs, thresholds/policies, state machines, protocols,
  migrations — anything with several numbers or several paths. Skip for
  copy/UX-local fixes.

## Phase 2 — Cross-table adjudication

When everyone is back (wait for completion notifications — the tree stays
frozen):

1. Build a finding × reviewer cross-table (who caught what), **with a
   unique-find column**: which findings only one reviewer caught, and which
   reviewer. This is the data the Sizing table is re-tuned from — if the
   unique finds keep coming from one model family, keep that family; if the
   third copy of a prompt never adds a unique find, drop to two next time.
2. **Majority agreement = apply first.** A finding from only one reviewer
   (1-of-N) is adopted only after the main agent reproduces it directly with
   the code or a runtime probe — if it can't be reproduced, reject it.
3. Conflicting proposals (same problem, different fixes) are decided by the
   main agent on principle: subtractive fixes before bolt-ons; new machinery
   only for a proven failure.
4. **Three rules against over-adoption** ("is the defect real?" isn't enough —
   also judge "is it worth fixing now?"):
   - Removing or moving > bolting on — when two proposals close the same
     defect, the one that shrinks the code wins. **But "removing" means code,
     not user data** — a fix that deletes state the user created (drafts,
     records) isn't subtractive even if it shrinks the code; it's destructive.
     A one-line gate may be the right answer. (Real case: a "subtractive"
     proposal that deleted a user's pending draft state was judged destructive
     on re-review and reversed into a one-line gate.)
   - **1-of-N finding + pre-existing defect this diff didn't create + narrow
     window of occurrence = backlog by default.** To adopt it anyway, record
     "why now" explicitly in the adjudication record.
   - If the fix round's cumulative blast radius grows beyond the original
     bug's surface (new channels, new callbacks, other subsystems), confirm
     scope with the user before applying the batch.
5. **Record apply / adapt / reject with a reason for every finding** — the
   rejected titles become the next round's "rejection list". Put the record
   **in the feature's existing canonical doc, as a review section**; if there's
   no such doc system, use the PR description or commit message. Either way,
   the point is not to create a new review-only document (git history holds the
   full originals).
6. Tendencies: Codex is strong on runtime probes, protocols, and idempotency
   (tends to inflate severity — recalibrate its P0s); Opus is strong on
   product, UX, and fit with intent; Sonnet is strong on concrete
   test-coverage gaps and user flows (2026-10-15: its unique find was a
   missing multi-line draft restore case).

## Phase 3 — Apply and re-verify

1. Apply the adjudicated fixes in one batch, adding regression tests with them.
2. Confirm full tests and lint are green, then commit (summarize the review
   round in the commit message).
3. **The fix round must get a "fix-of-the-fix" review** — either a full
   re-fan-out or at least a mini-check of two: one closure reviewer ("replay
   each round-1 failure against the fix; break only this fix diff") **plus**
   the bolt-on auditor. The auditor counts as one of the two, not an extra. Real case: two applied fixes were themselves regressions, caught
   only by the re-review. **The bolt-on auditor belongs in this round even
   when the first round skipped it** — bolt-ons are born while fixing
   findings (a reviewer proposes a blocklist, a retry, a flag; the fix batch
   adopts three of them). Hand the auditor the round-1 findings with their
   dispositions and ask: which adopted fix added machinery that a deletion or
   an existing chokepoint would have covered?
4. Record the round where Phase 2 item 5 says — no separate handoff documents.
5. Report to the user: cross-table + applied/rejected + remaining decisions for
   the user.

## Variants (on request)

- **+1 fresh main**: add a new general-purpose agent running the same model
  as the main agent as one more reviewer — same-model eyes that
  don't share the main agent's context. It has proven useful for arbitrating
  cross-model conflicts with runtime evidence.
- **Final-gate lens**: once at least one round of diff-level review is done,
  switch the prompt to the lens "the original problem (user's words) ↔ solution
  design ↔ whole implementation, plus deployment constraints (platform
  asymmetries, etc.)" — this is where missed intent and release-readiness gaps
  surface, which a diff lens structurally can't find.
- **Mini-check**: before committing a fix batch, a reduced 1–2 reviewer
  fan-out on the fix diff only (in Phase 3: closure reviewer + bolt-on
  auditor).
- **+Visual reviewer**: add the visual reviewer (Phase 1 section above) —
  recommended whenever the change is a design, threshold/policy, state
  machine, protocol, or migration.
- **Per-reviewer emphasis**: keep the identical core prompt (independence)
  but append one assigned emphasis per reviewer — correctness, tests,
  backward-compat, docs/copy — each still free to report anything. Use it
  when a previous round showed heavy overlap; it spreads attention without
  sharing results. (The dedicated lens of `32` is the fuller version of this.)

## Don'ts

- Don't fan out without fixing the self-review findings — the freeze starts at
  fan-out, not right after self-review.
- Don't modify the working tree while reviewers are running (apply in one
  batch after adjudication).
- Don't apply a reviewer's diff unreviewed — the main agent always adjudicates.
- Don't defer a backlog item flagged in two consecutive rounds (e.g., test
  infrastructure) — promote it to the next batch. Real case: P1s kept turning
  up in an area whose missing tests had been deferred for several rounds.
- Don't add reviewers to feel safer — size by the table, name the reason for
  any scale-up, and prefer a new lens (the bolt-on auditor, a final-gate pass)
  over another copy of the same prompt.
- Don't skip the bolt-on auditor on the fix round because round 1 was clean —
  that is exactly when it earns its keep.
