# Smallest revealing interface

Which is the smallest number of exposed old IDs on which a failed implication can be observed? The [finite solver](HISTORYSOLVER.md) can produce a counterexample at a specified cap. The functions here optimize across missing images before pruning the test list.

```lean
import LeastGraph
open Envelope Envelope.HistoryLeast
#eval narrowest src dst
#eval shortest 2 src dst
#eval shortest 3 src dst
#eval enough 2 3 src dst
#check unrestricted
#check law
#check leastLength
#check noJoint
```

A missing image is a mixed word obtained by assigning labels on a raw target word or a selection of its first occurrences. No source word supplies the resulting proportions. For finite lists T and S the functions take source T before target S.

* `narrowest T S` returns none exactly for unrestricted implication. Otherwise it returns a missing image whose width b is the minimum exposing interface size. All bounded unit histories agree under the implication at every cap below b. The printed DAGs already witness failure at b.
* `shortest k T S` returns none exactly for implication at cap k. Otherwise it minimizes the number of positions of a missing image subject to the cap.
* `enough k n T S` decides existence of such an image with at most k distinct labels and n positions.

## Why these minima differ

Take source `src = [[0,0,1]]` and target `dst = [[0,1,2],[0,0,0,1]]`. At cap two the shortest failure is four positions long. At cap three a failure of length three becomes possible. No single missing image realizes both minima. Kernel reduction verifies both attainable bounds and the excluded corner.

Length measures the exact selected or raw image before reducing counts. It can differ from the original word length or the length of a proportional representative. Neither objective minimizes the number of graph vertices, edges or future appends.

Even the width objective needs care. With source [0,1] and target [0,1,2], a minimum test list at cap three contains only a width-three word. An image of width two and ratio 2 to 1 already exposes failure. Pruning preserves the decision at the specified cap and can discard a smaller witness.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryLeast.law
python3.13 -B research/lean/historyleast_controls.py
```

The controls check both graph pairs in the tradeoff, then repeat after renaming onto acquired ranks. They model observations on generated graphs.
