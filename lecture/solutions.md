# Introduction to Lean 4: Solutions

These match [`lean-intro/LeanIntro/Solutions.lean`](lean-intro/LeanIntro/Solutions.lean).
Most exercises have many correct solutions, and any proof that Lean accepts is correct.

> **Verification status:** machine-checked with Lean 4.36.0 (`lake build` in `lean-intro/`). See [`README.md`](README.md).

## Part A

```lean
def triple (n : Nat) : Nat := 3 * n
#eval triple 14                      -- 42

-- The empty product is 1, the identity for *, so that
-- myProduct (xs ++ ys) = myProduct xs * myProduct ys still holds.
def myProduct : List Nat → Nat
  | []      => 1
  | x :: xs => x * myProduct xs
#eval myProduct [1, 2, 3, 4]         -- 24

def treeToList {α : Type} : Tree α → List α
  | .leaf       => []
  | .node l x r => treeToList l ++ [x] ++ treeToList r
#eval treeToList t1                  -- [1, 2, 3]

structure Rect where
  width  : Nat
  height : Nat
  deriving Repr

def Rect.area (r : Rect) : Nat := r.width * r.height
#eval (Rect.mk 3 4).area             -- 12
```

## Part B

```lean
variable (p q r : Prop)

-- Term mode: h.1 is the left component of the pair h.
theorem B1 : p ∧ q → p :=
  fun h => h.1

-- Case analysis on the disjunction; both cases are the same.
theorem B2 : p ∨ p → p := by
  intro h
  cases h with
  | inl hp => exact hp
  | inr hp => exact hp

theorem B3 : (p → q) → (q → r) → (p → r) := by
  intro hpq hqr hp
  exact hqr (hpq hp)

-- Anonymous-constructor patterns ⟨_, _⟩ take nested pairs apart.
theorem B4 : (p ∧ q) ∧ r ↔ p ∧ (q ∧ r) := by
  constructor
  · intro ⟨⟨hp, hq⟩, hr⟩
    exact ⟨hp, ⟨hq, hr⟩⟩
  · intro ⟨hp, ⟨hq, hr⟩⟩
    exact ⟨⟨hp, hq⟩, hr⟩

-- ¬p is p → False, so `intro hp` works; the goal becomes False.
theorem B5 : ¬(p ∨ q) → ¬p := by
  intro hnpq hp
  apply hnpq        -- goal: p ∨ q
  exact Or.inl hp
```

## Part C

```lean
theorem C1 (n : Nat) : n * 1 = n := by simp
theorem C2 (a b : Nat) (h : a ≤ b) : a < b + 1 := by omega
theorem C3 : 2 ^ 10 = 1024 := by decide
theorem C4 : ∃ n : Nat, n + n = 10 := ⟨5, rfl⟩
```

* `simp` knows `Nat.mul_one`. `omega` would also work here, because multiplying by a literal is linear.
* `omega` decides linear arithmetic over `Nat` and `Int`.
* `decide` evaluates the decidable proposition `2 ^ 10 = 1024` to `true`.
* In C4 the witness is `5`, and the remaining goal `5 + 5 = 10` holds by computation (`rfl`).

## Part D

```lean
open MyNat

theorem myNat_add_assoc (a b c : MyNat) : a + b + c = a + (b + c) := by
  induction c with
  | zero => rfl                       -- both sides compute to a + b
  | succ c ih =>
    -- goal: a + b + succ c = a + (b + succ c)
    rw [add_succ, add_succ, add_succ, ih]
    -- succ (a + b + c) = a + (b + succ c)
    -- succ (a + b + c) = a + succ (b + c)
    -- succ (a + b + c) = succ (a + (b + c))
    -- then ih closes it

open L1

theorem myMap_append {α β : Type} (f : α → β) (xs ys : List α) :
    myMap f (xs ++ ys) = myMap f xs ++ myMap f ys := by
  induction xs with
  | nil => simp [myMap]
  | cons x xs ih => simp [myMap, ih]

theorem myLength_myReverse {α : Type} (xs : List α) :
    myLength (myReverse xs) = myLength xs := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    simp only [myReverse, L2.myLength_append, ih, myLength]
    -- goal: myLength xs + 1 = 1 + myLength xs
    omega

theorem size_mirror {α : Type} (t : Tree α) : t.mirror.size = t.size := by
  induction t with
  | leaf => rfl
  | node l x r ihl ihr =>
    simp only [Tree.mirror, Tree.size, ihl, ihr]
    -- goal: r.size + 1 + l.size = l.size + 1 + r.size
    omega
```

**Notes on D.**
* In D1 you must induct on `c`. Inducting on `a` gets stuck, because `a + b` only computes when the
  *second* argument is a constructor.
* In D3 the lemma `myLength_append` does the real work. Proving a helper lemma first is the normal way to
  structure larger proofs.
* In D4 the `node` case has two recursive subtrees, so it has two induction hypotheses, `ihl` and `ihr`.
