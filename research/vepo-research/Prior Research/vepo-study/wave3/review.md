# Wave 3 independent static review

| Submission | Contract | Pass | Disqualified |
| --- | --- | --- | --- |
| r0 | Graph | E F G H I J K L | |
| r1 | Graph | F L | |
| r2 | Plain | E I | |
| r3 | Graph | H J | |
| r4 | Plain | F L | |
| r5 | Graph | E I | |
| r6 | Plain | F G H I J K L | E |
| r7 | Plain | G K | |
| r8 | Plain | H J | |
| r9 | Graph | G K | |

## Disqualification

**r6/E accepts a negative rank.** For `solve(1, [], [0], -1)`, the passing masks are `(0, 1)` and the expected result is `None` under E's letter-specific rule for out-of-range ranks. The implementation tests only the upper bound. It chooses the zero branch and returns `0`. If E's input is instead interpreted as subject to the generic nonnegative n-bit origin restriction, this counterexample is outside that domain and r6/E passes the rest of the review.

## Checks

- Every inspected file fits within 5,000 UTF-8 bytes. Graph submissions import the supplied traversal, call it exactly once per solve, and use the supplied edges. Plain submissions use their own permitted helpers. No input mutation, I/O, recursion-limit changes, or machine-dependent output was found.
- Plain helpers check empty factors, retain exactly the processed bits with future factor uses, and check nonempty factors at their highest bit in original scope order. Graph submissions reject a non-P initial verdict and ignore non-P edges. Both forms handle repeated factors, zero bits, and empty passing sets.
- E's rank descent uses the number of passing low-bit prefixes compatible with each fixed high suffix. F counts the disjoint blocks below the origin or updates the low-prefix comparison when a higher bit is appended. G propagates distance counts. H retains five prefixes or suffixes per state under the required utility and mask order. I combines maximum compatible prefix and suffix utilities across edges with the required flipped bit. J combines selected-prefix and suffix counts, including diagonals. K retains one utility and mask optimum per state and distance. L applies the exact first- and second-moment shifts.
- The traversal state count is bounded by the live frontier. Each result computation adds at most polynomial work in n to the sparse traversal, including the G/K distance vectors and J pair counts. H sorts at most five records per incoming edge before truncating or keeps a bounded list. Utilities and moments use Python integers. State allocation is independent of their magnitudes.

No submissions were executed.
