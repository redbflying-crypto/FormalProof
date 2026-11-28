:::lead
The paper behind thread ③, and the most honest of the three about what goes wrong. It's a set of case studies rather than a single theorem, so read it like a field report.
:::

**While you read, watch for:**
* the layers: the mathematics, the algorithm, the floating-point implementation. Most failures happen where two layers get blurred;
* the guardrail line “a faithful `sorry` is worth more than a dishonest theorem”, and why it was needed;
* where the agents struggled because Mathlib lacked the theory (multivariable Taylor bounds, spectral bounds, Chebyshev polynomials, IEEE floats), and how fast they were when the theory existed.
