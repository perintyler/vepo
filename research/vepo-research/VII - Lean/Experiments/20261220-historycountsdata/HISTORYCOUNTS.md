# The first increase in test cost

For a target of seven equally frequent labels, increasing the number of old IDs allowed can make implication harder to test and then easier.

| Old IDs allowed | Minimum worst-case answers |
| --- | --- |
| 0 or 1 | 0 |
| 2 | 8 |
| 3 | 9 |
| 4 | 6 |
| 5 | 3 |
| 6 or more | 1 |

Lean checks the three central values 8, 9 and 6 by kernel reduction and proves the corresponding budget equivalences. It also proves no adjacent increase with **both** caps between 2 and d−1 for any target width d below seven. The remaining table entries are executable checks. See [the general cost theorem](HISTORYKCOST.md) for the decision problem and the meaning of a Boolean answer.

## Getting a minimum list

For an intermediate cap k, enumerate the ordered positive k-tuples of sum at most d. Turn each tuple into a word by repeating each successive label the indicated number of times. Skip equal-count words. Compare two words by scaling the multiplicities of each by the length of the other and testing whether the resulting lists are permutations. Multiplicity matters. The tuples (1,1,2,3,3) and (1,2,2,2,3) have identical sets of counts, width and total. They give different profiles.

Keep one word per profile. The representative need not be the shortest word. Its length is bounded by d. Enumeration is suited to small instances. The proof concerns the number of replies, with no time bound on producing the list or evaluating the universal agreement predicate.

```lean
import CountSeven
open Envelope.HistoryCounts
#eval tests 3 7
#eval price 3 7
#check law
#check first
#check reversal
```

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryCounts.reversal
python3.13 -B research/lean/historycounts_controls.py
```

The nine-probe control uses the list from Lean and three acquired ranks on generated graphs. This tests finite modeled answers, separate from the noncomputable universal reply used to state the lower bound.
