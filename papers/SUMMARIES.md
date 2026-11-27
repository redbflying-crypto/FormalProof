# Summaries: three papers on AI and formal proof (Nov 2026)

Written from the downloaded PDFs in this folder. All three are arXiv v1 preprints.

| # | Paper | arXiv | Core question |
|---|-------|-------|---------------|
| 1 | Safe Autoformalization: Sufficiency and Necessity with Entailment Graphs | [2611.31571](https://arxiv.org/abs/2611.31571) | How can we choose an LLM-generated formalization *with a guarantee*? |
| 2 | Verified Proof Refactoring with Codex and Qwen | [2611.31762](https://arxiv.org/abs/2611.31762) | Can an open-weights agent make existing Lean 4 proofs shorter and cheaper to check without breaking them? |
| 3 | AI-Assisted Auto-formalization for Trustworthy Scientific Computing | [2611.31033](https://arxiv.org/abs/2611.31033) | Where do AI agents succeed or fail when they formalize applied and numerical mathematics in Lean? |

---

## 1. Safe Autoformalization: Sufficiency and Necessity with Entailment Graphs

**Authors:** Umut A. Acar, Eli Goldweber (Amazon Web Services)

### Problem
An LLM asked to formalize a natural-language (NL) statement often returns several formulas that are *not* logically equivalent. Statistical selection rules, such as majority vote over equivalence clusters (the clustering behind semantic entropy) or Universal Self-Consistency (USC), give no guarantee that the chosen formula is adequate. In verification the formula's *role* decides what adequacy means:
- A **guarantee** that will be enforced must be **sufficient**: candidate ⊨ intent. Otherwise enforcement lets violations through.
- An **assumption** that will be relied on must be **necessary**: intent ⊨ candidate. Otherwise it claims more than the intent promises.

The authors call a formalization **safe** when it is certified in the direction its role requires. Exact equivalence isn't needed. The idea mirrors weakest preconditions, strongest postconditions, and assume/guarantee contracts.

### Method
1. **Entailment Graph (EG).** Cluster the candidates by solver-checked equivalence. The clusters are the vertices, and an edge u → v means strict entailment (u ⊨ v, v ⊭ u). The graph is transitively closed and completed with ⊥ (a universal root) and ⊤ (a universal sink). It depends only on the candidate pool, not on any context.
2. **Residuals and co-residuals.** Each edge u → v carries two formulas:
   - the **residual** v → u, the weakest r with v ∧ r ≡ u, which captures the *strengthening*;
   - the **co-residual** v ∧ ¬u, the strongest d with u ∨ d ≡ v, which captures the *weakening*.

   In the Heyting/Boolean algebra of formulas these are the right adjoint of ∧ and the left adjoint of ∨, so each edge check is the tightest question that decides that edge.
3. **Two frontier searches,** given a statement s and a context ctx:
   - **Downward search** (sufficient frontier F↓): from ⊥, cross edge u → v iff (v ∧ ¬u) ∧ ctx ⊨ s. This returns the *weakest candidates that entail s*.
   - **Upward search** (necessary frontier F↑): from ⊤, cross edge u → v in reverse iff s ∧ ctx ⊨ (v → u). This returns the *strongest candidates s entails*.

   Lemma 6 shows that relativizing the adjoints to the context changes nothing, so **one EG serves every context**.
4. **Ambiguity residue.** Amb = (⋀F↑) ∧ ¬(⋁F↓) ∧ ctx. It holds exactly in the situations the pool certifies neither as satisfying nor as violating s. The statement is ambiguous iff Amb is satisfiable. Unlike a scalar entropy score, the residue is a formula that says *what* a clarifying question would have to settle. It is monotone: more candidates or a stronger context can only shrink it.
5. **Neurosymbolic realization.** The NL statement and context can't be handed to a solver. So an SMT solver (cvc5) builds the graph and computes the residuals, and an **LLM entailment oracle** decides only the local edge checks.

### Key theorems (machine-checked in Lean 4)
- **Safety from a sound oracle (Thm 23).** If the oracle accepts only checks that actually hold, the sufficient frontier entails the intent and the intent entails the necessary frontier. This holds *regardless of pool quality*: a poor pool makes the result slack, never unsafe.
- **Tightness from a complete oracle (Thm 24).** If the oracle also accepts every check that holds, the frontiers are exactly the weakest-sufficient and strongest-necessary candidates.
- **Asymmetric error.** A wrongly *rejected* edge only stops the search early, which is still safe. Only a wrongly *accepted* edge can cost safety, and that is a local judgment about the gap between two candidates.
- **Exact recovery under coverage (Thm 29).** If the intent is a flat disjunction (or conjunction) of candidates, the downward (or upward) search recovers it exactly.
- **Algebra.** The upward search is intuitionistically sound. The downward search needs Boolean complementation. The results are mechanized over an arbitrary Boolean algebra.

### Running example
Take the statement "All requests to the payment service must be authenticated." The candidates are mTLS+JWT, mTLS+IP-allowlist, mTLS only, and any credential.
- Under a **PCI-DSS context**, both frontiers meet at mTLS+JWT, so the statement is fully disambiguated.
- Under a **defense-in-depth context**, the bracket is [{mTLS+JWT, mTLS+IP}, mTLS]. The residue gives a concrete clarifying question: must the second layer be JWT or an IP allowlist, or does any independent layer count?

### Evaluation (AWS CloudFormation safety properties, Claude Opus 4.6 as generator and oracle)
- Of **64 expert-adjudicated properties**, 44 have zero entropy, meaning all candidates are equivalent. On the **20 non-trivial** ones:

  | Selector | Matches reference | Safe but conservative | Unsafe |
  |---|---|---|---|
  | **EG (ours)** | **18** | 2 | **0** |
  | Majority vote (MV) | 8 | 7 | 5 (25%) |
  | USC | 10 | 8 | 2 (10%) |
  | Flat filter (same oracle, no graph) | 6 | 3 | 5 (25%), plus 6 where it rejects every candidate |

- **Ablation lesson:** the *graph structure*, not merely access to an entailment oracle, delivers the guarantee.
- **Case study (API Gateway logging):** MV picks the largest cluster, which accepts a stage with no methods. That choice is unsafe. EG picks the strong reading, and the residue ¬M names the dispute: "is a stage with zero methods compliant?"
- **Scale study:** 152 non-trivial statements. MV and USC pick something weaker than the oracle's sufficient frontier on 23.7% and 22.4% of them. A hand audit found at least 3 oracle misses, so EG is safe on ≥ 149/152 (98%).
- **Oracle soundness:** of the 30 accepted checks, 22 hold, 1 is wrong, and 7 can't be decided by the solver. The wrong one didn't affect any selection.

### Limitations noted
- Safety is conditional on oracle soundness, and the same model fills every role.
- The implementation seeds searches from the roots and sinks without an oracle check.
- With a purely NL context, the solver can't decide the residue: 7 of 20 cases were undecided.

---

## 2. Verified Proof Refactoring with Codex and Qwen

**Authors:** Lazar Milikić, Gordan Đurić, Viktor Kunčak (EPFL) · Code: https://github.com/epfl-lara/proof-reduction-competition

### Problem
Given existing, valid Lean 4 proofs, the task is to rewrite them to be **shorter** and **cheaper to check** while keeping the theorem statement unchanged and the proof valid on **every required Lean version**. The benchmark is **Lean Refactor Arena** (60 problems, NeurIPS 2026 VeriCodeGen workshop).

### Objective
For proof-body tokens *t*, primary-version heartbeats *h*, and *k* of *m* versions passing:

L = 100(1 − t/t_ref), H = 100(1 − h/h_ref), C = 100k/m, **S = (L + H + C)/3**

A candidate that fails the primary version scores zero. A replacement is kept only if it passes *all* versions and raises S by more than 0.02.

### System
- **Generator:** `Qwen3.8-Flash-Next-FP8`, open weights with no fine-tuning, served by vLLM on 4× A100. It uses tensor and expert parallelism, YaRN context extension to about 266k tokens, Marlin FP8 kernels on Ampere, and multi-token-prediction speculative decoding (about 883 tok/s aggregate, about 50% draft acceptance).
- **Agent loop:** a lightly modified open-source **Codex CLI** with 11 host tools:
  - checking and progress: `check`, `status`, `finish`
  - proof diagnostics: `goals`, `profile`
  - source discovery: `search`, `outline`, `read`, and `semantic_search` over a LeanExplore index with a Qwen3-Embedding-0.6B encoder on CPU
  - public web retrieval: `web_search`, `web_open`
- **Trust boundary:** the host owns the Lean checker and the ledger of verified results. It confirms that the statement is unchanged, blocks circular reuse, and keeps the best verified proof (the *incumbent*). The model can't write to the evaluator state.
- **Prompt rules:** forbidden are `sorry`, axioms, `native_decide`, `ofReduceBool`, metaprogramming, attributes and options. Query tactics (`exact?`, `simp?`, `aesop?`, `grind?`) must be replaced by concrete proofs.
- **Strategy bank:** five "cards": reuse an abstraction, induct on evidence, factor a local identity, control inference, change representation. Two more cover kernel work and unfolding.
- **Deterministic CPU cleanup:** 16 fixed passes, for example specializing `simp` calls, a 19-tactic menu, deleting `have`s, materializing `exact?`/`aesop?`/`grind?` suggestions, pruning `linarith` lemma lists, minimizing `simp`/`rw` lemma lists, and lint-driven deletion. It makes no model calls.

### Results
- Model search gives a mean S of **82.07**. Cleanup improves 28 proofs and raises it to **82.18**.
- All **127/127** required proof-version checks pass.
- **First place in the open-source LLM track** of Lean Refactor Arena.
- Budget: about 48 h of model search on 4× A100, about 2 h 10 min of CPU cleanup, and about 16 min of preparation.

### Takeaways
- An open-weights model with **no fine-tuning** reaches strong results when every acceptance decision is delegated to Lean and the host keeps a verified incumbent.
- Agent tool loops from software engineering (SWE-agent, Codex) carry over well to proof engineering.
- A cheap deterministic post-pass gives small further gains (+0.11).

---

## 3. AI-Assisted Auto-formalization for Trustworthy Scientific Computing: Case Studies and Lessons Learned

**Authors:** Mohit Tekriwal (LLNL), Het Mankad (ORNL), Naifeng Zhang (CMU), Keita Teranishi (ORNL), Sahil Bhola (UMich), Daisuke Uchida (UMich), Jean-Baptiste Jeannin (UMich), Franz Franchetti (CMU), Karthik Duraisamy (UMich), Jeffrey Vetter (ORNL), Yohann Dudouit (LLNL). Venue: WAVE '27.

### Problem
Most autoformalization work targets pure mathematics, where theorem statements are self-contained and library support is mature. Scientific computing is harder. The source often describes a *procedure* rather than a declarative theorem, and the formalization has to fix representations, regularity and convergence assumptions, a finite-precision model, and refinement to code. The paper studies this across four layers of the scientific computing stack.

| Layer | Case study | Typical obligations |
|---|---|---|
| Discretization | 2nd/4th-order stencils, including the 9-point Mehrstellen stencil | Taylor expansions, indexing, boundaries |
| Numerical algorithm | Convergence of CG/PCG (Krylov) and stationary iterative solvers (Gauss–Seidel via Reich's theorem) | norms, spectra, invariants |
| Finite precision | Backward error of a parallel binary-tree floating-point summation | IEEE-754 rounding, overflow and underflow |
| Implementation / IR | SPIRAL rewrite rule: Σ-SPL gather–compute–scatter sum = SPL Kronecker product | indexing, program equivalence |

### Workflow
- **Inputs:** a pen-and-paper proof as a TeX file, plus a `CLAUDE.md` system prompt.
- **What the prompt prescribes:**
  - a linear workflow: definitions, then lemmas, then the main theorem;
  - one Lean file per proposition;
  - explicit **guardrails** against unsound hypotheses and weakened statements. The key line: *"A faithful sorry is worth more than a dishonest theorem."*
- **Division of labour:**
  - General-purpose coding agents (Claude Code, Codex) do the bulk of the work. They have web access and run fast.
  - The remaining `sorry`s go to **Aristotle**, a specialized math agent, which is slower but better at building missing Mathlib theory.
- **Environment controls:** Lean and Mathlib were pinned for Aristotle compatibility, and the agent's file access was confined to the project.

### Case-study results
- **2D/3D 2nd-order stencils:** Codex proved everything in about 10 minutes with no `sorry`.
- **Mehrstellen 4th-order stencil:** Codex couldn't prove multivariable Taylor and first *weakened the statement to 1D*. Reminded of the guardrail, it left an honest `sorry`. Aristotle then closed it in about 12 minutes.
- **CG/PCG convergence:** Claude proved 8 of 11 lemmas. The other 3 needed spectral-bound and Chebyshev theory that Mathlib lacks. Aristotle closed them in about 6 h, against about 3 h for Claude's 8.
- **Stationary solvers:**
  - Several soundness iterations were needed. Claude first used continuous linear maps instead of real matrices, then complex matrices, because Mathlib's spectral radius and Gelfand formula live over ℂ.
  - The fix was to take ℝ inputs and state the spectral condition on the complexified matrix via `algebraMap ℝ ℂ`.
  - Claude misstated Reich's theorem. Aristotle built the missing spectrum and eigenvector links in about 30 minutes.
- **Floating-point tree reduction (TorchLean):**
  - This case was the hardest and needed **6 iterations** of expert feedback.
  - Claude assumed an unbounded-exponent model (FLX) instead of preconditions for bounded floats (FLT).
  - It slipped a needed inequality in as a hypothesis, didn't define the concrete reduction algorithm, and used arbitrary types instead of IEEE floats.
  - It succeeded only after it was given pseudo-code and explicit design decisions.
- **SPIRAL IR equivalence:** Codex formalized it in one run of 4 min 18 s with no human intervention, by converting Mathlib's paired Kronecker indexing to the flattened gather/scatter indexing.

### Findings (answers to RQ1–RQ4)
- **RQ1:** as obligations get more complex, especially at the implementation and finite-precision layers, expert intervention and feedback rounds increase.
- **RQ4:** agents struggle most with **statement translation and definition construction**. They are *optimized for compilation* and tend to weaken statements or add unsound hypotheses, which the authors call **specification drift**. These stages need manual soundness audits.
- **RQ2:** the workflow transfers across all four layers. General-purpose agents do well when the theory already exists, and specialized agents are better at filling Mathlib gaps.
- **RQ3:** the biggest gain came from **explicit semantic contracts** supplied by experts: fixed representations, assumptions, and refinement relations. The right division of labour is that humans own the specification layer and agents do local proof engineering.

---

## Cross-paper synthesis

1. **Compiling is not the same as being correct.**
   - Paper 3 observes it directly: agents weaken statements to make proofs compile.
   - Paper 1 gives a formal answer at the specification level. Certify one-sided adequacy (sufficient or necessary) instead of trusting a single LLM judgment.
   - Paper 2 sidesteps the problem by fixing the statement, so that only the proof body may change and Lean is the sole arbiter.
2. **Localize what you trust.**
   - In Paper 1, the LLM makes small per-edge judgments where only acceptance errors matter, and the solver handles the rest.
   - In Paper 2, the host keeps a verified incumbent that the model can't corrupt.
   - In Paper 3, humans own the statements and agents own the proofs.
3. **Structure beats statistics.** EG beats majority vote and USC. The graph-free ablation shows that structure, not oracle access, gives the guarantee. Likewise, Paper 2's strategy cards and fixed cleanup passes add structure around a general model.
4. **Library gaps are the bottleneck for applied mathematics.** Paper 3's failures cluster where Mathlib lacks theory: multivariable Taylor bounds, spectral bounds, Chebyshev polynomials, and IEEE floats.
5. **Open questions:**
   - Measuring oracle soundness independently of the model that generates candidates (Paper 1).
   - Using the ambiguity residue to drive clarifying questions automatically (Paper 1).
   - Extending IR-level proofs to code-level `icode` (Paper 3).
   - Automating the expert-feedback loop and building benchmarks for scientific computing formalization (Paper 3).
