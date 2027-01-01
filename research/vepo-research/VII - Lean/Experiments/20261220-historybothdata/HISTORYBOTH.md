# What changes when both policies use one-parent futures?

A unary future adds vertices with at most one parent each. Queries may use old exposed IDs and fresh IDs, with different symbols named distinctly. Compare the raw winner ID, the ordered first-occurrence maximal list and its winner ID. There is no winner at arity zero or one, or if no common candidate exists.

## Fixed pair

For bounded rows and a word with at least two distinct symbols, unary agreement is equivalent to two tests.

* Check reachability between exposed old IDs.
* Take the original word and every ordered filter of its first occurrences. Keep faces with at least two distinct symbols. Assign their symbols to exposed old IDs, allowing assignments to coincide. Compare the winning IDs including absence for each resulting word.

The second test permits merges because different fresh tips can enter the old history at the same ID. Repeated occurrences of a tip must enter at the same ID. If a fresh vertex can be the common winner, the single-parent paths give it priority over all old vertices. Otherwise a feasible old comparison reduces to the common entry assignment. The converse uses a fan to expose reachability and [single-parent paths](HISTORYLINE.md) to expose a selected comparison.

For words with at most one distinct symbol the old repeated-site test suffices. The fixed-pair theorem does not require unit rows. The implication results below do.

## Across all pairs

Assume bounded unit rows and at most k exposed old IDs. The source and target policies may be infinite. The following table describes when agreement on the source forces agreement on the target for every pair.

| Source futures | Target futures | Necessary and sufficient condition |
|---|---|---|
| All | All | [Coverage at k](HISTORYINTERFACE.md) |
| All | Unary | Same coverage |
| Unary | Unary | Same coverage |
| Unary | All | k below two, or every target word has at most one distinct symbol |

Winner IDs are invariant under proportional multiplicities at arities of at least two. This transfers agreement to covered images. A failure of coverage already has a counterexample with unrestricted source agreement and a unary target failure.

The last row is different. Give two exposed sites distance one to a shared hidden root, then double both distances. Every unary word agrees. A two-site comparison has the same old winner at scores two and four. Any mixed target can expose that gap under unrestricted extensions. Even access to every unary source word cannot rule it out.

```lean
import BothGap
open Envelope.HistoryBoth
#check key
#check policy
#check law
#check finite
#check upgrade
#eval Envelope.HistorySolver.accept 2 [[0,0,1]] [[0,1,2]]
#eval Envelope.HistorySolver.accept 3 [[0,0,1]] [[0,1,2]]
```

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryBoth.upgrade
python3.13 -B research/lean/historyboth_controls.py
```

The acquired graph check subdivides each observed edge in a model. The IDs agree in 7,500 unary observations. Two fresh tips with two parents each make a new common vertex win only on the subdivided graph. The subdivision and extensions are counterfactual.
