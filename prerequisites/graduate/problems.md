# Graduate problem set: before you read the three papers

*Accompanies the two graduate lectures. Solutions: [`solutions.md`](solutions.md). Lean problems: [`../prereq-lean/Prereq/Graduate/Problems.lean`](../prereq-lean/Prereq/Graduate/Problems.lean), with solutions in `ProblemSolutions.lean`.*

| After lecture | Pen and paper | Lean | Mini-project |
|---|---|---|---|
| 1 (specifications) | P1–P6 | L1–L5 | choose one of M1–M5 |
| 2 (trust, numerics) | P7–P12 | L6 | (continue) |

★ marks harder problems. Problems marked **open** have no known clean answer; a careful partial answer is a good result.

---

## Part A: Order, logic and Entailment Graphs (Lecture 1)

**P1. Galois connections.** Let A, B be posets and l : A → B, u : B → A with l a ≤ b ⟺ a ≤ u b.
1. Prove that l preserves every join that exists in A, and u preserves every meet that exists in B.
2. Prove that each adjoint determines the other: if l ⊣ u and l ⊣ u′, then u = u′.
3. Show that u ∘ l is a closure operator on A (extensive, monotone, idempotent).

**P2. Heyting algebras.**
1. In any Heyting algebra, prove a ∧ (a ⇒ b) = a ∧ b and (a ∧ b) ⇒ c = a ⇒ (b ⇒ c).
2. The open sets of ℝ form a Heyting algebra with U ⇒ V = interior((ℝ ∖ U) ∪ V). Compute ¬U and ¬¬U for U = ℝ ∖ {0}, and conclude that the algebra is not Boolean.
3. In the same algebra, find opens u ⊆ v such that u ∪ (v ∩ ¬u) ≠ v. Compare with the three-element chain in `Algebra.lean`.

**P3. Lemma 6 (one graph, every context).** Let B be a Boolean algebra and c ∈ B. In the relative algebra ↓c = {a : a ≤ c}, show that:
1. relative implication is a ⇒_c b = c ∧ (a ⇒ b), and relative complement is c ∧ ¬a;
2. for u ≤ v, the residual of (u ∧ c) ≤ (v ∧ c) in ↓c is (v ⇒ u) ∧ c, and the co-residual is (v ∧ ¬u) ∧ c.

Explain in two sentences why this lets Paper 1 compute the graph once, offline.

**P4. What the residue certifies, and what it does not.**
1. Assume a sound and complete oracle. Prove that adding a candidate to the pool can only shrink Amb (as a set of models).
2. ★ Now drop soundness. Construct a pool, a statement s and an oracle such that Amb is unsatisfiable but the chosen element of F↓ is *not* sufficient for s. Conclude that "the residue is empty" is not a certificate without oracle soundness.

**P5. The first-order twist.** Use the candidates of `smt/eg_build.py`.
1. Show that over a one-element universe of requests, the intent `∀r. P(r) → mtls(r) ∧ (jwt(r) ∨ ip(r))` is equivalent to TLS_JWT ∨ TLS_IP.
2. Show that two requests suffice for a countermodel in general, and that Z3's model is one.
3. Which single candidate, added to the pool, makes the downward search recover the intent exactly? Relate your answer to Paper 1's Theorem 29.

**P6. Complexity.** Let the candidates be propositional formulas c₁, …, c_k over n variables.
1. How many SAT calls does building the Entailment Graph need, as a function of k? What is the complexity class of each call?
2. Given the frontiers, prove that deciding whether Amb is satisfiable is NP-complete.
3. **open** Define the "best clarifying question" as a model of Amb that, once labelled by a human as satisfying or violating s, minimises the expected size of the new residue. Is choosing it hard? State a precise version and argue a lower or upper bound.

---

## Part B: Trust, search and numerics (Lecture 2)

**P7. The trusted base.**
1. Sketch Diaconescu's argument that choice, propositional extensionality and function extensionality together prove p ∨ ¬p.
2. For each ban in Paper 2 (sorry, axioms, `native_decide`/`ofReduceBool`, metaprogramming, attributes, options), describe one concrete way a dishonest or careless agent could raise its score without a valid proof if the ban were lifted.
3. Explain why comparing the *source text* of a statement is not enough for statement preservation, and why comparing the *elaborated type* in an uncontrolled environment is not enough either.

**P8. Paper 2's score.** A problem has t_ref = 200 tokens, h_ref = 5000 heartbeats and m = 3 Lean versions. The incumbent is the reference proof.
1. Compute S for the reference, for candidate A (t = 80, h = 6000, passes 3/3) and for candidate B (t = 150, h = 1500, passes 3/3). Which is accepted first, and what happens if both are proposed in sequence?
2. Candidate C has t = 20, h = 900 and passes 2/3 versions. What is its score, and is it accepted?
3. Argue for or against the linear aggregation S = (L + H + C)/3. Propose an alternative that cannot reward a proof that gets much slower to check.

**P9. Rounding-error constants.** With γ_n = nu/(1 − nu) and (a + b)u < 1:
1. Prove γ_a + γ_b + γ_aγ_b ≤ γ_{a+b}.
2. Use it, with Higham's Lemma 3.1, to prove the pairwise summation bound |ŝ − s| ≤ γ_{⌈log₂ n⌉} Σ|xᵢ|.
3. Under the FLT model (gradual underflow), additions and subtractions whose result is subnormal are exact. Explain why the summation bound therefore survives underflow, while a bound for dot products does not. What hypothesis would you add to a faithful Lean statement for dot products?

**P10. Finite differences.**
1. Derive h* = (48u|f|/|f⁗|)^{1/4} and E(h*) = 2√(u|f||f⁗|/3) for the three-point second difference. Check the predictions against `NumericsG.lean`.
2. The five-point fourth-order formula (−f(x+2h) + 16f(x+h) − 30f(x) + 16f(x−h) − f(x−2h))/(12h²) has truncation error −h⁴f⁽⁶⁾(ξ)/90. Derive its optimal h and the order of the best attainable error in terms of u.
3. State the Lax equivalence theorem precisely. Which of its hypotheses would a faithful Lean statement of Paper 3's stencil theorems have to include, and which are absent from the stencils' consistency proofs?

**P11. Stationary iterations.**
1. Prove: if ρ(G) < 1 then xₖ₊₁ = Gxₖ + c converges for every x₀. (Hint: for every ε > 0 there is an induced norm with ‖G‖ ≤ ρ(G) + ε.)
2. Give a real 2 × 2 matrix G with ρ(G) > 1 and no real eigenvalue. Explain why the converse direction's proof needs complex eigenvectors, and how this explains Paper 3's `algebraMap ℝ ℂ`.
3. Change the off-diagonal entries of `Aspd` from 0.8 to 0.4. Predict whether Jacobi and Gauss–Seidel converge, compute ρ for Jacobi, then check by editing `NumericsG.lean`.

**P12. Conjugate gradients.**
1. Prove that CG in exact arithmetic terminates in at most d steps, where d is the number of distinct eigenvalues of A whose eigenvectors have a non-zero component in r₀.
2. Explain why `cgResiduals (lap 10) (ones 10)` reaches 0 at step 5.
3. Using the Chebyshev bound, how many steps are needed to reduce the A-norm error by 10⁻¹⁰ for this matrix? Why is the bound so pessimistic here, and when is it sharp?

---

## Part C: Lean problems

Each is a `sorry` in [`Problems.lean`](../prereq-lean/Prereq/Graduate/Problems.lean). Run `lake build` to check your work.

| # | Statement | Hint |
|---|---|---|
| L1 | the right adjoint of a Galois connection is monotone | use the counit, then the adjunction |
| L2 | l ∘ u ∘ l = l, up to the preorder | counit for one side, `monotone_l` and the unit for the other |
| L3 | Paper 1's Theorem 7 implies excluded middle, with no axioms | choose u := p, v := True, s := p ∨ ¬p, ctx := True |
| L4 | the upward search with a complete oracle reaches every necessary candidate | dual of `down_complete` |
| L5 | a larger sufficient frontier can only shrink the residue | unfold `Amb` |
| L6 | `rev_len_verbose = rev_len_term` by `rfl`: explain why | what kind of thing is a proof of a `Prop`? |

---

## Part D: Mini-projects (pick one, 2–4 weeks)

**M1. Measure an oracle.** Reimplement Paper 1's pipeline on 5–10 properties of your choice. Generate candidates with an LLM, build the graph with `eg_build.py`, and answer each edge check twice: once with the LLM and once with a formal stand-in for the intent decided by Z3. Report precision and recall with confidence intervals, and whether any LLM error changed a selection.

**M2. Thm 24 over a Boolean algebra.** Port `Frontier.lean` to Mathlib's `BooleanAlgebra` and prove both halves of tightness: with a sound and complete oracle, F↓ is exactly the set of maximal sufficient candidates and F↑ the set of minimal necessary ones.

**M3. Summation under FLT.** In Lean with Mathlib (or Rocq with Flocq), define a bounded-exponent floating-point format and prove the recursive summation bound with explicit range hypotheses. Compare your hypotheses with Paper 3's final TorchLean statement.

**M4. A drift detector.** Given an informal theorem and two Lean statements of it (a reference and an agent's), use entailment between hypotheses and between conclusions to classify the agent's statement as equivalent, weakened, strengthened or incomparable. Test it on deliberately drifted versions of 10 Mathlib lemmas.

**M5. Version robustness.** Take 20 short proofs from an old Mathlib version and replay them on several later versions. Classify the failures (renamed lemma, `simp` set change, tactic behaviour). Which proof styles survive? Relate your findings to Paper 2's C term and its cleanup passes.
