:::lead
Last checkpoint. If you can answer these four, you're ready to read all three papers, and to argue with them.
:::

:::check formula
What does Paper 1's safety theorem (Theorem 23) assume, and what does the ambiguity residue certify?
???
It assumes only that the oracle is **sound**: it never wrongly answers "yes". Nothing is assumed about the candidate pool. The residue is exactly the region the frontiers can't classify: inside the context and outside the residue, the intent holds iff some sufficient-frontier candidate does.
:::

:::check trust
A colleague's Lean proof of an important theorem compiles. What do you run before believing it, and what are you looking for?
???
`#print axioms`. You expect at most `propext`, `Classical.choice` and `Quot.sound`. Anything else, such as `sorryAx` or the auxiliary axiom `native_decide` creates, means the kernel took something on trust. Then read the **statement** itself, because no command checks that.
:::

:::check numbers
Why is the best achievable error of the centred second difference near 10⁻⁸ rather than 10⁻¹⁶?
???
The total error is E(h) = (|f⁗|/12)h² + 4u|f|/h². The two terms trade off, and the minimum, at h* = (48u|f|/|f⁗|)^¼ ≈ 2.70 × 10⁻⁴, is of order √u ≈ 10⁻⁸. Rounding is amplified by 1/h², so you can't push h to zero.
:::

:::check guess
Name the three ways to make an unreliable generator safe, and place each paper.
???
**Perfect verifier, fixed statement** (Paper 2): safety is free and quality is search. **Imperfect verifier, one-sided target** (Paper 1): safety holds as long as the verifier's "yes" answers are right. **Perfect verifier, unfixed statement** (Paper 3): the kernel guarantees the proof and a human the statement, and neither is enough alone.
:::
