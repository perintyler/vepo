# A work law through the transition to polynomial search

In the F261 hidden alternating order problem, let R count adaptive batches and n be the size of each group. Q is the total number of pass/fail schedule queries, capped on every run. All lower bounds hold for randomized success ≥2/3 on uniform words. The upper bounds give deterministic exact recovery.

* If R→∞ and R=o(n), then log Q ∼ (n/R) log R for the optimal work.
* For any fixed integer d≥2 and ceil(n/d)≤R≤floor(n/(d−1)), write s=n−(d−1)R. Then optimal work is Θ_d(n^d+s^(d+1)).
* For R≥n the order is Θ(n²).

Together with F262 this describes the exponent across all round scales. For example, reducing n batches by s costs order n²+s³ down to R=ceil(n/2). A small reduction is cheap until s reaches order n^(2/3). Another cost is latency within a batch if the team cannot execute all its queries at once.

## A repeated-hit bound

For the current middle containing h actions of each group let depth k be the size of the shorter side of a prefix cut, relative to this middle. An inconsistent query has no chance of a yes. Otherwise the probability of a specified yes under a fresh uniform middle is 1/B(h,k), with B the F262 binomial product. Queries outside the middle are already determined. Fix integers H>t≥0 and 0<λ<log 2. Define

    M = sup_{h≥H, t<k≤h} exp(λ(k−t))/B(h,k).

For any algorithm, success under a fresh uniform middle with R batches remaining and budget Q is at most

    exp(MQ−λ(h−tR−H)).

When h≤tR+H this is trivial. For no batches the exact guess probability is at most 1/(h!)², giving the base case. Fix the coins. Enforce the work cap even on impossible transcripts. For induction take a first batch of q fixed tests.

1. Expose t actions from each end, answer determined queries correctly and all deeper ones negatively. This covers every input with no deeper yes. For an upper bound drop that last restriction on inputs.
2. For each deeper query include a separate branch assuming it is a deepest yes. Expose k actions on each side, keeping just the requirement that this named query be positive. Give exact answers at depths ≤k and answer all deeper queries negatively. This covers every remaining input, with possible overlap.

Each exposure leaves equal group sizes and determines the specified answers under that simulation. The designated hit is measurable from the exposed ends. Conditioning on their ordered values leaves the middle uniform once restrictions on deeper tests are dropped. Thus the baseline has the inductive bound with h−t,R−1,Q−q. A depth k branch costs at most that same bound times exp(λ(k−t))/B(h,k). The sum has factor at most 1+qM≤exp(qM), proving the claim. This reasoning uses the decay of success under repeated expensive events as in [Drucker's direct product work](https://people.csail.mit.edu/andyd/SDPT.pdf). The independent-input theorem there does not apply directly to a single hidden order with adaptive overlapping queries.

Sol depth263 confirmed the covering induction and supplied the following uniform estimate. From binom(h,a)≥(h/a)^a,

    exp(λ(k−t))/B(h,k) ≤ exp(λ(k−t)) ((k+1)/(2h))^k.

The logarithm on the right has positive second derivative (k+2)/(k+1)², so it suffices to consider k=t+1,h. In particular

    M ≤ max{exp(λ)((t+2)/(2H))^(t+1), e(exp(λ)/2)^H}.

## Consequences

For fixed t and growing L=n−tR use H=floor(L/2). Since M=O_t(L^(−t−1)), constant success needs Ω_t(L^(t+2)) queries. With t=d−1 this gives Ω_d(s^(d+1)) when s grows. With t=d−2 it gives Ω_d(n^d), because n−(d−2)R≥n/(d−1). The latter covers bounded s too. With t=0 the argument is independent of R.

For the matching algorithm peel d−1 positions from each end in the first R−s batches, then d per end in the remaining s. Peeling k means testing every prefix candidate at all depths through k on both ends, intersecting with previously known positions. This determines both lists. The first phase costs O_d(n^d). The second starts with ds per group and costs O_d(s^(d+1)). For R≥n peel one per end.

For R→∞ and R=o(n), set H=floor(n/log R), t=floor((n−2H)/R). Then H/t∼R/log R, t∼n/R, and h−tR−H≥H at the initial h=n. Both terms in the bound for M are at most exp(−(1−o(1))(n/R)log R). Conversely distribute peeling depths floor(n/R),ceil(n/R) evenly to remove n per side. With D=ceil(n/R), at most 2RD binom(2n,D) tests suffice by counting all subsets at each depth, bounded by 2RD(2en/D)^D. The log of the prefactor is negligible since both n/R and R diverge. This proves the joint limit independently of the fixed-R expansion.

## Record

Run python3.13 -B charge.py here. Pre-reserved 313657 structural units, consumed exactly that many. The script counts the peeling work with possible duplicate center probes, verifies 4631 feasible (n,d,R) triples for n≤100 and d=2…8, and checks binomial symmetry and the applicable weighted inequalities over 8256 ranks through h=128 with one deterministic threshold per h. It also finishes the F262 coefficient illustration through R=10000 using 30 bisections per root. The normalized coefficient 2R c_R/log₂ R is approximately 1.07442 there. This is a numerical illustration without certified rounding. No claim of exhaustive adaptive strategy evaluation. Inference unknown. EVIDENCE.sha256 digest 0ea6d13f17949f9f4bff7c8d21950d34178139d4073a4f1d83db02347860aed0. Saved 872f951abc3f1d0ab7742670e76f8fe4dd143e23585f670355db71291bad4e38, Git base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged.

Next build a bounded planner of actual schedule batches, with explicit assumptions and rejection of inconsistent replies. Distinguish the output route from independent certification under weaker promises.
