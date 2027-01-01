# How many distinct labels suffice?

A word's width is the number of distinct labels in it. A policy Q allows any set of words. Agreement for Q means the two histories give the same observations for those patterns under every legal continuation and injective naming.

## One exact test

For d ≥ 2 the following conditions are equivalent.

* Some word in Q has at least d distinct labels.
* Agreement for Q forces agreement for all words of length at most d across all bounded unit histories.
* It forces agreement for all mixed words whose proportions have [representatives](HISTORYFINITE.md) of length at most d.
* Q distinguishes the two [printed DAGs](HISTORYDAG.md) generated for [0,1,…,d−1], with any owner in that word.

For d below two the two policy implications are automatic. The test is unnecessary. For a narrower target family the width threshold can be stronger than necessary. For example [0,0,1] covers itself with two labels.

**Why**. Select as many first occurrences as the short representative has positions. Map each selected occurrence to the corresponding symbol of the representative. This may merge labels. In the other direction, matching the all-distinct target requires at least d distinct source labels. Combining many narrow words cannot supply them. First-occurrence reduction is essential. A raw word with three distinct positions cannot be split evenly in two, but its two-element face can.

## Round 2 without a word limit

A policy recovers the unrestricted criterion on every bounded unit history pair exactly when the widths of its words are unbounded. Agreement then coincides with equality of the old optimal score and winning ID, including absence, on pure words of length at least two. The dominance criterion also holds across the formal finite DAGs and for the stronger family of all bounded rows. The pure-score equivalence here uses unit rows.

If all widths are below d, the same printed pair agrees on Q and preserves exposed reachability. One hidden edge deletion makes it fail unrestricted substitutability. This witness can use d exposed labels. Restricting the interface size changes which witnesses are available.

Counts n to one give a policy of width two that [admits no finite test](HISTORYFINITE.md) and still misses unrestricted agreement. The tests quantify over pairs of histories. A single acquired merge-base answer does not evaluate such a test.

```lean
import WideGap
open Envelope.HistoryWidth
#check law
#check gap
#eval width [42,8,42,7]
```

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryWidth.gap
python3.13 -B research/lean/historywidth_controls.py
```
