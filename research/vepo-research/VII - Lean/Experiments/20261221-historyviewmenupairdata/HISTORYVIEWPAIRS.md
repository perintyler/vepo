# Validate every ordered pair of raw or joint menus

```lean
import ViewPairLaw
open Envelope Envelope.HistoryMenuPair
#check HistoryMenuPair.criterion
#check HistoryMenuPair.law
#check HistoryMenuPair.optimal
#eval packedPair 2 true true 12
#eval packedPair 2 false true 12
#eval zeroWord 2
```

Both menus are legal and use the same observation interface. One sample must validate every ordered change, including the unchanged case. The arguments are width, whether each menu must identify permitted hits, whether replies are joint, and the bitset of permitted packed masks.

For a family containing an injective menu, include every permitted hit. When any hit is permitted, also require this implication for every ordered pair. If equality of source replies implies equality of destination replies on the sample, it must do so globally. The reverse order is included separately. This gives an exact test even when the family is infinite.

For identifying menus, the least sample from HISTORYVIEWMENUS.md for forward validation against identity still works. It contains every pattern that can collide under an allowed source menu when hits are possible. For unrestricted menus, any permitted hit forces the entire cube in both channels. Without permitted hits an empty catalog suffices.

For example, width-two joint menus with 2 and 3 permitted need [2,3] with identification and [0,1,2,3] without it. The unrestricted identity comparison needs only [1,2,3]. To see why zero matters for menu changes, take the empty menu as source and the one query [2,3,5] as destination. Every nonzero mask has the same destination reply, but zero has a different one.

```sh
python3.13 -B research/lean/library.py check Envelope.HistoryMenuPair.contrast
python3.13 -B research/lean/historyviewpairs_controls.py
```
