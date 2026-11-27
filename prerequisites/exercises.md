# Exercises: Prerequisites for the Three Papers

Part A is pen and paper. Part B is in Lean: open `prereq-lean/Prereq/Exercises.lean` and replace each `sorry`. Solutions are in [`solutions.md`](solutions.md) and `prereq-lean/Prereq/Solutions.lean`.

★ = short, ★★ = medium, ★★★ = harder.

---

## Part A: Pen and paper

### A1 ★ Strength
Order these formulas over the integers by entailment, from strongest to weakest, and draw the Hasse diagram:
`x > 3`, `x > 3 ∧ x even`, `x ≥ 0`, `x = 4`, `False`, `True`.

### A2 ★ Sufficient or necessary?
Let `s` = "the S3 bucket is not publicly readable". For each condition, say whether it is sufficient, necessary, both or neither. Assume the usual meaning of each AWS setting.
1. "Block Public Access is enabled and no bucket policy grants `*` read access."
2. "Anonymous (unauthenticated) requests cannot read the bucket."
3. "The bucket is encrypted at rest."
4. "No principal outside the account can read the bucket."

### A3 ★★ Entailment as unsatisfiability
1. Write the satisfiability question a solver must answer to check `p ∧ q ⊨ p ∨ q`. What answer do you expect?
2. Do the same for `p ∨ q ⊨ p ∧ q`, and give the counterexample model.

### A4 ★★ Residuals and co-residuals
For the edge `u = p ∧ q`, `v = p` (so `u ⊨ v`):
1. Compute the residual `v → u` and simplify it.
2. Compute the co-residual `v ∧ ¬u` and simplify it.
3. Check `u ≡ v ∧ (v → u)` and `v ≡ u ∨ (v ∧ ¬u)` with a truth table.

### A5 ★★ Frontiers by hand
The candidate pool over Boolean facts `a`, `b` is `{a ∧ b, a, b, a ∨ b}`, and the context is `True`.
1. Draw the Entailment Graph, including ⊥ and ⊤.
2. Let the intent be `s = a`. Find the sufficient frontier F↓ and the necessary frontier F↑.
3. Repeat for `s = a ∧ ¬b`. What does F↓ = {⊥} tell you?
4. For `s = a ∧ ¬b`, compute the ambiguity residue `(⋀F↑) ∧ ¬(⋁F↓)`.

### A6 ★ Soundness vs completeness
An LLM oracle answers 100 edge checks.
* It wrongly says **yes** to 2 checks that are false.
* It wrongly says **no** to 10 checks that are true.

Which of these errors can make Paper 1's selection *unsafe*? Which only make it *slack*? Is the oracle sound? Is it complete?

### A7 ★★ Majority vote can be unsafe
Construct a pool of 5 candidate formalizations of "every method has logging enabled" in which the largest equivalence cluster is *not* sufficient for the intended strong reading ("at least one method exists, and all methods log"). Model it on Paper 1, §7.2.

### A8 ★★ Taylor and the centered difference
Using Taylor's theorem with Lagrange remainder up to order 4, show that
`(f(x+h) − 2f(x) + f(x−h)) / h² = f''(x) + (h²/24)(f⁽⁴⁾(ξ₊) + f⁽⁴⁾(ξ₋))`.
Why is `f ∈ C⁴` enough for `O(h²)` but not for `O(h⁴)`?

### A9 ★★ Spectral radius
For `A = [[4, 1], [2, 5]]`:
1. Write the Jacobi iteration matrix `G = −D⁻¹(L + U)`.
2. Compute its eigenvalues and `ρ(G)`.
3. Repeat for `A = [[1, 3], [2, 1]]`.
4. Explain the two `#eval` results on the "Jacobi converges, or not" slide.

### A10 ★★ Floating point
1. Why is `(1e16 + 1) + 1 = 1e16` in binary64, while `1e16 + (1 + 1) = 1e16 + 2`? (Hint: what is the spacing between consecutive doubles near 10¹⁶?)
2. Evaluate `γₙ = nu/(1 − nu)` for `n = 2²⁰` with `u = 2⁻⁵³`, for both recursive summation (`γ_{n−1}`) and tree summation (`γ_{log₂ n}`).
3. Paper 3 says the agent "assumed the FLX model". Give a concrete input where an FLX-based error bound is false for actual binary64.

### A11 ★★★ Spot the drift
Each Lean statement below is meant to formalize "the Jacobi iteration converges for every starting vector when ρ(G) < 1". Say what is wrong with each one, without proving anything.
1. `theorem t1 (G : Matrix n n ℝ) (h : ∀ x, Tendsto (fun k => G^k *ᵥ x) atTop (𝓝 0)) : ∀ x, Tendsto (fun k => G^k *ᵥ x) atTop (𝓝 0)`
2. `theorem t2 (G : Matrix n n ℂ) (h : spectralRadius ℂ G < 1) : ...` (when the source talks about real matrices)
3. `theorem t3 (G : Matrix n n ℝ) (h : ‖G‖ < 1) : ∀ x, Tendsto ...`
4. `theorem t4 (G : Matrix n n ℝ) (h : spectralRadius ℝ G < 1) (h' : 1 < 0) : ...`

---

## Part B: Lean (`prereq-lean/Prereq/Exercises.lean`)

| # | Statement | Hint |
|---|---|---|
| B1 ★ | `Sufficient (n % 6 = 0) (n % 3 = 0)` | `intro`, then `omega` |
| B2 ★ | `(fun x => p x ∧ q x) ⊑ p` | a term: `fun _ h => …` |
| B3 ★ | strengthening a sufficient condition keeps it sufficient | function composition |
| B4 ★ | weakening a necessary condition keeps it necessary | function composition |
| B5 ★★ | `Sufficient c₁ s → Sufficient c₂ s → Sufficient (c₁ ∨ c₂) s` | `Or.elim` |
| B6 ★★ | `Necessary c₁ s → Necessary c₂ s → Necessary (c₁ ∧ c₂) s` | anonymous constructor `⟨_, _⟩` |
| B7 ★★ | finish `sumTo n ≤ n * n` | `Specs.sumTo_closed`, `Nat.le_mul_self`, `Nat.mul_succ`, `omega` |
| B8 ★★ | refactor the 6-line proof of `(xs ++ ys).length = ys.length + xs.length` | find the library lemma |

**B9 ★★ (exploration).** In `Prereq/Order.lean`, add the candidate `("TLS_JWT_IP", fun x => mtls x && jwt x && ipok x)` to `pool`.
* Predict the new `edges`, and both frontiers for `intentDefense`, *before* running `#eval`.
* Does the residue change? Why not? (Proposition 20: monotonicity.)

**B10 ★★★ (exploration).** Install Z3 or cvc5 and run `smt/entailment.smt2`.
* Then add a check that the *residual* of the edge `TLS_JWT → TLS`, namely `TLS → TLS_JWT`, is equivalent to `TLS → JWT` under the definitions.
* Explain the result.
