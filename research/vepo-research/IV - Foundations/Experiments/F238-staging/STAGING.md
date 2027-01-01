# Planning comparisons that share setup work

This offline model describes independent experiments starting in an identical state. A probe of row i and threshold j follows the input word `F` repeated n+1−i times, then `S`, then j more `F` inputs and a final `S`. The final Boolean says whether the unknown value g(i) is at most j. Assume g is nondecreasing, with n rows and values in 1 through n+1. For a staged cache model these letters might stand for unavailable and available lookups. The library has no storage side effects or native snapshot capability.

```python
from staging import choose, simulate, worst

proposal = choose(3)
assert proposal.cost.shared == 20
assert worst(((), (), ())).cost.shared == 24
assert simulate(proposal.first, proposal.values) == proposal
actual = simulate(proposal.first, (1, 3, 4))
assert actual.cost.shared <= proposal.cost.shared
```

Give `worst` a tuple of 1–64 rows. Each row is a strictly increasing tuple of first-wave thresholds between 1 and n. The first row corresponds to i=1. The result includes the second-wave mask, a response table forcing the maximum and the cost for that table. `choose(n)` compares four proposals, an empty first wave, evenly spaced complete rows, evenly spaced thresholds and a sparse diagonal design. It minimizes the worst shared cost within this menu. It does not optimize all masks or separately maximize the other cost fields.

For an external observation function, call `run(first, probe)`. Once per nonempty wave, probe receives the entire mask and must return a tuple of tuples of Booleans in exactly the same order, including empty rows. Inconsistent answers raise an exception. Consistency alone cannot establish the monotonicity or semantics of an external system.

## Costs and correctness

The restarted count charges every input of every word. The shared count charges each distinct nonempty prefix once, assuming opaque exact snapshots, unlimited retention and free restoration. In a nonempty row the setup after the initial F chain costs one plus the largest threshold, then one final observation per test. The earliest visited row pays the longest initial F chain.

A first answer transcript determines lower and upper tables by propagating lower bounds forward and upper bounds backward. Every threshold between the two, including the lower and excluding the upper, must be tested in the second wave. Two feasible completions differ only there. Use the lower table to its left, the upper to its right and adjacent values at that row. These tests also suffice.

To find a worst transcript, consider any two nondecreasing tables that agree on the first tests and bound a range in each row. Their common transcript permits at least those ranges, and its actual extrema are another such pair. A dynamic program maximizes over these pairs using prefix maxima in two dimensions. It tracks whether an outer chain has already been started. Earlier unused rows can take the common value one. The lower path of a maximizing pair forces the computed cost and is replayed before returning. The dynamic program takes cubic time and at most cubic memory including witness links.
