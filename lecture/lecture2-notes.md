# Lecture 2: Propositions Are Types, Proofs Are Programs

*Introduction to Lean 4, lecture 2 of 2 · 60 minutes · undergraduates in CS and mathematics*

| | |
|---|---|
| **Slides** | [`slides/lecture2.html`](slides/lecture2.html), 25 slides. Press **F** for fullscreen and **P** to print or save as PDF. |
| **Code** | [`lean-intro/LeanIntro/Lecture2.lean`](lean-intro/LeanIntro/Lecture2.lean), with every example from the slides in slide order. It imports `Lecture1.lean`. |
| **Mathlib taster** | [`extras/MathlibTaste.lean`](extras/MathlibTaste.lean). Needs a Mathlib project, see the file header. |
| **Exercises** | Parts B–D of [`exercises.md`](exercises.md), with solutions in [`solutions.md`](solutions.md) |

## Learning objectives

By the end of the lecture students should be able to:

1. State the Curry–Howard correspondence and translate `→ ∧ ∨ ¬ ∀ ∃ =` into their type-theoretic counterparts.
2. Write short term-mode proofs in propositional logic.
3. Read the goal display (`hypotheses ⊢ target`) and use `intro`, `exact`, `apply`, `constructor`, `cases`, `rw`, `simp`, `omega`, `decide` and `induction`.
4. Prove simple properties of recursive functions by induction, including choosing a helper lemma.
5. Know where to continue learning: NNG, TPIL, FPIL, MIL and Zulip.

## Timing plan

| Time (min) | Slides | Segment |
|---|---|---|
| 0–3 | 1–2 | Title, recap, today's question (`add_comm`) |
| 3–15 | 3–6 | **Part I: Propositions as types** (term-mode proofs) |
| 15–41 | 7–15 | **Part II: Tactic mode**, live in VS Code |
| 41–55 | 16–22 | **Part III: Induction and worked examples** |
| 55–60 | 23–25 | Cheat sheet, Mathlib taster, resources, exercises |

**If you're short on time:** skip slide 21 (`add_comm` on built-in `Nat`) and the Mathlib slide (24). Do **not** skip the `MyNat` worked example (slides 19–20). It answers the question from the end of Lecture 1.

## Before the lecture

* Open `Lecture2.lean` in VS Code with the infoview visible. Tactic proofs only make sense when students *see the goal change* as you move the cursor line by line.
* A useful rehearsal: delete the proof of `MyNat.add_comm`, leaving `by sorry`, and practise re-doing it live.

---

## Part I: Propositions as types (min 3–15)

**Slide 2: Recap.** Restate the cliffhanger. Testing `two + two` tells us nothing about all `a b`, because there are infinitely many cases.

**Slide 4: Curry–Howard.** This is the conceptual centre of the course. Go through the table slowly and give the *computational* reading of each row:

* A proof of `P → Q` is a *machine* that turns proofs of `P` into proofs of `Q`.
* A proof of `P ∧ Q` is a *pair*.
* A proof of `P ∨ Q` is a *tagged* value: you know which side holds.
* `False` has no proofs, so `¬P := P → False` says "a proof of P would give me something impossible".
* A proof of `∀ x, P x` is a *function* that takes any `x` and returns a proof about it. This is why it's called a *dependent* function: the result type depends on the input.
* A proof of `∃ x, P x` is a pair: a witness together with evidence.

Then the punchline: **checking a proof = type-checking a program**. That's why the kernel can be small.

*Aside for mathematicians:* Lean's logic is classical when you want it (`Classical.em`). Curry–Howard doesn't force constructivism on you. We just don't need excluded middle today.

**Slide 5: First theorem.** Show that `theorem`/`def` have the same shape. `rfl` works because both sides *compute* to `4`, and the kernel evaluates them. **Demo:** change `4` to `5` and read the error message together. Introduce `sorry` as a legitimate tool for proof *sketching*.

**Slide 6: Term-mode logic.** Live-code `modus_ponens` and `and_swap`. Ask students to predict the term before you type it. For `or_swap`, point out that `match` on a proof is the same `match` as in Lecture 1.

*Common confusion:* "`hp` is a proof, not a boolean." Proofs are data you can pass around. Nobody evaluates `p` to true or false.

## Part II: Tactic mode (min 15–41)

From now on, **live in VS Code**. Put the cursor at the end of each tactic line and narrate the goal.

**Slide 8: Goal display.** Spend time on reading `h : p ∧ q ⊢ q ∧ p`: hypotheses above the turnstile, the target after it. The game metaphor works well: the goal is the board position and tactics are moves.

**Slide 9: `intro` / `exact` / `apply`.** Make the point that the tactic proof *builds* the term-mode proof from slide 6. If time allows, add `#print imp_trans_tac` to show the generated term.

*Pitfall:* students try `exact hqr` when the goal is `r`. `hqr` has type `q → r`, not `r`. Explain the difference between `apply`, which leaves `q` as a new goal, and `exact hqr (hpq hp)`.

**Slide 10: `constructor` / `cases`.** Cover structured `cases … with | intro hp hq =>`. Explain the focusing dot `·`. Mention `obtain ⟨hp, hq⟩ := h` and `rcases` as more compact alternatives students will see in Mathlib.

**Slide 11: `¬` and `↔`.** The key trick is that `¬p` *is* `p → False`, so `intro` works on it. `↔` is a structure with two fields, so `constructor` splits it.

**Slide 12: Quantifiers.** `intro n` reads as "let n be arbitrary". A witness for `∃` is supplied with the anonymous constructor `⟨7, _⟩`. `refine ⟨7, ?_⟩` leaves a hole (`?_`) as a new goal. In the last example, `by omega` runs inside a term, which shows that term mode and tactic mode can be mixed freely.

**Slide 13: `rw`.** Rewriting is left-to-right by default, rewrites *all* instances of the instantiated pattern, and finishes by trying `rfl`. Show `←` for right-to-left.

*Pitfall:* `rw` fails with "motive is not type correct" or "did not find instance of the pattern". Usually the term in the goal doesn't *syntactically* match. Look at the goal carefully, or use `simp only`.

**Slide 14: `simp`.** `simp` is a rewriting engine with a curated lemma set. `simp only [...]` is predictable. `simp?` prints a `simp only` call you can paste in. The advice on the slide (use plain `simp` only to *finish* a goal) is a Mathlib style rule that also prevents fragile proofs.

**Slide 15: `omega` / `decide`.** These are decision procedures, so they either solve the goal or fail with no partial progress. Be clear about their limits: `omega` handles **linear** integer and natural-number arithmetic, so no `x * y`. `decide` only handles **closed** decidable statements: `∀ n : Nat, …` is not decidable by evaluation.

**Slide 16: Case analysis on data.** `cases` works for any inductive type. `<;>` is a combinator. The `succ k` case motivates induction: we know nothing about `k`.

## Part III: Induction and worked examples (min 41–55)

**Slide 18: Induction.** Connect to paper induction: *base case* and *inductive step with hypothesis*. Technically `induction` applies the type's **recursor** (`Nat.rec`), and a proof by induction *is* a structurally recursive function that returns proofs. Present the recipe as a slogan: **unfold, use ih, tidy up.**

**Slides 19–20: `add_comm` for `MyNat`.** **Do this live, without looking at the slides.**

1. Start with `theorem add_comm (m n : MyNat) : m + n = n + m := by induction n with …`
2. In the `zero` case the goal is `m + zero = zero + m`. `rw [add_zero]` works, but then we're stuck on `m = zero + m`. *We need a lemma*, so go and prove `zero_add` (slide 19).
3. In the `succ` case, after `rw [add_succ, ih]` we're stuck on `succ (n + m) = succ n + m`. *We need another lemma*: `succ_add`.
4. Come back and finish.

This "get stuck → state a lemma → prove it → resume" loop is how real formalisation works. Doing it live is more valuable than presenting the finished proof.

Why induct on `n` and not `m`? Because `add` recurses on its **second** argument, so `n + succ m` unfolds and `succ m + n` doesn't. Choosing the induction variable to match the recursion is the single most useful heuristic for beginners.

**Slide 21: `Nat.add_comm`.** The built-in `Nat` shows the successor case as `n + 1`. Point out the naming convention (`Nat.add_assoc`, `Nat.add_right_comm`) and lemma search (`exact?`, Loogle). Finish with `omega` proving it in one word. Proving things by hand is for learning. In practice you use the library and automation.

**Slide 22: List reverse.** If you try `myReverse (myReverse xs) = xs` directly, the `cons` case gets stuck at `myReverse (myReverse xs ++ [x]) = x :: xs`. The missing ingredient is `myReverse_append`, and with it the proof is one `simp` call. Stress that `simp [myReverse]` unfolds the *definition* through its equation lemmas.

## Wrap-up (min 55–60)

**Slide 23: Cheat sheet.** Suggest students print it. It's organised by *what the goal or hypothesis looks like*, which is how you choose a tactic.

**Slide 24: Mathlib.** This is a teaser only. `ring`, `linarith`, `positivity` and `norm_num` cover most routine algebra.

**Slide 25: Resources.** Recommend the Natural Number Game first, then *Theorem Proving in Lean 4* for the theory, or *Mathematics in Lean* for mathematics. Point to Zulip `#new members` for help, and tell students it's friendly. The box on the same slide assigns the exercises: Parts B–D. D1 (`MyNat` associativity) closely mirrors the worked example, and D4 (tree mirror) is the challenge.

---

## Likely questions

* **"Is `rfl` a tactic or a term?"** Both. There's a term `rfl : a = a` and a tactic `rfl` that tries it, along with other reflexivity lemmas.
* **"How does `simp` know what to do?"** Lemmas tagged `@[simp]`, oriented left-to-right towards a simpler normal form.
* **"What about classical logic / proof by contradiction?"** It's available (`Classical.byContradiction`, the `by_contra` tactic in Mathlib). We didn't need it today.
* **"Can automation prove anything?"** No. First-order logic is undecidable and arithmetic is incomplete. Tactics like `omega` decide useful *fragments*. AI provers add heuristic search on top, and the kernel still checks the result.
* **"Why does `decide` time out on big numbers?"** It evaluates by kernel reduction. Use `norm_num` (Mathlib) or `omega` instead.
* **"`rw` says 'motive is not type correct'."** You're rewriting a term that other parts of the goal depend on. Try `simp only [h]`, or restructure the proof. (This is rare in beginner exercises.)

## Assessment ideas (beyond the exercise sheet)

* Ask students to formalise a statement from another course, statement only with `sorry` as the proof. Then discuss whether the formal statement *means* what the informal one says. That's the autoformalisation fidelity problem from Lecture 1, slide 7, made concrete.
* Pair exercise: one student writes a `sorry`'d statement and the other proves it.
