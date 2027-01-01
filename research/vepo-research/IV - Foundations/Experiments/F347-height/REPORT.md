# Parallel verification capacity depends on the spare slots

Saved 7d8ee5fbe4528252717cc22f035bf9fe0bfafc1baabc11067e65f4e1255c628e, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 45bbeac219914e810e1866e89367c7ed6dc4f6a7881a87ebf5c959bd37a4b644. Use F343's known gate requiring two successes on n checks. A round selects up to P previously unobserved inputs before seeing any of that round's results. We measure probability of still being undecided after n−1 checks. All checks take one slot. The scheduling ingredient is [Hu's parallel sequencing of assembly trees](https://peterhuistyping.github.io/CPU_Scheduling_Review/Sched/SMP-1961-USA_Hu-ParallelSequencingAssembly.pdf). The reduction and worst verification penalty exploit the freedom to change the inspection tree.

## Exact capacity of a policy

For a rooted tree from F343 write N_d for its number of vertices at depth ≥d, with root depth zero and height h. The minimum round count is

    B(P)=max_(1≤d≤h) [d−1+ceil(N_d/P)].

Equivalently to meet b≥h one needs max_d ceil(N_d/(b−d+1)) workers. Extra workers never take the policy below h rounds.

Indeed, consider the all-zero path of a b-round strategy. The omission on the singleton at i must occur strictly later on that zero path than i or be the zero path's omission. Simultaneous probes cannot adapt to one another. Thus all nonroots need slots strictly before their parents with the root left unqueried. Conversely follow any such schedule until the first positive round. If i is the sole positive there, omit its parent and fill remaining slots with every other unobserved check. The parent is still free. If multiple positives occur the gate is resolved. This realizes exactly the specified tree loss. Early decisions may be padded within the given capacity.

Sol workers347 gave the following proof of the scheduling formula. Each vertex of depth ≥d needs at least d−1 later slots on distinct rounds for ancestors. For sufficiency remove up to P deepest currently eligible leaves each round. Once fewer than P leaves at depth at least d are removed, all eligible leaves there have been taken. Their count in later rounds cannot increase since each removed vertex enables at most one parent and no higher vertex in the tree can enable a deeper vertex.

Let t be the first round with fewer than P jobs, h' the remaining height at its start. Completion time is t+h'−1 by stripping all leaves thereafter. If there was no short round all slots were full and the d=1 lower bound suffices. Otherwise h'≥1. If some earlier round s removed fewer than P jobs at depths ≥h', the remaining height at s was h'+t−s since every subsequent step through t−1 stripped that deep part completely one layer at a time. Replace t,h' by s,h'+t−s and repeat. The sum is unchanged. At termination every earlier round used P jobs at depths ≥h' and at least one still remains. The lower bound at d=h' now matches completion time.

## Sharp worst penalty relative to sequential verification

Let ceil((n−1)/P)≤b<n−1 (so P≥2). Write

    slack = bP − (n−1),
    T = 1 + floor(slack/(P−1)),
    l = max(0,n−1−(b−1)P).

For a known arbitrary population, take the minimum b-round ambiguity probability minus the fully adaptive minimum, then the supremum over populations. Up to absolute constants this is

    (l−1)_+ / n  +  1/(nT).

For b≥n−1 the penalty is zero. Smaller than ceil((n−1)/P) is outside this fixed probe-count comparison. With unlimited workers and b≥2 below n−1 the penalty is of order 1/(nb). When every slot is required, l=P and the scale is P/n. In that regime adding workers can be valuable even when enough slots already exist.

### Upper bound

Take an optimal rooted tree. Preserve its root. Only new edge masses can increase loss. Pair weights sum to at most one. For b=1 use a star and the trivial bound one. For b≥2 and T<6 attach max(1,l) uniformly sampled nonroots to the root and every remaining vertex to one uniformly selected member of that sample. The schedule is feasible by the depth formula since at most (b−1)P vertices have depth two. Each root edge occurs with probability max(1,l)/(n−1), each other edge with probability at most 2/(n−1). This gives the claimed order.

For T≥6 any tree of height ≤T is feasible since N_d≤n−d for d≤h and (d−1)(P−1)≤slack. Put q=floor(T/3). Keep the q shallowest vertices with fixed tie breaking and their connecting edges. Pick u uniformly inside this prefix and v independently uniformly outside. Redirect v's parent to u. Choose a uniform depth residue modulo q. For every other exterior vertex at that original residue redirect its parent to v. No cycles are possible because chains reach the prefix or v in at most q steps, while v points directly into the prefix. Height is at most 2q+1. Each candidate connector has probability at most 1/(q(n−q)), and either endpoint of another new edge could be v with probability at most 2/(n−q), followed by the independent depth test of probability 1/q. This proves O(1/(nT)) even for concentrated workloads. Averaging proves a deterministic choice exists.

### Lower bound

Number vertices from 0 to n−1. Put half the probability on singleton 0. Split the other half uniformly over nonpath edges incident to at least one of vertices 0 through T−1, excluding all edges of the consecutive path. Here 1≤T≤n−2 since b<n−1. The path rooted at 0 has zero risk. Changing root costs at least one half. With that root, avoiding every paid edge forces a chain through the first T vertices with all later vertices at depth ≥T+1. This requires n−1−T≤(b−T)P by the depth restriction, impossible since T(P−1)>slack. At least one paid edge is required, costing Ω(1/(nT)). When l≥2 we have T=1. At least l children of the root are required, only one free, giving Ω((l−1)/n) on the same population. Randomization cannot lower these pointwise policy bounds.

## Computation

Python3.13 -B offline.py reproduces first.txt. Prüfer enumeration with root fixed through n=6. Direct subset scheduling DP agreed for every worker count 1..n−1, lower obstruction checked over every feasible tree and restricted horizon. Tested depth compression across all connector and residue choices on paths and binary trees at n=9,16,27 for T=6..n−1. 211711 units with one replay reserved. Inference unknown. Next implement round schedules with explicit capacity certificates and test where greedy scheduling an unconstrained optimum leaves avoidable delays.
