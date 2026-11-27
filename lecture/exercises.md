# Introduction to Lean 4: Exercise Sheet

You need a working Lean 4 install (see Lecture 1, *Installing Lean*). An alternative is the online editor at <https://live.lean-lang.org/>.

The exercises are also in machine-readable form in
[`lean-intro/LeanIntro/Exercises.lean`](lean-intro/LeanIntro/Exercises.lean).
Open the `lean-intro` folder in VS Code, edit that file, and replace each `sorry` with your answer.
You're finished when Lean no longer warns *declaration uses 'sorry'*.

The exercises use definitions from the lectures: `Tree`, `t1`, `myLength`, `myReverse`, `myMap` (Lecture 1)
and `MyNat` with `add_succ` (Lectures 1 and 2).

Solutions are in [`solutions.md`](solutions.md). Try the exercises yourself first.

---

## Part A: Functional programming (after Lecture 1)

**A1.** Define `triple : Nat → Nat` so that `#eval triple 14` prints `42`.

**A2.** Define `myProduct : List Nat → Nat`, the product of a list. What should the product of the
empty list be, and why?  Test: `#eval myProduct [1, 2, 3, 4]` should print `24`.

**A3.** Using the `Tree` type from the lecture, define `treeToList : Tree α → List α`. It should list the
elements *in order*: left subtree, then the root, then the right subtree.
Test: `#eval treeToList t1` should print `[1, 2, 3]`.

**A4.** Define a structure `Rect` with fields `width` and `height` (both `Nat`), and a function
`Rect.area`. Check that `(Rect.mk 3 4).area` evaluates to `12`.

## Part B: Logic (after Lecture 2)

Prove each statement for arbitrary propositions `p q r : Prop`. Try at least one in **term mode**
(a `fun ... => ...` expression) and at least one in **tactic mode** (`by ...`).

| | Statement |
|---|---|
| **B1** | `p ∧ q → p` |
| **B2** | `p ∨ p → p` |
| **B3** | `(p → q) → (q → r) → (p → r)` |
| **B4** | `(p ∧ q) ∧ r ↔ p ∧ (q ∧ r)` |
| **B5** | `¬(p ∨ q) → ¬p` (remember that `¬x` means `x → False`) |

## Part C: Automation (after Lecture 2)

Each of these takes a single tactic. Find out which one.

**C1.** `∀ n : Nat, n * 1 = n`
**C2.** `a ≤ b → a < b + 1` for `a b : Nat`
**C3.** `2 ^ 10 = 1024`
**C4.** `∃ n : Nat, n + n = 10` (this one needs a witness first)

## Part D: Induction (after Lecture 2)

**D1.** Prove that addition on `MyNat` is associative:
`a + b + c = a + (b + c)`.
*Hint:* do induction on `c`, because `add` recurses on its second argument. You'll need `add_succ`.

**D2.** Prove `myMap f (xs ++ ys) = myMap f xs ++ myMap f ys`.

**D3.** Prove `myLength (myReverse xs) = myLength xs`.
*Hint:* use the lemma `L2.myLength_append` from the lecture.

**D4 (challenge).** Prove that mirroring a tree keeps its size: `t.mirror.size = t.size`.
*Hint:* `induction t` gives you **two** induction hypotheses in the `node` case.

---

### Going further

* Play worlds 1–4 of the **Natural Number Game**: <https://adam.math.hhu.de/#/g/leanprover-community/nng4>
* Work through chapters 2–3 of **Theorem Proving in Lean 4**: <https://lean-lang.org/theorem_proving_in_lean4/>
