:::lead
The paper behind thread ②, and the best one to read first: short, concrete, and a clean example of the rule “the AI suggests, Lean decides”.
:::

**While you read, watch for:**
* the three parts of the score: length L, checking work H in heartbeats, and version compatibility C;
* the acceptance rule. A change is kept only if Lean accepts it on every required version *and* the score improves, so the best proof so far can never get worse;
* the ban list, and which hole each ban closes (G2's `native_decide` demo is the reason for one of them).
