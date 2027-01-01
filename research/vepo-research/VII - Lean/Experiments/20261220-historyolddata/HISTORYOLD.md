# Testing a target that permits only isolated appends

Suppose source agreement allows at least one parent per fresh vertex and target agreement allows zero. Bound the old exposed interface by k. Isolated appends can still supply arbitrarily many new names across tests.

For universal implication on bounded unit histories, check two conditions.

1. If k is at least two and the target contains a mixed word, the source must also contain one. A mixed word has two distinct symbols. An oversized target can still expose a reach difference by [padding with isolated IDs](HISTORYZERO.md).
2. For every mixed target word w with at most k distinct symbols, find a source word whose raw or filtered face can be renamed to give counts proportional to w. The assignment may merge symbols. This is the [original word coverage test](HISTORYCOVER.md) applied only to the target words that fit.

Condition two is necessary even if both parent budgets are zero. An uncovered word has a witness using old IDs alone. Sufficiency here requires a positive source allowance.

## Reading the diagnostic

`diagnose T S` takes finite source and target lists. The result is independent of k.

| Result | First failing k | How to see failure |
|---|---|---|
| `none` | Never | Every cap passes |
| `some (true,w)` | 2 | No mixed source. Compare two old IDs with and without one directed edge. Name the remaining symbols with isolated vertices. |
| `some (false,w)` | Number of distinct symbols of w | A minimum-width unmatched mixed target. Use `packet w` and the identity naming. |

A packet contains the exposed old IDs, two old edge lists, the query word and the winner ID picked only on the first graph. The second graph deletes one hidden edge. The corresponding formal certificate also supplies agreement on every source word for unrestricted continuations.

For either reason every cap strictly below the threshold passes and every cap at or above it fails. The diagnostic selects the reach reason first if the source has no mixed word.

```lean
import OldReason
open Envelope.HistoryOld
#check byWidth
#check decision
#eval diagnose [] [[0,1,2,3]]
#eval diagnose [[0,1]] [[0,1,2,3]]
#eval good 2 [[0,1]] [[0,1,2]]
#eval packet [0,1,2]
```

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryOld.decision
python3.13 -B research/lean/historyold_controls.py
```

The examples with the four-symbol target first fail at two and four respectively. At cap two a mixed pair suffices for a parentless triple target. Allow the triple one parent per fresh vertex and this implication fails. The controls also use fixture ranks in a generated old-only comparison. The synthetic graphs and padded reach tests are model calculations.
