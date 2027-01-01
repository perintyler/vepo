# One bit per ordered pair for parent-closed histories

```lean
import ClosedLaw
open Envelope Envelope.HistoryClosed
#check detect
#check rows
#check fullKey
#check lift
#check law
```

For each ordered pair of distinct exposed sites x,y, append a fresh tip B that points to y and has a private path to x. Use length two when y precedes x, three otherwise. Record whether the raw winner on [x,B] is y. In a finite DAG this bit says exactly whether x has direct parent y. This edge test works even when some parents are hidden.

If both exposed sets are the same and closed under parents, the bits recover all routes from exposed sites. Equality of the bits is then equivalent to equality of the rows, agreement on all continuations of the distinct pair pattern, and full substitutability for arbitrary words. No distance ceiling is needed. Extensions share fresh IDs and can reference only visible and previously appended sites. Initially hidden sites cannot be made visible later by an unrelated operation.

The uniform maximum length three is sharp for raw chain sweeps in this class. With visible sites 0,1 compare the empty graph to the single edge 0→1. At length two the alternative candidate 1 ties 0 and loses. The reverse orientation always returns 1. No shorter sweep distinguishes the graphs. This is a length bound and leaves open how many questions are necessary.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryClosed.law
python3.13 -B research/lean/historyclosed_controls.py
```

Controls reconstruct route rows, including longer paths. Vepo supplies disposable parent data. The probes themselves are modeled extensions.
