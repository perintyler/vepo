# Plan an inspection under a hard read cap

A trial contains a predeclared panel of binary checks. A clean result counts as a hit. The null hypothesis says all bits are independent and fair. The alternative says trials are independent and identically distributed and the probability of an entirely faulty panel is at least the supplied failure rate. Within an alternative trial any dependence is allowed.

This is a research model. Full revision IDs bind observations to their inputs. They provide no evidence of independent trials or fair checks. For example, successive saved revisions of one program often reuse almost all their bytes. A replay on such revisions tests the transport only.

## Example

Run from `research/foundations` with Python 3.13.

```python
from fractions import Fraction
from inspection import optimize, partition, plan

rate = Fraction(1, 2)
average = partition(3, 2)
assert plan(2, average, rate).cap == 6
best = optimize(2, 3, 2, rate)
assert best.widths == (2, 1)
assert best.cap == 5
assert best.false_alarm == best.worst_miss == Fraction(1, 4)
```

For two trials with three bits each, reading one bit first costs four reads on average under the null. Reading two first costs 4.5 on average, yet it lowers the required cap. The two rejection events overlap. Adding their probabilities would incorrectly rule out the five-read design.

## Using saved targets

Choose a design before looking at the outcomes. Call `run(deltas, paths, best.widths, rate)` with a tuple of distinct full saved IDs and a tuple of distinct literal relative Python paths. Their lengths must equal the trial count and total width used for planning. The runner computes a fresh plan from the actual inputs. Its default adapter uses Vepo syntax on the named revisions. A custom trusted adapter takes one revision ID and the current tuple of paths, returning a dictionary with one Boolean per path. True denotes a fault. Exceptions or incomplete receipts invalidate the experiment.

Each round queries the next block of paths on every revision without a hit yet. The runner serializes the commands for a precommitted batch. It only changes the next batch after receiving all answers in this one. It counts one read per requested path. The recorded decision is one of the following.

- `reject-cap` means that dispatching the whole next batch would exceed the read cap. No part of that batch ran.
- `reject-count` means at least the threshold number of panels had no hits.
- `retain` means neither rejection criterion was met. It does not establish the null.

Keep the design and ordered receipts with the decision. Repeating the test or choosing a panel after seeing any answers needs a separate error analysis.

## Exact guarantees

For B trials and alternative rate p, choose the largest h for which a Binomial(B,p) count falls below h with probability at most the requested error. Reject when the empty count is at least h or the planned cost exceeds the cap. For a fixed number k of empty trials the least possible cost is kn+(B−k)b, where n is panel size and b is first batch width. This cost is attained by putting hits in the first block of every nonempty trial. Thus the worst miss is exactly the binomial mass below h satisfying this cost constraint. A higher threshold can only satisfy the miss limit if overflow already excludes every additional count it would accept. Hence the chosen h allows the smallest cap in this test class.

Under the null count full words by the end position c of the first block containing a hit. A width w block ending at c contributes (2^w−1)2^(n−c) words costing c. An empty word costs n. The planner convolves the hit counts, inserts each permitted number of empty words with the appropriate binomial coefficient, and takes the first cost quantile meeting the false alarm limit. This accounts for the overlap exactly.

`partition` minimizes expected completion cost under the null. `plan` certifies a supplied partition. `optimize` enumerates small partitions to minimize the cap for common ordered widths and deterministic count thresholds. Splitting a block can only lower completion cost. The optimizer therefore uses all available rounds up to n. Other decision rules may do better.

Use 1 to 128 trials, 1 to 64 checks, and 1 to 8 rounds. Supply exact fractions with denominators below 2^64. The alternative failure rate must exceed 2^−n and the error must be strictly between zero and one half. The search rejects large partitions when its size estimate exceeds two million. Fixed-width planning remains available. The function raises ValueError if the trial count cannot support the requested guarantees in this class.
