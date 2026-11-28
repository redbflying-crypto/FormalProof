:::lead
The last stage is where the ideas become theorems. Two 90-minute lectures: one on the algebra and the safety proof behind Paper 1, one on trust, verified search and numerical analysis for Papers 2 and 3. Then the problem set, the papers themselves, and the finale.
:::

## What you should already know

First-order logic (syntax, structures, soundness and completeness), basic order theory (posets, lattices), and enough Lean, or another proof assistant, to read a proof. If any of that feels shaky, the earlier stages are one click away. The concept index shows exactly where each idea was introduced.

## What you'll leave with

* {{thread formula}} Galois connections and why the residual and co-residual are adjoints. A proof that the co-residual decomposition is equivalent to **excluded middle**, Paper 1's safety theorem proved by induction on reachability, and what the ambiguity residue certifies, including the first-order twist.
* {{thread trust}} Exactly what “Lean accepted it” certifies: the de Bruijn criterion, definitional equality, the three axioms, and a live proof of `False` through `native_decide`.
* {{thread numbers}} The floating-point model as a hypothesis, Higham's γₙ bounds, the **optimal step** h*, Ostrowski–Reich, conjugate gradients and the Kronecker index lemma.
* {{thread guess}} Structure versus statistics, a critical reading of the evaluation, and three ways to make an unreliable generator safe.

## A word on reading critically

From here on, I'll ask you to argue with the papers. A result of 0 unsafe picks out of 20 is evidence, not a proof; its 95% upper bound is 16.1%. Every guarantee has a hypothesis. Find it, name it, and ask how you'd test it.
