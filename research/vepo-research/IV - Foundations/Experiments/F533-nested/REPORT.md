# Exact deadline law for nested failure conditions

Saved 6eefac09514e9cb968959b1a07c4f619721d382a69c93b0c411ff794a1ee0e42, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 1f5881c04dd1f29f6b83f3d3faf720a4dca88555870d2a6c4ffb8969d2057243.

There are m sites A and m sites B. Reuse is unavailable if some changed A_i and changed B_j satisfy i≥j. Given arbitrary site bits at a stable state, commit all sites for each of r≥1 rounds before seeing the answers. Optimal deterministic worst-case cost is exactly

    m + ceil(m/(2r−1)).

Thus full parallelism costs 2m and sequential cost m+1 can require order m feedback depth. The same lower bound holds on any bipartite hazard graph with a perfect matching of m edges. This adds a round law to the independence testing model of [node queries](https://arxiv.org/pdf/1510.08267). No priority claim.

## Proof

Write m+c for worst-case cost. Follow the all-zero execution. In each batch mark all A sites queried in that batch and no other sites anywhere. This is a legal negative answer. Each marked A needs its matched B verified, and each remaining disjoint matching edge must be touched at least once or an unseen edge could be changed. These m inspections exclude the A sites in that batch. Thus at most c A sites are in each batch, and symmetrically at most c B sites. This argument only uses bipartiteness and a perfect matching. Sol gave the nested version via a single extremal mark.

After the first r−1 batches cost p≤2c(r−1), at least m−p matching edges are untouched on this path. In the final batch each requires both endpoints because either bit can be relevant on a completion of the prefix, and the batch is fixed. Thus m+c≥2m−p, proving the claim.

Conversely take c=ceil(m/(2r−1)). On an active interval of length n≤c read everything. Otherwise read the top c A sites and bottom c B sites. If both sides contain changes, the largest changed A and smallest changed B are known, determining the result. If exactly one side contains changes, the extremal change determines all possible opposite witnesses. Finish with at most n−c more inspections in one batch. If neither does, only the middle interval of length max(n−2c,0) matters. This works even when the two ranges overlap in indices since A and B are distinct sites. Each nonterminal all-zero batch spends one inspection per index removed. With s batches left maintain n≤(2s−1)c. A terminal all-zero overlapping batch costs 2c≤n+c. Every execution fits the cost and deadline.

## Evidence

Python3.13.12 -B offline.py reproduces first.txt, 309816 presummed units per pass, 619632 including replay. Enumerate every first batch on each induced subgraph and all independent positive subsets. Forced OR bits can be tested alongside the next batch and must all be queried on a hardest negative extension. Use the remaining subgraph's prior-round optimum as in F532. Exact values agree through m=4 and five rounds. At m=4 the sequence 8,6,5,5,5 recovers Sol's prior hand example. Inference unknown. Next replace the line by a general dependency order.
