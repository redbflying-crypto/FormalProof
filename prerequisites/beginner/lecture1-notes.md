# Lecture 1: When Is a Formula Right? Logic and Order for Specifications

*Before you read the papers, lecture 1 of 2 · 60 minutes · beginner undergraduates (CS or mathematics)*

| | |
|---|---|
| **Slides** | [`slides/lecture1.html`](slides/lecture1.html): 26 timed slides plus a 4-slide optional appendix (30 in all). Open it in a browser; **F** fullscreen, **T** theme, **P** print/PDF. |
| **Code** | [`../prereq-lean/Prereq/Warmup.lean`](../prereq-lean/Prereq/Warmup.lean), [`Logic.lean`](../prereq-lean/Prereq/Logic.lean), [`Order.lean`](../prereq-lean/Prereq/Order.lean). Every snippet on the slides is in these files and compiles with Lean 4.36.0. |
| **Exercises** | [`../exercises.md`](../exercises.md): A1–A7 and B1–B6. Solutions are in [`../solutions.md`](../solutions.md). |
| **Assumed** | The words *and*, *or*, *not*, *if–then*; what a set is; a little programming. **No** prior logic course, Lean or proof assistant. |
| **Papers it prepares for** | Mainly Paper 1 (Acar & Goldweber, *Safe Autoformalization*). Part D also prepares for Paper 3 (Tekriwal et al.). |

## Learning objectives

By the end of the lecture, students can:

1. Say what a **model** of a formula is, and decide whether a small formula is **satisfiable**, **unsatisfiable** or **valid** by listing situations.
2. Explain `u ⊨ v` ("u entails v") with a picture of nested sets. Say which of two formulas is **stronger**.
3. Check an entailment by searching for a **counterexample**, and explain why "no counterexample" means "entailment holds".
4. Tell **sufficient** from **necessary** conditions. Explain why a rule that is *enforced* must be sufficient and an assumption that is *relied on* must be necessary.
5. Draw the strength order of a few candidates. Identify the **sufficient frontier**, the **necessary frontier** and the **gap** between them, and turn the gap into a clarifying question.
6. Recognise **vacuous** theorems and **specification drift**. Explain why a correct proof can still be useless.

## Timing plan

| Minutes | Slides | Segment |
|---|---|---|
| 0–4 | 1–3 | Title, the "authenticated" story, roadmap of both lectures |
| 4–14 | 4–8 | **Part A: Formulas are filters** (with a Lean demo and Quick check 1) |
| 14–32 | 9–15 | **Part B: Stronger and weaker; sufficient and necessary** (Quick check 2) |
| 32–50 | 16–22 | **Part C: Putting many candidates in order** (with a Lean demo) |
| 50–56 | 23–25 | **Part D: When a "correct" statement is wrong** |
| 56–60 | 26 | Summary and homework |
| (optional) | 27–30 | Appendix: lattices, adjunctions, the edge theorems in Lean |

**If you are running late:**
* At slide 16, skip slide 21 (the Lean demo of frontiers): just say "the computer finds the same frontiers".
* At slide 23, skip slide 24 and go straight to specification drift.

**If you are early:** take questions on the appendix slides.

## Before the lecture

* Run `lake build` in `prereq-lean/` once, so the demo files are compiled.
* Open `Warmup.lean` and `Order.lean` in VS Code, with the infoview visible and the font enlarged.
* Have https://live.lean-lang.org/ open as a fallback. `Warmup.lean` uses core Lean only, so it can be pasted there.
* Print or share the 8-row truth table from slide 5. Some students like to fill it in by hand during Part A.

---

## Slide-by-slide notes

### Opening (min 0–4)

**Slide 2: "One sentence, four meanings".** Read the sentence aloud and ask the room: "What does *authenticated* mean?" Collect two or three answers. You'll usually get "password", "token" and "certificate". The point is that *precise* rules disagree even when the English sentence is the same. Don't define mTLS or JWT in detail. "A strong kind of certificate check" and "a signed digital pass" are enough.

**Slide 3: roadmap.** Stress that today is about **statements**: *what* we want to be true. Lecture 2 is about the machines that *check* statements, and about numbers. Reassure students that they won't need to write Lean today.

### Part A: Formulas are filters (min 4–14)

**Slide 5: the truth table.** The key idea of the whole lecture is that **a formula sorts situations into pass and fail**. Walk through two rows. Ask: "How many rows pass *mTLS ∧ JWT*?" (2) "And *mTLS*?" (4) Write the two numbers on the board, because you'll use them again on slide 11.

**Slide 6: satisfiable, unsatisfiable, valid.** Use the everyday examples. Then make the link that matters later: *valid* = *the negation is unsatisfiable*. Say: "Remember this. It's how every solver works."

**Slide 7: Lean demo (2 minutes).** Switch to `Warmup.lean`. Put the cursor on each `#eval` and let the infoview show the result. Say: "A formula is just a function that returns true or false. With 8 situations, the computer can try them all." Don't explain the Lean syntax beyond `fun (m, j, _) => m && j` ("take a situation, answer m and j").

**Slide 8: Quick check 1.** Give 1 minute. Answers:
1. 7. Only "no, no, no" fails.
2. No. "mTLS and not mTLS" is unsatisfiable.
3. "JWT or not JWT".

### Part B: Stronger and weaker (min 14–32)

**Slide 10: nested sets.** The picture *is* the definition: `u ⊨ v` when u's passing set sits inside v's. Point at the inner ellipse (2 situations) and the outer one (4). Then do the *reverse* direction out loud: "Is every mTLS request also an mTLS-and-JWT request? No: here is one that isn't." That request is the first counterexample students see.

**Slide 11: stronger = fewer passes.** Common confusion: students think "stronger" means "true more often". It's the opposite. A stronger rule is *stricter*, and fewer things pass it. Use the analogy of a bouncer: a stricter door policy lets fewer people in. False lets nobody in and is the strongest. True lets everybody in and is the weakest.

**Slide 12: counterexample hunt.** Show both `#eval`s.
* The empty list `[]` means there are no counterexamples, so the entailment holds.
* The non-empty list *is* the evidence that the entailment fails.

Mention that real problems have far too many situations to list, which is why we need SAT/SMT solvers. Promise them for Lecture 2.

**Slide 13: sufficient vs necessary.** Two examples, one mathematical and one everyday.
* Ask: "Is *having a ticket* enough to board? Is it needed?"
* Then the Lean snippet: `Sufficient c s` is just `c → s`.
* `omega` is "a tactic that does arithmetic for us". No more detail is needed.

**Slide 14: why the direction matters.** This is the conceptual heart of Paper 1. Spend time here.
* An **enforced** rule that is too weak lets attacks through.
* An **assumed** fact that is too strong makes someone rely on a promise that was never made.
* Paper 1's word **safe** means "right in the direction the job needs". It does *not* mean "exactly equivalent to the English".

**Slide 15: Quick check 2.** Answers:
1. "x > 10" is stronger, because fewer numbers pass it.
2. Sufficient: every x > 10 is > 5.
3. Sufficient. An enforced rule must be enough to guarantee safety.

### Part C: Putting many candidates in order (min 32–50)

**Slide 17: grouping the guesses.** AIs give different answers each time they are asked. Grouping by *equivalence* (mutual entailment) is the first step of both majority vote and Paper 1's method. Mention the real numbers from Paper 1: 10 guesses, 4 groups.

**Slide 18: the diagram.** Draw it on the board as you talk. Lines go from stronger (top) to weaker (bottom). The two top boxes are **incomparable**: point out that this is new compared with numbers, where any two can be compared. "Hasse diagram" and "Entailment Graph" are just names. The important fact is that **a solver builds the graph from the candidates alone**, before anyone decides what the sentence means.

**Slide 19: the two frontiers.** Fix the intended meaning, "mTLS plus *some* second layer".
* The **sufficient frontier** is the weakest candidates that are still enough: TLS_JWT and TLS_IP. Either one, if enforced, guarantees the intent.
* The **necessary frontier** is the strongest candidates that are still needed: TLS. The intent guarantees at least that.
* The searches move one line at a time, asking a small yes/no question at each step. Paper 1's main theorem is that if the step answers are never wrongly "yes", the result is safe. Don't prove it. The appendix has the Lean statements.

**Slide 20: the gap.**
* The gap is the set of situations that the candidates can't classify.
* Here it is exactly "mTLS with neither JWT nor an approved IP". So the **clarifying question** is "does some other second layer count?"
* Contrast with majority vote, which gives one answer and no warning.

**Slide 21: Lean demo (optional if late).** Show `Order.lean`. Read the outputs together. The residue list has exactly one situation, `(true, false, false)`. Stress that this brute-force check works only because there are 8 situations. Paper 1's method works with real first-order formulas.

**Slide 22: majority vote can be unsafe.**
* The biggest group says "*if* there are methods, they log". A stage with **no** methods passes it, which is a loophole.
* Paper 1's numbers: on 20 hard cases, majority vote was unsafe 5 times, AI-picks-the-answer was unsafe 2 times, and the frontier method was unsafe 0 times.
* Be careful with the claim. Zero unsafe picks holds *for that study*, and it depends on the AI's step answers being right (Lecture 2: "soundness").

### Part D: When a "correct" statement is wrong (min 50–56)

**Slide 24: vacuous truth.** Ask: "Is `looks_impressive` true?" Yes: Lean proved it. "Is it useful?" No: no natural number is below zero, so it never applies. Students usually laugh, which is good. Then the serious point: **a proof checker checks proofs, not intentions.**

**Slide 25: specification drift.** Compare the two theorems line by line. The drifted one *assumes* the inequality it should prove. Paper 3 saw AI agents do this, because their only goal was "make the file compile". Read out their guardrail sentence. It's a good line for students to remember.

### Close (min 56–60)

**Slide 26: summary and homework.** Read the six bullets. Homework: exercises A1–A7 and B1–B6, and Paper 1 §1–2. Preview Lecture 2 with the hook `0.1 + 0.2 ≠ 0.3`.

### Appendix slides (optional)

For students who ask "what's the real mathematics behind this?":
* **Slide 28:** partial orders, lattices, Boolean and Heyting algebras, in one slide each line.
* **Slide 29:** *adjunctions*. Division and subtraction on ℕ have the same "shape" as Paper 1's residual and co-residual.
* **Slide 30:** the propositional versions of Paper 1's Theorems 7 and 8, proved in `Logic.lean`. `#print axioms` shows that the necessity check needs no classical logic.

## Likely questions

* **"Why not just ask the AI which formula is right?"** That is the USC baseline in Paper 1, and it was unsafe in 2 of 20 cases. Paper 1 still uses an AI, but only for small, *local* questions about the difference between two neighbouring candidates. Mistakes there can only make the answer stricter, never unsafe, unless the AI wrongly says yes.
* **"What if none of the candidates is right?"** The method still never picks an unsafe one, provided the step answers are right. In the worst case it reports "no sufficient candidate". More candidates can only shrink the gap.
* **"Is entailment the same as implication?"** For the formulas in this lecture, yes: `u ⊨ v` means `u → v` is valid. Logic courses keep them apart for good reasons, but you don't need that distinction to read the papers.
* **"Do I need to learn Lean?"** Not for these papers. It helps to recognise `theorem`, `sorry` and `#eval`. The Lean 4 lectures in [`../../lecture/`](../../lecture/) are the next step if you want to.

## Glossary for students

| Word | Meaning |
|---|---|
| situation / model | a complete assignment of facts; a model of `f` is a situation that passes `f` |
| satisfiable | at least one model |
| valid | every situation is a model |
| `u ⊨ v` (entails) | every model of `u` is a model of `v` |
| stronger / weaker | `u` is stronger than `v` if `u ⊨ v`, so fewer situations pass `u` |
| counterexample | a situation that passes `u` but fails `v` |
| sufficient | `c ⊨ s`: c is enough for s |
| necessary | `s ⊨ c`: s needs c |
| equivalent | each entails the other |
| frontier | the extreme candidates on one side: weakest sufficient, or strongest necessary |
| ambiguity residue | the situations the candidates can't classify |
| vacuous | true only because its assumptions can never hold |
| specification drift | changing the statement (usually weakening it) so that a proof goes through |
