# Hand-over: teaching materials for three papers on AI and formal proof

*Status as of 2026-11-27. Everything lives under `E:\Formal Proof\`. The folder is a git repository (branch `main`, no remote); see §5.3.*

## 1. What this project is

The starting point was the three papers cited in `Research papers.txt`:

| # | Paper | arXiv |
|---|---|---|
| 1 | Acar & Goldweber, *Safe Autoformalization: Sufficiency and Necessity with Entailment Graphs* | 2611.31571 |
| 2 | Milikić, Đurić & Kunčak, *Verified Proof Refactoring with Codex and Qwen* | 2611.31762 |
| 3 | Tekriwal et al., *AI-Assisted Auto-formalization for Trustworthy Scientific Computing* | 2611.31033 |

Around those papers we built course material at three levels:
* an introduction to Lean 4;
* the background needed *before* reading the papers, in beginner, compact and graduate versions.

All Lean code is core Lean 4.36.0 with no Mathlib, so each project builds in about a minute.

## 2. What exists, by audience

| Folder | For | Contents |
|---|---|---|
| `papers/` | everyone | the 3 PDFs, `README.md` (index), `SUMMARIES.md` (one-page summary of each paper plus a cross-paper synthesis) |
| `lecture/` | undergraduates new to proof assistants | **Intro to Lean 4**: 2 × 60-min decks, notes, exercises, solutions; Lake project `lean-intro/`; `extras/MathlibTaste.lean` (needs Mathlib, not built). Built in a separate session; see its `README.md`. |
| `prerequisites/beginner/` | undergraduates with no logic background | **2 × 60-min lectures**: *When is a formula right?* (30 slides) and *Machines that check, machines that guess, numbers that round* (35 slides), each with full notes |
| `prerequisites/` (top level) | students who know some logic | **Compact 1 × 90-min lecture**: `slides/prereq.html` (43 slides), `notes.md`, `exercises.md` (A1–A11, B1–B10), `solutions.md` |
| `prerequisites/graduate/` | first-year graduate students | **2 × 90-min lectures**, each with a 60-min cut in its notes: *Specifications as a lattice* (34 slides) and *Trust, search and finite precision* (32 slides). Plus `problems.md` (P1–P12, L1–L6, mini-projects M1–M5) and `solutions.md`. |
| `prerequisites/prereq-lean/` | shared by all prerequisite versions | Lake project. Library `Prereq` (beginner/compact files plus `Prereq/Graduate/*`) and a separate library `Unsound` (see §5). |
| `prerequisites/tools/` | maintainers | verification tools: slide-code cross-check, browser overflow check, graduate numbers (see §5.2) |
| `prerequisites/smt/` | shared | `entailment.smt2` (compact/beginner), `eg_build.py` (graduate: builds the Entailment Graph and runs both frontier searches with Z3), `cores.smt2` (unsat cores) |

**Homework mapping:**
* Beginner L1: A1–A7, B1–B6.
* Beginner L2: A6, A8–A10, B7–B8 (A11, B9, B10 optional).
* Graduate L1: P1–P6, L1–L5.
* Graduate L2: P7–P12, L6, plus one mini-project.

Every notes file has the same structure: objectives, timing plan, cuts for running late, set-up checklist, slide-by-slide notes, likely questions.

## 3. How to run things

**Slides.** Open any `slides/*.html` in a browser. Keep `deck.css` and `deck.js` next to the HTML; each folder has its own copy, because the beginner and graduate copies add styles.
* Keys: ← → navigate, **F** fullscreen, **T** theme, **P** print/PDF.
* `#12` in the URL jumps to slide 12, but only on a fresh load.

For a local server, `.claude/launch.json` defines two:

| Name | Port | Serves |
|---|---|---|
| `lecture-slides` | 8765 | `lecture/` |
| `prereq-slides` | 8766 | `prerequisites/` |

**Lean.** Install elan and run:

```powershell
cd "E:\Formal Proof\prerequisites\prereq-lean"
lake build
```

Expected result: success, with only intentional `sorry` warnings:
* 1 in `Specs.lean`;
* 7 in `Exercises.lean`;
* 6 in `Graduate/Problems.lean`.

From Git Bash, first run `export PATH="$HOME/.elan/bin:$PATH"`. `lecture/lean-intro/` builds the same way, with 16 intentional `sorry` warnings, all in `LeanIntro/Exercises.lean` (re-checked 2026-11-27).

**Z3.** Installed with `pip install z3-solver` (Z3 5.4.1). `z3.exe` is **not on PATH**:

```powershell
& "$env:USERPROFILE\.pyenv\pyenv-win\versions\3.11.9\bin\z3.exe" prerequisites\smt\cores.smt2
```

`eg_build.py` runs with the same Python: `python prerequisites\smt\eg_build.py`.

## 4. Verification status

Checked:
* **Build:** all three Lean libraries (`Prereq`, `Unsound`, `LeanIntro`) build with Lean 4.36.0.
* **Quoted outputs:** every `#eval` / `#print axioms` output quoted on a slide or in notes was copied from a real build. Every Z3 output was copied from a real Z3 5.4.1 run, and the expected outputs are recorded as comments in the source files.
* **Slide code:** a script confirmed that every Lean line on the beginner, compact and graduate decks exists in the sources. It ignored trailing comments and the deliberate `...` placeholders on beginner Lecture 2's "Statement vs proof" slide.
* **Layout:** all prerequisite slides (43 compact, 65 beginner, 66 graduate) were checked in a browser for overflow.
* **Computed numbers:** the numbers on the graduate slides were computed by script:
  * the Wilson intervals;
  * the step counts (Jacobi ≈ 557, Chebyshev bound ≈ 82);
  * the speculative-decoding factors;
  * the P8 and P11.3 answers.

Not machine-checked:
* the written proofs in `graduate/solutions.md` (P1–P12);
* the pseudo-Lean in compact exercise A11;
* `lecture/extras/MathlibTaste.lean`;
* the B9 answer, which was checked by a brute-force script only.

## 5. Things a successor must know

1. **`Unsound` proves `False` on purpose.** `prereq-lean/Unsound/NativeDecide.lean` uses `native_decide` with `@[implemented_by]` to prove `False`. This illustrates why Paper 2 bans these features (graduate Lecture 2, slide 7).
   * It is a separate Lake library, so `import Prereq` stays consistent.
   * Never import `Unsound` elsewhere.
   * `lake build` still checks it because it is a default target.
2. **Re-run the checks after every edit.** `prerequisites/tools/` holds the three verification tools; see its `README.md`.
   * `check_code.py`: slide code against the sources, plus `<div>` balance, for all 7 decks.
   * `check_overflow.js`: paste into the browser console on a deck.
   * `graduate_numbers.py`: recomputes every derived number in the graduate material.

   On 2026-11-27, all three passed on every deck: 466 code lines, 225 slides.
3. **Version control.** The folder is a git repository (branch `main`). `.gitignore` excludes the `.lake/` build folders, `__pycache__/` and `.claude/settings.local.json`; everything else, including the three paper PDFs, is tracked. There is no remote. Before pushing to a public host, check the PDFs' arXiv licences (or untrack `papers/*.pdf`; `papers/README.md` has the links).
4. **The papers are arXiv v1 preprints.** `SUMMARIES.md`, and every number quoted from the papers on the slides, refer to v1. Re-check them if a new version appears.
5. **Two versions of the running example tell different stories, intentionally.**
   * The beginner and compact material uses a propositional one-request model, where the defence-in-depth residue is `(true, false, false)`.
   * The graduate `eg_build.py` uses first-order candidates. Z3 finds a two-request model where the intent holds but neither candidate does.

   The graduate notes explain the difference (slide 25, Problem P5). Keep both.
6. **Floating-point output is printed in scientific notation on purpose.** `#eval` of a `Float` shows 6 decimals, so the numerics files print through the `sci` helper in `Numerics.lean`.
7. **Shared slide engine.** Each deck folder has its own copy of `deck.js` and `deck.css`. A fix to the engine has to be copied to `lecture/slides`, `prerequisites/slides`, `beginner/slides` and `graduate/slides`.

## 6. Suggested next steps

| Priority | Task |
|---|---|
| Medium | Dry-run each lecture against its timing plan; the plans are estimates and haven't been tested in a classroom. |
| Medium | Mini-project M2 (full Theorem 24 over Mathlib's `BooleanAlgebra`) would also give the graduate course a Mathlib-based companion. |
| Low | Export PDFs of the decks (**P** in the browser) for students who can't run HTML. |

## 7. Where to start reading

1. `papers/SUMMARIES.md`: ten minutes for the big picture.
2. `prerequisites/README.md`: the map of all prerequisite versions, the syllabus and the verification details.
3. The notes file for whichever lecture you will teach next.
