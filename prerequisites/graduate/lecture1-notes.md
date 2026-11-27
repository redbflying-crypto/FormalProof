# Graduate Lecture 1: Specifications as a Lattice

*Entailment, adjunctions and certified selection of autoformalizations · lecture 1 of 2 · 90 minutes · first-year graduate students (CS, logic or applied mathematics)*

| | |
|---|---|
| **Slides** | [`slides/lecture1.html`](slides/lecture1.html): 31 timed slides plus 3 appendix slides (34 in all). **F** fullscreen, **T** theme, **P** print/PDF. |
| **Lean** | [`Graduate/Algebra.lean`](../prereq-lean/Prereq/Graduate/Algebra.lean) (Galois connections, residuals, the three-element chain) and [`Graduate/Frontier.lean`](../prereq-lean/Prereq/Graduate/Frontier.lean) (the searches and their soundness). Core Lean 4.36.0, no Mathlib; `lake build` checks everything. |
| **SMT** | [`smt/eg_build.py`](../smt/eg_build.py): builds the Entailment Graph and runs both searches with Z3 as the oracle. Needs `pip install z3-solver`. |
| **Problems** | [`problems.md`](problems.md): P1–P6 and L1–L5 after this lecture; mini-projects M1–M5. Solutions in [`solutions.md`](solutions.md). |
| **Assumed** | First-order logic (syntax, structures, soundness and completeness); basic order theory (posets, lattices); reading Lean or another proof assistant. The two beginner lectures in [`../beginner/`](../beginner/) cover the intuition if a student needs it. |
| **Paper** | Acar & Goldweber, *Safe Autoformalization: Sufficiency and Necessity with Entailment Graphs*, arXiv 2611.31571. |

## Learning objectives

By the end, students can:

1. State the selection problem precisely: candidates, roles, and why one-sided adequacy (sufficient or necessary) replaces equivalence.
2. Place an entailment query in the decidability landscape and say what a solver's `sat`, `unsat` and `unknown` certify.
3. Define Heyting, co-Heyting and Boolean algebras and Galois connections. Prove that residual and co-residual are adjoints, with their "weakest" and "strongest" characterisations.
4. Prove that the co-residual decomposition is equivalent to excluded middle, and exhibit a Heyting algebra where it fails.
5. Prove Paper 1's safety theorem (Thm 23) by induction on reachability, and explain the asymmetry between false acceptances and false rejections.
6. Explain what the ambiguity residue certifies, and why first-order quantification makes it richer than the propositional picture.
7. Critically assess the empirical evaluation: sample sizes, intervals, correlated errors, and the conditional nature of the guarantee.

## Timing plan

| Minutes | Slides | Segment |
|---|---|---|
| 0–5 | 1–3 | Title, goals, the problem stated precisely |
| 5–13 | 4–7 | **Part I: Semantics and decidability** |
| 13–36 | 8–15 | **Part II: Heyting algebras and Galois connections** (Lean on slides 12–14) |
| 36–70 | 16–25 | **Part III: Entailment Graphs and frontier search** (proofs on slides 18, 20–23; Z3 demo on 24–25) |
| 70–86 | 26–30 | **Part IV: Structure versus statistics** (5-minute discussion on slide 29) |
| 86–90 | 31 | Summary and assignment |
| (optional) | 32–34 | Appendix: Lemma 6 proof, costs, references |

**60-minute version** (for a 1-hour slot):
* Skip slide 6 (decidability table) and slide 15 (program logic): mention each in one sentence.
* Present slide 13 (the excluded-middle equivalence) as a statement only and assign L3.
* Merge slides 21 and 22: show the two `#print axioms` lines and state the asymmetry.
* Shorten Part IV to slides 28 and 29, with no discussion break.

**If you are running late**, cut in this order: slide 30 (literature), slide 15, the board proof on slide 11 (leave it on the slide).

## Before the lecture

* Run `lake build` in `prereq-lean/` (it takes a minute or two from a clean checkout). Open `Graduate/Algebra.lean` and `Graduate/Frontier.lean` in VS Code with the infoview visible.
* Run `python smt/eg_build.py` once so that Z3 is warm and you have seen the output (it takes about a second).
* Have a board ready for three proofs: the residual adjunction (slide 11), Thm 23 (slide 20), and the first-order countermodel (slide 25).
* Students should have read Paper 1 §§1–3 before the session; say so in the announcement.

---

## Slide-by-slide notes

### Opening (min 0–5)

**Slide 3: the problem stated precisely.** Write the two roles on the board, and keep them up all lecture:

  *guarantee:* c ∧ ctx ⊨ s  *assumption:* s ∧ ctx ⊨ c.

Stress that *s* is not a formula: it is the intended meaning of an English sentence. Every guarantee in the paper is either about formal objects (decided by the solver) or *conditional* on an oracle that reads English. Ask: "Which weakest-precondition fact does this remind you of?" (A precondition you *establish* must imply wp; a postcondition you *rely on* must be implied by sp.)

### Part I: Semantics and decidability (min 5–13)

**Slide 5.** Quick. The point for later is that a `sat` answer comes with a checkable model, while `unsat` is only as trustworthy as the solver, unless it emits a proof. That sets up Lecture 2's trust-base discussion.

**Slide 6: decidability.** Don't dwell on the table; use it to locate Paper 1.
* CloudFormation properties quantify over resources but rarely need arithmetic beyond linear constraints, so the solver almost always answers.
* Plant the "7 of 20 undecided" number now; it returns on slide 29.
* If asked: EPR is decidable because Skolemization introduces only constants, so the Herbrand universe is finite.

**Slide 7: Lindenbaum–Tarski.** The important sentence is the sub-bullet: **the pool is a sub-poset, not a sub-lattice.** The join of two candidates is usually not a candidate. This is why the searches return *antichains* (frontiers), and why the first-order twist on slide 25 can happen.

### Part II: Heyting algebras and Galois connections (min 13–36)

**Slide 9.** Give the open-sets example aloud: U ⇒ V = interior((ℝ ∖ U) ∪ V). Problem P2 asks students to compute ¬¬(ℝ ∖ {0}) = ℝ. The "exam question" box previews slide 13: the co-residual problem is not about notation.

**Slide 10: Galois connections.** Prove the unit and counit on the board (one line each). Mention abstract interpretation: anyone who has taken a static-analysis course has seen α ⊣ γ.

**Slide 11: residual and co-residual (board proof).** Prove the residual half fully:
1. v ∧ (v ⇒ u) = v ∧ u, by P2.1;
2. v ∧ u = u, because u ≤ v;
3. weakest: if v ∧ r ≤ u then r ≤ v ⇒ u, by the adjunction.

Then say "dually" for the co-residual, and point at the word **Boolean**: in a Boolean algebra v ∖ u = v ∧ ¬u, and that identity is the whole issue. Use the payment example to make "residual = what to add, co-residual = what is admitted beyond" concrete.

**Slide 12: Lean.** Show `residual_gc` (pure currying, a term proof) next to `coresidual_gc` (needs `Classical.em`). Hover over `#print axioms` in the infoview. Ask: "Is the classical step an artefact of this proof, or necessary?"

**Slide 13: the equivalence with excluded middle.** The forward direction is the instructive one: instantiate u := p and v := True. Emphasise that the *equivalence* is proved with **no axioms**, so it is a genuine reverse-mathematics fact. Assign L3, which does the same for Theorem 7 itself.

**Slide 14: the three-element chain.** Draw the chain. Compute ¬½ = ½ ⇒ ⊥ = ⊥ (the largest c with c ∧ ½ ≤ ⊥ is ⊥). Then u ∨ (v ∧ ¬u) = ½ ∨ ⊥ = ½ ≠ ⊤.
* The co-Heyting difference ⊤ ∖ ½ = ⊤ does restore v. So finite Heyting algebras have a correct co-residual; it simply isn't the formula v ∧ ¬u.
* `decide` checks all 27 triples of both adjunctions.

**Slide 15: program logic.** One minute: sp ⊣ wlp, assume/guarantee. The table is the reason "safe" is role-relative. If short of time, skip.

### Part III: Entailment Graphs and frontier search (min 36–70)

**Slide 17: definitions.** Two facts to state explicitly, because the proofs use them:
1. the graph is **transitively closed** with ⊥ and ⊤ added;
2. Suf is a **down-set** and Nec an **up-set**.

The SVG is the Hasse diagram (transitive reduction) for readability; the searches in Paper 1 walk the reduction too.

**Slide 18: Theorems 7 and 8.**
* Prove 8 on the board in one line (modus ponens).
* For 7, split on em(u).
* Lemma 6 is in the appendix (A1) and is Problem P3; say only "the context relativises cleanly, so one graph serves every context".

**Slide 19: the searches.** The inductive `Down` is the key modelling decision: it describes the *reachable set* of any fair execution of the loop, so the proof never mentions loop invariants or termination. Ask: "Is the result deterministic?" (The reachable set is; the order of visits isn't.)

**Slide 20: Theorem 23 (board proof).** Write the invariant "every reached node is sufficient", then:
* **base:** ⊥ is vacuously sufficient;
* **step:** given u sufficient and the edge check (v ∧ ¬u) ∧ ctx ⊨ s, split a model of v ∧ ctx on whether it satisfies u.

Then show the Lean proof: it is exactly this. Stress what is *not* assumed, namely anything about the pool.

**Slide 21.** The two `#print axioms` lines are the punchline of Part II made concrete. Paper 1 states the asymmetry in prose; here the kernel reports it.

**Slide 22: asymmetry and tightness.** Two points.
1. `sound_of_fewer`: soundness is downward-closed in the oracle. So "be conservative" is always safe, and safety is a **precision** requirement. The reject-everything oracle is sound and useless.
2. The "why a graph?" box. With a transitively closed graph and a complete oracle, the single edge ⊥ → v suffices, so `down_complete` is almost trivial. The graph earns its keep because the *questions* it asks are local, and LLM precision degrades with question size. The flat-filter ablation is the paper's evidence. Make clear this is an empirical claim about LLMs, not a theorem.

**Slide 23: residue.** Read `decided_outside_residue` aloud: inside ctx and outside Amb, s holds iff some sufficient-frontier candidate holds. So Amb is *exactly* the region of uncertainty, given sound frontiers. Contrast with semantic entropy: a number, with no direction and no witness.

**Slide 24: Z3 demo (live, 3 minutes).** Run `python smt/eg_build.py`. Walk through the output:
* 17 solver calls to build the graph;
* 8 oracle calls for both searches;
* F↓ = {TLS_IP, TLS_JWT} and F↑ = {TLS}, matching the beginner lecture's propositional answer.

Then the surprise: Amb ∧ intent is **sat**.

**Slide 25: the first-order twist (board).** Draw two requests:

| request | mTLS | JWT | IP |
|---|---|---|---|
| r₁ | ✓ | ✓ | ✗ |
| r₂ | ✓ | ✗ | ✓ |

Each request has *a* second layer, so the intent holds, but neither ∀JWT nor ∀IP holds. In propositional logic (one request) the residue would be empty. Theorem 29 needs the intent to be a flat disjunction of candidates, and ∀(a ∨ b) is not ∀a ∨ ∀b. Problem P5 asks which candidate would close the gap (the intent itself).

### Part IV: Structure versus statistics (min 70–86)

**Slide 27: baselines.** The key argument: all three statistical selectors are invariant under reversing the order, so they cannot be safe by construction for a one-sided role. Frequency measures the *sampler's* beliefs. Make the API Gateway case concrete: the largest cluster's reading accepts a stage with zero methods.

**Slide 28: results.** Read the table; don't over-interpret yet.

**Slide 29: critical reading (5-minute discussion).** Put students in pairs. Prompt: "Design an experiment that measures oracle soundness independently of the generator." Good answers:
* use a different model as oracle;
* use formal stand-ins for the intent (as in our demo), so that ground truth is decidable;
* adversarially perturb residual formulas;
* report precision with intervals, stratified by residual size.

The numbers on the slide:
* 0/20 unsafe has a 95% Wilson upper bound of 16.1%;
* MV's 5/20 has CI [11.2%, 46.9%];
* oracle precision 22/23 = 95.7%, CI [79.0%, 99.2%].

**Slide 30: literature.** Version spaces are the most illuminating connection: S and G boundaries bracket the target concept, as F↓ and F↑ do, and candidate elimination shrinks the gap with labelled examples, as clarifying questions would shrink Amb. Problem P6.3 is open.

### Close (min 86–90)

**Slide 31.** Read the five points. Assignment: Paper 1 in full; P1–P6, L1–L5; extend `eg_build.py` with a fifth candidate and *predict* the frontiers before running it.

### Appendix

* **A1 (Lemma 6).** Full proof; it is also P3.
* **A2 (costs).** Useful if someone asks about scale. 152 statements were feasible because the solver work is offline and per-pool.
* **A3.** References.

---

## Likely questions

* **"Isn't oracle soundness just assuming the answer?"** No. It is a *local* assumption about small questions (one residual at a time), which can be measured and improved separately. The theorem converts local precision into global safety, independent of the pool. That is the same structure as LCF: trust a small component and derive trust in the whole.
* **"Why not ask the oracle about ⊥ → v directly?"** You can, and with a complete oracle that suffices (`down_complete`). The paper's ablation suggests LLMs are much less precise on such global questions. The graph is a *prompting strategy* with a correctness proof.
* **"Does the Lean model match the paper's?"** Ours is semantic (`σ → Prop`), and the paper's is an arbitrary Boolean algebra. Ours proves soundness and one half of tightness; the full Theorem 24 is mini-project M2. The intuitionistic/classical split is the same in both.
* **"Can the residue be used to generate the clarifying question automatically?"** A model of Amb *is* a scenario to show a human. Choosing the most informative one is open (P6.3), and close to active learning.
* **"What if the solver returns `unknown` on an edge?"** Treat it as "no edge" when building the graph. The searches then cross fewer edges, which costs tightness, not safety, provided the edges you do include are real.

## Board plan

| Board | Content | Keep until |
|---|---|---|
| Left | the two roles: c ∧ ctx ⊨ s and s ∧ ctx ⊨ c | end |
| Middle | residual proof (slide 11), then Thm 23 proof (slide 20) | slide 23 |
| Right | the three-element chain (slide 14), then the two-request countermodel (slide 25) | end |
