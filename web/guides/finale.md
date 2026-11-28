:::lead
We started with one sentence about a payment service, and a question that sounded simple: *is this formula right?* Look how far that question has carried us.
:::

Each thread ended in its own ★. Put them side by side.

* {{thread formula}} “Right” is two questions, not one. Certify the side your role needs, and let the residue tell you what only a human can decide.
* {{thread trust}} The kernel checks programs, so the writer of a proof needs no trust. What you *do* trust is a short, printable list: the axioms, and the statement.
* {{thread numbers}} A theorem about the reals is not a theorem about floats. The faithful statement names its model of the world, and rounding is a hypothesis you have to write down.
* {{thread guess}} A brilliant, unreliable generator becomes safe when you pair it with a sound checker and a precise statement.

Now notice that these are four views of the **same** design. In each paper something untrustworthy proposes (an LLM sampling formulas, an agent rewriting proofs, agents formalising numerics), something small and mechanical checks, and something is left over that no machine can check: the oracle's honesty, the statement, the model of the world. The papers differ in how good their checker is and in what they leave to people.

:::aha
**Generate freely, check soundly, and say out loud what the check does not cover.**

Compiling is not the same as being correct. So keep trust small, keep the checking mechanical, and make the leftover visible: an axiom list, an unsat core, a residue formula, a human-owned statement. That is what it takes to build with AI and still know what you know.
:::

If this course did its job, you can now pick up any paper on AI and formal methods and ask three questions straight away. **Who proposes? Who checks? What's left to trust?** The rest is detail, and detail is what you're now equipped for.

## Where to go from here

The open questions are real research. Each one matches a mini-project in the {{practice graduate | graduate problem set}}:
* measure an oracle's soundness independently of the model that generates the candidates (M1);
* combine Papers 1 and 3 into a drift detector that certifies a formal statement against its informal source (M4);
* build floating-point theory for bounded exponents, summation under FLT (M3);
* make proofs robust across Lean versions (M5).

Thank you for coming all this way with me.

*— Your professor*
