# Validate changes between reduced menus

```lean
import ViewReducedSelector
open Envelope Envelope.HistoryReducedPair
#check HistoryReducedPair.splitIff
#check HistoryReducedPair.possible
#check HistoryReducedPair.inclusion
#check HistoryReducedPair.optimal
#eval packedReduced 3 true 8
#eval packedReduced 3 true 128
#eval packedReduced 3 false 128
```

Fix the width, whether both menus must identify each permitted input, and the bitset of permitted masks. A sample serves every ordered pair of legal reduced menus. See HISTORYVIEWPAIRS.md for the general sample implication test and HISTORYVIEWTOP.md for validation against identity.

An empty permission set needs no samples. Otherwise include every permitted mask and every mask that can collide under an allowed source menu. Unrestricted menus therefore require the entire cube.

With identification, a mask s can collide exactly when some coordinate i has this property. After ignoring bit i, no permitted mask contains every set bit of s. Permitted masks may have extra bits. The condition describes a possible one-bit collision at s.

To force s into the sample, query every other singleton and each pair of i with another set bit of s. Add a query containing i and every unset bit of s. Exactly one previously equal pair becomes distinguishable, s and its flip at i. Other collisions in the source menu can remain.

At width three with only 3 permitted, the least identifying sample is [3,4,5,6,7]. Comparing against identity misses the need for 4. With only 7 permitted the identifying sample is [7], and removing identification requires all eight masks. The length results count input rows. The graph tests use synthetic shortcuts and a separate projection of disposable Vepo ID order.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryReducedPair.contrast
python3.13 -B research/lean/historyviewredpairs_controls.py
```
