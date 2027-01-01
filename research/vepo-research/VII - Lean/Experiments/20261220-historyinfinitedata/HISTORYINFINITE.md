# Repetition changes the required fresh budget

```lean
import InfinitePolicy
open Envelope Envelope.HistoryInfinite
#check contrast
#check exactPlain
#check extract
#check finiteOnly
#check fixed
```

`Plain` admits every pattern without repeated symbols. `HistoryWidth.Full` admits all patterns. The target extensions have at most one parent per fresh vertex, and the source allows at least one. The common interface is capped at k exposed sites. Bounded unit rows may have arbitrarily many hidden sites across comparisons.

## Two formerly equivalent policies

With no fresh limit the two policies imply each other. For k at least two they behave differently under a finite limit on fresh source vertices.

* Full needs zero fresh vertices to certify every unary target. A query with several entries leading to the same old site can use repeated copies of that old ID.
* Plain has a sufficient finite budget for each finite list of targets. No one finite budget works for all lists, even restricting comparisons to a single hidden deletion. Plain also fails to certify itself at every finite budget.

The exact condition for Plain is a uniform bound on the length of a nonempty proportional representative of every mixed target projection fitting the old cap. Such a representative has the same normalized counts on all IDs. With two old IDs the ratio one to N already requires N + 1 positions. Distinct inputs can simulate this ratio with arbitrarily many fresh vertices. For a fixed fresh budget d an injective input uses at most d + k positions.

## Extracting finite sources

For any source policy that implies a finite target list in the ordinary unary test, `extract` proves existence of a finite list of permitted source patterns. The count is at most the size of the canonical list of target tests. The maximum width of these chosen patterns suffices as a fresh budget. This is an existence proof. It does not assume access to a decision procedure for an arbitrary source policy.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryInfinite.fixed
python3.13 -B research/lean/historyinfinite_controls.py
```

The controls use finite DAGs, small schedules and labels from a disposable fixture. The infinite conclusions come from Lean.
