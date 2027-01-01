# Deciding history implication for finite policies

Given two lists of equality patterns, does agreement on the source imply agreement on the target for every bounded pair of unit histories with at most k exposed old IDs? [Interface semantics](HISTORYINTERFACE.md) describes the quantifiers. Inputs may have repeated labels, duplicate words and arbitrary natural-number names.

```lean
import SolverLaw
open Envelope Envelope.HistorySolver
def src : List Word := [[0,0,0,1]]
def dst : List Word := [[0,1,2,3]]
#eval tests 2 dst
#eval price 2 dst
#eval accept 2 src dst
#eval miss 2 src dst
#eval accept 2 (src ++ [[0,1,2]]) dst
#check law
#check reject
```

At cap two the target needs both 3 to 1 and 2 to 1. The source supplies the first and misses the second. Adding a three-distinct word supplies the missing ratio. A returned word v generates a pair of graphs with the same old reachability. The source agrees on them and the target distinguishes them.

```lean
#eval (miss 2 src dst).map fun v =>
  (v.eraseDups, CoverDAG.emit v (owner v) true, CoverDAG.emit v (owner v) false)
```

The two edge lists differ by one hidden edge. This is a witness in the finite graph model. The solver makes no minimum graph size claim. The rank fixture checks both the returned graph pair and a relabeled version against a separate graph calculation.

## Why the search is finite

* Enumerate the raw word and every filtered selection of first occurrences. Assign labels consistently to every occurrence of each symbol.
* To check supply of a mixed target, only names on its support can occur in a proportional image. To project a face, use a carrier of size at most the smaller of k and the number of distinct labels in that face. Every image can be renamed into this carrier and restored.
* Discard nonmixed images. Process the remaining list from the end. Skip a word supplied by a retained word. Otherwise insert it and remove all retained words it supplies. Simultaneous deletion could lose both members of an equivalent pair.
* The [minimum list theorem](HISTORYBASIS.md) identifies the resulting length with the exact worst-case budget for the universal Boolean test model. Only the finite policy comparison and list construction are executable here. Enumerating functions can be expensive. Use small examples.

```sh
python3.13 -B research/lean/library.py check Envelope.HistorySolver.law
python3.13 -B research/lean/historysolver_controls.py
```
