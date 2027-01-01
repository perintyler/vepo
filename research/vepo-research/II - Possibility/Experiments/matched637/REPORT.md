# Does dependency placement matter beyond signed degrees?

Private 2d173b7cdbd6af7aa0fa782755255e2fc821fe9054c1afb022402bcaf48a73e1. Replay from the pinned Slot with E set here via bash "$E/replay.sh". Byte-identical replay. Source theory and exact Git pins in windows635, formulas pinned by b2c38cfe42b7cb5e0ea035be3d9d79c2e09d16c9e4af16991f020539644d2c8f. No seam clauses in either arm.

## Result

Across 24 changed adjacent controls 11 required more synthesis state pairs, four tied, none completed with fewer and nine refused. Thus 20 meet the prospective composite endpoint. Failures under hard resource limits are not measured costs of completion. The three additional overlapping controls on 16→0 all exceeded the projection forward check budget.

Offsets | Real pairs | Controls 63701, 63702, 63703
---|---:|---
96→80 | 449 | S, S, S
80→64 | 429 | 12659, 39070, 35264
64→48 | 101 | 105, 101, 101
48→32 | 117 | 188, 158, 442
32→24 | 64 | 64, 64, 66
24→16 | 246 | 1400, 984, 1205
16→8 | 11186 | P, P, P
8→0 | 1528 | S, 113044 then D, S

P denotes refusal at 40M forward subsumption charges in target projection. S denotes refusal on attempted synthesis state pair 200001. D denotes decoder pair refusal. For all 21 controls reaching ordering, min-fill induced width rose in 14. Width here concerns the combined projected conflict graph and the chosen heuristic. The 96→80 row moves from 7 to 21,17,23. Maximum caller family count alone cannot account for it. Following Sol, condition on completed controls whose target count is within a factor of two of the real count. Nine cost more, four tie. Of five completed with strictly smaller target families all cost more. One example 80→64 seed 63702 has 0.675 times the target cardinality, 39070 versus 429 synthesis states and four advance bits versus zero. The same four ties have equal output cardinalities. No estimator of a causal width effect or population inference from these selected cohorts.

## Design and validity

Using [fixed-degree graph randomization](https://arxiv.org/abs/1608.00607) as a design reference, exchange two clause incidence endpoints of identical sign and identical two-donor variable assignment, preserving the sign and donor truth at every position, signed degrees, widths, base laws, observations and nestedness. Reject induced repeated variables and duplicate clauses. Reseed by trial on each interval. Retain 12 proposals per added literal. Adjacent trials replace 4704 of 4818 clause instances measured as multiset differences. No uniform draw, mixing estimate or independence of these trials. The extra dependencies no longer have source semantics. Logical redundancy and observability of variables remain potential confounds.

For each successful run check both rank round trips and recover three pairs of CNF witnesses with exact active labels. For real controls also compare to every recorded front field in windows635. Synthesis pairs omit projection, frontier and decoder costs, recorded separately in main.log. Low-benefit 32→24 and 64→48 include ties even after most clauses change. Next distinguish reductions that preserve all exact observations from those preserving only maximal sets. Then test whether partitioning by shared dependence can explain or recover the lost performance.

Git pairs and file counts, with 16→0 joining last two.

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

Evidence 512e3f67a04e345ae843163164cbed67a1cd50b0f7c072519be9ee294e32d1fe.
