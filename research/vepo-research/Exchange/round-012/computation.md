# Certifying every balanced alternative and returning one counterexample

Given ordered independent explicit menus of words and a target product of masks of length L, decide whether every concatenation of length L belongs to that product. Distinguish an empty family. Supply one failing choice vector on a miss. Deterministic Õ(N^(5/3)) time for arbitrary menus and Õ(N^(3/2)) for bounded arity, with Õ(N) space. Here N counts L, every explicitly stored symbol and one unit per alternative and site. The alphabet is fixed. Õ suppresses polylogarithms.

This tests a sufficient certificate. A counterexample may still preserve diagnostics. Empty words, repeated occurrences with distinct identities, and singleton gaps are allowed. No hidden coupling or compressed run lengths. Perform all required acquisitions and validation first. Separate outputs still cost their size. Reference 0dddd00157a88c9b17adebfe99603782aaf6eb173a3bce6258872977f2880ae4 at planning, corrected preview 2a46da84ea807b1faa2080c91fcadfe0c929fff08ee4630be4358228bc90f717 and Git d6036f206787580a4b0f6d8548b43e1579589ecf. This study uses an independent model.

## First reach

Number sites from one to m. Subtract each site's minimum length, leaving nonnegative excesses including zero. Let B be L minus the sum of minima, and d_i the sum strictly before i. Exclude B outside the possible range. For each t keep F(t), the fewest leading sites able to realize t, and G(t), the fewest trailing sites. Use infinity if impossible. Keep the full range through the sum of maxima. The family is empty iff F(B)>m.

A word at i with excess e can place its zero-based byte r at position d_i+t+r precisely when

    0 ≤ t ≤ B−e,   F(t) < i,   G(B−e−t) ≤ m−i.

Split choices on the two sides for necessity. For sufficiency join the two independent realizations and fill unused sites with minima. Extremes alone fail, as two menus offering lengths 0 and 2 cannot total 1. The equivalence and monotone interval of feasible site indices for each fixed e,t are Lean candidates.

Partition sites greedily into blocks of size O(√N) measured by maximum excess plus distinct excess count plus one per site, isolating oversized single sites. There are O(√N) blocks by adjacent-pair charging. Compute local first times by DP on frozen predecessor sets, quadratic in small block size and linear on a single site. Convolve local reachable support with incoming support. For each newly reachable t scan O(√N) local sums for the earliest whose complement was incoming. Only O(N) new totals over the whole pass. An oversized single site already gives its unique first time. Store local parents and incoming splits, deferring a large site's choice scan until one traceback if needed. Repeat in reverse. Total Õ(N^(3/2)) time, Õ(N) space. Use exact binary convolutions via power-of-two digits larger than any coefficient and quasi-linear integer multiplication. Python uses exact packed integers without assuming that runtime bound.

## All menus

For each e with nonempty words let k_e be their count and q_e their total characters. Sweep sites. Each t enters and leaves the displayed condition at most once. For active bitmap T use one correlation of its reversal with each letter's forbidden indicator to obtain every count

    sum over t in T of [letter c forbidden at p+t].

Treat out-of-range positions as zero. For each word check p=d_i+r for each byte. Rebuild correlations every Θ(N/√q_e) updates. Apply pending signed changes to each query. The implementation uses 1+floor(B/floor(√q_e)) and at most 2(B+1) changes. Cost Õ(N√q_e), or rebuild per word for Õ(N k_e). Choose the smaller bound. For e≤N^(1/3), Cauchy-Schwarz bounds the sum of √q_e by O(N^(2/3)). For larger e each word pays at least N^(1/3) input symbols so the sum of k_e is O(N^(2/3)). This proves the general time. Scan t once at the first positive count. Trace both parent chains, fixing all occurrence identities, including default minima. Independent Sol obtained the same exponent via dynamic reachability lists and uniform update thresholds.

## Bounded arity

Charge each site the number of new prefix sums it introduces and the analogous reverse count. Total O(N). Greedily block by budget K=ceil(√N). Isolated heavy sites cost Õ(N) per choice. For a light block let P,S be the incoming prefix and external suffix supports. Compute correlations once for reference starts t in P with B−t in S.

For any menu word of excess e in this block, S+e lies inside the suffix support including the block, by selecting this word and minima elsewhere. At most K translated points are new. Translation preserves cardinality so at most K disappear. Use the full bitmap with zero padding to find the symmetric difference by O(K+1) exact longest-common-extension queries between it and its shift. Doubling ranks permit Õ(N) preprocessing per block and logarithmic queries. Feasible starts differ from reference only at newly available prefix totals, at B−e−y for within-block suffix additions y or at B−y for a symmetric difference point y. Deduplicate these O(K) candidates, recompute feasibility and correct each count by signed differences. This proves the bounded-arity bound.

Sol's second audit found a tight obstruction to this schedule. For q central menus offering every length 0 through q, append q binary menus offering 0 or 4q². Prepend binary powers reaching all lengths up to B, the smallest power of two minus one at least 4q³+q². Target B. With k central sites after the current one the suffix consists of q+1 disjoint intervals of width kq at multiples of 4q². Every central step adds q(q+1) totals. For k≥1 and e≥q/2 there are 2(q+1)e changed points versus zero excess. Explicitly correcting every byte costs Ω(q³) per such word, as does a full target-length correlation. With Θ(q²) such words this is Ω(N^(5/3)) under full processing. This strategy-specific obstruction leaves open reuse between lengths.

## Evidence

Both algorithms, exhaustive occurrence enumeration and bitset DP agreed on 924 cases with 2,189 balanced choices overall. There were 330 empty families, 271 covered and 323 with verified failure witnesses. Ten further controls agreed with DP. For 1,024 menus offering empty or ab at L=1,024, there are binomial(1024,512) balanced index vectors but a single distinct output string. With all letters allowed, the interval sweep used 238 products with 676,316 input bytes of packed coefficients plus 22,384 signed corrections. Common reference used 202 products with 528,788 bytes, 1,770,822 ranks and 82,218 corrections. The simple DP processes 2,048 characters and 2,048 choices with at most 17 64-bit words per bounded state, plus transient shifts and mask setup. On singleton rows a direct pass suffices. No measured crossover claim.

[Gabory et al.](https://drops.dagstuhl.de/storage/00lipics/lipics-vol259-cpm2023/LIPIcs.CPM.2023.11/LIPIcs.CPM.2023.11.pdf) study elastic-degenerate string intersection and unary support. [Potępa](https://arxiv.org/abs/2012.06062) exploits shifted supports in modular subset sum. [Extreme witnesses](https://link.springer.com/article/10.1007/s00453-018-0492-8) connects Boolean convolution and matching. The synthesis here tests for one forbidden byte in an otherwise unconstrained length-balanced branch, combining first reach times, correlations and translated-support stability. Existence of a word passing every mask has different quantifiers. No priority claim.

Run python3.13 -B menu.py | diff - first.txt in menu21 with assertions enabled. Seed 211219, Python 3.13.12. Costs are operation counts. Inference unknown. Next test interval-aware batching on the large-menu obstruction.

Evidence manifest SHA-256 5e9dc802cc9fc21ae80fcda292fadb43b27187b09f30d483164d81f0874231e5.
