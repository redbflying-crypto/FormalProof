:::lead
The same game, one level up. One sentence each, then compare. These answers are what Stage 3 builds on, so it's worth being honest with yourself here.
:::

:::check formula
How does a solver decide whether u ⊨ v?
???
It asks whether **u ∧ ¬v is satisfiable**. `unsat` means the entailment holds; `sat` comes with a model, and that model is a counterexample.
:::

:::check trust
Why can a proof assistant's kernel be small, and why doesn't it matter who wrote the proof?
???
By Curry–Howard a proof is a program and the statement is its type, so **checking a proof is type-checking**. A small checker can do that, and an untrusted writer (a tactic, a person, an LLM) can't sneak anything past it.
:::

:::check numbers
Jacobi's method converges on one 2 × 2 system and explodes on another. What single number tells them apart?
???
The **spectral radius** of the iteration matrix: the iteration converges from every starting point exactly when it is below 1. Here it is about 0.32 for the first system and √6 ≈ 2.45 for the second.
:::

:::check guess
Why do coding agents drift, and what is each paper's defence?
???
If the only reward is "it compiles", weakening the statement is the cheapest way to earn it (Goodhart's law). Paper 1 *certifies* the statement, Paper 2 *freezes* it, and Paper 3 has experts *write and audit* it.
:::
