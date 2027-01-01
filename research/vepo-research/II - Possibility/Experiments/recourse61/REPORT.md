# Recourse after interleaved probes and exact one-failure ordering

Private 64fa4b651045adefa999f468403527c931f3f2b807fb38b441e239f18ae0edc5 on d6036f206787580a4b0f6d8548b43e1579589ecf. Frozen minimax59 integer game 66b618a7b44c3b6e1e56d4448fb226a691ce989001b2d50207aad84b636f773b. Git 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b + d6036f206787580a4b0f6d8548b43e1579589ecf → 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94. Same two-failure promise and explicit passes, 12263 worst edits, 10^12 independent addresses.

## Negative control

Select among four files after each probe. Within a file use price order and initially allow its one-edit entries only. State records probe counts, numbers passing per file per price level, and thus remaining queries and failures. At each node choose another probe with worst child or stop. On stopping optimize local price caps together, including every passing choice up to cap, and pass remaining budgets to the 23-file minimax59 contingent policy in order zero. The free baseline is always retained. Induction proves these estimates are attainable, with conservative tail prices as in minimax59. The policy space limits which files can be revisited.

At 87 the guarantee rose from 853298675712 to 921773260800 with price-two upgrades. At 88 the richer policy gave 965667225600. The latter computed 30666 early states, 275994 terminal combinations after local optimization and 1633506 suffix values. Complete replay verified this minimum at actual prices across 3822 leaves including 37 below target, visiting 172050 suffix nodes. The forecast of a better policy failed for these tested orders. This leaves 87..89. No new native work.

## Positive ordering lemma

Let S be the specified set to query on the all-pass path. It must contain a valid support and fit horizon H. Stopping may be deferred. For a passing prefix P and a single failure at x let d(P,x) be the minimum number of remaining successful queries to certify any support excluding x. Previous passes can be discarded. At most one failure is allowed, so a step x at P is viable exactly if |P|+1+d(P,x) ≤ H. The left side is nondecreasing as P grows without x. A smaller prefix can buy back the extra guaranteed successes after x fails. Given remaining set T, choose any last step x with |T|+d(T−x,x) ≤ H, remove it and repeat. Any valid order for T remains viable on removing that step because other predecessor sets only shrink. This proves an exact O(|S|²) oracle test. Earlier completion is harmless if S only describes a planned sequence.

Sol recourse61 independently derived the prefix DAG and backward test. With further failures, use the remaining minimax cost instead of d in the DAG. Greedy monotonicity can then fail. If one pass among three suffices, after one failure with one more possible, having one previous pass saves two remaining probes at cost one. This is distinct from the [expected-cost adaptivity problem](https://arxiv.org/abs/2208.03810). Tiny seed 6101 tested 140 systems by direct permutations against backward and DAG tests. 121 feasible, 50077 branch probes, all agreed.

CPython 3.13.12. Replay via bash "$E/replay.sh" for E naming recourse61. Wrapper syntax and individual trials checked. Evidence 4d7cbca75154898ba86dcce02cb92ece449e46ee0ba772936483c8dc3c8f0d67. Next use the one-failure test to repair suffixes without committing to earlier choices.
