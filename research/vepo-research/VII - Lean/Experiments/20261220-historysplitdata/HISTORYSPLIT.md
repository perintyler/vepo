# Exact cost for two exposed IDs

The target is one word with d distinct labels. We want to know whether agreement under an unknown policy Q guarantees target agreement on every bounded unit history pair with at most two exposed IDs. Queries return one Boolean answer per [contextual comparison](HISTORYBASIS.md). The cost counts answers.

## The optimal list

* For d below two, ask nothing.
* At d = 2, test the balanced pair [0,1].
* For d ≥ 3, take every pair of positive integers a < b with no common factor above one and a+b ≤ d. Ask about the printed comparison for a zeros followed by b ones.

| Positions d | 2 | 3 | 4 | 5 | 6 | 10 | 20 | 40 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Two-ID tests | 1 | 1 | 2 | 4 | 5 | 15 | 63 | 244 |
| Unrestricted tests | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |

The two problems quantify over different families of histories. The two-ID cap limits which implications must hold. Even when the tester can select arbitrary predicates answered universally on Q, the required number of bits can increase.

## Why every pair matters

Every mixed two-label image of a face has total length at most d. Conversely every binary split at such a length can be obtained by selecting that many first occurrences and assigning them to two labels. Order and common scale can be removed for the old-score comparison. Every mixed pattern also covers a balanced pair using two first occurrences.

Take the unknown policy to be exactly the displayed list. Deleting any item changes the correct decision. Indeed a two-label source can supply an unbalanced target only at its original proportions, possibly swapped. Each universal query distinguishes at most one deletion from the full list. The [accepting-path lower bound](HISTORYBASIS.md) applies even to adaptive strategies.

## Replay

```lean
import SplitLaw
open Envelope.HistorySplit
#check law
#check one
#eval tests 4
#eval price 40
```

Expect [0,1,1] and [0,1,1,1] in the first list and 244 in the second evaluation.

```sh
python3.13 -B research/lean/library.py check Envelope.HistorySplit.law
python3.13 -B research/lean/historysplit_controls.py
```

The native fixture acquires ID order and parent edges. Its five-by-five check uses generated graphs and simulated policy observations. The proof gives a count of logical queries, with no bound on Vepo runtime or on the cost of computing a universal answer.
