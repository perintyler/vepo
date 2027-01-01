# When a standalone work frontier stops being substitutable

Use POOLED's local bit queries, independent conjunction, designated accepting point and r synchronous rounds. The observer is the Pareto frontier of worst and designated probes after optimizing the joint task. A summary is substitutable if equality suffices in every such future conjunction. Scalar tradeoff frontiers suffice for r=1 or 2 and fail for **every r≥3**, even with total Boolean tasks.

For one round work is fixed on all inputs. For two, write the vector as (a,b,e). The last batch on the designated first answers can always be made minimum. Then b=e≤a because a includes those residual costs. In fact if the last batch were longer, replacing it by a minimum batch could only lower b and e. Thus the projected Pareto set determines the whole reduced profile (a,e,e). Substitution follows from POOLED.

## A separating family

Independent Sol separate292 supplied the depth-two selector example. The following extends it to all larger depths. Put d=r−1. Take two signal bits x,y, and output x if a selector h is true, otherwise y. Designate both signals true and all selector bits zero.

* A uses parity of d fresh bits.
* B uses a complete depth-d decision tree with distinct bits at each internal vertex, following the bit to the next vertex. At the last level output that vertex's bit.
* Context C is OR of two new bits with first true and second false.

Each selector has real multilinear degree d. For the tree, the two subtrees have disjoint variables, so multiplying their difference by the root bit raises degree by one. Therefore each signal task has degree d+1, including after either one signal is fixed, and degree d after the two signals are set unequal. A deterministic depth-k decision tree has degree at most k by summing its accepting path indicators. See [Nisan and Szegedy on Boolean degree](https://web.vu.lt/mif/s.jukna/boolean/Nisan-Szegedy.pdf). Parallel probes can always be serialized.

Work d+1 suffices by reading the selector then one signal. At this budget both signals must wait until the selector has been determined on the designated path. More precisely for B the only possible first probe in a work-optimal computation is the root. Fixing any other selector bit leaves the untouched opposite subtree and a degree-d selector, so a query there followed by a signal decision would exceed the budget. This also forbids any other query in the first batch since it could be serialized first. Repeat after the answer, down to a single selector bit. For A every restriction of fewer than d parity bits leaves parity or its complement on the rest, with the same argument excluding early signals. Hence minimum designated work at d+1 is d+1, and B requires d+1 rounds to attain that budget.

For d>2 intermediate designated costs need care. At work d+2, probing both signals first, then computing the selector only on inequality achieves designated work two. One probe cannot certify acceptance. Since the worst budget is integral, the complete frontier of either task is {(d+1,d+1),(d+2,2)}.

In the joint task with C, A attains work d+3 and designated cost three. Probe the first OR bit alone. If false, spend one more on OR and solve A optimally in two remaining rounds or more. If true, probe the signals and handle any inequality by parallel parity. For B designated three forces both signals and only those in B. Any single selector bit leaves a nonconstant selector at d≥2, so no other two probes can certify the designated point. If batch one probes no B bits, B needs at least d+2 work in d remaining rounds. If it probes one signal, fixing it retains degree d+1. If both, choose them unequal. In every case B contributes at least d+2 to the first-round commitment and C at least two. Thus B requires d+4 or more for designated three. No independent optimizer may safely identify A and B by their standalone frontiers.

## Checks

Run python3.13 -B -m unittest test_contextual. A separate feasibility oracle tested every indicated budget (worst 3 through 7, designated 2 through worst) for the joint total tasks at d=2 over one through three rounds, visiting 32,137 states. At three rounds A with C gives (5,3) and B with C gives (5,4),(6,3).

An additional promised example replaces the selector tasks with NOR of two bits versus a two-input multiplexer controlled by a third bit. An auxiliary bit can always be one and can be zero only at all-zero data. Designate all zero including this bit. Computed standalone frontiers both give (2,2),(3,1), while the same OR context separates them at (4,2). sweep computes effects of larger OR contexts. Next seek a decision procedure for equivalence against all continuations.

Sun Dec 20 05:02:15 UTC 2026 parent 5826780566d717e09262121ae300043322470493b6c1de61004352cb779d7612 new 55c950b6fe578ad5d54759a72378978bd67b13ed32f03ec28ce77e9ffd6f73c8 op 3595. Clean CLI MCP 2bb27f6. Verified 799 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 801 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol separate292 supplied the total three-round witness. Next full abstraction.

Evidence manifest SHA-256 95220bca5e39c336d8ef1b96524ba5cf27806cdab7d1e16a9cb5b555720d205e.
