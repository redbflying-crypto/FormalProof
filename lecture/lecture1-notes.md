# Lecture 1: Programs You Can Trust (Lean as a Programming Language)

*Introduction to Lean 4, lecture 1 of 2 · 60 minutes · undergraduates in CS and mathematics*

| | |
|---|---|
| **Slides** | [`slides/lecture1.html`](slides/lecture1.html), 26 slides. Open it in a browser and press **F** for fullscreen and **P** to print or save as PDF. |
| **Code** | [`lean-intro/LeanIntro/Lecture1.lean`](lean-intro/LeanIntro/Lecture1.lean), with every example from the slides in slide order |
| **Exercises** | Part A of [`exercises.md`](exercises.md) |
| **Prerequisites** | Some programming. Functional programming helps but isn't needed. No logic beyond a first proofs course. |

## Learning objectives

By the end of the lecture students should be able to:

1. Explain what an interactive theorem prover does, what the trusted kernel is, and what it does *not* guarantee (that the statement is right).
2. Give two or three examples of what formal verification has achieved in mathematics, software and AI.
3. Install Lean 4 with `elan`, create a project with `lake`, and use the VS Code infoview.
4. Write and evaluate simple Lean functions with `def`, `#eval`, `#check`, pattern matching and structural recursion.
5. Define their own `structure` and `inductive` types, including recursive ones (`Tree`, `MyNat`).

## Timing plan

| Time (min) | Slides | Segment |
|---|---|---|
| 0–3 | 1–2 | Title and roadmap of both lectures |
| 3–15 | 3–8 | **Part I: Why interactive theorem proving?** |
| 15–22 | 9–12 | **Part II: Setting up Lean** (with a live demo) |
| 22–56 | 13–25 | **Part III: Lean as a functional language** (live coding) |
| 56–60 | 26 | Summary, homework, questions |

The footer of each slide shows the *planned* start minute and the time elapsed since you first pressed a key. If you're running more than 5 minutes behind at slide 13, skip slide 17 (types are values) and summarise it in one sentence. Lecture 2 brings it back.

## Before the lecture

* Install Lean on the lecture machine and run `lake build` in `lean-intro/` once, so the first `#eval` in the demo isn't slowed down by a cold start.
* Open `Lecture1.lean` in VS Code next to the slides, and turn up the font size (`Ctrl+=`) a few times.
* Have <https://live.lean-lang.org/> open in a browser tab as a fallback if the local install misbehaves.
* Optional: send students the install instructions (slide 10) a few days ahead.

---

## Part I: Why interactive theorem proving? (min 3–15)

**Slide 4: What is an ITP?** The key message is *you propose, the machine checks*. Contrast an ITP with

* **automatic theorem provers or SAT/SMT solvers**: push-button, but limited in what they can express or prove;
* **testing**: checks finitely many cases, and is the way most students currently gain confidence in code.

Spend a minute on the **de Bruijn criterion**: however clever the automation (or an AI) is, its output is a proof term that a small kernel re-checks. Then the **caveat**: a proof of the wrong statement is worthless. That leads into slide 7.

*Good question to ask the room:* "Have you ever read a proof that said 'clearly' when it wasn't clear?"

**Slide 5: Milestones.** Don't read the table out. Pick two:

* *Kepler / Flyspeck*. Hales's proof was too long for referees to be fully certain, so he spent about a decade formalising it.
* *Liquid Tensor Experiment*. Peter Scholze, a Fields medallist, wasn't sure his own proof was correct. Lean users checked the crucial part within about six months, and finished the whole project in 2022.

For CS students, mention **CompCert** and **seL4**: testing found bugs in other compilers that a verified compiler like CompCert is designed to rule out. (Csmith, Yang et al. 2011, is a good pointer for students who want to follow up.)

**Slide 6: Why it matters.** There are three audiences: mathematicians, software engineers and AI researchers. Point out the qualifier *with respect to a spec*. Verification moves the risk into the specification, it doesn't remove it.

**Slide 7: AI-assisted formalisation.** Three arXiv preprints from Nov 2026 are in `papers/`. Use them as evidence that this is an active research area, not as content to teach:

* *Acar & Goldweber (AWS)*: the hard problem in autoformalisation is whether the formula actually means what the natural-language statement intended. They don't use majority voting. Instead they bracket the intent between a *sufficient* formula, which is safe to enforce, and a *necessary* formula, which is safe to rely on.
* *Milikic, Đurić & Kunčak (EPFL)*: an LLM agent rewrites Lean 4 proofs to be shorter and faster to check. A rewrite is kept **only if Lean accepts it** on every required Lean version. This is the "Lean as an incorruptible referee" pattern.
* *Tekriwal et al. (ORNL, LLNL, CMU, Michigan, …)*: case studies on scientific-computing code. In applied maths the source text often describes a *procedure* rather than a theorem. The paper gives a taxonomy of where AI agents fail and what expert feedback fixes it.

The **takeaway** is that AI is making formal proofs cheaper to produce, which makes it *more* important that people can read and write formal statements.

**Slide 8: Lean 4 at a glance.** Lean is both a programming language and a prover. Show the three lines and tell students that by the end of Lecture 2 they'll understand all three.

## Part II: Setting up Lean (min 15–22)

**Slide 10: Installing.** The VS Code extension route is the most reliable for beginners. It installs `elan`, and `elan` then fetches the Lean version a project asks for. Explain the three tools with the Rust analogy: `elan` ≈ `rustup`, `lake` ≈ `cargo`.

*Windows pitfall:* in Windows PowerShell 5.1, `curl` is an alias for `Invoke-WebRequest`, so the official one-liner needs `curl.exe`, as written on the slide. After installing, students must open a **new** terminal so that `PATH` picks up `~/.elan/bin`.

**Slide 11: Projects.** The `lean-toolchain` file pins the Lean version for the project, and elan reads it automatically. For Mathlib, stress `lake exe cache get`: without it, students will spend hours compiling Mathlib and decide that Lean is broken.

**Slide 12: The editor.** **Live demo (about 3 minutes):**

1. Open `Lecture1.lean`.
2. Put the cursor on `#eval 2 + 3` and show the infoview.
3. Hover over `double` to show its type, and `Ctrl+click` `List.range` to jump into the library source.
4. Type `\to` and a space to show the unicode input.
5. Introduce an error (e.g. `#eval double "x"`) and show the red underline and the message.

## Part III: Lean as a functional programming language (min 22–56)

Live-code from here on where possible: type the examples rather than just showing slides. Every snippet is in `Lecture1.lean`.

**Slide 14: `#eval` / `#check`.** Read `e : T` as "e has type T" and use that phrase from now on. Mention that numerals default to `Nat` unless annotated.

**Slide 15: `Nat` subtraction.** Students remember this slide. Use it to introduce **totality**: every Lean function is defined everywhere. That is what lets Lean treat functions as mathematical objects, and it comes back in Lecture 2. (`Int` and `Rat` behave as expected. Mathlib's `Real` division also has `x / 0 = 0`.)

**Slide 16: Functions.** Cover juxtaposition (`f x`, not `f(x)`), **currying**, and partial application `add3 1`. `(· * 10)` is shorthand, and `·` is typed `\cdot`.

**Slide 17: Types are values.** Keep this short: say `Type : Type 1`, mention Russell's paradox in one sentence, and flag `Prop` as next lecture's protagonist. If anyone asks about dependent types, the example is `Vector α n`: the type mentions a number.

**Slide 18: Pattern matching.** Demo: delete the `_` case in `describe` to show the "missing cases" error. Patterns `0` and `n + 1` reflect how `Nat` is built (`zero`/`succ`), and slide 25 makes that explicit.

**Slide 19: Recursion and termination.** Demo: uncomment `loop` in the file to show the error. Explain *why* Lean needs termination: a non-terminating definition `loop n := loop n + 1` would "prove" `0 = 1`. Lean accepts structural recursion automatically. Other recursion needs `termination_by` (not covered here), and `partial def` opts out of termination checking at the price of not being able to prove anything about the function.

**Slide 20: Polymorphism.** `{α : Type}` is an implicit argument. We define our own `myLength`, `myReverse` and `myMap` *on purpose*: Lecture 2 proves `myReverse (myReverse xs) = xs`.

*Common confusion:* `myReverse xs ++ [x]` is `(myReverse xs) ++ [x]`, because function application binds tighter than any operator.

**Slide 21: `Option`.** This is the totality story again: instead of `head []` crashing, the type says the result may be missing. Compare with `null` in Java or C.

**Slide 22: Structures.** Cover anonymous constructor notation, dot notation through the `Point.` namespace, and `deriving Repr`. Students coming from OOP will see `p1.add q` as a method call. It's just namespacing.

**Slide 23: Enumerations.** `inductive` with nullary constructors. Point out that `Bool` is defined exactly this way in Lean's core library. `Ctrl+click` `Bool` to show it.

**Slide 24: Trees.** These are the first *recursive* inductive type: `Tree.size` and `Tree.mirror`. Ask the room: "is `t.mirror.size = t.size` for every tree? How would you convince me?" The answer is induction, in Lecture 2 (exercise D4).

**Slide 25: `MyNat`.** This is the most important slide for Lecture 2. Make sure everyone sees that

* `add` recurses on the **second** argument, so `n + zero = n` and `n + succ m = succ (n + m)` hold *by definition*;
* `zero + n = n` therefore does **not** hold by definition. It needs a proof, and that's the first thing we prove next time.

`instance : Add MyNat` is a one-line preview of type classes. Don't go further.

## Wrap-up (min 56–60)

Go over the summary and assign the homework: install Lean, build `lean-intro`, and do Part A. Recommend world 1 of the Natural Number Game.

---

## Likely questions

* **"Is Lean better than Coq/Rocq or Isabelle?"** They're different trade-offs. Lean has the largest unified maths library (Mathlib), a fast-moving community, and is the most common target of current AI-for-maths work. Isabelle has very strong automation (Sledgehammer). Coq/Rocq has the longest track record in verified software.
* **"If AI can write proofs, why learn this?"** Someone still has to write and check the *statements* (slide 7). AI output also has to be read, debugged and maintained.
* **"Is the kernel itself verified?"** Not fully. It is small, there are independent re-implementations (external checkers), and the type theory is well studied. That's far smaller than the trust you'd otherwise place in a long paper proof.
* **"Why does `2 - 5 = 0`?"** Totality (slide 15). If you want negatives, use `Int`.
* **"Can Lean run real programs?"** Yes. Lean 4 compiles to C, and Lean itself, Lake and the VS Code server are written in Lean. *Functional Programming in Lean* covers `IO`.

## Board work (optional)

Draw the "pipeline" for slide 4:
`statement (human or AI) → proof (human, tactics or AI) → proof term → kernel → ✓`
and circle the first arrow: "this is where the trust problem moves."
