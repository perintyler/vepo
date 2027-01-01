# The price of insurance against a second fault

**Exact audit law.** Fix n≥1 paths with stable binary fault labels. A legal probe returns its complete named vector. The legal family is hereditary, covering the paths in at most b probes. Random choices are independent of the fixed input. Require exact diagnosis on clean and every singleton fault set. Allow probability ε_ij of error on each fixed double fault {i,j} with 0≤ε_ij≤1. No obligation for larger fault sets. Charge every submitted path, including repeats. Consider the sum of expected costs on singleton worlds i with weights w_i≥0. Clean adds n times its weight whatever the optimal policy. This is a different objective from F20's CLI calls.

Let P range over ordered legal partitions into ≤b blocks, x a probability mixture over P. Let d_ij be the probability that i occurs strictly before j in x. The optimal savings from a full scan on the singleton worlds are exactly the maximum of

    sum_{i≠j} w_i q_ij
    0≤q_ij≤d_ij,    q_ij+q_ji≤ε_ij    for all pairs.

This is a finite linear program in x and q. For unit weights discard the order within the optimization. With s_ij the probability of separation, the objective reduces to maximizing sum over unordered pairs of min(ε_ij,s_ij). Thus an error allowance can be used in full on every pair precisely when it is dominated by a mixture of legal partition separations. For a common small allowance its threshold is the best minimum pair separation. In particular any pair forced to remain together at the deadline wastes its entire allowance.

## Why arbitrary adaptive trees reduce to partitions

Fix the random tape, ignoring null sets of failures of mandatory exactness. On clean every path must be queried or an unseen singleton would also look clean. First appearances give P by heredity. In the run with fault i, path i is queried. If j is absent then i strictly precedes j in P. The same tape on faults {i,j} has the same transcript as on i alone and must fail. The corresponding reverse event is disjoint, even before averaging. These are the two q terms. A repeat never saves a label. This proves the upper bound on savings, including for decoders that try to guess missing labels.

Conversely draw P. Inspect until the first positive block. On one positive i, independently of P draw one common uniform number U on [0,1). Omit each still pending j with U<q_ij/d_ij, using zero for 0/0. Inspect all remaining scheduled members within their blocks, discarding empty calls. With multiple positives in the first block take all remaining receipts. Always report the observed faults. Subsets stay legal. Each directed omission has exactly its specified probability. On {i,j} errors are exactly the two omission events. There are no repeats. This constructive proof yields a policy under every feasible LP solution. Correlations between tail omissions do not matter for this contract.

This links adaptive diagnosis to [Šámal's fractional covering by cuts](https://arxiv.org/pdf/0911.2589). That work considers cut coverage and its polytope. Here legal multiway partitions restrict the available columns, directed precedence attaches prices to different singleton worlds and the caps give partial credit. The contribution is the two-way reduction including the adaptive decoder. No absolute novelty claim.

## Consequences

Write N=binom(n,2). With all subsets legal and a common ε and unit weights, use k=min(n,b) balanced groups. Put D=N−sum binom(group size,2). Then **optimal cost is n²−min(εN,D)**. Convexity minimizes tied pairs at balanced sizes. A uniform permutation realizes equal separation probabilities D/N if N>0. Mix first-positive stopping with full coverage. With enough slots for singletons and unequal weights, use descending weights and omit the later j with probability ε_ij. The sharp savings are sum over pairs ε_ij max(w_i,w_j).

With four paths let maximal legal sets be 12,34,13,24, budget two. Only partitions 12|34 and 13|24 fit up to order. Pairs 14 and 23 always separate. The other four have total separation two. Equal mixing equalizes them, so savings are 2ε+4 min(ε,1/2). At ε=1/2 this costs **13 labels versus 14** for the best mixture of complete receipts and any optimizer ignoring errors. The latter must omit every separated later member to save four, thus always fails on 14 and 23. Only one unit of extra coverage is needed if one instead audits just the opposite partner. Fresh Sol independently derived this same example, the unrestricted bound and the sharp branch for ε≥1/2.

In F20's two triples only within-triple probes are legal. Nine pairs always separate. The other six have average separation at most a_b=0,1/3,2/3,5/6,1 for b=2,…,6. A triple split into 1,2,3 groups achieves 0,2,3 separations. Allocate the available extra blocks by largest marginal gain and symmetrize between and within triples. Thus optimal savings are 9ε+6 min(ε,a_b). For ε=1/4 the third slot already saturates the risk budget. More slots cannot improve these savings. The native portfolio remains in full mode by default.

More generally if r legal blocks suffice, write b=tr+u, 0≤u<r, t≥1. Give every block t colors and u uniformly selected blocks one more. Within each block assign colors independently and uniformly. Drop empty colors. Cross-block pairs always separate, others with probability

    1 − (1−u/r)/t − (u/r)/(t+1).

This universal lower bound on the saturation threshold is asymptotically sharp for fixed r,b. Take r disjoint equal groups of size m with probes restricted to one group. If group j uses k_j blocks it ties at least (m²/k_j−m)/2 pairs by Cauchy. The sum of reciprocals is minimized at t or t+1, hence the average within-group separation is at most the displayed bound times m/(m−1). Let m grow.

## Evidence and limits

audit.py enumerates 4913 deterministic two-probe policies on three paths including repeats and empty probes, ignoring immaterial continuations after a visible pair. It checks the pair identity on each. It enumerates balanced maxima through n=7, then integrates the constructed policy exactly on every clean, singleton and pair input at five allowances for the four- and six-path examples. No random draws. 94677 counted cases, states, trials and slots of 100000, with a shared precharge guard. Inner arithmetic over one candidate is grouped. Run python3.13 -B audit.py from the evidence on a separate replay. Python 3.13.12, Git base d6036f206787580a4b0f6d8548b43e1579589ecf, clean 2bb27f6, unchanged Delta 5042d7fca9f33db322bb06fa0335e1243a3783cc0c66041c11d7d3184f4538fc. EVIDENCE.sha256 digest 60c61aa06e3d1e32833d06a9c93e141496d6f96728f2f033271d2754e5173edc. No native or timing run, inference costs unknown.

An adaptive adversary who sees the realized schedule is outside scope. Missing receipts and interactions can invalidate the indistinguishability argument. A practical next question is whether the same savings survive a uniform error bound on every larger fault set or whether higher-order risks fundamentally change the geometry.

