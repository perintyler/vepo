# A binomial tree controls fragmentation of private retries

Vepo reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. n active rows, p paths, independent private unavailable sets of size ≤d. A rectangle asks one ordered path list on a group of rows. Each row separately returns all listed records or only its first failure, with earlier readable files certified but their payloads hidden. All singleton records required, with at most one more appearance per row than its actual failure count. Distinct appearances across rows can share a request.

Every unresolved row must ask precisely the complement of its observed failure set F. Indeed no further failures is a compatible completion, and a redundant failure or an incomplete success would exhaust its remaining appearance. An all-failure row requires no final empty call. Thus clamp d to min(d,p−1) for the worst count, since the last path after p−1 failures costs one request either way. For p=0 cost is zero.

## Exact coalesced worst case

Serve all rows with equal F together, starting with all rows at the root. Children of any batch can never merge with each other because a later first failure certifies all earlier paths readable, whereas the earlier sibling retains its failure. If u paths are still of unknown status, the jth possible new loss leaves u−j such paths. A common order or any adaptive choice on each whole group therefore gives the same abstract tree. Nodes are increasing sequences of at most d indices among p, including the empty root. The worst number of calls is

    W(n,p,d) = min over 0≤L≤d+1 of nL + Σ_{i=0}^{d−L} binom(p−L,i).

An empty sum is zero. To prove this, consider the maximum union of n root-to-node paths. Every desired path can be realized by consistent responses, choosing branch positions adaptively and then freezing private outcomes. In each subtree the marginal gains from assigning one more row are nonincreasing. Merge child marginal lists in descending order and add one to the largest term for the root. A leaf contributes one unit. Induction proves the claim by distributing rows greedily. Equivalently each node points to one deepest child. This partitions nodes into chains with lengths equal to the marginal gains. Counting all links within a chain including its last node, its residual lengths run from the chain length down to one. Hence the sum of positive parts of chain lengths minus L is the number of nodes with subtree height in nodes greater than L. Such a node has depth ≤d−L and last index ≤p−L. Their count gives the binomial sum. Minimizing nL plus that sum gives the largest n gains.

This is a worst-case occupied prefix count, related to the [analysis of tries](https://algo.inria.fr/flajolet/Publications/ViFl90.pdf). At p=12,d=11 even with 32 rows the coalesced worst count is 255, versus twelve path vectors if the per-row limit is dropped. The exponential saturation is 4095 calls.

## Unrestricted lower bounds

Different initial orders after deliberate splits may allow mergers. Sol identified this obstacle and gave two exact cases.

* If n≤p−d+1 and d≥1, on each row's first appearance assign it the first d paths after excluding first failures of all previously assigned rows. Every later row then excludes the first marker of every earlier row. Positive-depth calls cannot combine. Thus 1+nd is necessary and sufficient.
* For d=2<p assign the first min(n,p−1) rows distinct markers and pairs this way. Continue assigning unused terminal pairs, reserving a row for the last singleton marker if n>binom(p,2). Every terminal pair forces a separate success. This gives 1+min(n,p−1)+min(n,binom(p,2))+[n>binom(p,2)], exactly W. Also d=1 is immediate by distinct terminal losses.
* If n≥Σ_{i=0}^d binom(p,i), force every failure set. Each distinct terminal complement must be a call. For all n this yields the smaller of n and that sum.
* For fixed d, h<d and p^h=o(n), n=o(p^(h+1)), the unrestricted optimum is (d−h)n+o(n). Choose n d-subsets with pairwise intersections at most h. Greedy deletion of every set sharing h+1 elements removes O_d(p^(d−h−1)) neighbors per choice, leaving capacity Ω_d(p^(h+1)). This is the usual [constant-weight packing](https://fanchunggraham.ucsd.edu/ron/papers/80_05_constant_weight.pdf) argument. Each row forces d−h calls with |F|>h, unshareable by the intersection limit. The matching leading upper term follows by L=d−h. Exact general minimax remains open.

## Checks

Python 3.13.12. Run nice -n 15 python3.13 -B test.py, more.py and height.py separately. First two search all useful splits, successor labelings and path orders at small sizes, with permutation symmetry, disjoint possible-state components and pruning. When a fresh failure remains possible, success can be omitted in maximizing calls because deleting that row cannot increase the continuation value. In a homogeneous state any ordering of the eligible paths is equivalent. The first sweep tested through n=4 at p=3,4 and d=p−1 in 3968 states with 44999 choices and outcomes. The extension checked through n=5 at p=4 and n=3 at p=5 in 36374 states with 498547 choices and outcomes. No deviations from W. Direct bottom-up chain construction matched the formula through p=12, 45057 nodes and 24576 marginal ranks. Next ask how extra successful appearances change exponential fragmentation and connect this to small families generating arbitrary sets.
Evidence manifest SHA-256 814f8cff68fa3499fed803fbed083d319fae5b6d638652a2611fd2a43cde23bd.
