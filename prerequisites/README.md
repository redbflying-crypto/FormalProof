# Prerequisites Lecture: Before You Read the Three Papers

The background needed to read three papers on AI and formal proof. It comes in three versions built on the same Lean project:

* **Beginner version: two 1-hour lectures** in [`beginner/`](beginner/), for students with no prior logic course or Lean. This is the recommended version for most undergraduates.
* **Compact version: one 90-minute lecture** (this folder's `slides/` and `notes.md`), for students who already know some logic. It covers more of the mathematics in the main slides.
* **Graduate version: two 90-minute lectures** in [`graduate/`](graduate/), for graduate students. It has proofs, the algebra behind Paper 1, the trusted base of Lean, numerical analysis with derivations, a critical reading of the evaluations, and a research-level problem set. Each lecture's notes include a 60-minute cut.

The three papers:

1. Acar & Goldweber, *Safe Autoformalization: Sufficiency and Necessity with Entailment Graphs* (arXiv 2611.31571)
2. Milikić, Đurić & Kunčak, *Verified Proof Refactoring with Codex and Qwen* (arXiv 2611.31762)
3. Tekriwal et al., *AI-Assisted Auto-formalization for Trustworthy Scientific Computing* (arXiv 2611.31033)

The PDFs and summaries are in [`../papers/`](../papers/). For a first introduction to Lean itself, see [`../lecture/`](../lecture/).

## Contents

### Beginner version: two 1-hour lectures

| File | What it is |
|---|---|
| [`beginner/slides/lecture1.html`](beginner/slides/lecture1.html) | **Lecture 1, "When is a formula right?"**: 26 timed slides plus a 4-slide optional appendix. Formulas as filters, stronger/weaker, sufficient/necessary, ordering candidates, frontiers and the ambiguity gap, vacuity and drift. |
| [`beginner/lecture1-notes.md`](beginner/lecture1-notes.md) | Lecture 1 notes: objectives, timing plan, slide-by-slide talking points, quiz answers, likely questions, glossary |
| [`beginner/slides/lecture2.html`](beginner/slides/lecture2.html) | **Lecture 2, "Machines that check, machines that guess, numbers that round"**: 29 timed slides plus a 6-slide optional appendix. Proof assistants, `sorry`, refactoring, SMT solvers, sound/complete, AI agents and drift, floating point, finite differences, Jacobi and the spectral radius. |
| [`beginner/lecture2-notes.md`](beginner/lecture2-notes.md) | Lecture 2 notes, in the same format |

Homework split: Lecture 1 covers exercises A1–A7 and B1–B6. Lecture 2 covers A6, A8–A10 and B7–B8, with A11, B9 and B10 optional.

### Graduate version: two 90-minute lectures

| File | What it is |
|---|---|
| [`graduate/slides/lecture1.html`](graduate/slides/lecture1.html) | **Lecture 1, "Specifications as a lattice"**: 31 timed slides plus a 3-slide appendix. Decidability; Lindenbaum–Tarski; Heyting/co-Heyting/Boolean algebras; Galois connections; residual and co-residual as adjoints; the co-residual decomposition is equivalent to excluded middle; Entailment Graphs; Paper 1's safety theorem proved in Lean; the residue; a first-order twist found by Z3; statistics vs structure; a critical reading of the evaluation. |
| [`graduate/lecture1-notes.md`](graduate/lecture1-notes.md) | Lecture 1 notes: objectives, timing plan with a 60-minute version, slide-by-slide notes with board proofs, discussion prompts, likely questions, board plan |
| [`graduate/slides/lecture2.html`](graduate/slides/lecture2.html) | **Lecture 2, "Trust, search and finite precision"**: 29 timed slides plus a 3-slide appendix. Lean's kernel and trusted base; definitional equality; axioms; a `native_decide` exploit; why each of Paper 2's bans exists; refactoring as anytime search; speculative decoding; CDCL/DPLL(T)/quantifiers; unsat cores; FLX vs FLT; summation bounds against measurements; optimal finite-difference step; spectral radius and Ostrowski–Reich; CG; the Kronecker index lemma; Paper 3's failure modes. |
| [`graduate/lecture2-notes.md`](graduate/lecture2-notes.md) | Lecture 2 notes, in the same format |
| [`graduate/problems.md`](graduate/problems.md) | Problem set: P1–P12 (pen and paper, some open), L1–L6 (Lean), mini-projects M1–M5 |
| [`graduate/solutions.md`](graduate/solutions.md) | Solutions and marking notes |
| [`smt/eg_build.py`](smt/eg_build.py) | Builds the Entailment Graph from first-order candidates with Z3 and runs both frontier searches |
| [`smt/cores.smt2`](smt/cores.smt2) | Unsat-core example |

### Compact version and shared material

| File | What it is |
|---|---|
| [`slides/prereq.html`](slides/prereq.html) | **Slide deck**, 43 slides, about 90 min. Same keyboard controls as the Lean lectures: ← →, **F** fullscreen, **T** theme, **P** print/PDF. Keep `deck.css` and `deck.js` beside it. |
| [`notes.md`](notes.md) | **Lecture notes**: objectives, timing plan, and the full content of all four parts, written to be readable without the slides |
| [`exercises.md`](exercises.md) | 11 pen-and-paper exercises (Part A), 8 Lean exercises and 2 explorations (Part B) |
| [`solutions.md`](solutions.md) | Worked solutions |
| [`prereq-lean/`](prereq-lean/) | Lake project (core Lean only, pinned to `leanprover/lean4:v4.36.0`) with every Lean example on the slides |
| [`smt/entailment.smt2`](smt/entailment.smt2) | SMT-LIB example: deciding entailment by checking unsatisfiability |

## Syllabus

| Part | Topics | Mainly for |
|---|---|---|
| I. Logic for specifications | models, satisfiability, validity; entailment and strength; sufficient vs necessary; contexts and vacuity; wp/sp and contracts; specification drift | Papers 1, 3 |
| II. Orders, lattices, adjunctions | preorders and partial orders; DAGs, Hasse diagrams, transitive closure, frontiers; lattices, Boolean and Heyting algebras; Galois connections; residual and co-residual; computing frontiers and the ambiguity residue | Paper 1 |
| III. Machines that check, machines that guess | Lean kernel and trusted base; `sorry`, axioms, `native_decide`; tactics, Mathlib, versions, heartbeats; proof refactoring; SAT/SMT and SMT-LIB; soundness vs completeness; LLM sampling, majority vote, USC, semantic entropy; coding agents; serving vocabulary | All three |
| IV. Just enough numerical computing | Taylor and truncation error; stencils (5-point, Mehrstellen); spectral radius, Jacobi/Gauss–Seidel, CG and Chebyshev; IEEE-754, unit roundoff, FLX vs FLT, γₙ, forward vs backward error; Kronecker products and SPIRAL | Paper 3 |

## The Lean project

```
prereq-lean/
├── lakefile.toml, lean-toolchain     (core Lean 4.36.0, no Mathlib; libraries Prereq and Unsound)
├── Prereq.lean                       (imports everything)
└── Prereq/
    ├── Warmup.lean     Beginner lecture 1: situations, models, satisfiable/valid, counterexample hunting (all with #eval)
    ├── Logic.lean      Part I and the propositional versions of Paper 1's Lemmas 3, 5 and Theorems 7, 8
    ├── Order.lean      Part II: adjunctions on ℕ, and a computable Entailment Graph with both frontiers and the residue
    ├── Specs.lean      Part III: faithful/weak/vacuous statements, drift, sorry, #print axioms, native_decide, refactoring
    ├── Numerics.lean   Part IV: Float experiments (non-associativity, γₙ, tree sums, finite differences, Jacobi)
    ├── Exercises.lean  Part B exercises (students replace the sorrys)
    ├── Solutions.lean
    └── Graduate/
        ├── Algebra.lean           Galois connections; residual/co-residual adjunctions; co-residual ⟺ excluded middle; the 3-element Heyting chain
        ├── Frontier.lean          Entailment Graphs, both searches, soundness (Thm 23), completeness, asymmetric error, the residue theorem
        ├── Trust.lean             definitional equality, axioms, statement checks, Kronecker indices
        ├── NumericsG.lean         FLX vs FLT, summation bounds vs measurements, Kahan, optimal step, Jacobi vs Gauss–Seidel, CG
        ├── Problems.lean          graduate Lean problems L1–L6 (students replace the sorrys)
        └── ProblemSolutions.lean
Unsound/
└── NativeDecide.lean   graduate lecture 2: proves False via native_decide + @[implemented_by] (separate library)
```

> **Isolation.** `Unsound/NativeDecide.lean` deliberately proves `False` (`oops`) through `native_decide` and `@[implemented_by]`, to show why Paper 2 bans them. It is a separate Lake library, `Unsound`, which `Prereq` never imports, so `import Prereq` stays consistent. `lake build` still checks it because both libraries are default targets. Don't import `Unsound` into work you care about.

To build it:

```powershell
cd "E:\Formal Proof\prerequisites\prereq-lean"
lake build
```

## Verification status

**Machine-checked with Lean 4.36.0** (`lake build`, 2026-11-27, Windows 11).
* The build succeeds.
* The only warnings are intentional `declaration uses 'sorry'` warnings: one in `Specs.lean` (the "faithful sorry" example), seven in `Exercises.lean` and six in `Graduate/Problems.lean`.
* All other files build with no warnings, including `Graduate/ProblemSolutions.lean`.
* Every `#eval` and `#print axioms` output quoted on the slides and in the notes was copied from the actual build output.
* A script checked that every line of Lean and SMT code on the slides appears in `prereq-lean/` or `smt/`.
* The slides were rendered in a browser and checked for overflow: all 43 compact slides and all 65 beginner slides (30 + 35).
* The same script checked that every line of code on the two beginner decks appears in `prereq-lean/` or `smt/`. The only exceptions are the `...` placeholders on Lecture 2's "Statement vs proof" slide, which stand for proofs that are in `Specs.lean`.
* **Re-runnable checks:** these checks are now saved in [`tools/`](tools/) and cover every deck, including the Lean intro in `../lecture/`.
  * `check_code.py`: slide code against the sources;
  * `check_overflow.js`: layout, run in the browser console;
  * `graduate_numbers.py`: derived numbers.

  Last run on 2026-11-27: 7 decks, 466 code lines and 225 slides, with no problems.
* The Z3 output quoted on Lecture 2's SMT slide is abridged from the real Z3 5.4.1 run.
* **Graduate decks:** all 66 slides (34 + 32) were checked in a browser for overflow, and a script confirmed that every line of Lean on them appears in `prereq-lean/`. Trailing `--` comments are ignored, and outputs shown in result panels were copied from the build. The SMT-LIB code on the cores slide matches `smt/cores.smt2`, and the `eg_build.py` output is verbatim. One long output line is wrapped for display.
* The numbers on the graduate slides were computed rather than typed in: the Wilson intervals, the 557 and 82 step counts, the speculative-decoding factors, and the P8 and P11.3 answers.

**SMT example: checked with Z3 5.4.1** (2026-11-27).
* `smt/entailment.smt2` gives `unsat`, then `sat` with a model, then `sat`, exactly as its comments predict.
* The counterexample Z3 finds for `TLS ⊭ TLS_JWT` is a single payment request that uses mTLS and has no JWT.
* The solution to exercise B10 was also run: the residual check returns `unsat`.
* Z3 came from the official `z3-solver` package on PyPI (`python -m pip install z3-solver`). That package puts `z3.exe` in Python's `bin` folder, which isn't on `PATH` here. Run it by full path, or add that folder to `PATH`:

```powershell
& "$env:USERPROFILE\.pyenv\pyenv-win\versions\3.11.9\bin\z3.exe" smt\entailment.smt2
```

**Not checked:**
* The Mathlib-style statements in exercise A11 are illustrative pseudo-Lean and aren't compiled.
* The B9 answer was checked by a brute-force script, not in Lean.
* The graduate pen-and-paper solutions (P1–P12) are written proofs and are not machine-checked. Their numerical answers were checked by script.
* `smt/eg_build.py` and `smt/cores.smt2` were run with Z3 5.4.1, and their recorded outputs match.
