---
name: "13333"
version: 1.0.0
description: 1+3×7 adversarial review fan-out — the main agent self-reviews and fixes first (the 1), then 21 independent reviewers, three copies each of seven models (Claude Fable, Opus, Sonnet + Codex Astra-6.3, Astra-6, Sol-6.2, Sol-6.1) on an identical prompt, plus one bolt-on auditor, review without seeing each other; findings are adjudicated via a cross-table and applied. Also reviews a running or planned job (training run, migration in flight) from a dossier instead of a diff. Aliases "13333", "1+3×7", "21인 검수", "final review 13333". Release-grade changes and long, expensive runs only.
---

# /13333 — 1 + 3×7 adversarial review fan-out

The roster (owner directive 2026-12-01, "for the time being"): **1** self-review
+ **3 copies each of seven models = 21 reviewers**, plus one bolt-on auditor.

| Family | Model | How to call | Copies |
|---|---|---|---|
| Claude | Fable | Agent tool, `model: fable` | 3 |
| Claude | Opus | Agent tool, `model: opus` | 3 |
| Claude | Sonnet | Agent tool, `model: sonnet` | 3 |
| Codex | Astra-6.3 | `codex exec -m gpt-6.3-astra` | 3 |
| Codex | Astra-6 | `codex exec -m gpt-6-astra` | 3 |
| Codex | Sol-6.2 | `codex exec -m gpt-6.2-sol` | 3 |
| Codex | Sol-6.1 | `codex exec -m gpt-6.1-sol` | 3 |

Bolt-on auditor ×1: Agent tool, `model: opus` (or the main agent's model).
Visual reviewer: optional, as in the base procedure.

When the owner says "13333", this roster is the default — do not ask which
models. Change it only when the owner names a different set, and update this
table when they do. Slugs drift: before launching, confirm each Codex slug is
still listed (`python3 -c "import json;print([m['slug'] for m in
json.load(open('$HOME/.codex/models_cache.json'))['models']])"`). If one is
gone, say so in the report and substitute the nearest listed model of the
same line — never silently drop a column.

## Procedure — same phases as the base procedure

Follow the **Base procedure** at the end of this file (formerly the separate `/1333` skill): its Phase −1 (design gate),
Phase 0 (self-review + fixes + gate), Phase 1 (identical prompt file in the
scratchpad, bolt-on auditor with its own prompt, optional visual reviewer),
Phase 2 (cross-table adjudication), Phase 3 (apply + fix-of-the-fix) and
Don'ts. Only the differences are written here.

### Phase 1 differences

- **Launch all 21 + auditor in one message.** Twelve Codex runs as background
  Bash (one call each), nine Claude reviewers + auditor via the Agent tool.
- Codex command (one per run, N = 1..3 per model; reasoning `high` unless the
  owner says otherwise):

  ```bash
  SP="<scratchpad>" && codex exec "$(cat "$SP/review-prompt.txt")" \
    -m <slug> -C "<absolute repo or dossier dir>" -s read-only \
    -c 'model_reasoning_effort="high"' \
    < /dev/null > "$SP/<slug>-N.out" 2> "$SP/<slug>-N.err"; echo "<slug>-N exit $?"
  ```

- Claude reviewers: `subagent_type: general-purpose`, `model: fable|opus|sonnet`,
  same short pointer prompt as the base procedure ("Read the prompt file … do exactly what it
  says … return the report raw").
- In the prompt, "You are one of 22 independent reviewers" (21 + auditor).
- **Privacy preflight** as in the base procedure: the twelve Codex runs send what they read
  to OpenAI. If the material can't leave, run the nine Claude reviewers only and
  label the report "no Codex — 9 of 21".

### Phase 2 differences

- Cross-table columns = the 21 reviewers grouped by model (7 groups × 3) + the
  auditor. Keep the unique-find column **and a per-model tally** (unique true
  finds per model, false-positive count per model). This roster is
  provisional; the tally is what decides which models stay.
- Majority rule: a finding from ≥ 2 models (not just 2 copies of one model) is
  "agreed". A finding from a single model, however many copies, is reproduced
  directly before adoption.
- Tendencies seen so far: Codex lines inflate severity (recalibrate P0s);
  Sonnet finds concrete test/flow gaps; Opus finds intent and product fit.
  Add Fable / Astra / Sol observations here as the tallies come in.
- Tally, 2026-12-01 (a long training-run review, 21 + auditor, all "continue"):
  - All 12 Codex (Astra-6.2/6, Sol-6.2/6.1) converged almost identically on
    code-level monitor bugs (status parser, drift off in decay, autostop
    reset, skip semantics), each with runnable reproductions. The only
    Codex-unique find was skip double-counting across the hand-off (Astra-6.2,
    Sol-6.2). Three copies per Codex model added little; 2 per model would
    likely have found the same.
  - Claude found every decision-relevant finding that Codex missed: the free
    in-run English trend against an old reference log (all 3 Sonnet + 2
    Fable, 0/12 Codex), code not pinned for the decay launch (3/3 Fable
    only), scorer OOM on the training GPUs (Opus/Sonnet/Fable), the resume
    wrapper never executed (Sonnet/Fable/Opus), an early-decay rollback
    landing in the stable phase (Opus, unique), and the LR-matched read
    point (Fable, unique).
  - The auditor's unique find: the existing 10-minute watcher should run the
    status rules, cutting latency from 12 h to 10 min.
  - For a running-job / plan review, keep Fable and Sonnet at 3; Codex at 2
    per model is likely enough.

### Phase 3 differences

- Fix-of-the-fix: closure reviewer (Codex Sol-6.2 has done this well, e.g.
  gpt2-research final review 2026-11-28) + the bolt-on auditor. A full 21-way
  re-run only if the fix round's blast radius grew.

## Reviewing a running or planned job (no diff)

For a long, expensive run that is already going (e.g. a multi-week training
run) or about to start, there is no `git diff` to review. Adapt:

1. **Dossier instead of diff.** Phase 0 builds one self-contained dossier
   directory in the scratchpad: the goal in the owner's words, the decision
   trail that led here (prior experiments, reports), the exact launch command
   / config / code commit, data recipe, hardware and throughput, current
   status (step, losses, incidents), resume and checkpoint plan, evaluation
   plan and the decision rule at the end. Copy files verbatim; mark every
   number with its source. Reviewers run with `-C <dossier dir>`.
2. **The freeze is the running job.** Reviewers and the main agent never
   touch the job, the pod, or its files. All output is findings.
3. **Self-review (the 1) ends in a list, not fixes** — the main agent must not
   change a running job on its own. Items it already knows go into the prompt
   as "known, pending owner decision" so reviewers don't re-report them.
4. **Focus list for the prompt** (replaces the code-review focus): does the
   run test the question it was launched to answer (confounds, missing
   baseline/control, comparability with earlier runs); data (mixture, held-out
   integrity, contamination, repetition/epochs, filtering); optimisation
   (LR/schedule vs batch and token budget, warmup/decay lengths, precision on
   this hardware); throughput/ETA arithmetic; checkpoint cadence, disk,
   retention; resume correctness (optimizer, data-loader position, RNG);
   monitoring and early-abort signals; evaluation and decision rule;
   shared-hardware impact. Severity anchors: **P0 = the run's result will not
   answer its question or is lost → stop now; P1 = fix at the next safe point
   (checkpoint/restart) without losing progress; P2 = fix for the next run.**
5. **Stop-or-continue is the headline.** The report to the owner opens with
   one verdict — continue / continue + fix at next checkpoint / stop now —
   weighed against the sunk cost (days already spent) and the remaining cost.
   Never recommend a restart to fix a P2.
6. Record the review in the experiment's canonical doc (or the run's log
   directory), per Base procedure Phase 2 item 5.
- Tally, 2026-12-08 (strategy review, no diff: a channel's character direction + a film plan; 21 + auditor):
  - Answers split cleanly by family, not by model: all 12 Codex chose the new character, all 9 Claude + auditor the
    returning one. Within Codex the 4 models were near-identical (same "10 viewers request it" threshold); 3 copies × 4
    Codex models added almost no diversity. Claude reviewers viewed the images and cited specific frames; Codex
    reasoned mostly from the text descriptions.
  - Unique decision-relevant finds came from Claude/auditor: IG-only push (IG 14.5× vs YT 1.8× prior best), face
    height under the Reels overlay, bauble size in the wide shot (~4–6 px), 180 bpm = 5 frames per strike, pre-glowing
    targets, day→dusk arc. Codex contributed the unanimous "2 s phone test before committing".
  - For strategy questions: Claude 3 per model is worth it; Codex 1 per model is likely enough.
- Tally, 2026-12-18 (Keyring code diff: permission scope change + catalog publish + dashboard estimate; 21 + auditor):
  - No reviewer found a real P0. The one highest-impact true find was single-model: Fable (1 of 3) traced
    a catalog value into the separate agent client and showed it would compact every turn; another Fable
    copy flagged it as "unverified". Cross-repo consequences are where Fable earns its seat.
  - Astra-6.3 (all 3) and Sol-6.2 (all 3) reproduced the catalog tail-name widening with runnable
    probes; Astra-6.3 also filed 2 pre-existing defects as P0 (recalibrate). Astra-6 and Sol-6.1:
    4 of 6 "No findings", the rest duplicates — 0 unique finds; 1 copy each would have sufficed.
  - Opus/Sonnet/Fable all converged on the same 4-5 display/wording P2s; Sonnet gave the most concrete
    test-gap lists; Opus had one unique (pending-claim card). The auditor's "same rule in three places"
    was adopted and also closed a Codex-found race.
- Tally, 2026-12-09 (creative review of two film previews from frame strips; 21 + auditor):
  - Codex needs `--skip-git-repo-check` when `-C` points at a scratchpad dossier (not a git repo); without it all 12
    exit 0 with empty output. Images were attached with `-i`; Codex then cited frames as precisely as Claude.
  - The top find (a bough hiding the face on the climactic last note) came from 21 of 22, all 7 models. Codex 12 were
    again near-identical (same 0–2 s splice, same 1.2 s cascade timing, all "cane flex"). Sol-6.1 ×3 alone among
    Codex flagged the face hidden after the landing.
  - Claude-unique, verified finds: the 1 Hz cane spring peaks 5.5 frames late (Fable ×3, Opus-3, auditor), a cascade
    timed before take-off happens off-frame (Fable-2/3), a line-of-sight check is missing (Fable, Opus-1, auditor),
    the verse-1 barrel roll steals verse 2's lift (Fable-2/3). The auditor added the Reels safe-zone test.
  - Confirms: Codex 1 per model for creative/strategy reviews; Fable 3 earned its keep.
- Tally, 2026-12-09 #2 (creative review: one film preview + a planned revision + a character-variation question;
  21 + auditor; Codex given 10 images with `-i` and `--skip-git-repo-check`, all 12 exit 0):
  - Consensus came from every model: the punchline face held too briefly, the end-frame character under the Reels
    caption, the pre-roll idle too long, a dim character in the mid-film. Codex near-identical again (pre-roll
    0.5 s in 7 of 12; "+0.7 stop character fill" in 9 of 12).
  - Claude-only, verified by frames or keys: the camera widening just before the pop (Opus-3, Fable-1), the face
    cropped at the opening swing (Opus-1/-3, Fable-1), the pop face clipped lower-left (Fable-2/-3), the hat twitch
    to keep a silent pause alive (8 Claude). The auditor alone found a light blob over the mouth and argued to vary
    behaviour instead of costume.
  - Codex-unique ideas (unverified, creative): lights answering a hit (Sol-6.2-3), a glint on the next target
    (Astra-6.2-1). Astra-6.2 x3 alone said no to the hat bounce.
  - Confirms again: Codex 1 per model is enough for creative reviews; Claude 3 per model (Fable especially).
- Tally, 2026-12-10 (creative review: one shot's motion design from 3 frame strips + a world-space arc plot; 21 + auditor):
  - 22 of 22 agreed on the root cause, the camera riding the subject (no on-screen travel), and on the fix: a
    world-anchored camera, ≥30–45 % on-screen rise, a 2–3-frame freeze at the drop. Most named "on-screen travel" as
    the single number; several Codex runs gave the same 30–37 % figure almost verbatim.
  - Claude-only (8 of 9 + auditor, 0 of 12 Codex): the director's "지수적으로" means an ACCELERATING rise, and the last
    version's rise decelerated; also that its drop moved UP the screen because the camera craned faster than the fall.
    Codex kept a decelerating "speed drains away" rise. The auditor alone said keep the path and fix camera + sound,
    and proposed the cheapest test (a screen-space y(t) plot before rendering) — that plot became the tuning tool.
  - Unique: Fable-3 "keep the camera high, never the subject against black sky"; Opus-2/Fable-2 "elevator" move on
    the final shot's azimuth (adopted). Sonnet ×3 fine but less specific. Again: Codex 1 per model is enough.
- Note, 2026-12-11 (Astra-6.2 as a solo IMPLEMENTER, not a reviewer, on the wish film's jump): good taste (the director
  kept its version as the base), but it shipped a scene-graph bug that its own checks could not see: it set a child
  object's location to a point its mesh was already built at (offset applied twice -> the paw floated off the body on
  every frame of its style). Its verification was numbers only (camera screen-y, clearance); it could not render.
  The main agent's review also missed it (checked the camera numbers and a coarse contact sheet, not the hand).
  Lesson: when a Codex model edits scene/rig code, diff every object-transform line it touches and render a close-up
  still at a quiet moment AND mid-action before adopting; never accept "verified" from analysis-only checks.
- Tally, 2026-12-11 (creative evaluation of a finished preview vs its predecessor from contact sheets; 21 + auditor;
  zsh note: pass Codex images as an ARRAY ("${IMGS[@]}") -- a string of "-i f" args is one word in zsh and all 12 runs
  exit 2 with empty output):
  - Scores split by family again: Claude mean 6.8, Codex 7.75 (all 12 within 7.5-8). Ending pick 12/12 Codex and
    8/9 Claude for the same option; every reviewer named the same legibility risk.
  - Codex-unique: concrete cheap edits (trim 0.4 s at the start, cut a whole phrase on matching beats, duck the band
    under the first hits) and "face + cane tip + bell in one frame" as a test. Claude-unique: title payoff ("Make a
    wish."), struck bells staying lit as a progress trail, the hat gag lost in the dark. Auditor-unique: the 30-min
    naive-viewer phone test, "is the mechanic a gag at all?", and that darkness is lighting, not preview quality.
  - None knew a prior director constraint (brighter foliage rejected): include past rejections in the brief.
- Tally, 2026-12-11 #2 (a small verse-2 accent + one caption, from frame sheets; 21 + auditor): unanimous B+ and
  unanimous "the switch-on is unseen" -- the panel was most useful as a legibility detector. Model splits: sound cue
  (Claude yes-if-visible vs Codex "skip, muddies the premise"); Hooray drop 18 (all Codex, Sonnet, Fable) vs keep 4
  (all Opus + auditor). Codex astra-6.2 x3 were the most economical (one cheap tweak each). Two Sonnets misattributed
  pre-existing scene lights to the change -- include a "what was already there" note/before frames in the brief.
  One Fable read the Codex .err logs mid-review (independence breach): keep Codex outputs outside the dossier dir.
- Tally, 2026-12-12 (a loop-seam choice for a finished Reel; 21 + auditor): Codex 12/12 the same pick (A) with the
  same argument; Claude split A 4 / C 5. Everyone agreed the question mattered little; the useful output was the
  side finding (a frozen last second + fade to silence) and cheap fixes (push-in, wrapped audio tail). Codex outputs
  kept outside the dossier dir this time (no independence breach). For low-stakes taste questions, a 9-Claude + auditor
  panel would have been enough.
- 2026-12-12 (director): the roster's Astra-6.2 slot is now Astra-6.3 (gpt-6.3-astra, Codex CLI >= 0.177.3). Codex astra pair = astra-6 + astra-6.3. Older notes below mention 6.2 as run then.
- Tally, 2026-12-14 (training-run post-mortem + restart choice, dossier mode; 19 of 22 — all 3 Fable failed: "Fable 5.2 now
  requires usage credits"): checkpoint split by family again — Codex 12/12 + Sonnet 3/3 chose 27000, Opus 3/3 +
  auditor chose 29000; all 19 chose MAX_LR 5e-4 and rejected z-loss/QK-norm/clip changes for the restart. Codex 12 were
  near-identical (verdict line almost verbatim; all found the status parser dropping the resume-step val row, with the
  same diff). Claude-only finds: status thresholds missed the 30k event by one notch (exact 3 skips, exact 8,192)
  (6 Claude + auditor, 0 Codex); "LR drop improves val at once, judge by norm/scale" (Sonnet-3, Opus-3, auditor);
  replay sanity check of the resume-step val (Opus-1); load_state_dict silently overriding scaler/optimizer hparams
  (Sonnet-2); automation over a new creep rule (auditor). Everyone corrected the same main-agent claims (train loss
  flat, scale 4 = 10^4x gradients, forward activation overflow). Codex 1 per model would have sufficed again.
  Fable ×3 re-run the same day once credits worked (the first launch had produced 0 tokens — refused before any call):
  all 3 chose 27000 + 5e-4 (final 18 of 22 for 27000), with SKIP 200 as a deliberate data-trigger test (replays the
  old event batches at old−200). Fable-unique finds: the 30k skips came right after the scaler's routine doubling
  (27,725 + 2,000-step growth interval); the "7.75" exit loss is a window mean that back-solves to ~3.08 then ~33 nats
  over the last ~19 steps (a blow-up, finite forward loss → backward overflow, inference); weight/LayerNorm-gain/Adam
  stats from kept checkpoints to separate wd-equilibrium vs un-decayed gain growth vs sharpness (3/3); non-decayed
  LN gains/biases as the part a lower LR cannot shrink (Fable-1); batch-content check at skip steps; ECC check; a
  scale-drop-from-peak warning that would have fired at 27,725; pre-agreeing the overrun of the 30-day budget.
  Again: Fable 3 earned its keep on a diagnosis question.

## Base procedure (formerly /1333)

The phases below are written for the smaller 1+3+3+3 roster (Codex×3, Opus×3, Sonnet×3 + auditor). Under /13333, apply the roster and the differences above; where the text says Codex/Opus/Sonnet, read the seven-model roster.

### Phase −1 — Design gate (before implementing, 3 lines)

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

### Phase 0 — Self-review (the 1)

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

### Phase 1 — Fan-out (default 3+3+3, plus the bolt-on auditor)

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
> entirely; this procedure is a one-shot fan-out, so it's a deliberate trade-off to cut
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

### Phase 2 — Cross-table adjudication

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

### Phase 3 — Apply and re-verify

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

### Variants (on request)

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

### Don'ts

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
