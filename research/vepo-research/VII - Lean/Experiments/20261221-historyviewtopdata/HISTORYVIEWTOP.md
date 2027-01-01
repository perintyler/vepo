# Reduced replies and the all-ones mask

```lean
import ViewTopCompare
open Envelope Envelope.HistoryTopMenu
#check HistoryTopMenu.peakTest
#check HistoryTopMenu.isolated
#check HistoryTopMenu.law
#check HistoryTopMenu.inclusion
#check HistoryTopMenu.withPeak
#eval packedTop 3 false false 128
#eval packedTop 3 false true 128
#eval packedTop 3 true false 1
```

Fix the width, the transfer direction, the menu restriction and the permitted hit bitset. Use false for reduced keys to identity and true for the reverse direction. The second Boolean restricts the comparison to legal menus identifying every permitted mask when true. False includes all legal menus.

Always include the permitted masks. With any permitted hit forward, or two distinct permitted hits in reverse, also include the endpoints of each edge from the all-ones mask to one of its one-bit deletions. For identifying menus skip an edge if either endpoint is permitted. This list is least by membership. At width zero there are no edges.

Reduced queries test disjointness from a group of coordinates. A query separating all ones from a one-bit deletion must isolate the deleted coordinate. Separating all these pairs therefore certifies injectivity. Conversely a legal list can make any one such pair its only collision. A general menu may have other collisions too.

At width three with just mask 7 permitted, forward validation across unrestricted reduced menus needs [3,5,6,7]. Identifying menus need just [7]. Unrestricted joint validation implies unrestricted reduced validation. Identifying raw validation implies identifying reduced validation. Each implication preserves the direction. The graph controls check modeled replies using natural ranks and projected Vepo ID order.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryTopMenu.contrast
python3.13 -B research/lean/historyviewtop_controls.py
```
