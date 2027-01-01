# Action budgets can remove a parallel advantage

Saved 66b4bcda957573143e99c7c797dc681fef42260ab61777100a2c73c9a967da24, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 1f1f22e6469c67e13532d0b1a7f7a18d178eb834f15daf103bb8fc04d9245309. For N≥2 hidden diagnostic refinements in F401 let digit budget L lie in [N,64N] and allow at most S+1 actions per worker, 1≤S≤N. Put r=N/S. For guaranteed identification the minimum simultaneous query count is Θ(r log N/log(er)). With unrestricted feedback the minimum total queries in the worst case is Θ(r+log log(N+2)). When r grows with log r=o(log N), the simultaneous optimum is asymptotic to r log N/(2 log r), assuming r→∞. The factor two comes from learning both a worker identity and its digit. Compare [bounded separating systems](https://www.sciencedirect.com/science/article/pii/S0166218X19304974), where test answers are binary.

## Nonadaptive probes

By F401 integer queries are exact, with digit support ≤S. For uniform hidden index a reply is positive with probability p≤1/r and has mean ≤64. Its entropy is at most h(p)+p log(64e/p) by the geometric bound conditional on positivity, using binary entropy h. This is at most (2 log r+O(1))/r by h(p)≤p log(e/p). Total entropy must be at least log N.

Take groups of d=max(2,ceil r) workers, b=floor r. Each group returns one positive label 1..b at one worker. With k=ceil(log N/log(db)) groups there are enough words. Balance them by cyclically shifting the active worker in every group by the same amount, holding digits fixed. Each orbit has d words. Select full orbits then a partial one. Every worker is active at most ceil(N/d)≤S times and spends ≤Sb≤N. Thus dk workers suffice, giving both bounds above. The explicit construction may be nonmonotone in S due to rounding. Any smaller cap can always be chosen voluntarily.

## Adaptive probes

The all-zero path can retain at least N−qS candidates after q queries, giving the coverage lower bound. For another lower bound, among m remaining candidates at least half have digits ≤128N/m. Some reply therefore retains at least m²/(258N) candidates. Iterating gives a doubly logarithmic lower bound. Sol action409 independently found both orders.

For sufficiency locate a block of size ≤S by at most ceil r−1 occupancy tests. Given m remaining candidates choose min(m,floor(N/m)+1) groups and assign balanced consecutive digits starting at zero. Each query spends ≤N. Halving suffices until m≤N/4 up to harmless integer rounding. Then either finish or retain ≤2m²/N, so N/(2m) at least squares, giving the second term. For S=1 both bounds reduce to N−1 exact tests. Counting the explicit actions instead of workers, at least N−1 total hinge locations must be available on the all-zero path. The adaptive construction uses O(N) actions there and in the worst case by geometric decrease.

## Checks

Python3.13.12 -B bounded.py reproduces second.txt. Exhaustive cap sweep through N=22 and selected cases at 257 and 1024 checked orbit uniqueness, per-worker loads and worst-case adaptive sizes. The wider sweep stopped at its precharge guard, see AMENDMENT.md. 485452 units with replay plus 750000 reserved for original. Inference unknown. Next determine the value of a fixed number of feedback rounds.
