# Isolated bad comparisons destroy the two-batch equivalence

Saved 75e23c92be777760b3809a72eb6ceb60c49315fac8a200a86299fd1968a28f4d, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 0f9dba6a1386089fb9e5d8ec21509f8569f16a0d68ede1b476aed2009061859b.

Start with a clean single-cut history known to the planner, flip comparison bits on a uniformly random matching of f≥1 edges and buy k whole stars, 2f+1≤k≤n−f−2. The certificate still ranges over all histories and arbitrary bad incident answers within budget. Unlike [independent probing with submodular objectives](https://arxiv.org/abs/1608.00673), the hidden matching correlates answers and completing both endpoints is complementary.

Every feasible full support must hit each flipped edge. Otherwise an honest third vertex forms an inconsistent XOR triangle. Thus supports are precisely choices of one endpoint per edge. Certification requires selecting all 2f endpoints, since an unselected variable vertex admits F623's missing comparison flip. Selecting them all suffices. Every partial hypothesis shares an honest anchor with a true hypothesis, so extends to the actual table since all unread edges are clean under the latter. All partial supports are therefore confined to anchors. Now F618 gives certification.

## Optimal values

One batch succeeds with probability C(k,2f)/C(n,2f). For two, try all first sizes t. The probability of seeing a whole edges, s single endpoints and u=t−2a−s isolated positions is

    C(f,a) C(f−a,s) 2^s C(n−2f,u) / C(n,t).

Include all s revealed mates. Any remaining choices are equivalent by symmetry. Multiply by C(k−t−s,2(f−a−s))/C(n−t−s,2(f−a−s)), treating insufficient capacity as zero, sum and maximize over t.

For unrestricted feedback probing a revealed mate gives no new information and can be deferred, reserving its cost. Every unknown position is exchangeable. With N unknown vertices, m remaining edges and r remaining allowed misses, the optimum is

    A(N,m,r) = (2m/N) A(N−2,m−1,r) + (1−2m/N) A(N−1,m,r−1).

Negative r fails, m=0 with nonnegative r succeeds. Start at n,f,k−2f. Equivalently use a uniform random order of unknown choices, skipping known mates. Win when every edge appears before the (r+1)st isolated position. For j specified edges to miss this deadline all the first r+1 positions in the restricted order of isolated vertices and these endpoints must be isolated. Hence with z=n−2f

    A(n,f,r) = sum_j (−1)^j C(f,j) C(z,r+1)/C(z+2j,r+1).

## Evidence

Python3.13.12 -B -P offline.py with research/foundations on PYTHONPATH. 886996 inclusive units. At n=9,f=2,k=5 F619 verified all 378 matchings for a fixed panel, 15 sufficient. Exhaustive second batches by observation class gave optima 15,27,59,111,63,15 by first size. Sequential achieves 123. Sol independently obtained these values. The inclusion-exclusion sum agreed with the recurrence for all specified dimensions through n=25. Inference unknown. These are controlled distributions, with no estimate of real errors. Next determine the exact number of rounds to match sequential search.
