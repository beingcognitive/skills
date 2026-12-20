# kh-slide — map first, one yellow, sentences that carry the who/what/when

*How I build a Discussion Deck with Claude Code: the frame first, then the evidence, then the decisions.*

**English summary.** `kh-slide` is a writing-and-layout standard for Korean discussion/report decks
built with Claude's Slides artifact type. It came out of one real deck (a company's response to
agentic commerce), revised slide by slide from the presenter's feedback, and keeps the rules that
survived:

- **Structure.** Cover → the frame (a MECE map: introduce each axis before you use it) →
  Executive Summary whose rows double as the table of contents → white section dividers →
  evidence → per-channel actions → benchmarks → measurement, roadmap, decisions.
- **Sentences.** Every title is the slide's governing message: it lifts 2–3 words from the body,
  stays on the deck's single storyline, and parallel slides use parallel sentence shapes.
  Transitive verbs name their objects. No "we", no navigation remarks ("next four slides…"),
  dates instead of internal round numbers, facts kept apart from guesses.
- **Numbers.** "23.4% (75 / 321 answers)", a source-and-period footer on every slide.
- **Look.** Black-and-white monotone; yellow (#FFD400) for exactly one focal point per slide.
  Different kinds of thing get different shapes (entities = rounded boxes, steps = chevrons).
  One reading direction per slide. Jargon gets a one-line footnote.
- **Evidence as captures.** robots.txt / llms.txt / JSON-LD are shown as trimmed window-style
  captures (`scripts/capture.py`), same line count when side by side.
- **Build steps by conversational chunk**, only where the presenter talks through chunks.
- **Korean line breaks.** The Slides renderer breaks Hangul mid-word and drops
  `word-break: keep-all`; `scripts/keepall.py` inserts U+2060 word joiners so lines break only
  at spaces.
- **Check before handing over.** `scripts/render.py` renders the deck locally (headless Chrome),
  makes contact sheets and counts yellow per slide.

The rules are in Korean (`SKILL.md`), because the decks are. Examples use "A사" for the company.

## Prerequisites
- Claude Code with the claude-artifacts connector (Slides type).
- Python 3 + Pillow; Google Chrome for `render.py` / `capture.py` (headless, throwaway profile).

## Install
> Install this skill into ~/.claude/skills:
> https://github.com/beingcognitive/skills/tree/main/kh-slide
