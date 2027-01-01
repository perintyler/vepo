# Certifying a known two-parent line

```lean
import ReferenceBound
open Envelope Envelope.HistoryReference
#check HistoryReference.law
#check HistoryReference.bound
#check HistoryReference.valid
#eval HistoryReference.certificate id (fun x => if x=1 then some 3 else none) 4
```

Assume the visible vertices form a line in a known ancestry order with all consecutive links, arbitrary distinct IDs and at most one additional forward edge at each source. Both graphs must satisfy this promise with the same order, exposure and numeric bound B. For the reference graph supply the extra parent of each site, or none. Describes requires exact information. This cost excludes acquiring the reference.

Choose a fresh extension per probe. Attach tip B directly to y and by a private chain of length L to x. Record whether y wins the raw observation on [x,B]. All questions are fixed before observing the comparison graph. Equality of these bits is equivalent to unrestricted substitutability. The schedule has length at most ⌊(n−1)²/4⌋ + 1, with truncated subtraction, and is empty for n ≤ 2.

* A known extra edge needs just its direct test. Use L = 2 when y has smaller ID than x and 3 otherwise.
* With no extra edge from x, pair possible targets consecutively starting two ranks later. Use a direct test on a leftover singleton.
* For a pair z,y in that order use the probe to y with L increased by one. An edge to either site in the comparison graph forces a positive answer. The reference answers negatively unless the immediate successor of x has an extra edge to y. In that case use both direct tests.

For example, on 0→1→2→3 with 1→3, a grouped probe from 0 to 3 also answers positively after adding 0→2. Splitting the pair detects the difference. Each split costs one question, which the bound charges against the following row. See ReferenceBudget.lean for the induction and HISTORYTWOPARENTS.md for the adaptive comparison of two unknown graphs.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryReference.bound
python3.13 -B research/lean/historyreference_controls.py
```

The simulator checks raw graph answers against the emitted Lean probes. The ranked fixture uses one synthetic edge for line completion. No claim of optimality or of a native Vepo probe API.
