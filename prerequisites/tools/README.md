# Verification tools

Three scripts that re-check the teaching material after an edit. They cover all seven decks in the project:

| Folder | Decks |
|---|---|
| `lecture/slides/` | the Lean intro: 2 decks |
| `prerequisites/slides/` | the compact lecture: 1 deck |
| `prerequisites/beginner/slides/` | 2 decks |
| `prerequisites/graduate/slides/` | 2 decks |

Run them from the project root, `E:\Formal Proof`.

| Tool | Checks | How to run | Last result (2026-11-27) |
|---|---|---|---|
| [`check_code.py`](check_code.py) | every code line on every slide occurs in the Lean sources or `smt/`; `<div>` tags balance per slide | `python prerequisites/tools/check_code.py` (optional filter: `… check_code.py graduate`) | 7 decks, 466 code lines, 0 problems |
| [`check_overflow.js`](check_overflow.js) | no slide content runs past the footer or right margin; no code block or result panel needs a scrollbar | open a deck in a browser, paste the file into the developer console (F12) | 7 decks, 225 slides, 0 problems |
| [`graduate_numbers.py`](graduate_numbers.py) | recomputes every derived number in the graduate slides and problem set (Wilson intervals, step counts, speculative decoding, P8, P10–P12), each labelled with where it is quoted | `python prerequisites/tools/graduate_numbers.py` | all values match the slides and `graduate/solutions.md` |
| [`check_site.py`](check_site.py) | crawls the built course website in `site/`: every link and `#anchor` resolves, every `#slide-N` link names a real slide, every knowledge-thread station names exactly one slide, and every copied deck is byte-identical to its source | `python web/build.py`, then `python prerequisites/tools/check_site.py` | (2026-11-28) 56 pages, 3,451 links, 62 stations, 15 deck files, 0 problems |

The Python scripts are standard-library Python 3. `check_site.py` was itself tested: a planted missing file, a bad slide number and a missing anchor were all reported.

## What the code check does and does not do

* **Comparison rules:** it compares *code*, not layout. Comments are removed on both sides, and whitespace, including line breaks, is collapsed.
  * So a slide may re-wrap a long line, drop a comment, or add a `-- output` comment.
  * But it may not change a token.
* **Placeholders:** lines containing `...` are skipped. This is used deliberately on beginner Lecture 2's "Statement vs proof" slide.
* **SMT-LIB blocks** are recognised by content, so they're checked against `smt/*.smt2` even when a deck highlights them as Lean.
* **Solver output** in shell blocks (`sat`, models, cores) is not checked. Outputs quoted on slides are recorded as comments next to the code that produces them, in the `.lean`, `.smt2` and `eg_build.py` files.
* **New decks:** add an entry to `DECKS` at the top of the script, giving the deck path and its source folders.
* **It can catch errors:** tested by planting a wrong Lean line, a wrong SMT line and an unclosed `<div>`. All three were reported.

## What the overflow check does and does not do

* **Units:** it measures in stage pixels (the 1280 × 720 canvas), so the window size doesn't matter. Use a reasonably large window anyway.
* **Visibility only:** it checks that content is visible, not that it looks good. Glance at changed slides too.
* **It can catch errors:** tested by injecting an over-long code line into a slide. It was reported.
* **Local server:** to serve the decks locally, use the `prereq-slides` (port 8766) and `lecture-slides` (port 8765) configurations in `.claude/launch.json`, or open the HTML files directly.

## The rest of the verification

These scripts complement, not replace:
* `lake build` in `prerequisites/prereq-lean/` and `lecture/lean-intro/`;
* running Z3 on `smt/*.smt2` and `python smt/eg_build.py`.

Compare the results with the recorded outputs in those files. See the "Verification status" section of [`../README.md`](../README.md).
