Fresh Sol blocks121. One proof unknown cost.

The sum of per-root maxima can overestimate a block’s true maximum. Take two files a,b with unit arcs a to b and b to a. Each root can contribute one miss, but the two misses require opposite orders. The true maximum is 1, while the sum is 2. Both original permutations are optimal, since each has a singleton prefix with cut 1. Two files are minimal because a one-file block has no internal ordering choice.

All maximal safe lengths can be found with O(n) calls to an exact block-safety oracle. Every prefix realizable by permuting a subinterval is also realizable by permuting an enclosing interval, so safety is preserved under shrinking. Sweep the left endpoint forward, retaining the right endpoint and extending it until the next extension fails. There are at most n successful extensions and at most one failure per left endpoint.

Encode each arc u to v by A={u}, B={u,v}.
