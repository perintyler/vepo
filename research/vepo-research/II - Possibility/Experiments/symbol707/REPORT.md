# A normalized decision diagram for all positive priorities

Private 947a63d5516d31927df996e07031ff4fdfc8ec8f5a0798a8a888636d82a00960. Weights706 6c129ff6ee4458090a2784865546709f52598c0cc1d59e76c9c5524846ce1a0c supplies the semantics and 24 anchors. A finite support family maps each changed occurrence set to its minimum paid physical Hamming cost. Store as a [zero-suppressed family](https://www-alg.ist.hokudai.ac.jp/~thomas/TCSTR/tcstr_04_1/tcstr_04_1.pdf) with [edge offsets](https://mpedram.com/Papers/kluwer_evbdd_chap.pdf) normalized by subtracting each subtree's minimum finite fee. This is a synthesis with subset pruning for paired repair. A zero high child suppresses its node. Equal children alone do not justify suppression because one side includes the pivot occurrence.

## Operations

Disjoint products add fees. They preserve minimality because if one support is a strict subset, all factors are subsets and at least one strict, implying a strictly higher fee for that factor. Pointwise minimum on alternative branches first merges duplicates. Recursively minimize both sides. On the high side discard every suffix having a low subset at weakly smaller fee. This includes equal suffixes, with branch offsets applied as Sol noted. A discarded low subset has its own witness subset of weakly lower fee, so comparisons with minimized low suffice. To cut A by subsets from B, cut low A by low B and high A by both children of B. Decreasing remaining variables proves termination. None of these rules require enumerating a family. Worst-case size and apply work remain exponential.

Branch counts sum. Unranking selects a branch by the low count and accumulates fees down that path. Ranking inverts this using support bits. All 851 real records matched both ways. 1406 source nodes, 31258 operation calls, 10287 memo entries and 3180 created nodes summed over separate diagrams. 1196 nonterminals reachable at roots. On 16→0 sample 5 the 328 repairs use 68 reachable nodes, 242 created. On sample 9 the 192 need 259 reachable. Simple explicit records can be smaller. Neither cardinality nor calls alone imply a speed ratio.

250 random fee families and 240 tiny source instances matched exhaustive controls. A synthetic disjunction per pair with additional hidden mismatch for one option yields 2^100 efficient effects at 200 reachable nodes and 10200 created using adjacent pairs. Ten pairs with all first choices before seconds take 2046 reachable nodes against 20. Indeed every first-half assignment requires a different exact second-half completion. Guarded caps reduced for the host memory advisory. Replay bash "$E/replay.sh" from the Slot with E here. Next search for genuine combinatorial branching at an adversarial real input, keeping the independent sample separate.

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

Evidence 0ae5544d26e37d1d70c1e5f7553ad97676145bb994442010c6892ed1321b32a7.
