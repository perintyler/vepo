# How many agreement tests does an ID cap require?

Let a target use d distinct labels, each appearing equally often. An unknown source policy Q permits agreement tests. The decision is whether agreement under Q implies agreement under the target on every bounded pair of unit histories exposing at most k old IDs. See [interface semantics](HISTORYINTERFACE.md) and the [Boolean test model](HISTORYBASIS.md).

| Condition | Minimum worst-case Boolean answers |
| --- | --- |
| min(k,d) < 2 | 0 |
| 2 ≤ d ≤ k | 1 |
| 2 ≤ k < d | One per unequal-count [profile](HISTORYISOM.md) on k labels admitting a representative with at most d positions |

To count in the third case, list positive multiplicities in sorted order, with total at most d. Drop equal-count tuples. Use only the shortest copy at each ratio by dividing through by the common gcd. The Lean theorem specifies representatives via proportional renaming. The arithmetic enumeration here is a separate Python check. For d=7 it gives 8, 9 and 6 at k=2, 3 and 4. The [binary result](HISTORYSPLIT.md) includes an executable enumeration for k=2.

## Why the price is exact

The projected target is equivalent to all mixed words with at most k labels and length at most d. If such a word has at least k positions, split repeated occurrences into fresh labels until there are k. Merging back recovers its counts. Shorter words can be supplied by selecting first occurrences. An equal-count requirement at full width is supplied by any full-width word. When k<d we can always repeat one label once to get unequal counts.

Conversely a bounded source covering any retained requirement must have the same width and profile. Thus dropping any representative breaks coverage. The accepting path argument in the basis theorem rules out cheaper adaptive strategies even with arbitrary per-word predicates under the same universal reply semantics.

```lean
import KCostUniform
open Envelope.HistoryKCost
#check law
#check cost
#check uniformDecision
#check distinctDecision
```

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryKCost.distinctDecision
python3.13 -B research/lean/historykcost_controls.py
```

The fixture uses three acquired ranks as labels for generated comparison graphs. It checks five independent modeled probes for d=6 and k=3. The answer count ignores computation inside a test. Unequal-count targets need separate analysis.
