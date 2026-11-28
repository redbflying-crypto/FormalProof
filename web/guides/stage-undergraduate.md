:::lead
Now you get the tool. Two lectures teach Lean 4, first as a programming language and then as a language for proofs. A third, longer lecture retells everything from Stage 1 at full speed and gives each idea its proper name.
:::

## What you should already know

Some programming; functional programming helps but isn't required. Either Stage 1 or a first course in discrete mathematics (propositional logic, sets, induction). For the last part of U3, first-year calculus and linear algebra: Taylor's theorem and eigenvalues, at the level of "I've seen them".

## What you'll leave with

* {{thread trust}} The **Curry–Howard correspondence**: propositions are types, proofs are programs, and checking a proof is type-checking. You'll write term-mode and tactic proofs, and prove `add_comm` by induction on numbers you built yourself.
* {{thread formula}} Entailment as **unsatisfiability**, written in SMT-LIB. Hasse diagrams, lattices, Heyting and Boolean algebras, and the adjunctions behind Paper 1's edge checks.
* {{thread numbers}} The precise floating-point model (u = 2⁻⁵³), truncation versus rounding, the spectral radius, conjugate gradients, and why tree summation has a much smaller error bound.
* {{thread guess}} Sampling and selection, coding agents, and the serving vocabulary you'll need for Paper 2.

## Before you start

Install Lean before U1 if you can. The U1 slides walk you through it, and the notes list the Windows pitfalls. If installing is a battle, <https://live.lean-lang.org/> runs every example from U1 and U2 in the browser.
