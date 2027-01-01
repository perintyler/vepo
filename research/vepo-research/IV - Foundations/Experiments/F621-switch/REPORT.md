# Selecting comparisons becomes hard at the second shared fault

Saved 8bbc93fab7eaa02cf0d179f8fcd7d0aca000b783acadca18c5f327320358ae69, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 4039bd696dbaadb75071346bcbc5d0c680d69c1ece007a5e513b71d02f5b156e.

Given weighted explicit coherent templates (binary vector per snapshot, comparisons report XOR), pick k anchor positions to maximize mass where F619 certifies all feasible joint explanations under arbitrary bad incident answers. Assume 2f+1 ≤ k ≤ n−f−2. By F620 success on each feasible template means including the entire set J of positions with variable fault membership. In the full coherent table each surviving bit must change at most once, and must change exactly once when both original endpoints survive. These conditions suffice by filling gaps and placing any missing change by a deleted endpoint.

## One fault

If no deletion is necessary every position can be deleted and J is full. Otherwise intersect the allowed singleton deletions for each bit. No changes permits just the endpoints. One change permits every deletion. Two changes permit only deletion of a singleton first or last run. Sol proposed admitting a singleton middle run too, but this would leave a constant with neither endpoint deleted. Three changes require deletion of a singleton internal run. If both internal runs qualify they occupy consecutive interior positions. More changes are impossible. Thus on feasible templates J is empty for a unique support, full, or an edge of the path on the interior plus the separate endpoint edge. This last graph embeds in a cycle. All interior edges can occur via a single local inversion, and a constant bit realizes the endpoint edge.

Aggregate weights on these edges and a constant offset from empty J. For each first-vertex decision scan left to right, storing the highest induced edge weight by last decision and number taken. Add an edge weight just when both endpoints are taken, including the final closing edge once. This costs O(nk) after input processing. Prefix and suffix summaries recording changed bits and repeats permit testing all deletions with O(n) mask operations per template, by joining the two summaries and the bypass edge. Consecutive triples need not rank first. Put mass on one interior edge away from the boundary and the extreme edge, and choose four anchors to cover both.

## Two faults

Reduce from [densest k-subgraph](https://users.cs.utah.edu/~bhaskara/files/dksubgraph.pdf). For m vertices use m disjoint consecutive pairs of positions, with three extra positions on either side. Each graph edge gives one equally weighted template. Use one bit per endpoint of that edge, zeros before its designated pair, then 10, then ones. Each bit forces at least one deletion from its pair because both outside runs survive and the inversion would remain. Either choice works with exactly one per pair. Hence J is the union of the two pairs.

Alternatively use the same base staircase on every template, where position j has its first j bits set. Simultaneously replace the first position i of each affected pair by the original value at i+2. The bit introduced at i+2 forces deletion of i or i+1 by the same argument. All four choices leave a nested sequence with both endpoints. These templates model local copy errors on a single strict history.

For graph budget b≥3 take 2b anchors. The fully covered pairs induce exactly the edges scored. Any panel can be rounded to b full pairs without decreasing score, and any b vertices translate back. The optimum and approximation ratios transfer exactly. Asking for b choose 2 edges decides clique. Fixed f=2 permits polynomial verification by enumerating supports, so the threshold problem is NP-complete. This concerns joint template frequencies, with no claim for independent draws of copy locations.

## Checks

Python3.13.12 -B -P offline.py. 1087212 units including replay. Every single-bit word of lengths 6 through 10 and all length-six two-bit words passed. For the two constructions all 3003 six-anchor panels on 14 positions had identical score vectors for the six possible edges, yielding 11 distinct patterns. All 64 graphs matched the predicted optimum. Inference unknown. Next isolate how dependence between errors affects planning.
