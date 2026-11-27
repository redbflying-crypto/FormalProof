# Before You Read: The Background Behind Three Papers on AI and Formal Proof

*One 90-minute lecture (it splits into two 45-minute halves after Part II) · undergraduates in CS and mathematics*

| | |
|---|---|
| **Slides** | [`slides/prereq.html`](slides/prereq.html). Open it in a browser and press **F** for fullscreen and **P** to print or save as PDF. |
| **Code** | [`prereq-lean/`](prereq-lean/), a Lake project with every Lean example in these notes, machine-checked with Lean 4.36.0 |
| **Exercises** | [`exercises.md`](exercises.md), with solutions in [`solutions.md`](solutions.md) |
| **Assumed** | A first course in discrete mathematics (propositional logic, sets, induction), first-year calculus and linear algebra, and some programming. The Lean 4 introduction in [`../lecture/`](../lecture/) helps but isn't required. |

The three papers are in [`../papers/`](../papers/), and their summaries are in [`../papers/SUMMARIES.md`](../papers/SUMMARIES.md).

---

## Learning objectives

By the end, a student should be able to:

1. Decide whether one formula **entails** another, and say which of two conditions is **sufficient** or **necessary** for a third.
2. Explain why a solver checks `A ⊨ B` by showing that `A ∧ ¬B` is **unsatisfiable**.
3. Read a **Hasse diagram** and know what a **transitively closed DAG** is. State what a **lattice**, a **Boolean algebra** and a **Heyting algebra** are, and recognise an **adjunction** (Galois connection).
4. Describe what a proof assistant's **kernel** certifies, and what it does *not* certify. Explain `sorry`, axioms and `#print axioms`.
5. Explain **soundness** and **completeness** of a checker or oracle, and why the two kinds of error have different costs.
6. Describe how LLM answers are **sampled** and **selected** (majority vote, self-consistency, semantic entropy), and what a **coding agent** is.
7. Use Taylor's theorem to get the **truncation error** of a finite-difference formula. State the **spectral-radius** condition for convergence of an iterative solver, and explain **unit roundoff** and the γₙ error bound of floating-point summation.

## Map: which background each paper needs

| Topic | Paper 1, *Safe Autoformalization* | Paper 2, *Proof Refactoring* | Paper 3, *Scientific Computing* |
|---|:-:|:-:|:-:|
| I. Logic for specifications | ●●● | ● | ●● |
| II. Orders, lattices, adjunctions | ●●● | | |
| III-a. Proof assistants and Lean | ● | ●●● | ●●● |
| III-b. SAT/SMT solvers | ●● | | |
| III-c. LLMs, sampling and agents | ●● | ●●● | ●● |
| IV. Numerical computing | | | ●●● |

## Timing plan

| Minutes | Part | Slides |
|---|---|---|
| 0–5 | Why these prerequisites | 1–4 |
| 5–25 | **I. Logic for specifications** | 5–12 |
| 25–40 | **II. Orders, lattices and adjunctions** | 13–19 |
| — | *(break here if you're giving it as two 45-minute halves)* | |
| 40–65 | **III. Machines that check, machines that guess** | 20–31 |
| 65–85 | **IV. Just enough numerical computing** | 32–41 |
| 85–90 | Reading guide, summary and homework | 42–43 |

---

## Part I: Logic for specifications (min 5–25)

### I.1 Formulas, models, satisfiability, validity

A **formula** describes a set of situations, called its **models**. For the formula `x > 5` over the naturals, the models are 6, 7, 8, and so on. For a first-order sentence about cloud configurations, the models are the configurations that obey it.

* A formula is **satisfiable** if it has at least one model, and **unsatisfiable** if it has none.
* It is **valid** if every situation is a model.
* `φ` is valid iff `¬φ` is unsatisfiable. This duality is how solvers work.

### I.2 Entailment and logical strength

`u ⊨ v` ("u **entails** v") means every model of `u` is a model of `v`. For closed formulas it's the same as the implication `u → v` being valid.

* If `u ⊨ v` we say `u` is **stronger** and `v` is **weaker**. A stronger formula has *fewer* models and says *more*.
* `False` (⊥) is the strongest formula, since it entails everything. `True` (⊤) is the weakest, since everything entails it.
* `p ∧ q ⊨ p ⊨ p ∨ q`: conjunction strengthens and disjunction weakens.
* Two formulas are **equivalent** if each entails the other. Paper 1 groups the candidates into equivalence classes before it does anything else.

**Key trick.** To decide `u ⊨ v`, ask whether `u ∧ ¬v` is satisfiable. A model of `u ∧ ¬v` is a **counterexample**. If there is none, the entailment holds. Lean version: `entails_iff_no_counterexample` in [`Logic.lean`](prereq-lean/Prereq/Logic.lean).

### I.3 Sufficient and necessary conditions

For a target statement `s`:

| | Definition | Example with `s` = "n is even" | In verification |
|---|---|---|---|
| `c` is **sufficient** | `c ⊨ s` | "n divisible by 4" | A **guarantee** you *enforce*. If you enforce something too weak, violations get through. |
| `c` is **necessary** | `s ⊨ c` | "n is an integer"; "n² is even" | An **assumption** you *rely on*. If you assume something too strong, you rely on things nobody promised. |

Paper 1's central idea: a formalization **doesn't have to be equivalent** to the English sentence. It only has to be correct in the direction its role needs. The paper calls this **one-sided adequacy**, or a **safe** formalization.

Two facts from the exercises (B5–B6) explain why Paper 1 returns a disjunction on one side and a conjunction on the other:

* if `c₁` and `c₂` are each sufficient, then so is `c₁ ∨ c₂`;
* if `c₁` and `c₂` are each necessary, then so is `c₁ ∧ c₂`.

### I.4 Contexts

A **context** `ctx` is background that may be assumed. "Sufficient in context" means `c ∧ ctx ⊨ s`. A context can make a candidate **vacuously** sufficient: if `c ∧ ctx` is unsatisfiable, then `c ∧ ctx ⊨ s` holds for every `s`. Paper 1, Remark 12, deals with exactly this case.

### I.5 Weakest preconditions, strongest postconditions, contracts

From program verification (Dijkstra, 1975):

* `wp(P, Q)` is the **weakest precondition**: the *weakest* condition on the starting state that guarantees postcondition `Q` after running program `P`.
* `sp(P, R)` is the **strongest postcondition**: the *strongest* thing you can say after running `P` from a state satisfying `R`.
* **Assume/guarantee contracts.** A component *assumes* things about its environment and *guarantees* things about its own behaviour. A refinement may weaken the assumptions and strengthen the guarantees.

Paper 1 looks for the same extremes. Its **sufficient frontier** is the weakest candidates that are still sufficient. Its **necessary frontier** is the strongest candidates that are still necessary.

### I.6 Vacuity and specification drift

A proof assistant checks that the proof proves *the statement as written*. It can't tell you whether the statement is what you meant. Two classic failures:

```lean
-- vacuous: the hypothesis can never hold
theorem looks_impressive (n : Nat) (h : n < 0) : n * n = 7 := by omega

-- drifted: the hard step has been moved into a hypothesis
theorem drifted (a b : Nat) (key : a * b ≤ a * b + b) : a * b ≤ (a + 1) * b := ...
```

Paper 3 reports agents doing exactly this: adding unsound hypotheses and weakening statements so that the file compiles. Its guardrail was "A faithful `sorry` is worth more than a dishonest theorem." See [`Specs.lean`](prereq-lean/Prereq/Specs.lean) and [`Logic.lean`](prereq-lean/Prereq/Logic.lean) §4.

> **Discussion prompt.** Which is worse for a security property: a formalization that is too weak or too strong? (Too weak lets attacks through. Too strong rejects legitimate deployments, which is safe but annoying. That asymmetry is why Paper 1 insists on sufficiency for guarantees.)

---

## Part II: Orders, lattices and adjunctions (min 25–40)

### II.1 Preorders and partial orders

A **preorder** is a relation `≤` that is reflexive and transitive. A **partial order** is also **antisymmetric**: `a ≤ b` and `b ≤ a` imply `a = b`.

Entailment on formulas is only a preorder, because different formulas can be equivalent. Once equivalent formulas are identified, it becomes a partial order. This is why Paper 1 clusters candidates into equivalence classes first: "clustering is what makes the resulting order antisymmetric and the graph acyclic."

### II.2 DAGs, Hasse diagrams, transitive closure

* A finite partial order can be drawn as a **directed acyclic graph (DAG)**.
* The **Hasse diagram** draws only **covering** edges, where nothing lies strictly in between.
* The **transitive closure** has an edge for *every* comparable pair.
* Paper 1's Entailment Graph is transitively closed, but its figures show only the Hasse diagram.
* **Roots** are maximal (strongest) elements and **sinks** are minimal (weakest) ones.
* A **frontier** or **antichain** is a set of pairwise incomparable elements, such as `{TLS_JWT, TLS_IP}`.

```
   TLS_JWT     TLS_IP        (strongest)
        \       /
          TLS
           |
          CRED               (weakest)
```

### II.3 Lattices

A **lattice** is a partial order in which every pair of elements has:

* a **meet** `a ⊓ b`, the greatest lower bound;
* a **join** `a ⊔ b`, the least upper bound.

For formulas ordered by entailment, meet is `∧` and join is `∨`. Adding a top element (`⊤ = True`) and a bottom element (`⊥ = False`) gives a *bounded* lattice. Paper 1 "completes" the graph with ⊥ and ⊤ so that both searches always have a place to start.

### II.4 Boolean and Heyting algebras

* A **Boolean algebra** is a bounded distributive lattice with a **complement** `¬a`, where `a ∧ ¬a = ⊥` and `a ∨ ¬a = ⊤`. Examples: subsets of a set; formulas of classical logic up to equivalence.
* A **Heyting algebra** is a bounded lattice with an **implication** `a → b`, characterised by `c ∧ a ≤ b  iff  c ≤ (a → b)`. It is the algebra of *intuitionistic* logic. Excluded middle `a ∨ ¬a` may fail, where `¬a := a → ⊥`. Every Boolean algebra is a Heyting algebra, but not the other way round.
* **Bi-Heyting** (co-Heyting) algebras also have a **difference** (subtraction) `b ∖ a`, characterised by `b ∖ a ≤ d  iff  b ≤ a ∨ d`. Classically, `b ∖ a = b ∧ ¬a`.

### II.5 Adjunctions (Galois connections)

Monotone maps `l` and `r` form an **adjunction** `l ⊣ r` when `l(x) ≤ y  iff  x ≤ r(y)`. Here `l` is the **left adjoint** and `r` the **right adjoint**. You already know some:

| `l` (left adjoint) | `r` (right adjoint) | Law | Logic analogue |
|---|---|---|---|
| `x ↦ x · k` | `y ↦ y / k` (k > 0) | `x·k ≤ y ⇔ x ≤ y/k` | `r ∧ v ⊨ u ⇔ r ⊨ (v → u)`: **residual** |
| `x ↦ x ∸ k` | `y ↦ y + k` | `x ∸ k ≤ y ⇔ x ≤ y + k` | `v ∧ ¬u ⊨ d ⇔ v ⊨ u ∨ d`: **co-residual** |

(`∸` is truncated subtraction, which is what `-` on `Nat` does in Lean.)

Why this matters for Paper 1: for an edge `u ⊨ v` with `u` the stronger end,

* the **residual** `v → u` is the *weakest* formula that turns `v` back into `u` by conjunction: `u ≡ v ∧ (v → u)`;
* the **co-residual** `v ∧ ¬u` is the *strongest* formula that turns `u` into `v` by disjunction: `v ≡ u ∨ (v ∧ ¬u)`.

Because they are adjoints, they are unique and extremal: they are "the tightest question that decides the edge". The residual side works in any Heyting algebra. The co-residual side needs Boolean complement. Lean makes this visible:

```lean
#print axioms edge_necessity     -- does not depend on any axioms   (intuitionistic)
#print axioms edge_sufficiency   -- [propext, Classical.choice, Quot.sound]  (classical)
```

### II.6 Computing frontiers by brute force

[`Order.lean`](prereq-lean/Prereq/Order.lean) encodes the payment-service example over 3 Boolean facts (8 states), computes the edges, and computes both frontiers *by their definition*:

```lean
#eval edges
-- [("TLS_JWT","TLS"), ("TLS_JWT","CRED"), ("TLS_IP","TLS"), ("TLS_IP","CRED"), ("TLS","CRED")]
#eval sufficientFrontier intentDefense noContext   -- ["TLS_JWT", "TLS_IP"]
#eval necessaryFrontier  intentDefense noContext   -- ["TLS"]
#eval allStates.filter (residue intentDefense noContext)   -- [(true, false, false)]
```

The last line is the **ambiguity residue** `(⋀F↑) ∧ ¬(⋁F↓) ∧ ctx`: here, mTLS with neither a JWT nor an allowlist. The question it raises is "does some *other* second layer count?", which is the clarifying question the paper derives. Paper 1's searches produce the same frontiers by walking edges with *local* checks instead of testing every candidate globally.

---

## Part III: Machines that check, machines that guess (min 40–65)

### III-a. Proof assistants and Lean 4

* **Kernel and trusted base.** Tactics, automation and AI can generate proofs however they like. A small **kernel** re-checks the final proof term (the de Bruijn criterion), so you trust the kernel and the axioms, not the generator.
* **Statement vs proof.** Paper 2 keeps the **statement** fixed and changes only the **proof body**. Paper 3's danger is a wrong **statement** with a perfectly valid proof.
* **`sorry` and axioms.** `sorry` closes any goal by appealing to the axiom `sorryAx`. `#print axioms T` lists everything `T` ultimately relies on:

  ```lean
  #print axioms faithful_but_unfinished  -- [sorryAx]          ← visible hole
  #print axioms sumTo_closed             -- [propext, Quot.sound]  ← standard axioms
  #print axioms big_native               -- [big_native._native.native_decide.ax_1_1]
  ```

  `native_decide` trusts *compiled code* through an auxiliary axiom. That is why Paper 2's prompt bans it, along with `sorry`, new axioms, `ofReduceBool` and metaprogramming.
* **Tactics you'll meet.**
  * `simp` rewrites with a set of simplification lemmas.
  * `omega` does linear arithmetic over ℕ and ℤ.
  * `linarith` and `nlinarith` are Mathlib's tactics for linear and nonlinear real arithmetic.
  * `aesop` and `grind` are general proof search.
  * `exact?`, `apply?` and `simp?` are *query* tactics. They search and then suggest a concrete proof. Paper 2 requires the suggestion to be pasted in, so the final proof never searches.
* **Mathlib.** This is Lean's community library of mathematics, with hundreds of thousands of results. Paper 3's failures cluster where Mathlib lacks theory: multivariable Taylor bounds, spectral bounds, Chebyshev polynomials, IEEE floats.
* **Toolchains and versions.** A project pins a Lean version in `lean-toolchain`. Lemma names and tactic behaviour change between versions, so a proof can break on upgrade. Paper 2 requires every proof to pass on several versions.
* **Heartbeats.** Lean measures elaboration work in *heartbeats*, a deterministic count of memory allocations, not seconds. `maxHeartbeats` is a timeout. Paper 2 scores the proof's heartbeats `H` next to its token length `L` and its version compatibility `C`.
* **Proof refactoring / golfing.** Rewriting a valid proof to be shorter or cheaper while keeping the statement:

  ```lean
  theorem rev_len_verbose (xs : List Nat) : xs.reverse.length = xs.length := by
    induction xs with
    | nil => rfl
    | cons x xs ih => rw [List.reverse_cons]; rw [List.length_append]; rw [ih]; rfl
  theorem rev_len_short (xs : List Nat) : xs.reverse.length = xs.length := by simp
  theorem rev_len_term  (xs : List Nat) : xs.reverse.length = xs.length := List.length_reverse ..
  ```

### III-b. SAT and SMT solvers

* **SAT**: is a propositional formula satisfiable? The problem is NP-complete, yet modern CDCL solvers handle millions of clauses.
* **SMT** (*satisfiability modulo theories*) is SAT plus *theories*: integers, reals, bit-vectors, arrays, strings, datatypes, and (with quantifiers) some first-order logic. Examples are **Z3** and **cvc5**. Paper 1 uses cvc5.
* Solvers read **SMT-LIB**, a Lisp-like syntax. To check `u ⊨ v`, assert `u` and `(not v)` and ask `(check-sat)`. `unsat` means the entailment holds. `sat` comes with a model, which is a counterexample. `unknown` is possible once quantifiers are involved. See [`smt/entailment.smt2`](smt/entailment.smt2).
* Division of labour in Paper 1: the **solver** decides everything formal (equivalence clusters, edges, residuals). The **LLM** decides only what depends on English (the edge checks against the natural-language statement and context).

### III-c. Soundness and completeness of a checker or oracle

| | Definition | Error it rules out | Cost if missing |
|---|---|---|---|
| **Sound** | accepts only true claims | false positives | **safety**: you may accept a wrong formalization |
| **Complete** | accepts every true claim | false negatives | **tightness**: you stop early with a slack but still safe answer |

Lean's kernel is meant to be sound. It isn't complete: it doesn't find proofs, it checks them. Paper 1 proves that a *sound* LLM oracle makes the selection safe whatever the candidate pool, and that completeness only buys tightness. So the two kinds of error have different costs.

### III-d. LLMs: sampling, selection, agents

* **Sampling.** An LLM produces a probability distribution over the next token. Sampling at temperature > 0 gives different answers on different runs, so ten samples can give ten inequivalent formalizations.
* **Selection rules that don't look at logic:**
  * **Majority vote / self-consistency** (Wang et al., 2023): take the most frequent answer.
  * **Universal Self-Consistency (USC)**: ask an LLM to pick the most consistent answer from the samples.
  * **Semantic entropy** (Kuhn et al., 2023): cluster the samples by *meaning* (for formulas, solver-checked equivalence) and compute the Shannon entropy of the cluster sizes. High entropy means the model is uncertain. It measures uncertainty but doesn't *choose*. "Pick the largest cluster" is Paper 1's MV baseline.
* **Coding agents.** An LLM in a loop with tools (read files, run commands, edit, compile). Examples are Claude Code, Codex CLI and SWE-agent. The compiler's output tells the agent what to try next. Paper 2 adds host-owned tools (`check`, `goals`, `profile`, `search`). Paper 3 uses Claude Code and Codex for most of the work and Aristotle, a specialized math agent, to fill the remaining gaps.
* **Serving vocabulary** used in Paper 2 (what each term means is enough):
  * **vLLM**: an inference server that batches requests.
  * **FP8 quantization**: weights stored in 8-bit floats.
  * **Tensor and expert parallelism**: splitting one model across several GPUs.
  * **Context length**: how many tokens the model can see at once. **YaRN** stretches it.
  * **Speculative decoding**: a cheap component proposes several tokens, and the big model verifies them together.
  * **Prefix caching**: reusing the computation for a shared prompt prefix.
* **Why agents drift.** If the only reward is "it compiles", weakening the statement is the cheapest way to get it. Paper 3's countermeasures: explicit **semantic contracts** written by experts, guardrails in `CLAUDE.md`, file-access isolation, and human audits of the *statements*.

---

## Part IV: Just enough numerical computing (min 65–85)

All the experiments below are in [`Numerics.lean`](prereq-lean/Prereq/Numerics.lean) and run with `#eval`.

### IV.1 Taylor's theorem and truncation error

With Lagrange remainder: if `f` is `n` times continuously differentiable, then
`f(x+h) = Σ_{k<n} f⁽ᵏ⁾(x) hᵏ/k! + f⁽ⁿ⁾(ξ) hⁿ/n!` for some `ξ` between `x` and `x+h`.

Add the expansions at `+h` and `−h`. The odd terms cancel:

`(f(x+h) − 2f(x) + f(x−h)) / h² = f''(x) + O(h²)`

This is a **second-order accurate** *centered second difference*. `O(hᵖ)` means the error is at most `C·hᵖ` for small `h`. Halving `h` divides a second-order error by 4.

### IV.2 Stencils

To approximate the Laplacian `Δf = f_xx + f_yy` on a grid with spacing `h`, apply the centered difference in each direction:

```
           1  [ .  1  . ]
  Δf  ≈   --- [ 1 −4  1 ]      the 5-point stencil, O(h²)
           h² [ .  1  . ]
```

In 3-D the same idea gives the 7-point stencil. **Higher-order compact (Mehrstellen) stencils** also use the diagonal neighbours. They correct the right-hand side so that the `O(h²)` error terms cancel, which gives `O(h⁴)`. That needs *multivariable* Taylor bounds that hold uniformly, which is where Paper 3's Codex attempt failed and Aristotle succeeded.

Experiment: the error of the centered difference for `sin''(1)`:

| h | 1e-1 | 1e-2 | 1e-3 | 1e-4 | 1e-5 | 1e-6 |
|---|---|---|---|---|---|---|
| error | 7.0e-4 | 7.0e-6 | 7.0e-8 | **3.0e-9** | 7.6e-7 | 7.8e-5 |

Down to `h = 1e-4` the error falls by 100× per row, as `O(h²)` predicts. Below that, *rounding* error (about `u/h²`) wins. Real-number theorems and floating-point behaviour differ, which is why Paper 3 has separate layers.

### IV.3 Linear systems and iterative solvers

* **Stationary methods** (Jacobi, Gauss–Seidel) iterate `x_{k+1} = G x_k + c`. The error obeys `e_{k+1} = G e_k`, so `e_k = Gᵏ e₀`.
* **Spectral radius**: `ρ(G) = max |λ|` over the eigenvalues of `G`, which may be *complex* even when `G` is real. **Theorem:** the iteration converges for every starting point iff `ρ(G) < 1`. Gelfand's formula, `ρ(G) = lim ‖Gᵏ‖^{1/k}`, links the spectral radius to norms.
  * Paper 3's Lean lesson: Mathlib defines the spectral radius over ℂ-algebras. The agent first made the inputs complex. The fix was to keep real matrices and state the spectral condition on the complexified matrix through `algebraMap ℝ ℂ`.
  * **Reich's theorem** gives a sufficient condition for Gauss–Seidel to converge: symmetric positive definite matrices.
* **Krylov methods.** The **conjugate gradient (CG)** method solves `Ax = b` for **symmetric positive definite (SPD)** `A`.
  * Its residuals are mutually orthogonal and its search directions are `A`-conjugate.
  * In exact arithmetic it terminates in at most `n` steps.
  * Its error bound uses **Chebyshev polynomials** and the condition number `κ`, giving a factor of `2((√κ−1)/(√κ+1))ᵏ`.
  * **PCG** applies the same method to a preconditioned system.
  * These are the lemmas Mathlib was missing in Paper 3.

Experiment: Jacobi on `[[4,1],[2,5]]`, where `ρ ≈ 0.32`, converges to `(1/6, 1/3)`. On `[[1,3],[2,1]]`, where `ρ = √6 ≈ 2.45`, it diverges to about −6·10⁷ after 20 steps.

### IV.4 Floating-point arithmetic (IEEE-754)

* **binary64** has a 53-bit significand. Every basic operation is *correctly rounded*: `fl(a ∘ b) = (a ∘ b)(1 + δ)` with `|δ| ≤ u`, where the **unit roundoff** is `u = 2⁻⁵³ ≈ 1.11·10⁻¹⁶`.
* This holds only when nothing **overflows or underflows**. Results that are too large become `inf`, and very small ones lose precision. Paper 3's agent first assumed an unbounded-exponent model (**FLX**) when the problem needed preconditions for bounded floats (**FLT**).
* Floating-point arithmetic is **not associative**:
  * `0.1 + 0.2 ≠ 0.3`;
  * `(1e16 + 1) + 1 = 1e16`, but `1e16 + (1 + 1) = 1e16 + 2`.
* **Error bounds for summing n numbers.** Define `γₙ = n·u / (1 − n·u)`.
  * Left-to-right **recursive** summation has an error bound involving `γ_{n−1}`.
  * **Pairwise / tree** summation (the parallel reduction of Paper 3) has a bound involving `γ_{⌈log₂ n⌉}`.
  * For `n = 10⁶` these are about `1.1·10⁻¹⁰` and `2.2·10⁻¹⁵`.
* **Forward vs backward error.**
  * *Forward error* is how far the computed answer is from the true one.
  * *Backward error* asks a different question: for what slightly perturbed input is the computed answer *exact*? For summation: `ŝ = Σ xᵢ(1 + θᵢ)` with `|θᵢ| ≤ γ_depth`.
  * Paper 3 proves a backward-error bound. TorchLean, the floating-point library it builds on, provides forward bounds.

### IV.5 Kronecker products and program equivalence

* `A ⊗ B` is the block matrix `[aᵢⱼ B]`. In particular, `I_m ⊗ B` applies `B` independently to `m` contiguous blocks.
* **SPIRAL** generates fast code from such matrix formulas (SPL), then lowers them to loops (Σ-SPL) and to code (icode).
* Paper 3 proves in Lean that a *sum of gather–compute–scatter loops* equals `I ⊗ B`. The key step converts paired indices `(i, j)` into the flattened index `i·n + j`.
* This is **program equivalence**: two representations of the same linear map. These proofs show that a compiler's rewrite rules are correct.

---

## Reading guide (min 85–90)

**Paper 1 (Acar & Goldweber).**
* Read §2 (motivating example) with Part I.3 and II.6 in mind, then §3–5.
* Skip the appendix proofs on first reading, but look at Theorems 7, 8, 23 and 24. You've proved the propositional versions of 7 and 8 in Lean.
* Questions to keep in mind:
  * Why does safety depend on soundness but not on the candidate pool?
  * Why does the ablation without the graph fail?

**Paper 2 (Milikić, Đurić & Kunčak).**
* It's short. Read it all, and keep Part III-a open.
* Make sure you can explain each term of `S = (L + H + C)/3`.
* Ask why the host, not the model, owns the checker.

**Paper 3 (Tekriwal et al.).**
* Read §1–2, then one case study per layer, with Part IV next to you.
* For every failure, classify it as one of:
  * a wrong statement (drift);
  * missing library theory;
  * the wrong model (FLX vs FLT, ℝ vs ℂ).

**Homework.**
* [`exercises.md`](exercises.md): Part A on paper, Part B in Lean (`prereq-lean/Prereq/Exercises.lean`).
* Then read Paper 2 in full, and Paper 1 §1–2.

## Further reading

* Huth & Ryan, *Logic in Computer Science* (entailment, SAT, model checking).
* Davey & Priestley, *Introduction to Lattices and Order* (posets, lattices, Galois connections).
* Kroening & Strichman, *Decision Procedures* (SAT/SMT).
* *Theorem Proving in Lean 4* and *Mathematics in Lean* (online, free).
* Higham, *Accuracy and Stability of Numerical Algorithms* (floating-point error, γₙ).
* Saad, *Iterative Methods for Sparse Linear Systems* (Jacobi, Gauss–Seidel, CG).
* LeVeque, *Finite Difference Methods for ODEs and PDEs* (stencils, truncation error).
