# Policy implication for every pair of parent bounds

Use the table for universal implication on bounded unit rows. The histories share at most k exposed old IDs. Rows need a zero-length self-entry and no other zero-length endpoint. Parent bounds apply separately to each fresh vertex. A word is mixed if two distinct symbols occur.

| Source bound | Target zero | Target one | Target two or more |
|---|---|---|---|
| Zero | Direct matches on fitting words, plus reach | Direct matches on all fitting mixed images | Trivial cases only |
| One | Ordinary matches on fitting words, plus reach | Ordinary matches on all fitting mixed images | Trivial cases only |
| Two or more | Ordinary matches on fitting words, plus reach | Ordinary matches on all fitting mixed images | Ordinary matches on all fitting mixed images |

* A fitting word is a mixed target word with at most k distinct symbols.
* For fitting mixed images, take each target word and each ordered filter of its first occurrences. Allow arbitrary symbol assignments, retaining each mixed result with at most k distinct values.
* A direct match uses a **raw** mixed source word. Assign its symbols injectively on the occurring labels to give counts proportional to the required word. All positions with the same original label use the same name.
* An ordinary match can also select an ordered filter of first occurrences and merge distinct symbols. See [coverage](HISTORYCOVER.md).
* The reach condition requires some mixed source word whenever k is at least two and the target contains any mixed word. It includes oversized mixed targets.
* The trivial cases are k below two or no mixed target.

Bounds of two or more give unrestricted agreement even on a fixed pair by [composition](HISTORYJOIN.md). For the distinction between unary and unrestricted observations see [the doubled example](HISTORYBOTH.md).

## Why a parentless source needs a direct match

Take a mixed word w. A distinguished common candidate wins only at its proportional counts. Use rows with and without this candidate. Insert the same positive distance from one exposed symbol of w to another in both histories, priced one above the distinguished candidate's total score on w. It cannot defeat the winner there. Every profile with different proportions still agrees on both winner and cost. A maximal query can never include both marked symbols. Thus filtering cannot expose the missing ratio. The raw query on w still separates the two histories.

For example, take source [0,0,1] and target [0,1]. The source would expose the pair through deduplication if both symbols survived. After the long route is added, they cannot survive together. As a separate control, a three-symbol source cannot inject all its symbols into two exposed IDs. Three unary children can instead enter those IDs in a 2-to-1 ratio.

For sufficiency, proportional words with the same support may list maximal sites in different orders. They have the same set of maximal sites in each history, so their maximal winners transfer. Agreement on reach gives the correct order separately for the target word.

```lean
import LinkLaw
open Envelope.HistoryDirect
#check Direct
#check zero
#check one
#check Criterion
#check law
```

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryDirect.law
python3.13 -B research/lean/historydirect_controls.py
```

The counterexample is a pair of bounded unit row relations. It uses direct distance entries. It imposes no transitive closure or shortest-path realization on these entries. The native fixture supplies acquired rank labels and a checked old graph. The altered rows are modeled.
