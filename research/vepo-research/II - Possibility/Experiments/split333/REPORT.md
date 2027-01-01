# Every indexed map lies on a peak-optimal monotone route

Private 477844cc0b52709fc751147f72e3415e33577d230b54ea94af7924b5cc16b9d9. Git 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b to d6036f206787580a4b0f6d8548b43e1579589ecf. Same lexical model as atlas329. Run bash "$E/replay.sh" in Slot with E set here. Passed.

The universal waypoint peak is exactly eight files. Every monotone endpoint route needs eight because an implication cycle touches eight distinct paths. The previous star orders already achieve that for the suffix by taking the dual formula on absent bits and reversing the result. The prefix star order has only two nine-file batches. Their restricted versions admit a two-step refinement determined by a single bit of the waypoint. No other cost is asserted optimal. This is a constructive result on the pinned [reconfiguration](https://arxiv.org/abs/1404.3801) instance, including all approximately 2.88 × 10^533 indexed projections.

Let X be the chosen representative set. Add each prefix batch D restricted to X. For a split, first do the selected bits outside the deferred subset H, then those inside it. A failure after the first part would activate every antecedent with some latest antecedent in this batch. The previous max-time guarantee puts all consequents at or before this batch. X contains some consequent and no selected one could be earlier, so the latest consequent is tied here, as Sol verified.

Times below start at zero in reversed growth order. On batch 394 defer 1550 and 1426 if 1425 belongs to X. Otherwise defer 1587. On batch 715 defer 2022. On all 14 and 24 tied clauses the first part is safe because either a local antecedent is deferred or known absent, no consequent is deferred, or an undeferred consequent is guaranteed selected. Each part touches at most eight files even before restriction. This analytical check in tiny333 covers all targets independently of their correlations. Also checked all 63 and 6141 projections occupying nine labels and 13203 safe transitions on seeded tiny controls. Dropping checks admitted 955 invalid tiny transitions.

The two uncompressed orders have 1614 and 1757 steps before splits and restriction. Only nonempty steps count. The split choices came from tie inspection followed by exhaustive verification. Next merge batches and exploit file labels to bound navigation cost.

Evidence 1756782a799c8695f0220589cec6a4685911fde35b140d028e69d7d96e845b0b.
