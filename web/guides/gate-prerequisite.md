:::lead
Before Stage 2, try to answer each question below **in one sentence**, out loud or on paper. Then open the model answer. If you can't get close, that's useful information, not a failure: the thread link takes you back to the exact slide.
:::

:::check formula
Why can a formula be *safe to enforce* even though it isn't exactly what the English sentence means?
???
Because a rule you enforce only needs to be **sufficient**: every situation that passes it must satisfy the intent. It's allowed to be stricter than the English. Equivalence is not required, only correctness in the direction the job needs.
:::

:::check trust
A proof checker accepted a theorem. What exactly does that guarantee, and what can it not see?
???
It guarantees that the proof really proves the statement **as written**. It can't see whether the statement is what you meant: it might be vacuous (its assumptions never hold) or drifted (weakened until it was easy to prove).
:::

:::check numbers
Why does shrinking h eventually make a finite-difference approximation *worse*?
???
The formula's own (truncation) error shrinks like h², but rounding error grows like u/h². Below about h = 10⁻⁴ the rounding term wins.
:::

:::check guess
Why isn't majority vote a safety guarantee?
???
How often an answer appears measures what the AI tends to say, not whether the answer is safe, and it ignores the direction of the error. In Paper 1's study the most popular reading contained a loophole, and majority vote was unsafe in 5 of 20 cases.
:::
