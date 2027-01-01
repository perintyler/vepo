# When one history policy covers another

Suppose all allowed [patterns](HISTORYSHAPE.md) in Q give the same contextual observations on two histories. Does this guarantee agreement on P? The answer below is universal over visible interfaces and bounded old rows. A fixed pair of histories can agree for other reasons.

A **mixed face** of a pattern is the raw pattern itself if it contains at least two symbols, or any selection of two or more symbols from its ordered first occurrences. Define coverage by this test.

For every mixed face v of P, find a mixed face u of Q. Relabel the symbols of u, allowing merges. Each symbol must then occur in exactly the same proportion as in v. In Lean, `Ratio` compares counts by cross multiplication.

| History assumptions | Necessary and sufficient for Q to imply P |
|---|---|
| Zero self cost and no other zero cost | Coverage |
| Arbitrary nonnegative row relations | Coverage and, if P permits any word of length at least two, so does Q |

The first row is `HistoryCover.unitLaw`, the second `HistoryCover.law`. Both use a common upper cut on old IDs. Neither requires acyclicity. The first row concerns the full class of unit rows. The path tests below give finite examples on DAGs.

## Why the test works

A caller can assign distinct fresh tips to classes that enter at the same old ID. Thus [0,0,1,2] covers [0,0,0,1]. A pair is also covered by [0,1,2], using a reduced list. Reordering and scaling all multiplicities preserves the winner and scales its total. The transfer proof applies this in both directions after cross multiplication.

For a missing v of length L, take its symbols as visible. Each has only itself at zero. Offer an earlier hidden candidate at distance L+1 from each symbol. For each symbol i with count p, add two later rivals. From source x their distances are L+1 plus or minus the difference between L times the indicator of x=i and p. All distances are positive. At the target proportions all rivals tie with the hidden candidate. At every other proportion one beats it. Removing the candidate preserves visible reach and every tested optimum while changing the missing one. Arbitrary rows also allow a lone visible input to have no comparison candidate, which explains the extra arity condition.

```lean
import CoverLaw
open Envelope Envelope.HistoryCover
#check unitLaw
#check law
#eval [0,1].map (fee [0,0,0,1] 0 true)
#eval [0,1].map (fee [0,0,0,1] 0 false)
```

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryCover.law
python3.13 -B research/lean/historycover_controls.py
```

The controls read Lean fees, expand them into private unit paths and check winners by breadth-first search. The Vepo fixture supplies an old graph and ID order. A modeled shortcut and deletion are distinguishable even with a pair, despite that policy missing 3-to-1 universally.
