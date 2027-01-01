# A partition function for independent local copy faults

Saved 8bbc93fab7eaa02cf0d179f8fcd7d0aca000b783acadca18c5f327320358ae69, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence dbab59080995595d46cb88d5159c742c59dc36b2de232ddcd93d0558a45ff351.

Use a strict growing staircase on n positions 0,...,n−1 as in F621. Choose simultaneous targets i among m consecutive eligible positions f+1 through n−f−3. At each target report the original vector from i+2. Use independent odds w_i≥0 conditioned on at most f targets. Let R have k positions, 2f+1≤k≤n−f−2. F619 checks all pairs incident to R.

## Theorem

Write Z_h(G) for the sum of products of edge odds over all h-edge matchings. On the path with edges (i,i+1) for eligible i, the probability that the complete explanation set is certified is

    Z_f(path induced by R) / sum_{h=0}^f e_h(w)

where e_h sums every h-fold squarefree product. Conditional on exactly f use just e_f in the denominator, if positive. This is a coefficient of the classical [monomer-dimer model](https://doi.org/10.1007/BF01877590). The contribution here is deriving the matching constraint from the audit.

Indeed every decreasing pair of reported staircase ranks is of the form i,i+1 ending a run of targets at i. These pairs are disjoint. Each forces deletion of an endpoint since a surviving earlier prefix position gives an alternating triple in a distinguishing bit. Hitting every pair suffices by monotonicity with original extremes unchanged. With fewer than f runs every position can be omitted from a minimum support and then added, so F620 gives failure regardless of R. Otherwise there are exactly f isolated targets. Every choice of one endpoint per pair is feasible and the varying set is precisely their union. Sol derived this criterion independently. Thus neighboring faults can hide one another even with all their targets inspected.

For uniform positive odds the best numerator equals w^f times binom(min(k,m+1)−f,f), taken as zero if too few vertices. Compress the selected positions on the path, preserving all induced adjacencies. A contiguous interval realizes the bound by subtracting 0,1,...,f−1 from the chosen left endpoints to remove the gap constraint. Extra anchors can go anywhere after saturation. For heterogeneous odds compute all coefficients through f by adding the last position and either skipping its left edge or multiplying that edge weight by the prefix two positions back, with an unavailable edge weighted zero. This O(mf) evaluation need not favor a single interval.

## Checks and limits

Python3.13.12 -B -P offline.py. Initial allowance refused before enumeration. Dated reduction projected every panel onto the seven relevant positions and also retained whole contiguous blocks. 913772 inclusive units. For (n,f,k)=(13,2,5),(15,3,7) exhaustive deletion and score enumeration agreed for all target sets and projected panels. Uniform best counts were 3 and 4. For odds 10,1,1,1,1,10 the first instance scored 110 versus the best block's 21. The second tied at 220 as all seven relevant positions fit. No estimates of real error rates. Inference unknown. Next test how one round of feedback changes the achievable mass.
