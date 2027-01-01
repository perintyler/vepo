# A change budget limits distinguishable versions almost exactly

Saved 77d9f14623a274940e42971d413a6298cd9035b1aabfc4300c09a58939fda1af, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 9cc5ef3a0d826a5f1461e3135876faf5d930bcdef12bf3d058a1a291bc18d893.

Take k fixed binary observations with at most r changes each down an ordered history. Let M be the maximum number of distinct signatures over all such histories. For r≥1 and k growing, uniformly in r,

    (1−O(log k/k)) min(2^k,kr+1) ≤ M ≤ min(2^k,kr+1−[r even]).

The upper counts states and changes. Equality at kr+1 requires r single-bit changes in every coordinate, impossible at even r since both endpoints then coincide. For r=0 capacity is one. [Bhat and Savage](https://doi.org/10.37236/1249) give balanced Gray codes for full traversal. Here partial traversal and the uniform relative guarantee at every change budget are the focus. No exact general formula is claimed.

Take p=ceil(log₂(k²)), B=2^p and d=k−p with k sufficiently large. Traverse addresses on p bits in reflected Gray order, keeping the d data bits at their current values when the address changes. If r≤B use just r addresses, sweeping all d bits once in each. Obtain r(d+1) distinct signatures. If r>B use all addresses. Within each block take the first L=min(2^d−1,floor(r/ceil(B/d))) reflected Gray steps translated by the initial data vector. Rotate the assignment of data coordinates one place per block as suggested by Sol. Every d consecutive blocks use each data bit L times. Thus each data bit changes at most r times and address bits change fewer than B times. The B(L+1) distinct signatures number at least min(2^k,rd/(1+d/B)), hence at least min(2^k,r(d−1)). Both regimes give ratio ≥1−(p+2)/k. Sol's original address split gives a constant-factor construction.

For N versions and uniformly sampled distinct version pairs, the smallest possible miss probability with capacity M is

    [M q(q−1)+2a q]/[N(N−1)],    N=Mq+a, 0≤a<M.

Indeed equalize the sizes of the signature classes by convexity. Repeat each state by the desired multiplicity in a maximizing history after keeping only first occurrences. Removing states never increases binary change counts. This converts the bound to a cost floor for F594. A fixed real history may waste most of its variation by revisiting the same signatures.

The first generator wrongly used short rotated prefixes at low rates and failed the large-k test at r=1. Preserved without replay. Python3.13.12 -B sweeps.py tests corrected paths through k=13 and symbolic counts through 1024 on specified rates. 1269416 inclusive units with original allowance. Inference unknown. Next price additional adaptive rounds under a physical limit on observed sites.
