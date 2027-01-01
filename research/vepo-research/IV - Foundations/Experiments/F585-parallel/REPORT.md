# Two rounds simultaneously minimize report and incidence orders

Saved a5b72af9cf9de0262daf3da8d8404d04566e2ddc07d6da04543efe14a954b9e6, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 54f651daac113158d4c8d6983b6b7ddde576ed14054f18abeaaef8951e325cb3.

F584 pooled training at fixed small expected regret, m total sites, cap b per OR and q=m/b. Let Q be expected reports and W summed site incidences in expectation. Count a site again in every different pool using it. This is a communication and scan proxy. Reuse of a cached aggregate can change the underlying cost.

    One nonadaptive round needs Θ(m q log m / log(1+q)) reports.
    Two rounds need Θ(m(q+log m)) and suffice with W=O(m²).

Both lower bounds in the second line hold with unlimited feedback, since scanning all contributors simulates all pooled observations in W membership reads. The largest report ratio is Θ(log m / log log m), attained near q=log m, by splitting at that scale. This separates the cost of learning from [size-constrained group testing](https://arxiv.org/pdf/2004.03119) on a single instance.

## Entropy lower

Condition on the random nonadaptive design. Under the F584 hard family let L be the number of distinct answer columns on a task, including empty. The sum over neighboring orientations of task divergences is O((L−1)/m) by the leaf bound, zero for one column. Thus expected sum of L−1 over tasks is Ω(m²). Each nonzero column has probability between 1/(10m) and 1/5. Its entropy contribution is Ω(log m/m). By subadditivity the sum of row entropies must therefore be Ω(m log m) on average. A pool of width w is positive with probability ≤0.3w/m. Its entropy in nats is at most h(w/m), h(x)=x log(e/x) with h(0)=0. Concavity and the perspective inequality give

    Q h(W/(mQ)) ≥ Ω(m log m).

This is for expectations over randomized designs. Sol verified the incidence bound independently. Since W≤bQ, monotonicity proves the report claim.

## Constructive upper

Fix the sparse cutoff L from F584. In a group of M sites use g balanced blocks per partition with g≥(2L)^2 and g≥M/b. When too small use individual reports. Every fixed absent site and set of at most L others collide in one random partition with probability ≤L/g by the union bound, since (ceil(M/g)−1)/(M−1)≤1/g for integer g≤M. Take C_L log M/log g independent partitions. A union bound over at most (L+1) M^(L+1) pairs gives a positive probability of separating every site from every such set. Fix a successful design. Delete the sites in negative pools. This recovers every sparse set exactly, and dense sets always retain more than L candidates. Use F584's density handling. For one round take M=m and the least allowed g (or m). This matches Q and uses W=O_ε(m² log m/log(1+q)). Varying the effective b traces the incidence tradeoff up to constants.

For two rounds first partition into blocks of size at most min(b,ceil(m/log₂ m)). If more than L blocks are positive declare dense. Otherwise apply the preceding constant-fanout construction inside each positive block in one simultaneous second round. This takes O_ε(q+log m) reports and O_ε(m) incidences per task including the first round. Use O_ε(m) independent tasks as before. No claim of efficient offline design search or empirical optimization.

Python3.13.12 -B offline.py. On a 5 by 5 grid the row, column and diagonal partitions recover all supports through two and reject all triples. One round takes 15 reports and 75 incidences. Two rounds with individual follow-up need at most 15 and 35 respectively. Also verified the entropy inequalities on every ordered triple of masks for four sites. 989920 inclusive units. Inference unknown. Next address the computational cost of fitting and the statistical price of an efficient approximation.
