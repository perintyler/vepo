# How many fresh source vertices suffice?

```lean
import HorizonCheck
open Envelope Envelope.HistoryHorizon
#eval testZero 0 3 0 [[0,1,2]] [[0,1,2]]
#eval testZero 0 3 0 [[0,1,2],[0,1]] [[0,1,2]]
#eval testZero 0 3 0 [[0,1]] [[0,1,2]]
#eval budget [[0,0,1,2],[3,4]]
#check decision
#check sharp
#check positive
#check finite
```

The first three calls return false, true and false. The last returns three. Width counts distinct symbols. The source extension has a budget d on its total fresh vertices. Every target extension retains an unrestricted fresh count. The old interface has at most k exposed IDs and there is a separate parent bound on each side. The universal transfer property compares bounded unit rows on the same old interface.

## Zero parents on the source

`testZero d k n T S` decides transfer for target parent allowance n and finite source and target lists T and S. It checks ordinary transfer and one extra condition. When k is at least two and S has a pattern with two distinct symbols, T must have such a pattern with width at most d + 2. This works because a single pattern can test all off-diagonal reachability facts by using two exposed IDs and padding the remaining symbols with isolated vertices. All old-only queries remain available.

In particular, for one mixed pattern tested against itself and both parent bounds zero, width minus two is exact when k is at least two. On two exposed IDs fewer fresh vertices leave no possible naming. The example above shows how a smaller pattern can supply reach while the larger one remains essential on a larger interface.

## Positive parent allowance

At parent bound one, a fixed pair of bounded rows agrees on every continuation for one pattern iff it agrees through that pattern's width. No unit assumption is needed here. The proof recovers reach and old winners using a fan and a unary chain. For unit rows and target parent bound at most one, the maximum source width suffices at any source parent allowance. This last statement concerns the universal implication. It does not bound each pair's binary tests. A budget on fresh vertices still allows infinitely many choices of IDs.

The five-class control compares 352 direct unary schedules. Ten changed only the maximal winner, each with five fresh vertices. This enumeration omits longer chains. The rank control compares the observed fixture graph to a synthetic deletion.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryHorizon.decision
python3.13 -B research/lean/historyhorizon_controls.py
```
