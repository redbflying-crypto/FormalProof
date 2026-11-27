# Solutions: Prerequisites for the Three Papers

The Lean solutions (B1–B8) are machine-checked in `prereq-lean/Prereq/Solutions.lean`. The pen-and-paper answers are below.

---

## Part A

### A1
Over ℤ this is a chain:
`False ⊨ (x = 4) ⊨ (x > 3 ∧ x even) ⊨ (x > 3) ⊨ (x ≥ 0) ⊨ True`.
The Hasse diagram is a single vertical line. A useful contrast: if `x < 10` were added, it would be incomparable with `x > 3` and `x ≥ 0`, and the diagram would branch.

### A2
1. **Sufficient, not necessary.** Block Public Access plus no `*` grant rules out public reads. But a bucket can be private without Block Public Access enabled.
2. **Necessary, not sufficient.** If the bucket isn't publicly readable, anonymous requests certainly can't read it. But anonymous requests can be blocked while the bucket is still readable by *every* AWS account, for example through an "AuthenticatedUsers" grant, which counts as public.
3. **Neither.** Encryption at rest says nothing about who may read.
4. **Sufficient, not necessary.** It is necessary only if "public" meant "any other account", which it doesn't: a bucket can be shared with one partner account and still not be public.

The lesson: real specifications sit on both sides of the intent. You want certified *sufficient* ones to enforce, and certified *necessary* ones to assume.

### A3
1. Is `(p ∧ q) ∧ ¬(p ∨ q)` satisfiable? **unsat**, so the entailment holds.
2. Is `(p ∨ q) ∧ ¬(p ∧ q)` satisfiable? **sat**. A model is `p = true, q = false`, which is a counterexample to `p ∨ q ⊨ p ∧ q`.

### A4
* Residual: `p → (p ∧ q) ≡ ¬p ∨ (p ∧ q) ≡ ¬p ∨ q ≡ p → q`.
* Co-residual: `p ∧ ¬(p ∧ q) ≡ p ∧ (¬p ∨ ¬q) ≡ p ∧ ¬q`.
* Check: `v ∧ (v → u) = p ∧ (p → q) ≡ p ∧ q = u` ✓, and `u ∨ (v ∧ ¬u) = (p ∧ q) ∨ (p ∧ ¬q) ≡ p = v` ✓.

Reading: weakening `p ∧ q` to `p` admits exactly the extra situations `p ∧ ¬q`. Strengthening `p` back needs exactly the extra content `p → q`.

### A5
1. Edges (transitive closure): `⊥ → a∧b → a → a∨b → ⊤`, and `a∧b → b → a∨b`, plus all the implied edges, such as `a∧b → a∨b` and `⊥ → everything`.
2. `s = a`:
   * The sufficient candidates are `{⊥, a∧b, a}`, so **F↓ = {a}**.
   * The necessary candidates are `{a, a∨b, ⊤}`, so **F↑ = {a}**.
   * The frontiers meet, so the residue `a ∧ ¬a` is unsatisfiable. The statement is fully determined by the pool.
3. `s = a ∧ ¬b`:
   * No real candidate entails `s` (`a∧b`, `a` and `b` all fail), so **F↓ = {⊥}**. The search should report "no sufficient formalization in the pool" rather than emit `False`.
   * `s` entails `a`, `a∨b` and `⊤` (but not `b` or `a∧b`), so **F↑ = {a}**.
4. The residue is `a ∧ ¬⊥ ≡ a`, which is satisfiable.
   * The region `a` contains both `a ∧ b`, which violates `s`, and `a ∧ ¬b`, which satisfies `s`.
   * The pool can't tell these apart.
   * Adding the candidate `a ∧ ¬b` would close the gap. This is Proposition 20: more candidates can only shrink the residue.

### A6
* The 2 false **yes** answers make the oracle **unsound**. Only these can make the selection unsafe, because the search may walk across an edge it shouldn't and admit a violation.
* The 10 false **no** answers make it **incomplete**. They only stop a search early, so the selection is slack but still safe.

Paper 1 measured exactly this split: of 30 accepted checks, 22 were verified correct, 1 was wrong, and 7 were undecided.

### A7
Let `M` = "at least one method is configured" and `L` = "every configured method logs". The intent is `M ∧ L`. A pool of 5:
* three syntactically different forms of `L`: `∀ i < |ms|, logged(ms[i])`, `¬∃ i < |ms|, ¬logged(ms[i])`, and `|ms| = 0 ∨ ∀ i < |ms|, logged(ms[i])`. All three are equivalent to `L`.
* two forms of `M ∧ L`.

Majority vote picks the `L` cluster (3 > 2). But `L` is satisfied by a stage with **no** methods, which violates the intent. So `L ⊭ M ∧ L`, and the choice is unsafe. The residue `(⋀F↑) ∧ ¬(⋁F↓) = L ∧ ¬(M ∧ L) ≡ ¬M ∧ L ≡ ¬M` names the disputed case: "zero methods".

### A8
Expand `f(x ± h) = f ± h f' + (h²/2) f'' ± (h³/6) f''' + (h⁴/24) f⁽⁴⁾(ξ±)`. Adding the two expansions cancels the odd terms:
`f(x+h) + f(x−h) = 2f + h² f'' + (h⁴/24)(f⁽⁴⁾(ξ₊) + f⁽⁴⁾(ξ₋))`.
Subtract `2f(x)` and divide by `h²` to get the claim.

`f⁽⁴⁾` is continuous, so it is bounded near `x`, and the remainder is `≤ (h²/12)·sup|f⁽⁴⁾|`, which is `O(h²)`. That's the best possible: the leading error term is `(h²/12) f⁽⁴⁾(x)`, which is generally non-zero. To make precise statements about the *next* term, for example that the error is `(h²/12) f⁽⁴⁾(x) + O(h⁴)`, you need to expand further, which needs `f ∈ C⁶`. This is Paper 3's Remark A.3.

### A9
1. `A = [[4,1],[2,5]]`: `D = diag(4,5)` and `L + U = [[0,1],[2,0]]`, so `G = [[0, −1/4], [−2/5, 0]]`.
2. `λ² = (1/4)(2/5) = 1/10`, so `λ = ±0.316` and **ρ ≈ 0.32 < 1**. The iteration converges to the solution `x = 1/6`, `y = 1/3`.
3. `A = [[1,3],[2,1]]`: `G = [[0, −3], [−2, 0]]`, so `λ² = 6` and **ρ = √6 ≈ 2.45 > 1**.
4. In the first case the error shrinks by about 0.32 per step, so 50 steps reach machine precision. In the second case the true solution is (1, 1), and the error starts at `e₀ = (−1, −1)`. One can check that `e_{2k} = 6ᵏ e₀`. After 20 steps the error is `6¹⁰·(−1, −1) = (−60466176, −60466176)`, so the iterate is `(1, 1) + e₂₀ = (−60466175, −60466175)`, exactly the `#eval` output.

### A10
1. Doubles near 10¹⁶ are 2 apart, because `2⁵³ ≈ 9.007·10¹⁵ < 10¹⁶ < 2⁵⁴`.
   * `10¹⁶ + 1` is exactly halfway between 10¹⁶ and 10¹⁶ + 2. Round-half-to-even picks 10¹⁶, and the same happens on the second `+1`.
   * `1 + 1 = 2` is exact, and `10¹⁶ + 2` is representable.
2. With `n = 2²⁰`, `nu = 2⁻³³ ≈ 1.16·10⁻¹⁰`.
   * Recursive summation: `γ_{n−1} ≈ 1.16·10⁻¹⁰`.
   * Tree summation: `γ₂₀ = 20·2⁻⁵³/(1 − 20·2⁻⁵³) ≈ 2.22·10⁻¹⁵`, about 50,000 times smaller.
3. Two examples:
   * **Overflow:** `1e308 + 1e308` is `inf` in binary64, but FLX predicts `2e308·(1 + δ)`.
   * **Underflow:** `1e-200 * 1e-200` is `0` in binary64, a relative error of 1, far above `u`.

   An FLX-based bound needs a precondition, "no overflow or underflow occurs", stated in FLT terms.

### A11
1. **Circular.** The hypothesis is the conclusion. This is the purest form of specification drift.
2. **Wrong objects.** The source is about real matrices and real vectors. A theorem about complex matrices doesn't apply to the source statement without a stated bridge. The fix Paper 3 used is to take real inputs and complexify only in the spectral condition, through `algebraMap ℝ ℂ`.
3. **Stronger hypothesis than the source.** `‖G‖ < 1` implies `ρ(G) < 1`, but not the other way round. The theorem is true but *weaker* than the claim: it leaves out matrices with `ρ < 1 ≤ ‖G‖`.
4. Two problems:
   * `h' : 1 < 0` is inconsistent, so the theorem is **vacuous**.
   * More subtly, the spectral radius *over ℝ* only sees real eigenvalues. For `G = 2·(rotation by 90°) = [[0, −2], [2, 0]]`, the real spectrum is empty, so `spectralRadius ℝ G = 0 < 1`, yet the iteration diverges, since the complex eigenvalues are ±2i. This is the reason the spectral condition must be stated over ℂ.

---

## Part B

B1–B8: see `prereq-lean/Prereq/Solutions.lean`. It builds with no warnings. Some notes:
* **B3/B4.** "Sufficient" is preserved going **up** the Entailment Graph, to stronger formulas. "Necessary" is preserved going **down**, to weaker ones. This is why Paper 1's sufficient frontier is a *lower* boundary of the sufficient set, and its necessary frontier an *upper* boundary of the necessary set.
* **B7.**
  ```lean
  have h₁ := Specs.sumTo_closed n      -- 2 * sumTo n = n * (n + 1)
  have h₂ := Nat.le_mul_self n         -- n ≤ n * n
  rw [Nat.mul_succ] at h₁              -- 2 * sumTo n = n * n + n
  omega                                -- treats n * n as an atom
  ```
* **B8.** `rw [List.length_append, Nat.add_comm]` is 6 tokens of proof body (by Paper 2's tokenizer: `rw`, `[`, `List.length_append`, `,`, `Nat.add_comm`, `]`), against about 30 for the original. In Paper 2's terms, `L` goes up sharply. Heartbeats would also go down, because no induction is elaborated.

**B9.** The new candidate `TLS_JWT_IP` adds four edges: from `TLS_JWT_IP` to each of `TLS_JWT`, `TLS_IP`, `TLS` and `CRED`.
* The frontiers for `intentDefense` stay `F↓ = {TLS_JWT, TLS_IP}` and `F↑ = {TLS}`, and so does the residue.
* `TLS_JWT_IP` is sufficient, but strictly *stronger* than the existing sufficient frontier, so it is never one of the weakest.
* Proposition 20 says a bigger pool can only *shrink* the residue. It doesn't have to shrink. To shrink it you need a candidate *between* the frontiers, such as `mtls ∧ (jwt ∨ ipok ∨ otp)`.

(Checked by brute force over all 8 states.)

**B10.** Append to `smt/entailment.smt2`:
```smt
(push 1)
(assert (not (= (=> TLS TLS_JWT) (=> TLS JWT))))
(check-sat)   ; expected: unsat (the residual of TLS_JWT → TLS is equivalent to TLS → JWT)
(pop 1)
```
The residual is "what you must add to TLS to get TLS_JWT". Given TLS, that is exactly JWT, so `TLS → JWT`.
