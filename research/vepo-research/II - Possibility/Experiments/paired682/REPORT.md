# Pareto optimization over pairs of representations

Private 3e3e846784b1b4a8a987abbfae4c445c8e73196b9bef251f3abbc77da6ee610f. Fix an attached map. Allow any old assignment satisfying B and producing the map. Allow any new assignment satisfying F and preserving caller labels. Price paths and labelled bytes as usual, plus the Hamming distance of the pair. This changes the optimization question when hidden inputs matter. The old assignment may depend on the selected output.

## Method and result

This combines [Dalal's minimal change](https://cdn.aaai.org/AAAI/1988/AAAI88-084.pdf) with a [multiobjective](https://arxiv.org/abs/1802.08637) map quotient. Represent both endpoints by flips relative to any old witness. Propagate B with the observed activity and add a second variable for each undetermined old bit. For these coordinates put zero cost on both copies and a unit flip cost on a flag required by mismatch. For determined old bits the final flip alone pays. Keep the other positive flags for active changes and paths. Every optimal flag is exact because removing an unused one strictly improves price. Every caller is observable from the input map.

Reachability projection at each residual can discard hidden ties. As Sol emphasized, restoring a set of variables to zero while preserving feasibility and fixed choices cannot remove any positive flag from an efficient witness. All occurrence changes have positive prices and the flags determine output activity given the old vector. The projection therefore preserves a witness per distinct efficient image. Pareto elimination must retain ties until deduplicated by image. There is no guarantee on multiplicities of physical pairs.

On query 5 in 16→0 the fixed solver produced six choices. The paired solver found exactly three at (10,2195,14), (11,1960,13) and (12,1953,13). For the latter two it changed hidden old bits 1033,1038,1039,1048 before the paid edit. All six different physical input witnesses from unpriced681 give identical priced image results under paired optimization. On the anchor, 389 old variables remain after units. The joint solve charges 59 states, 33123 indexing and 68234 scan visits versus 51,28825,36825 for direct solution at a fixed representative. These solve different problems. Six of the 24 sample results changed when comparing the entire priced image sets. Every case completed. Tiny tests cover 360 instances including 278 with several old representations, 169 feasible requiring a change and two price groups with distinct tied images. Full pair enumeration agreed throughout.

A sharp compositional limit is that minimum Hamming separation between sets is not a metric. With three bits observable only under a gate, visible 000 and 111 with gate on are distance 3 apart. Each is distance 1 from the gate-off observation through different hidden representatives. One cannot concatenate the two witnesses for free. Replay bash "$E/replay.sh" in the pinned Slot with E here. Input unpriced681 8896b1fd6375de0bb75fafb935a7bf658b62214af50ad6094aa186b05cce7bcc. Next test if any common old witness supports every efficient output at its ideal price.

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

Evidence 98113c143bc132f9e5f2aed3b7900680d0f5dc78734eb60455bb49bd021482d9.
