# One required hit can need every distinguishing operation

```lean
import QueryStarLaw
open Cache Cache.QueryStar
#eval (Support.entries (sample 3)).map (assign 3 [0,1,2])
#eval (Support.entries (sample 3)).map (assign 3 [0,2])
#check QueryStar.correct
#check QueryStar.law
```

Acquire n down through 0, then require a hit on 0. Bypass the positive entries and keep 0 in a one-entry, one-byte cache. The original key of each successful acquisition is the entry itself. Query j returns true exactly on entry j+1.

The first list in the example gives [1,1,1,0,0]. Omitting query 1 gives [1,0,1,0,0], silently giving entry 2 the same label as 0. A common list of ordinary queries works for first-match numbering exactly when it contains every index from 0 through n−1. This attains the upper bound of HISTORYCORPUSQUERIES.md. For n positive, only two distinct labels are needed. For n zero, the list may be empty and one label suffices.

The contract requires correct key comparisons between demands and acquisitions anywhere in the corpus. Even assigning one constant label would keep this particular trace feasible. The lower bound counts operations in a common list for the comparison contract. It does not establish a cost for a cache policy or an adaptive comparison.

```sh
python3.13 -B research/lean/library.py check Cache.QueryStar.law
python3.13 -B research/lean/historycorpusquerysharp_controls.py
```
