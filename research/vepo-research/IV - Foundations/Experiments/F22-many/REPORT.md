# Clearing several faults before a verification deadline

For n paths and 1≤r<n, demand exact named diagnosis on every input with at most r faults. Permit error probability ε on each fixed input with r+1 faults. Inputs precede private randomization. Each of b≥1 serial calls reports all stable Boolean labels in any requested subset. Count path submissions with repeats. Among the binom(n,r) inputs with exactly r faults, sum expected submissions. Lower fault counts are mandatory too, but must query all n. No obligation is imposed beyond r+1.

**Sharp minimum.** Write C(n,j)=binom(n,j), k=r+1. Then the answer is

    n C(n,r) − min{ε C(n,k), G_b(n,r)}.

Compute G as follows. G_b(n,0)=n, G_1(n,r)=0 for r>0. For b≥2 and r>0 use

    G_b(n,r) = max over t=0,…,n of
                sum_j C(t,j) G_{b−1}(n−t,r−j),

where j ranges from max(0,r−n+t) to min(t,r). A table gives both an optimizer and a witness.

## From omissions to isolation

Fix the random tape. Exactness holds simultaneously on the finite set of mandatory inputs almost surely. When fewer than r faults have been seen, any unchecked file might differ between two mandatory inputs. Each inaccessible distinction must be resolved before stopping. On input R with r faults the only useful stopping point is after all r are seen. Any omitted x then makes R∪{x} give precisely the same transcript. Distinct (R,x) map to distinct failed inputs since the output on that transcript must be R. Summing over tapes yields the risk term. No strategy can improve savings by repetitions.

Ignoring the risk limit, expose t fresh files, then for each possible observed pattern independently optimize its tail. Counting patterns gives the recurrence, with stopping at r. For this strategy return all observed faults. On a k-set the only failures are the counted omissions. Randomly permute the n names to equalize failure on each k-set and, if necessary, mix with a full scan to attain the cap. At zero G use full coverage. This symmetry step can fail under restricted legality.

Equivalently G/C(n,k) is the **maximum probability of leaving exactly one mark** among k uniformly placed distinct marks at some point before the last call. Each query removes all marks it finds. Zero remaining is a loss, one a win, and larger counts proceed. With one mark left, the original strategy thinks all r have been found. This auxiliary win corresponds to a diagnostic error beyond the exactness promise. With predetermined blocks it is the probability of a unique latest mark. The baseline of choosing the entire block schedule first still allows stopping upon r.

For two calls maximize (n−t) C(t,r), so t=floor(r(n+1)/(r+1)) works by consecutive ratios. At fixed r as n grows, normalized savings without the risk cap tend to (r/(r+1))^r. A balanced split gives (r+1)/2^(r+1), exponentially worse as r grows after that limit. At n=8,r=2,b=3 an initial four followed by two if one fault remains or three if both remain gives 43 omissions. The best fixed schedule gives 42. At ε=43/56 these are 181 versus 182 total submissions. Both policies are equivalent in this objective for ε≤42/56. In particular a strong risk requirement may make further adaptation worthless.

## The effect of feedback at large deadlines

First consider independent continuous marks, so each step retains a chosen fraction p of the remaining region and the new count is binomial conditional on the old count. Write failure for the complement of auxiliary isolation. With b−1 thinning steps available, uniformly for every k≥2 as b tends to infinity,

| Schedule | Optimal failure |
|---|---:|
| Prechosen sizes | (2−2/k+o(1))/b |
| Sizes adapted to counts | (1+o(1))/b |

These measure the fraction of the combinatorial savings ceiling left unused, before applying the risk limit. They are not multipliers on running time or total submission count.

For prechosen blocks let D_b be optimal failure, D_1=1. Put mass 1−x in the last block. Success is k(1−x)x^(k−1)+x^k(1−D_{b−1}). Optimize at x=(k−1)/(k−1+D_{b−1}). Thus D_b=1−(1+D_{b−1}/(k−1))^(1−k). This is the timer selection problem in reverse order, compare [Shah, Mehta and Yim, Theorem 1](https://ece.iisc.ac.in/~nextgenwrl/papers/shah_2010_tcom.pdf). The recurrence is a rediscovery. For d in [0,1] the new failure is d−k d²/(2(k−1))+O(d³) uniformly by the third derivative bound. The magnitude of its second derivative is bounded below by e^(−3) there since (1+1/(k−1))^(k+1)≤e^3. Hence D_b=O(1/b) by the reciprocal increment. The new failure is at least d/(1+d) by Bernoulli's inequality. Therefore 1/D_b increases by k/(2(k−1))+O(D_{b−1}), giving the first formula including uniformity.

For adaptive sizes suppose at fewer stages all counts at least two have failure ≥q. With probability y per mark of removal, failure is at least

    y^k + q [1−y^k−k(1−y)y^(k−1)].

Minimization gives q times one minus ((k−1)q/(1+(k−1)q))^(k−1), at least q/(1+q) by Bernoulli. Induct from one. Two marks achieve equality 1/b by the fixed plan.

To approach this lower bound uniformly, take L=4 log b. If k>L thin once to expected count L. The chance of zero is at most b^(−4). In either case the expected remainder is at most L. For up to m=ceil(b^(3/4)) stages while the count exceeds two, remove each mark independently with probability δ=b^(−2/3). Hitting zero from above two costs at most mδ³=o(1/b) by union bound. The chance of still exceeding two is at most L(1−δ)^m by continuing a hypothetical unrestricted thinning on the same random coins. This too is o(1/b). At one stop. At two use the exact strategy for at least b−2−m remaining thinning steps. This proves the second formula. Simulating each stage by including each unqueried file independently implements the upper construction even for a finite population.

For the converse from continuum to finite, give k independent marks uniform labels among n and condition on distinctness. Any fixed or adaptive finite policy can be simulated with iid marks in n cells, allowing counts on repeated cells. Before each query unrevealed marks are conditionally uniform in the remaining cells, so the count process is controlled binomial thinning, even if past identities are recorded. Under distinctness the simulation is exact. Unconditionally its success differs by at most C(k,2)/n. In the other direction, independent random assignment of each file to a planned block, or independent thinning at every step, achieves the continuum probability in expectation. Thus both asymptotic constants carry over whenever b k²/n tends to zero. Dense populations can do better, with singleton slots sufficient at b=n.

## Evidence

Fresh Sol r_fault derived the exact recurrence, mixing and the strict eight-file example independently. Sol thinning challenged the uniform rates and gave an independent order-statistic proof for fixed schedules. The new synthesis links obligatory correctness, the isolation event and the cost of feedback. No claim to priority on election problems. No path interactions, acquisition failures, completion latency or cost of obtaining a sparsity guarantee are included.

Run python3.13 -B many.py from this folder, Python 3.13.12. A separate full-history oracle through four paths and three calls agreed even with repeated probes. The omission and isolation recurrences and fixed-block enumeration were compared on 264 instances through 12 paths and four calls. Fixed continuous values are floating illustrations only. Shared guard charged 37906 of 150000 cases, states, candidate comparisons and numerical steps. Manifest c0ce321c76220b2fddc0d5a725cb9e79cdae6c9cbbcc3ce90fd1d38f2abdcc1d. Unchanged Delta 5042d7fca9f33db322bb06fa0335e1243a3783cc0c66041c11d7d3184f4538fc, Git base d6036f206787580a4b0f6d8548b43e1579589ecf, clean 2bb27f6. No native or timing run. Inference costs unknown.

Next test whether certified correlations can improve a pre-spend bound without charging more to build the certificate than the observations it replaces.

