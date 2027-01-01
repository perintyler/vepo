# When the next pin depends on the answer

After a [pairwise cut test](PAIRWISE.md) fails, a solver can branch on one shared bit, specialize all copies, and try the test again. In each branch it can choose a different next bit. This library proves exactly how much that can save in worst-case depth.

## Running the solver

```lean
import AdaptiveCompact
open CutModel.Alignment.Residual.PairwiseCost
open CutModel.Alignment.Residual.PairwiseCost.Adaptive
#eval (leastPlan goal cubic []).isSome
#eval (leastPlan goal cubic [0,1,2]).map depth
#eval (leastPlan goal cubic [0,1,2]).map (fun p =>
  CutModel.Alignment.Residual.energy goal cubic (play goal cubic p))
```

Expect false, some 1 and some 2. The cubic file needs one pin for the pairwise solver. It also has a direct auxiliary cut outside that solver.

* Use `leastPlan t ss us` with the allowed indices in us. Supplying all site indices guarantees success. Failure means that some assignment to all allowed indices still fails the leaf test.
* `evaluate t ss p` checks a proposed tree. Each leaf must admit an exact pairwise decomposition and a switched cut. Flips can differ between leaves. Label restrictions are separate.
* `play t ss p` returns a global minimizer for any accepted tree. It optimizes both children and restores the pinned bit before comparing the costs. Using play on a rejected tree has no such guarantee.

Duplicate allowed indices are safe. Repeating a query on a path leaves its first answer in force, still requires both children to pass, and adds to the path length. The search may enumerate many trees. Depth counts branches along a longest path. It does not measure total work or elapsed time.

## How much can a tree save?

Let d be the smallest possible depth and n the fewest distinct bits in a fixed set sufficient for every assignment. Under the same allowed indices, whenever a plan exists,

    d ≤ n ≤ 2^d − 1.

The right bound follows by collecting all the internal labels. For pairwise inputs the lower bound is equality. The surviving quadratic coefficients are independent of the pinned values, so any one route through a valid tree gives a sufficient fixed set.

For unrestricted site-list energies **every pair in the interval occurs**. Take a tree with depth d and n internal nodes. Give each node three fresh bits s, a, b. The selector s chooses a child. On the selected path add two units exactly when s and a are true and b is false. Pinning the selectors on the path leaves only submodular pairs. An untouched active triple makes the interaction of a and b vary with s, contradicting pairwise representation. Each node is active for some input. Hence a fixed set must hit all n triples, and a deepest path forces d queries even for a different adaptive tree.

`Sharp.script` uses one clause per node. Ancestor literals disable a clause off its path. Three local literals disable it unless the surcharge applies. `Sharp.smallSpectrum` realizes the result in a single file with a target of 2n records and a source of at most n(d+3) records on every assignment. The construction uses two record values and shared decisions. The full depth-two example has a six-record target and a fourteen-record source. It needs three fixed pins.

## Replaying the evidence

Use `python3.13 -B research/lean/adaptive_controls.py`. Six controls compare small cases with independent truth tables, path and interaction checks, and prefix LCS calculations. See `AdaptiveLeast`, `AdaptiveRoute`, `AdaptiveFixed`, `AdaptiveUnion`, `AdaptiveSpectrum` and `AdaptiveCompact` for the main statements. These are guarantees for the mathematical optimizer. No native extraction, solver runtime or Rust integration is assumed.
