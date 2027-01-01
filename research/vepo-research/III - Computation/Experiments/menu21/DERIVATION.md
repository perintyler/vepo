2026-12-19T10:37:57Z
# A subquadratic upper bound

Subtract the shortest word length at each site, leaving nonnegative unary excesses including zero. Let B be desired total excess after subtracting all minima. For each excess t compute F[t] the first number of leading sites able to realize t, and G[t] the last starting index in an analogous suffix. Use one-based sites, F[0]=0 and G[0]=m+1. Infinity and negative infinity mean unreachable. For byte at offset r in a word of excess e from site i and baseline minimum prefix length d_i, the necessary and sufficient alignment test is

    F[t] < i < G[B-e-t]    and    b forbidden at position d_i+r+t.

If none holds every balanced word is certified. One hit gives the mandatory word and prefix and suffix lengths to backtrack. Naively O(N²), with N explicit total size including masks. Singleton gaps must be charged too.

For F and G, contiguous blocks of total size O(√N), isolating heavy single sites, yield Õ(N^1.5) via exact convolution between incoming reachable values and product-tree support of local sums. To refine times of new t inside a small block, compute local earliest numbers by ordinary DP at cost O(size²), and check all local sums against incoming reach for each newly attained t (at most N globally). A heavy single site needs no refinement. Reconstruct one witness via product-tree supports on the final chosen prefix/suffix, splitting a sum by scanning children.

For each distinct e, sweep events keyed by site. N+1 possible t each have one integer interval of activation times with O(N) total updates. For q_e byte queries batch Θ(√q_e) times with O(N/√q_e) changes by splitting the event stream on updates, even inside a group of equal-time updates. Query-free batches irrelevant. O(N) convolution size per batch and alphabet symbol for stable active t versus forbidden target positions. Handle exceptional t explicitly per query. Total Õ(N √q_e) including retrieval by one direct search. Or at cost Õ(N k_e), with k_e words, correlate each individual word against the full mask once and check all its offsets. Let H=N^(1/3). For e≤H, sum √q_e at most √((H+1)N). For e>H sum k_e at most N/H as every word pays its own e. Thus Õ(N^(5/3)) deterministic time and Õ(N) working space. No claim of optimality. Domain excludes implicit repeated glyphs, compressed words and correlations. Determine whether stratified lengths reusable together further reduce the exponent.

Draft initially composed before message from reviewer, dispatch interrupted. Reviewer independently gave same overall exponent with different reachability construction.
