# Backward propagation and a sub-percent bound

Propagate one Boolean predicate per file from all names revealing that file, following guarded call edges backward. At each name the resulting predicates give every reached file as a function of the source assignment. Exact trace counts from the exponential moment of moment88 for all roots succeeded on four pairs. The static maximum-width candidate main had greatest count in all four. The prediction that a maximum was missed has no positive evidence. The fifth pair 021 is unresolved.

|pair|roots|distinct predicate vectors|largest count L|extra rows sufficient U|U/L|
|---|---:|---:|---:|---:|---:|
|604|1919|368|78446527034305353351168|9554508413339173223|0.0122%|
|513|1766|250|318583494148096|990931583109|0.3111%|
|615|1766|320|815715053746721390592|182790852859920625|0.0225%|
|402|1919|150|377957122048|2239758375|0.5926%|

**L ≤ D(0) ≤ L+U.** One anchor per largest-root trace suffices for every root whose reached bits are always contained within that root's reached bits. At every assignment each trace fixes exactly its reached bits, so this containment is equivalent to partition refinement. For every remaining root add one representative per trace. Sol back89 confirmed equivalence and gave crossing single bits covered by 00 and 11, showing refinement unnecessary. Thus U is conservative.

Reverse propagation is the same least fixed point applied with shared targets. Compare [symbolic reachability](https://www.tvandijk.nl/pdf/2017spin_distributed.pdf). For successful cases the reverse passes consumed 168908–415581 edge visits per pair. Every root matched direct endpoint closure, and forward recomputation on selected roots matched canonical predicate vectors. Checked 175 random systems with 35018 root-assignment evaluations and exhaustive refinement comparison, seed 8901. The inputs are broad spelling lookups in binary endpoint products. No compiler or runtime savings claimed.

## Limits

021 exhausted 400000 Apply entries after 90346 visits. A BSD sed command failed during retry generation, inadvertently repeating the original failure. Corrected inter-column compaction made no difference before its first collection threshold between columns. Reordering by incidence and propagating greater mass first exhausted the same budget after 252500 visits. Forward per mandatory component hit the 150000 node limit on the first root. That attempt did not record its visit count before the exception. One structural inspection lacked a Python search path and was corrected. No exact result imputed. The initial design used identical-order forward validation inside the same manager. Compact and reordered attempts stopped before any separate forward validation could run.

Private 0b214981bc7f98acf622517dd5e319930f99316d9961f782a2eeeeecb360f25b, Git d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 8c60b57d786b40f83237c797d47cca82e7da897b08b7fb2057defa7e44ee8d78. Uses frozen moment88 56c6b49305af3f9f930e11de11909e0c41eb707f5ac0b70fe410104923c42d92. From Slot bash "$E/replay.sh" for back89. CPython 3.13.12. Stages exercised separately and script syntax checked.

    021 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b d6036f206787580a4b0f6d8548b43e1579589ecf
    604 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b
    513 0bab9ae8f1c14d7ba657a4d8a75f4e496d6f5857 551a7f51a598cfb1e99f026dfd95590e8cd4e543
    615 ffd495f9758eaf8e1b1e7d9485b29f653b8d50e9 551a7f51a598cfb1e99f026dfd95590e8cd4e543
    402 53193fa2cc5d39cda0a48a4d8ebea5c1c4f03a99 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b

Next test whether randomized free-bit extensions of one row per largest trace can certify exact coverage without extra rows.
