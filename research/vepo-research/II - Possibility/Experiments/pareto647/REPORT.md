# Complete tradeoffs for guards in five affected intervals

Private 2dfc8658b16c7eb98994bafdddcc371ac2f2505780fa79af347a067b42f1387a. On these ten theories, every assignment has one or two nondominated cost triples for simultaneous caller-preserving syntax repair. Coordinates count toggled V variables, changed attached paths, and bytes in the symmetric difference of labelled active chunks. The last measure charges a removed and an added chunk separately even if their text is similar. It is unrelated to a shortest textual edit script. This is a structural proof for these inputs, using explicit case recognition. Related [multiobjective optimization](https://arxiv.org/abs/1802.08637). The low frontier size follows from the costs and hard dependencies below and does not hold for arbitrary independent repairs.

## Coupled case

For 16→8 and 16→0, each failed free pair requires one toggle. Both choices affect only their own file and exactly one chunk each. Select the smaller chunk for each, namely 1481, 268 and 263 bytes respectively. The other simple guard is entailed. These independent contributions add and must be paid. An already valid core needs no edit.

If the reconcile guard fails, its two active chunks weigh 1052 and 1055. Keeping child reach on forces the 1052 chunk off and a 29-byte addition by unit implication. These two switches alone always work by repair638. Their only occurrences are on the same file. Hence (2,1,1081) dominates every other such core change.

Turning child reach off loses the 1055-byte chunk and the entire reached child, adding a second changed path. Let L denote its old payload. Old theory plus the trigger contradicts absence of all 13 child chunks, so L ≥ 25. If single-toggle removal is feasible, it attains (1,2,1055+L) and dominates every other reach-off choice. Both points survive as they trade paths and switches. When removal is infeasible alone, Sol's caveat is essential. A true caller that requires this reach forbids all reach-off completions. Otherwise some old clause formerly satisfied by reach now fails. Every such residual is a negative pair representing a currently active external chunk on a separate path. Any successful completion must turn that chunk off and change an additional bit. The external loss is at least 80 bytes. Thus even at L=25 all such multi-toggle choices are dominated by the reach-on repair. The proof uses the actual incidence check and the event tests in gap642.

The native old assignment has L=25 and the two triples (1,2,1080) and (2,1,1081). With L=46 the first costs 1101, reversing byte preference. Both payloads occur under both layers on both intervals, with all three free pairs passing or all three failing. The full program returns the corresponding costs and edits, verifying all clauses and observations.

## Single file cases

Each affected file has a common pivot. The unique way to satisfy the guards without changing the pivot requires turning on all missing alternatives. Equivalence mates also flip. Every edit there has a visible unconditional occurrence and a known byte cost. The pivot alone is always feasible. Once the required alternative weight reaches pivot cost it cannot improve any coordinate. Below pivot cost the union of required toggles breaks no hard row, does not touch callers and meets the lower bound. Discard dominated triples. When the input already passes, retain just the identity.

32→24 has a real trade at both failures, (1,1,1481) versus (2,1,227). At 24→16 one 546-byte edit dominates the 565-byte alternative. At 8→0 flipping 743 also requires 749, giving (2,1,240) versus (1,1,442). Another single option costs 373 and wins outright. The other alternatives cannot beat 442. Cross-check one witness per nonempty fault pattern in both models by exhaustive toggle subsets of the local universe, including 32256 subset probes per layer for 8→0. No general claim about exact frontier multiplicity of implementations outside these cases. Next automate the proof without file or literal templates.

## Replay

Byte-identical bash "$E/replay.sh" with E here in pinned Slot. Inputs windows635/fixed.log b2c38cfe42b7cb5e0ea035be3d9d79c2e09d16c9e4af16991f020539644d2c8f, seams636/scan.log 78106b97324039e1ca0c7219952da19c020a84d9499ff2875e311716863a26ca, paths646/fix.log e955a22add2bc3ce8c766cc41012f1602211d999731f96aa783690f4270b8136, rescue645/native.log 257c168a1a7806d175098cc37bf7cfaaf3b4fe780b4d826d40a25776bcb456bc. Git pairs and file counts, 16→0 joins last two.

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

Evidence 89631f165d182fde4208e483442ff99e76e64ed297911a2068cbbfef8382fdbf.
