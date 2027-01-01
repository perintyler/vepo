# Recover a physical repair by visible source ordinal

Revision 6bbd9a66e65a51db834119f439d9d7b1b2f26ed1f6523e5fdef4352ecf08b9fb, parent 8857b7ce8b823150d1edc4468ffb4f592d460021de19eebb8b8991b6627d2155, op 3795 on vfr-1219-possibility. decode737 ad3f44a10c11519ffed2485e5f887be0697164d66bd065e9b3e04e68a884a0c9. New command and API in research/possibility/SOURCE_NEAREST.md. Combines [projected elimination](https://escholarship.org/content/qt6484j1kw/qt6484j1kw.pdf?v=lg#page=165) and [ADD traversal](https://www.ijcai.org/proceedings/2022/250) with exact component payment limits. Clearing all nonreachable flips satisfies every inactive clause, so independent component minima sum to an achievable lower bound. Constrain payments to those minima and restore the entire theory for projection. Every optimum is retained, including the hidden extension in Sol's nested activity counterexample. Eliminate hidden choices by union then count visible choices by addition. Recover in reverse order by conditional integer branch ratios and choose either feasible hidden branch. Verify original clauses and labels directly.

The constructed double input over Git 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b to d6036f206787580a4b0f6d8548b43e1579589ecf admits 211344603217920000 nearest labelled outputs. This compilation created 7279 diagram nodes, 8095 memo entries, charged 303051 propagation units and 277056 scan units in addition to discovery and reading in native.log. Full projected moments729 required 109611 nodes for a richer task. Rank 211344603217919999 changes 56 labels on 44 paths, charging 23864 labelled bytes and 53 physical flips. Independent fixed-output solve agrees. Both preferences recover identical input and output fingerprints, parser and static audits passed. Initial verify738.py wrongly expected identical final physical activity. Retained this failed check. paired738.py shows 227 different physical bits in both endpoints and identical flip sets here. Equal flip sets are a case observation. Only the output, distance and source semantics of the bounded model must agree. No execution, runtime savings or behavioral equivalence claimed.

All 26 counts and distances verified against tie736, 477 rank inversions with both preferences. Six regression tests include 400 tiny exhaustive instances and 2^70 tied choices. Full direct suite passed 399. Scoped vepo check passed formatting only, host lock mismatch warning and no Rust tests. CLI and MCP clean 2bb27f6 as checked at start. All six saved files compared bytewise through MCP, CLI and disk, mode 600. Replay bash "$E/replay.sh" from Slot root with E set to the experiment directory. Next measure the exact distribution just above the minimum while counting each projected output once.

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

Evidence 0ca2ba39b3af7aaa7f7de006edd31c923c01a43674597dd7c34b7d24744bd4a1.
