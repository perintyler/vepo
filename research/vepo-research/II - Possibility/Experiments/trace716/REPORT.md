# Recover both physical endpoints from the original constraint search

Private 7028e840fae08e286cd196477b3f4017b5a1df42a1cc1b1fed9c003ec5f8dafb. On the same families as realize715 39b5dad693be1792f6a7ef87ab4d00b965d8d94f89f02fed7d0f2db33f71dc5f, retained search traces supply every tested witness without a new constraint solve. This is a reconstruction method over [compiled knowledge](https://arxiv.org/abs/1106.1819) and [shared subproblems](https://homes.cs.washington.edu/~beame/papers/cachet-heuristics.pdf), extending our projected antichain to carry provenance.

Keep at every search node its weighted effect root, a mask covering its changed ID domain, and its selected fixed variables, product children or alternatives. Trace references belong to search nodes, not just diagram IDs. The same projected price function can occur under different assignments. At a product, assign each child the subset of its own mask. At a choice test whether the first child contains the desired change set at the parent fee. Otherwise take the other. Union the selected true flip variables along this derivation and default all others to false. The two flip dictionaries recover the actual endpoints.

Sol identified the disjointness obligation. No charged occurrence flag can occur in two factors or already be assigned at an ancestor. Within these disjoint domains each retained support splits uniquely and its fee is the sum including assignment offsets. Pointwise minimum with subset reduction preserves at least one attaining alternative at every surviving support. Induction on residuals and the reachability clearing argument in native712 therefore recover a feasible witness. A support containing an unknown ID or outside the retained family is rejected. Witness choice can differ across equivalent solvers.

On double, 270 trace objects with 1073 stored fixed and link cells and 280477 logical mask bits replaced 61 pinned solves requiring 2281511 scan charges. For the same patch construction the new decoder charged 21507 diagram reads, 10259 trace visits, 6593 set insertions and 221186 materialization terms. For 130 ranks including endpoints, at most 524 diagram and trace visits combined. Output materialization and independent full audits are additional. Counts differ in unit and are not timings. All 26 families passed factor-local reconstruction again. All 851 original sample effects and 260 stress ranks had independently checked endpoints and fees. Each of the two interaction counterexamples failed patch certification but recovered all four effects by trace. 300 exhaustive tiny cases checked all 293 surviving effects and rejected malformed requests.

Replay bash "$E/replay.sh" from the Slot with E here. Next integrate trace recovery, exact lock queries and explanations into the native command.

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

Evidence 436bee8eb058737ac9cb7f9b7afeaa71abff59b8caddeb08b3abba9c5773adef.
