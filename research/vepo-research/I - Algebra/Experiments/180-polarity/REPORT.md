# The worst-case bit cost of insisting on OR

In the paired verification model prohibit both directions of waiting on each edge of a simple undirected graph G. A file may always await its own check. Write χ for the minimum number of colors in a proper vertex coloring. By SUBSPACES.md the minimum bitwise OR width is χ, since each block must be independent. Any static report alphabet needs at least χ **labels**. The principal write ideals of adjacent files are incompatible. Thus b general bits can always be replaced by at most 2^b OR bits.

**Exponential separation.** For arbitrarily large b there exist instances with minimum general merge width b requiring 2^Ω(b) OR bits. The distinction concerns the information cost of the merge operation, independent of the cost of realizing the waits.

Let N(X) be the common neighbors of files X. Take N(empty) to be all files. Let each write await all checks except its neighbors. Report N(X) for files whose first writes completed. Merge by intersection. Bypass exactly the complement, the union of all prerequisites. If two different vertices have at most one common neighbor, only the universe, neighborhoods, singletons and the empty set can arise. This uses at most 2n+2 labels for n files.

## Explicit family

Take an odd prime p ≥ 5. Use the n=p(p−1) ordered pairs (a,b) over the prime field with a² unequal to 2b. Declare (a,b) adjacent to (c,d) when ac=b+d. The exclusion removes all loops. Two distinct equations determine at most one common neighbor. This is the affine part of the classical polarity graph construction with the self-incident points removed. See [Tait and Timmons, Independent sets in polarity graphs](https://arxiv.org/abs/1601.05058) for the construction family and spectral method. Here the application is to the size of an associative report protocol.

For the chromatic bound use the symmetric adjacency matrix A on **all** p² pairs with loops retained. Every row sums to p. By counting solutions for common neighbors,

    A² = pI + J − diag(J_p, …, J_p),

where the all-ones blocks group equal first coordinates. On the orthogonal complement of the constants the operator norm of A is at most √p. An independent set of size s among retained vertices has indicator with zero quadratic form, so

    0 ≥ s²/p − √p (s − s²/p²).

Consequently s ≤ p²/(1+√p) and χ ≥ (1−1/p)(1+√p). General optimal merge width lies between log₂χ and ceil(log₂(2n+2)), hence grows as log p. OR width is at least of order √p. These are asymptotic bounds. The construction may incur nearly every unpriced wait.

## Executable reports and controls

polarity.Affine numbers points by the offset from the removed value at each first coordinate. It intersects two encoded neighborhoods by solving their two linear equations, with explicit empty, universe and singleton cases. Start with 0, add write i by merging tag 2+i. Bypass a check j when missing(tag,j) is false. For p=65,537 this gives 34 bits over 4,295,032,832 files, where OR needs at least 257 bits. This is an implicit arithmetic instance. No repository of that size was materialized.

Run python3.13 -B -m unittest test_polarity. Compared every pair of implicit tags at p=5,7,11 against explicit sets, plus 500 seeded triples each at 521 and 65,537. polarity.Common enumerates the intersection family with a cap. Checked all write sets on 1,135 graphs, exhaustive through five files and seeded through eight.

**Negative control.** In the 432 independent file chains of d6036f206787580a4b0f6d8548b43e1579589ecf forbid waits either between chronological neighbors in first-appearance order, or between files edited in the same historical commit. These are synthetic policy choices. Every clique of size h forces at least h bits even for arbitrary static dispatch. The minimal cuts on its write subsets pairwise conflict at a differing file.

| forbidden pairs | witnessed clique | greedy colors | grouped waits | common-neighbor labels | common-neighbor waits |
| --- | ---: | ---: | ---: | ---: | ---: |
| chronological neighbors | 2 | 2 | 93,312 | 862 | 185,762 |
| co-change | 133 | 133 | 4,586 | above 20,000 cap | 158,528 |

Descending-degree first-fit coloring attains minimum report width for both policies. Six sampled recovery compositions per coloring and six for the chronological common-neighbor plan agreed exactly. The abstract exponential advantage did not translate to these policies. The grouped waits have yet to be minimized.

Sat Dec 19 22:17:04 UTC 2026 parent fd19aa150bbe33178e9053cc0f90130238096a709b17ee71670decd70c22a684 new 15e2e3a66a1f26dc79faaaf6e1a3f35c6e9120354286a038f1181629eede2500 op 3412. Clean CLI MCP 2bb27f6. Verified 463 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 481 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol polarity_review confirmed spectral lower and closure upper. Next minimize grouped waits at clique-tight width.

Evidence manifest SHA-256 e969ea24997ce97d514d4d5de8b23eab00f788979582a9c943f9c784b5bdf0e1.
