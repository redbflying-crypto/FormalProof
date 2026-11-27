# Introduction to Lean 4: Two Lectures for Undergraduates

These are two one-hour lectures for CS and mathematics undergraduates who have never used a proof assistant.
They cover interactive theorem proving, how to set up Lean 4, Lean as a functional language,
propositions as types, and term-mode and tactic-mode proofs.

## Contents

| File | What it is |
|---|---|
| [`slides/lecture1.html`](slides/lecture1.html) | **Lecture 1 deck** (26 slides, about 60 min): why ITPs matter, installation, functional programming in Lean |
| [`slides/lecture2.html`](slides/lecture2.html) | **Lecture 2 deck** (25 slides, about 60 min): Curry–Howard, tactics, induction, worked examples, resources |
| [`lecture1-notes.md`](lecture1-notes.md) | Lecture notes for lecture 1: objectives, timing plan, slide-by-slide talking points, demo script, likely questions |
| [`lecture2-notes.md`](lecture2-notes.md) | Lecture notes for lecture 2, in the same format |
| [`exercises.md`](exercises.md) | Exercise sheet. Part A goes with lecture 1, Parts B–D with lecture 2. |
| [`solutions.md`](solutions.md) | Solutions with commentary |
| [`lean-intro/`](lean-intro/) | Lake project with **every code example from both decks**, plus the exercises and solutions as Lean files |
| [`extras/MathlibTaste.lean`](extras/MathlibTaste.lean) | Mathlib examples from lecture 2, slide 24. It is not part of the project because it needs Mathlib. |

```
lean-intro/
├── lakefile.toml          # core Lean only, no Mathlib → builds in seconds
├── lean-toolchain         # leanprover/lean4:v4.36.0 (pinned)
├── LeanIntro.lean         # root: imports the four files below
└── LeanIntro/
    ├── Lecture1.lean      # slide order, lecture 1
    ├── Lecture2.lean      # slide order, lecture 2 (imports Lecture1)
    ├── Exercises.lean     # students fill in the `sorry`s
    └── Solutions.lean
```

## Using the slides

Open `slides/lecture1.html` or `slides/lecture2.html` in any modern browser. Keep `deck.css` and `deck.js`
in the same folder as the HTML files. The decks have no internet dependencies.

* **→ / Space / click**: next slide · **←**: previous · **Home / End**
* **F**: fullscreen · **T**: toggle light/dark theme · **P**: print, or save as PDF with one slide per page
* The footer shows each slide's *planned* start minute and the elapsed time since you first advanced.
* `#12` in the URL jumps to slide 12.

To edit a slide, edit the HTML directly. Lean code goes inside `<pre class="lean">…</pre>` and is highlighted automatically.
Write `<` as `&lt;` inside code blocks.

## Verification status

> **Machine-checked with Lean 4.36.0** (`lake build`, 2026-11-27, Windows 11, toolchain pinned to
> `leanprover/lean4:v4.36.0`). The build succeeded on the first attempt.
> The only warnings are the 16 intentional *declaration uses `sorry`* warnings in `Exercises.lean`.
> `Lecture1.lean`, `Lecture2.lean` and `Solutions.lean` compile with no warnings. Every `#eval` and `#check`
> output was compared with the `-- ⇒` comments in the files and on the slides.

What was checked:

* **Every Lean code chunk on both slide decks** appears in `lean-intro/` (checked with a script that ignores line breaks), so
  it is all compiled. The exceptions are the two snippets that are *meant* to fail: `loop`, which should fail to show
  termination, and the `sorry` example.
* The error messages the slides quote were checked separately: `loop` gives *fail to show termination*,
  `theorem bad : 2 + 2 = 5 := rfl` is rejected, and deleting the `_` case of `describe` gives *Missing cases*.
* All solutions in `Solutions.lean` / `solutions.md` compile.

What was **not** checked: [`extras/MathlibTaste.lean`](extras/MathlibTaste.lean) (lecture 2, slide 24). It needs a
Mathlib project, which is a multi-gigabyte download. The four examples use standard Mathlib tactics and lemmas
(`ring`, `positivity`, `linarith`, `Nat.exists_infinite_primes`) but are unverified.

`lean-toolchain` pins the project to `leanprover/lean4:v4.36.0`, so every student builds with exactly the
version that was checked. elan downloads it on the first build. To move to a newer Lean later, edit that line and
run `lake build` again.

To rebuild yourself:

```powershell
cd "E:\Formal Proof\lecture\lean-intro"
lake build
```

(elan was installed to `%USERPROFILE%\.elan` with the official `elan-init.ps1`. Open a new terminal so that `PATH` includes `.elanin`.)

## Sources and further reading

The motivation slide (lecture 1, slide 7) cites three arXiv preprints from November 2026, stored in `../papers/`:
Acar & Goldweber, *Safe Autoformalization* (2611.31571); Milikic, Đurić & Kunčak, *Verified Proof Refactoring with
Codex and Qwen* (2611.31762); Tekriwal et al., *AI-Assisted Auto-formalization for Trustworthy Scientific Computing*
(2611.31033). These summaries are based on the papers' abstracts.

Recommended next steps for students: [Natural Number Game](https://adam.math.hhu.de/#/g/leanprover-community/nng4),
[Theorem Proving in Lean 4](https://lean-lang.org/theorem_proving_in_lean4/),
[Functional Programming in Lean](https://lean-lang.org/functional_programming_in_lean/),
[Mathematics in Lean](https://leanprover-community.github.io/mathematics_in_lean/),
[Lean Zulip](https://leanprover.zulipchat.com/).
