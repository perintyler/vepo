# Monotone symbolic saturation recovers both large buffered relations

Private 9526453baa54d3908a39f6b4a05af8c2f45dc297fa404e8672c3116ed0e7f58d. layout884 8528487086bb2736c0bf53516907d2ae7af44e7b922dc9421eb908b201208f06. Direct and verified bash "$E/replay.sh" in Slot. Same four buffered inputs and caps from prune883. This is a special case of [symbolic saturation](https://dl.ifip.org/db/conf/charme/charme2005/CiardoY05.pdf#page=10) for monotone packets, avoiding repeated fixed-point sweeps.

Let X be legal states and U the subset not yet seeded. Return X when U is empty and zero when U=X. Split both on the first variable either tests. Recurse on the low children to obtain L. Before recursing high, remove from the high nonseeds every suffix that can be obtained from L by adding bits of total weight at most cap minus the pivot weight. The fused difference from prune883 implements that step with no exterior move. Join low and high results by the tested bit. Memoize by (X,U). The initial seeds are empty moving sets at each exterior.

A path starting low can cross once, and can have arbitrary moves confined to either side. Its unique crossing can include other bits, so all affordable suffixes must be admitted together. This gives both directions by induction. Skipping an omitted variable works because either initial value is possible for each seed, and dropping any change to an irrelevant bit only lowers packet cost. Sol notes that bit-dependent transition guards would invalidate this. The cap applies afresh per batch. No cumulative cost across distinct batches.

30720 tiny masks checked against both explicit zero-start and arbitrary-seed reachability. Controls agree. With separator order 110 both 116-group legs complete, 57408 and 53807 memo entries before extraction, versus repeated pruning exhausting 500000 each. Including extraction, 208687 and 191256 entries, 8822 and 8473 total nodes. Exactly five exclusions per leg. Forward 64005715756726646400 and reverse 44718093887221195920 reachable local masks including exterior. DFS verifies both counts but hits 500000 entries on extraction. Both 49-group legs complete with either order at peak 13. Now check global volume and addresses and find concrete predecessors without retaining any layers.

 by offset

    0 d6036f206787580a4b0f6d8548b43e1579589ecf
    8 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94
    16 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b
    24 551a7f51a598cfb1e99f026dfd95590e8cd4e543
    32 1837df17cdfa2d216028bc45863d659facb10549
    48 d6a66552d3a40af452bba197cec284890bd8ccb9
    64 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99
    80 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857


Evidence 124418d64ef5a22266e2a0c67ce250bf4a3da18cef635995d514c646477ccb8d.
