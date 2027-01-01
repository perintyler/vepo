# When grouped verdicts suffice for cache comparisons

```lean
import GroupTransfer
open Envelope Envelope.GroupCache Cache
def traces : List (List (Event Nat Unit)) :=
  [[(.ok 3,false),(.ok 1,false),(.ok 0,false),(.ok 0,true)]]
#eval [0,1,3].map (key id (build traces (fun x y => x==y) 2 3 id))
#eval [0,1,3].map (key id (build traces (fun x y => x==y) 3 1 id))
#check GroupCache.law
#check GroupCache.checked
```

Choose one view index for each entry. Index 0 and every index larger than n select the empty reference graph. Indices 1 through n select single-edge alternatives. Target cache keys are arbitrary. Compare every successful required hit with every successful acquisition anywhere in the given corpus, including other traces. A hit counts as an acquisition.

Some menu of m all-ready groups of the kind in HISTORYCORPUSGROUPS.md preserves and reflects all these comparisons exactly when both conditions hold.

1. Acquisitions mapped to the same graph agree on key equality with every demanded entry.
2. The distinct demanded keys, plus a single class if any acquired key is never demanded, fit in 2^m labels.

With n=2, the example gives [0,0,0]. Entry 3 collides with 0 even with three bits. Increasing n to 3 lets one bit give [0,1,1]. Entries 1 and 3 can now share the second label safely for this comparison contract.

Given a correct Boolean test on the required pairs, build first-match numbers, close any gaps between used numbers, then take one representative per observed graph. Normalize the bits relative to the reference. Each returned key is the packed list of failed operations. The classical existence theorem needs no equality procedure. The count can be computed by Numbering.count.

With decidable equality for both fixed observation labels, GroupCache.checked combines menu existence and directed transfer across all cache budgets. Test the two conditions and run the binary comparison with the constructed keys. This uses the optional-bypass model of HISTORYOBLIGATIONS.md. Different traces, changing observation rules, other eviction policies or full answer recovery require separate justification.

```sh
python3.13 -B research/lean/library.py check Envelope.GroupCache.checked
python3.13 -B research/lean/historycorpusgroupcache_controls.py
```
