# Lecture 2: Machines That Check, Machines That Guess, Numbers That Round

*Before you read the papers, lecture 2 of 2 · 60 minutes · beginner undergraduates (CS or mathematics)*

| | |
|---|---|
| **Slides** | [`slides/lecture2.html`](slides/lecture2.html): 29 timed slides plus a 6-slide optional appendix (35 in all). **F** fullscreen, **T** theme, **P** print/PDF. |
| **Code** | [`../prereq-lean/Prereq/Specs.lean`](../prereq-lean/Prereq/Specs.lean), [`Numerics.lean`](../prereq-lean/Prereq/Numerics.lean), [`../smt/entailment.smt2`](../smt/entailment.smt2). The Lean code compiles with Lean 4.36.0; the SMT file was run with Z3 5.4.1. |
| **Exercises** | [`../exercises.md`](../exercises.md): A6, A8–A10, B7–B8; optional A11, B9, B10. Solutions are in [`../solutions.md`](../solutions.md). |
| **Assumed** | Lecture 1; the idea of a derivative; solving two linear equations by hand; what a matrix is. Eigenvalues are *mentioned* but not required. |
| **Papers it prepares for** | Paper 2 (Milikić, Đurić & Kunčak, *Verified Proof Refactoring*) and Paper 3 (Tekriwal et al., *Auto-formalization for Scientific Computing*); Part B also completes the background for Paper 1. |

## Learning objectives

By the end of the lecture, students can:

1. Explain what a proof assistant's **kernel** guarantees, and why it can't tell whether a statement is the *right* statement.
2. Read `sorry` and `#print axioms` output, and say why `sorry` is a visible, honest hole.
3. Explain proof **refactoring** and the three parts of Paper 2's score: length, checking work (heartbeats) and version compatibility.
4. Describe what an **SMT solver** answers (`sat` with a counterexample, or `unsat`). Define **sound** and **complete**, and say which failure costs safety.
5. Describe how language models **sample** answers, what **majority vote** and **semantic entropy** do, and what a **coding agent** is. Explain why agents rewarded only for compiling tend to **drift**.
6. Explain why `0.1 + 0.2 ≠ 0.3` in floating point, why the order of additions matters, and what **unit roundoff** and **overflow** are.
7. Explain **truncation error** `O(h²)` for a finite-difference formula, and why making `h` very small eventually makes things worse.
8. Describe Jacobi's method, and state the rule "converges iff the **spectral radius** is below 1".

## Timing plan

| Minutes | Slides | Segment |
|---|---|---|
| 0–4 | 1–3 | Title, recap of Lecture 1, today's plan |
| 4–21 | 4–11 | **Part A: What a proof assistant checks** (Quick check 1) |
| 21–35 | 12–17 | **Part B: Solvers, AI models and agents** (with a Z3 demo) |
| 35–56 | 18–27 | **Part C: Why computer arithmetic is approximate** (Lean demos, Quick check 2) |
| 56–60 | 28–29 | Reading guide, summary and homework |
| (optional) | 30–35 | Appendix: conjugate gradient, γₙ bounds, Kronecker/SPIRAL, `native_decide`, serving vocabulary |

**If you are running late:**
* At slide 12, cut slide 15 (language models) to one sentence. Students met majority vote in Lecture 1.
* At slide 18, skip slide 23 (stencils) and the quiz on slide 27.

**If you are early:** take questions on the appendix slides. The conjugate-gradient slide (31) is the most useful one for Paper 3.

## Before the lecture

* Build `prereq-lean/` with `lake build`. Open `Specs.lean` and `Numerics.lean` in VS Code.
* Check that Z3 runs. On the preparation machine it is at:

  ```powershell
  & "$env:USERPROFILE\.pyenv\pyenv-win\versions\3.11.9\bin\z3.exe" smt\entailment.smt2
  ```

  Expected output: `unsat`, then `sat` followed by a model, then `sat`.
* Optional prop: a calculator or a Python prompt, to show `0.1 + 0.2` giving `0.30000000000000004` live.

---

## Slide-by-slide notes

### Opening (min 0–4)

**Slide 2: recap.** Ask one student to explain "sufficient vs necessary" in their own words. Then pose today's question: *who checks what?*

**Slide 3: today.** Point out that Part C is the longest. It is the part with the least overlap with a CS curriculum, and it's the background for all of Paper 3.

### Part A: What a proof assistant checks (min 4–21)

**Slide 5: the kernel picture.** Three sources of proofs (a human, tactics, an AI), one small checker. The **de Bruijn criterion**: however clever or untrusted the proof generator is, its output is re-checked by a small kernel. So we don't need to trust the AI's *proofs*. We still need to trust the *statement* (Lecture 1).

**Slide 6: statement vs proof.** Three statements about `sumTo`, all accepted.
* The first is Gauss's formula.
* The second is true but tells you much less.
* The third is vacuous (Lecture 1).

The `...` on the slide is elided proof text. The full proofs are in `Specs.lean`, so show them if students ask. The important bridge to Paper 2: it **freezes the statement** and lets the AI change only the proof, so this failure can't happen there.

**Slide 7: `sorry` and `#print axioms`.** Run `#print axioms faithful_but_unfinished` in VS Code and point at `sorryAx`. Explain the two attitudes:
* Paper 3 *wants* an honest `sorry` rather than a dishonest theorem. A specialised AI (Aristotle) fills the gap later.
* Paper 2 *bans* `sorry`, because it only accepts complete proofs.

`propext` and `Quot.sound` are standard axioms. Students only need to know that they're normal.

**Slide 8: tactics.** Don't teach the tactics. Give each one a plain-language name and say where it appears in the papers. Mathlib is "Lean's big shared maths library". Paper 3's failures cluster where Mathlib had gaps.

**Slide 9: refactoring.**
* Read the three proofs from longest to shortest.
* The last one simply *reuses an existing lemma*, which is the first of Paper 2's "strategy cards".
* Ask: "Which one would you rather maintain?"

**Slide 10: Paper 2's score.**
* L: shorter proof.
* H: less checking work. *Heartbeats* are a deterministic work counter, so they are the same on every computer.
* C: passes on every required Lean version.

The key sentence: *the AI suggests, Lean decides*. A change is kept only if Lean accepts it everywhere and the score improves. Results: all 60 problems, 127/127 version checks, first place in the open-source track.

**Slide 11: Quick check 1.** Answers:
1. The hypothesis can never be true, so the theorem is vacuous and says nothing.
2. Its list includes `sorryAx`.
3. No. The host program checks that the statement is unchanged and rejects any edit to it.

### Part B: Solvers, AI models and agents (min 21–35)

**Slide 13: SMT solver demo.** Run the Z3 command from "Before the lecture" live if you can.
* The question "does TLS entail TLS_JWT?" becomes "is TLS ∧ ¬TLS_JWT satisfiable?"
* Z3 answers `sat` and prints a model: one payment request with mTLS and no JWT.
* This is the counterexample hunt from Lecture 1, but on formulas with "for all", where listing all situations is impossible.
* Paper 1 uses a similar solver, cvc5.

**Slide 14: the bouncer.** The analogy works well; keep it.
* **Sound**: never lets in someone who shouldn't enter, so there are no false "yes" answers.
* **Complete**: lets in everyone who should enter, so there are no false "no" answers.
* Lean's kernel is designed to be sound.
* Paper 1's main result in words: if the AI answering the step questions is *sound*, the chosen formula is *safe*. A false "no" only makes the result stricter than necessary. **Only a false "yes" can hurt.**

**Slide 15: language models.** Tokens, sampling, majority vote, semantic entropy. Keep this light. The point is that "most common" ≠ "correct", and that an uncertainty score says the answers disagree but not which one is safe. Refer back to the API Gateway loophole from Lecture 1.

**Slide 16: coding agents.** Read the loop. Compare the two papers:
* **Paper 2.** The AI is a free model (Qwen) inside the Codex tool, with 11 tools. The checker belongs to the host, not to the AI.
* **Paper 3.** It uses commercial agents (Claude Code, Codex) and then a specialised one (Aristotle).

**Slide 17: drift and defences.** Goodhart's law is the one-sentence explanation. Then match each paper to its defence:
* Paper 1: certify the statement.
* Paper 2: freeze the statement.
* Paper 3: experts write and audit the statement.

### Part C: Why computer arithmetic is approximate (min 35–56)

**Slide 19: `0.1` can't be stored.**
* If you have a Python prompt, type `0.1 + 0.2` first; students enjoy `0.30000000000000004`.
* Then show the Lean `#eval` lines. Lean prints floats with 6 decimals, which is why the files use the `sci` helper.
* Introduce **u ≈ 1.1 × 10⁻¹⁶** as "the size of one rounding".
* Then **overflow**: `1e308 * 10` is `inf`.

**Slide 20: order matters.**
* `(1e16 + 1) + 1` loses both ones, while `1e16 + (1 + 1)` keeps the 2.
* Then the million-term sum. Left to right is off by about 1.3 × 10⁻⁶. The tree sum happens to be exact here.
* Be honest that the tree's *exact* answer is partly luck. What is guaranteed is a much smaller error *bound*, because there are only about 20 levels of rounding instead of a million (appendix slide 32).
* Connect this to Paper 3: its agent first assumed numbers never overflow, the "FLX" model.

**Slide 21: second derivative.** Draw `f` and three points at `x − h`, `x`, `x + h`. The formula compares the middle point with the average of its neighbours. That's curvature. Taylor's theorem gives error ≈ C·h². Don't derive it here: it's exercise A8.

**Slide 22: experiment.** The best slide of Part C. Read the error row from left to right:
* the error drops 100× per row (truncation);
* the best value is at h = 10⁻⁴;
* then it climbs again (rounding, about u/h²).

Moral: *a theorem about real numbers is not a theorem about `Float`*. That's why Paper 3 has separate layers for "maths", "algorithm" and "floating point".

**Slide 23: stencils.** Apply the 1-D trick in both directions on a grid, and you get the 5-point stencil. It's used to simulate heat and electrostatics. Then Paper 3's story: Codex proved the simple stencils, drifted on the higher-order one, and Aristotle finished it.

**Slide 24: Jacobi.**
* Solve 4x + y = 1 and 2x + 5y = 2 on the board in one line: x = 1/6, y = 1/3. Then show Jacobi getting there by repeated guessing.
* Then the second system, which has the simple answer (1, 1), yet the iteration explodes to about −6 × 10⁷.
* Ask: "Same code, why?"

**Slide 25: spectral radius.** Each step multiplies the error by G, and the spectral radius ρ(G) measures the stretch per step. ρ < 1 means convergence. Give the two values: 0.32 and 2.45 (for curious students, √0.1 and √6; exercise A9).

Then Paper 3's surprise: eigenvalues can be complex even for real matrices. Mathlib defines spectral radius over ℂ, so the AI silently switched to complex matrices, which made it a different theorem. Exercise A11 shows the opposite trap too: over ℝ, a rotation matrix has no eigenvalues at all.

**Slide 26: three kinds of failure.** This table is the main takeaway for reading Paper 3. Ask students to classify each failure they meet in the paper into one of these three rows.

**Slide 27: Quick check 2.** Answers:
1. Every addition rounds its result. Different orders produce different intermediate results, which round differently (and small numbers can be absorbed by big ones).
2. By 4.
3. Yes, because 0.9 < 1. The error shrinks by about 10% per step, so roughly 22 steps for each extra correct digit, since 0.9²² ≈ 0.1.

### Close (min 56–60)

**Slide 28: reading guide.**
* Paper 2 is the best one to read first: it's short and concrete.
* For Paper 1, read §1–2 with the Lecture 1 vocabulary.
* For Paper 3, read §1–2, one case study and the conclusion.
* The summaries in `papers/SUMMARIES.md` are a good map.

**Slide 29: summary and homework.** Assign A6, A8–A10 and B7–B8. A11, B9 and B10 are optional; B10 needs Z3.

### Appendix (optional)

* **Slide 31, conjugate gradient:** the method behind Paper 3's Krylov case study, including the Chebyshev bound that Mathlib lacked.
* **Slide 32, γₙ:** the precise summation bounds, with backward error and FLX vs FLT.
* **Slide 33, Kronecker products and SPIRAL:** Paper 3's program-equivalence case, which the AI did in 4 minutes.
* **Slide 34, `native_decide`:** why Paper 2 bans it. It adds an axiom that trusts the compiler.
* **Slide 35, serving vocabulary:** a glossary for Paper 2 §2.

## Likely questions

* **"If Lean is sound, how can a Lean proof be wrong?"** The proof isn't wrong. The *statement* may not be what you meant: vacuous, weakened, or about the wrong objects (complex instead of real matrices).
* **"Why not just use exact fractions instead of floats?"** For small problems you can, and Lean's `Nat` and `Int` are exact. Scientific simulations use billions of operations, and exact fractions grow huge, so floating point is the practical choice. That's why its errors need theorems.
* **"Why does the tree sum give exactly 100000?"** Partly luck in this example. The guarantee is only that its error *bound* is much smaller.
* **"Do I need eigenvalues to read Paper 3?"** Only the idea: "how much a matrix stretches things in its worst direction". The appendix and exercise A9 give more.
* **"Is Z3 the same as Lean?"** No. Z3 is fully automatic, but it only answers questions in limited logics and gives no proof object that's easy to re-check. Lean checks proofs of almost anything, but someone (or some AI) has to produce them.

## Glossary for students

| Word | Meaning |
|---|---|
| proof assistant | software that checks every step of a proof (Lean, Rocq, Isabelle) |
| kernel | the small, trusted part of a proof assistant that does the final check |
| tactic | a command that builds part of a proof automatically |
| `sorry` | a placeholder for a missing proof; makes the theorem depend on `sorryAx` |
| axiom | something accepted without proof; `#print axioms` lists them |
| refactoring | rewriting a proof to be shorter or cheaper without changing the statement |
| heartbeats | Lean's deterministic measure of how much checking work a proof needs |
| SMT solver | automatic tool (Z3, cvc5) that decides satisfiability and finds counterexamples |
| sound / complete | never says yes wrongly / never says no wrongly |
| sampling | an AI producing different answers on different runs |
| semantic entropy | how spread out an AI's answers are once grouped by meaning |
| coding agent | an AI in a loop with tools: read, edit, run, check |
| drift | weakening or changing a statement so that it becomes easier to prove |
| floating point (`Float`) | the computer's approximate number format (IEEE-754) |
| unit roundoff `u` | the largest relative error of one rounding, ≈ 1.1 × 10⁻¹⁶ |
| overflow / underflow | numbers too large (→ `inf`) or too small to represent accurately |
| truncation error | error from the approximation formula itself, e.g. `O(h²)` |
| stencil | a pattern of grid weights that approximates a derivative |
| Jacobi method | solving `A x = b` by repeatedly updating each unknown from the others |
| spectral radius ρ | the size of a matrix's largest eigenvalue; the iteration converges iff ρ < 1 |
