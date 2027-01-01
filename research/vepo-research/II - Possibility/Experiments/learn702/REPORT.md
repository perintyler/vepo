# Discovering families of efficient repairs across real revisions

Private 947a63d5516d31927df996e07031ff4fdfc8ec8f5a0798a8a888636d82a00960. Input exactlift666/sample.log 62af43c7c146ede87e2f6f5e0f0f25769cae224819910fd3f4ae7adae24bffdd. All 24 sampled B inputs violating F across eight intervals (22 distinct interval and model pairs) produced certified cubes. Each has a uniform nonempty Pareto frontier of priced changed occurrence sets. Independent visible dimensions by interval were 64–74, 160–173, 68, 29–33, 68–70, 300–420, 219–314, 515–661 in history order, skipping 64→48 with no changed inputs and appending the overlapping 16→0. Seven of eight have a cube exceeding one trillion images. These are selected cases. Sets may overlap. No global coverage claim.

## Algorithm

Solve once for each anchor using paired682. Retain one physical old and new witness per distinct efficient price and visible change set. Build simultaneous hard requirements by substituting the two respective offsets from the anchor for each witness. Freeze all changed coordinates across these substitutions and all observations touching one. A greedy independent set of free switches leaves a fixed true literal per nontrivial hard clause and a private readable observation per varying bit. This guarantees the witnesses apply to every input on the cube. Independently check all projected activities, prices and caller equalities.

Keep only constant input observations for the lower solve, dropping other pins, callers and charges. Keep both endpoint theories and physical distance. Every full answer projects at weakly lower price. If every efficient projected priced XOR has a matching full lift, any full efficient answer has identical price to an efficient projection. Positive labelled bytes then force every omitted observation to be unchanged. Sol highlighted the need to compare with the full anchor prices and to exclude physical witness multiplicities. A hidden free bit can double the latter without changing any XOR.

If comparison fails, some projected efficient pair lies outside the anchor answers, since all those answers remain attainable and incomparable. It must differ from the anchor on an omitted old observation or change an omitted observation. Otherwise it would itself realize that undesired price and XOR at the anchor, contradicting the direct solve. Reinstate one such term per counterexample by removing all its free switches. Repeat. Progress is strict and the singleton cube is exact absent resource limits. This extends [abstraction refinement](https://ojs.aaai.org/index.php/ICAPS/article/download/13605/13454/17123) to simultaneous two-endpoint [Pareto](https://arxiv.org/abs/1802.08637) effects with varying inputs.

## Evidence and limits

13 immediate matches and 11 requiring 1–11 refinement rounds. 42 dimensions removed in aggregate. The 24 anchor solves cost 569 states and 810190 scans. 62 lower solves cost 1320 states and 1648239 scans plus 306820 hard, 1042218 check, 268924 witness and other charges in stats.log. Four further deterministic direct solves per cube agreed on every effect including two tied at (19,6169,30) on 8→0 query 9. They took 2278 states and 4402392 scans. Only these metrics are comparable directly. Verification, extraction and decoding have further costs. No elapsed time inference.

All 120 tiny anchor oracles and 197 feasible cube inputs matched exhaustive optimization. Ten mandatory changes gave a rigid zero-dimensional cube. A single disjunction with unequal fees allowed a cheap uniform lift but freeing the expensive coordinate let the lower bound disappear. Refinement restored a singleton. Replay bash "$E/replay.sh" from the Slot with E here. Next discover independent corrections whose priced XORs actually vary by input.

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

Evidence 12457d61dc151c2752baf545df0a9e35b1f5989f0ed42122f8f713c3911746e4.
