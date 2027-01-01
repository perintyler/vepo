# Exactly 72162936 price frontiers after hiding edit identities

Private a51e1d38702361cc9f5df638b697dc11662b344842ab2316eb1c3a523b751047. On the trillion698 source family at 16→0, each efficient output is described here by its price only. The 1219770712064 distinct priced XOR sets reduce to 72162936 distinct sets of price triples. The index can select a price set by rank and recover a realizing input representative. No uniqueness of the representative is assumed.

## Deduplication and inversion

A finite nonempty price set has a lexicographically first element. Store this anchor and subtract it from the set to obtain its normalized shape. Translation preserves shape and adds to the anchor. As Sol emphasized, a union within each shape is essential. There are 65 shapes among the 71 local cases. Seven connected cases have one common shape but different anchors. Each of the 64 full header cases has a different disconnection byte charge. They have a single common anchor. Thus only two anchor tables are needed.

Group the 34 independent toggles by their 20 paths. For each group enumerate every local subset with its path count (0 or 1), byte sum and size. For each attainable path and flip count in a prefix, store a bitset of exact byte sums. Translate and union these bitsets by each local choice, starting at offset zero. This is [packed subset-sum dynamic programming](https://uwaterloo.ca/computer-science/sites/default/files/uploads/documents/cs-2012-21.pdf) adapted to path grouping and set translations. Prefix induction proves exact membership. Apply the same update to add local anchors. Population counts give ranks and selecting a bit gives the anchor. Reverse through the anchor and group choices using membership in the previous prefix to reconstruct one realizing trillion698 index. The method is pseudopolynomial in total bytes. Path group enumeration can itself grow exponentially. Here the largest group has six switches.

## Controls

The main implementation built 1104416 distinct external offsets, with 1480312 anchors for the common shape and 1104416 for each of the other 64 shapes. It used 130 path subset entries, 13242 shift/union updates, 733314 source-and-shift width charges in 64-bit units and 9808569 packed bits summed across tables. This is neither a hardware instruction count nor peak memory. Rank/select and forward recovery succeeded for 503 price ranks and 500 original ranks.

The scalar sparse baseline independently constructed the offset set by 10173960 candidate insertions, then 7730912 direct marks for the seven proper headers. Counts and offsets agree. Meet699 independently partitioned intact paths into two 17-bit halves. Enumeration yielded 31053 and 40848 distinct signatures. In 240 membership tests it matched all 120 guaranteed hits and found 72 feasible and 48 impossible byte translations with 214324 complement probes. These tasks and build costs differ. Tiny699 exhaustively verified partial tables through 13 bits. Source proof, materialization, selection and prior discovery work are separate from the DP. No timing claim.

Replay bash "$E/replay.sh" in the Slot with E here. Prior trillion698 bfd85f55e0df7e4d82f5e68ded3956e44fe3d04e21e39c74146ab1e59d92fdca. Next integrate both ranks with native source verification and prove joint mapping at a high rank.

Inputs windows635/fixed.log b2c38cfe42b7cb5e0ea035be3d9d79c2e09d16c9e4af16991f020539644d2c8f, seams636/scan.log 78106b97324039e1ca0c7219952da19c020a84d9499ff2875e311716863a26ca, paths646/fix.log e955a22add2bc3ce8c766cc41012f1602211d999731f96aa783690f4270b8136, rescue645/native.log 257c168a1a7806d175098cc37bf7cfaaf3b4fe780b4d826d40a25776bcb456bc. Git pairs and file counts, 16→0 joins last two.

```
pair 96 80 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 51 63
pair 80 64 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99 63 80
pair 64 48 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99 d6a66552d3a40af452bba197cec284890bd8ccb9 80 80
pair 48 32 d6a66552d3a40af452bba197cec284890bd8ccb9 1837df17cdfa2d216028bc45863d659facb10549 80 87
pair 32 24 1837df17cdfa2d216028bc45863d659facb10549 551a7f51a598cfb1e99f026dfd95590e8cd4e543 87 88
pair 24 16 551a7f51a598cfb1e99f026dfd95590e8cd4e543 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b 88 94
pair 16 8 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94 94 169
pair 8 0 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94 d6036f206787580a4b0f6d8548b43e1579589ecf 169 195

```

Evidence 9da7964fea4df1cc42c76f51ab90886b9eaa42d3055017fdb9f3cc1ed510f364.
