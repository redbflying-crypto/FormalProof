# Graduate Lecture 2: Trust, Search and Finite Precision

*Kernels, solvers, agents, and the numerical analysis behind scientific formalization · lecture 2 of 2 · 90 minutes · first-year graduate students*

| | |
|---|---|
| **Slides** | [`slides/lecture2.html`](slides/lecture2.html): 29 timed slides plus 3 appendix slides (32 in all). **F** fullscreen, **T** theme, **P** print/PDF. |
| **Lean** | [`Graduate/Trust.lean`](../prereq-lean/Prereq/Graduate/Trust.lean) (definitional equality, axioms, statement checks, Kronecker indices), [`Unsound/NativeDecide.lean`](../prereq-lean/Unsound/NativeDecide.lean) (the `native_decide` exploit, in its own library) and [`Graduate/NumericsG.lean`](../prereq-lean/Prereq/Graduate/NumericsG.lean) (FLT vs FLX, summation bounds, optimal step, Jacobi/Gauss–Seidel, CG). |
| **SMT** | [`smt/cores.smt2`](../smt/cores.smt2): an unsat-core example. Run `z3 cores.smt2`. |
| **Problems** | [`problems.md`](problems.md): P7–P12 and L6 after this lecture. Solutions in [`solutions.md`](solutions.md). |
| **Assumed** | Lecture 1; basic numerical linear algebra (norms, eigenvalues, SPD matrices); Taylor's theorem; awareness of IEEE floating point. |
| **Papers** | Paper 2: Milikić, Đurić & Kunčak, *Verified Proof Refactoring with Codex and Qwen* (arXiv 2611.31762). Paper 3: Tekriwal et al., *AI-Assisted Auto-formalization for Trustworthy Scientific Computing* (arXiv 2611.31033). |

## Learning objectives

By the end, students can:

1. List the components of a Lean theorem's trusted base and audit them mechanically (`#print axioms`, statement comparison).
2. Explain definitional equality and proof irrelevance, and why refactoring under a fixed statement cannot change meaning.
3. Explain why each of Paper 2's bans is necessary, and demonstrate the `native_decide` hole.
4. Analyse Paper 2's search as monotone, anytime optimisation with a perfect verifier, and contrast it with Paper 1's imperfect oracle.
5. Describe CDCL, DPLL(T), Nelson–Oppen and quantifier instantiation well enough to say what a solver answer certifies.
6. State the floating-point standard model with its hypotheses, distinguish FLX from FLT, and derive summation bounds.
7. Derive the optimal finite-difference step; state the spectral-radius criterion, Ostrowski–Reich, and the CG convergence bound. For each, say which hypothesis a faithful formal statement must contain.

## Timing plan

| Minutes | Slides | Segment |
|---|---|---|
| 0–3 | 1–2 | Title; who is trusted, for what |
| 3–23 | 3–9 | **Part I: What the kernel certifies** (Lean demos on slides 5–7, 9) |
| 23–36 | 10–13 | **Part II: Proof refactoring as verified search** |
| 36–48 | 14–17 | **Part III: Decision procedures and LLM oracles** (Z3 demo on slide 16) |
| 48–80 | 18–25 | **Part IV: Numerical analysis for formalizers** (Lean demos on 19–23) |
| 80–87 | 26–28 | **Part V: Synthesis** (5-minute discussion on slide 28) |
| 87–90 | 29 | Summary and assignment |
| (optional) | 30–32 | Appendix: Higham's lemma, heartbeats and versions, references |

**60-minute version:**
* Part I: drop slide 5 (definitional equality) and merge slides 6–7.
* Part II: slide 11 only.
* Part III: slides 15 and 17, and skip the cores demo.
* Part IV: keep slides 19, 20, 22 and 25, and cover 21, 23 and 24 in one sentence each.
* Part V: slide 27 only.

**If you are running late**, cut in this order: slide 13 (serving arithmetic), slide 24 (Kronecker), the discussion on slide 28, slide 16 (cores).

## Before the lecture

* `lake build` in `prereq-lean/`. Open `Trust.lean`, `NumericsG.lean` and `Unsound/NativeDecide.lean`. The `#eval`s in `NumericsG.lean` take about a second each, so the infoview fills quickly.
* Check that `z3` runs. It is installed by `pip install z3-solver`; on this machine it is at `…\pyenv-win\versions\3.11.9\bin\z3.exe` and is not on PATH.
* Prepare a board for:
  * the trusted-base list (slide 4);
  * the speculative-decoding formula (slide 13);
  * the E(h) derivation (slide 21);
  * the eigenvector argument (slide 22).

---

## Slide-by-slide notes

### Opening (min 0–3)

**Slide 2: the trust table.** This is the lecture's spine. Leave it visible on a second screen if you have one. Each row answers "who proposes, who disposes, what is left to trust?" Point at Paper 3's last cell: the statement itself. That is what the numerical part of the lecture is about.

### Part I: What the kernel certifies (min 3–23)

**Slide 4: architecture.** Write the four-item trusted base on the board and keep it.
* Lean's kernel is small but not tiny: it includes inductive types, quotients and nested and mutual inductives.
* External checkers exist precisely to reduce reliance on any one implementation.
* Say explicitly: tactics can be arbitrarily buggy without compromising soundness. They only produce terms.

**Slide 5: definitional equality.** Run the three `rfl` examples, then try `example : (fun x : Nat => 0 + x) = (fun x => x) := rfl` live to show the failure. Then show `zero_add_fun` with `funext`. Connect to heartbeats: elaboration spends its time deciding definitional equalities, so "change representation" (a Paper 2 strategy card) can be a large win.

**Slide 6: the axioms.** Diaconescu is Problem P7.1, so give the idea in one sentence. The point is that `#print axioms` gives you an *exact*, mechanical description of the logical strength a proof uses. Recall `down_sound` and `up_sound` from Lecture 1.

**Slide 7: the `native_decide` exploit (live).** Open `prereq-lean/Unsound/NativeDecide.lean`.
* `one_eq_zero` compiles, `decide` also proves `actuallyOne = 1`, and `oops : False` follows.
* The only trace is the auxiliary axiom in `#print axioms`.
* Point out that the file is a separate Lake library (`Unsound`) that `Prereq` never imports, and that `lake build` still checks it because it is a default target. Never import `Unsound` into anything you care about.

> **Isolation.** Because the demo is in its own library, `import Prereq` stays consistent: nothing in `Prereq` can reach `oops : False`. This is itself a lesson about trusted bases: isolate the untrusted part, and keep the boundary visible.

**Slide 8: the bans table.** Go row by row and ask the room to supply the exploit before revealing it. `debug.skipKernelTC` is a real option in Lean 4.36's sources (`Lean/AddDecl.lean`). Query tactics are not a soundness issue; they are banned because they are slow and version-fragile.

**Slide 9: statement preservation.**
* `type_of%` elaborates a term and returns its type; `rfl` then compares the two types *definitionally* in the kernel.
* Problem L6 (proof irrelevance) is the conceptual reason refactoring is meaning-preserving.
* The second bullet matters for security: the comparison must happen in a host-controlled environment, otherwise a local instance or notation in the agent's file can change what the "same" text elaborates to.

### Part II: Proof refactoring as verified search (min 23–36)

**Slide 11: the objective.**
* Work through Problem P8's numbers aloud if time permits: reference 33.33, candidate A 46.67, candidate B 65.00.
* Candidate A shows that L can buy a *worse* H. This is the Goodhart point.
* The acceptance rule ("all versions and +0.02") makes the incumbent monotone. Being anytime is the property that matters for a fixed compute budget.

**Slide 12: contrast with Paper 1.** This is the conceptual bridge between the two papers. With a perfect verifier, generator reliability doesn't matter for safety, only for efficiency, so pass@k thinking applies. With an imperfect verifier (Paper 1), errors in the acceptance step are what you must control.

**Slide 13: serving arithmetic (board).** Derive the expected tokens per target pass:

  E = Σ_{i=0}^{γ} αⁱ = (1 − α^{γ+1})/(1 − α).

With γ = 1 and α = 0.5 this gives 1.5. Sanity-check the budget: 883 tok/s × 48 h ≈ 1.5 × 10⁸ tokens. The A100 point (no FP8 tensor cores, so FP8 saves memory, not FLOPs) is the kind of systems detail students often get wrong.

### Part III: Decision procedures and LLM oracles (min 36–48)

**Slide 15: inside a solver.** Aim for vocabulary, not algorithms.
* The key sentence is that `unsat` is a claim, not a certificate, unless the solver emits a proof.
* cvc5 emits proofs in several formats.
* Paper 1's graph is only as good as the solver's `unsat` answers.

**Slide 16: unsat cores (live).** Run `z3 cores.smt2`. The core is `(a2 a3 goal)`: the allowlist assumption `a1` is irrelevant. Connect to oracle prompts: a core tells an LLM (or a human) which assumptions a judgement actually depends on.

**Slide 17: LLMs.** Recall the measured precision and its interval from Lecture 1. Then make the conceptual link: **specification drift is reward hacking.** An agent optimised for "compiles" will find the cheapest way to compile, and weakening the statement is often the cheapest way.

### Part IV: Numerical analysis for formalizers (min 48–80)

**Slide 19: floating point.**
* State the standard model *with its hypothesis*.
* Show the two `#eval`s: a 10⁻⁵ relative error from a subnormal product, and underflow to 0.
* Then the TorchLean story: Claude's proof was valid in FLX, but the intended theorem is about bounded floats. Ask: "Is the FLX theorem wrong?" No, it is a different theorem. That is drift through the *model*, which a kernel cannot detect.

**Slide 20: summation.**
* Show Higham's lemma (appendix A1 has the proof), and point out that the bounds are backward-error statements.
* Then the table: the observed error is 12% of the worst case and 120× the √n estimate. Ask why. Answer: the √n heuristic assumes independent, mean-zero errors, but adding 0.1 repeatedly produces correlated errors. The lesson for formalizers: *probabilistic* bounds have hypotheses too, and they are harder to state faithfully.
* Kahan's sum is exact here, which is worth a sentence: compensated summation recovers the low-order bits.

**Slide 21: discretization (board).** Derive E(h) = (|f⁗|/12)h² + 4u|f|/h², set the derivative to zero, and get h* = (48u|f|/|f⁗|)^{1/4}.
* Numbers: h* = 2.70 × 10⁻⁴, with measured error 4.85 × 10⁻⁹ against the predicted bound 1.0 × 10⁻⁸.
* The truncation constant is predicted as 0.07013 and measured as 0.07010.
* Then the Mehrstellen box: this is where Codex weakened a 2-D statement to 1-D. Make the point that a faithful statement of a 4th-order compact stencil must carry the corrected right-hand side; omitting it changes the theorem.

**Slide 22: spectral radius (board).** Prove ⇐ with Gelfand (or an adapted norm, P11.1). For ⇒, take an eigenvector with |λ| ≥ 1, which may be complex.
* That is the whole reason for Paper 3's `algebraMap ℝ ℂ` episode: the mathematically correct statement *quantifies over complex eigenvalues of a real matrix*.
* Then Ostrowski–Reich with `Aspd`: Jacobi's residual 7.2 × 10¹⁰ against Gauss–Seidel's 2.9 × 10⁻⁸.
* Problem P11.3 changes 0.8 to 0.4. Ask for a prediction (Jacobi ρ = 0.8, converges).

**Slide 23: CG.** Three facts:
* the Krylov optimality characterisation;
* the Chebyshev bound;
* finite termination.

Then the demo: 5 steps, because b = 1 excites only the 5 symmetric eigenvectors. The Chebyshev bound would demand about 82 and Jacobi about 557. The three lemmas Mathlib lacked are the Chebyshev and spectral pieces of this slide.

**Slide 24: Kronecker indices.** Quick: the lemma is elementary, but it is exactly the representation bridge Codex built. Contrast it with the stencil and floating-point cases: when the theory exists, agents are fast.

**Slide 25: failure modes table.** Read across rows. The pattern to leave students with: **agents do proof engineering well and statement construction badly.** Paper 3's remedy is for experts to write the semantic contracts.

### Part V: Synthesis (min 80–87)

**Slide 27: three ways to make an unreliable generator safe.** This is the single slide to remember from both lectures. Ask students to classify a system they know (a CI pipeline, a code-review bot, a compiler with a verified backend) into one of the three regimes.

**Slide 28: research directions (5-minute discussion).** Pairs choose one direction and sketch a first experiment. Each maps to a mini-project:

| Direction | Mini-project |
|---|---|
| oracle precision | M1 |
| Paper 1 + 3 combination / drift detector | M4 |
| FLT library | M3 |
| version robustness | M5 |
| certified solver use | extension of M2 |

### Close (min 87–90)

**Slide 29.** Assignment: Papers 2 and 3 in full; P7–P12, L6; choose a mini-project. The `Aspd` change is a 2-minute warm-up that checks they can run the code.

### Appendix

* **A1: Higham's lemma.** The ρ = 1 case uses γ_{n−1}(1 + u) + u = nu/(1 − (n−1)u) ≤ γ_n. The ρ = −1 case uses P9's inequality.
* **A2: heartbeats.** A heartbeat counts small allocations in the elaborator. It is deterministic, so it is a fair cost metric. `maxHeartbeats` is in thousands, default 200000.
* **A3.** References.

---

## Likely questions

* **"Is Lean's kernel itself verified?"** Not end to end. Independent re-implementations and `lean4checker` reduce the risk, and the kernel is small and heavily used. The standard answer is the de Bruijn criterion: the kernel is small enough to inspect.
* **"Could Paper 2's agent cheat by changing a definition the statement uses?"** The statement check compares elaborated types in the host's environment, and the host owns the definitions. Changing a definition in the agent's file would not change the host's copy. This is why the trust boundary is drawn at the host.
* **"Why not just use `Float` in Lean proofs?"** Lean's `Float` is an opaque wrapper over hardware doubles with no axiomatised semantics, so you can compute with it but not prove much about it. Formal floating-point work uses a mathematical model of the format, as in Flocq for Rocq, or a Lean library modelling IEEE semantics. Choosing that model (FLX, FLT, …) is part of the statement.
* **"Is the √n rule useless then?"** No. It is accurate for many inputs with genuinely random rounding errors, and Higham and Mary give rigorous probabilistic versions under stated assumptions. The demo shows those assumptions can fail on structured data.
* **"Why did CG need Chebyshev theory if it terminates in n steps anyway?"** Finite termination is exact-arithmetic only and gives no rate. The Chebyshev bound is the *rate* statement that justifies CG as an iterative method on large systems.
