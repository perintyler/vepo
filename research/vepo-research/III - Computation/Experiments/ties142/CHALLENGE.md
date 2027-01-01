2026-12-19T18:06:03Z

# Independent paper challenge

Every optimal deterministic count-state policy admits an optimum with a positive fresh width whenever statuses remain. Simulate the original policy, deferring every pending-only retrieval to a single call after discovery. The records deferred on that trace are disjoint from all later simulated lists, since the original policy marks them complete. The simulator can advance using only counts and exposed statuses. Deferral preserves the position cost on each row, preserves the failure count and uses at most the original number of successes.

Submit fresh paths first in increasing prefix order, followed by pending paths in increasing order. The first index strictly increases along edges between positive-width lists. Every terminal list with at least two positions can be ordered so it is disjoint from the positive-width vertices:

- At length three or more, use descending order. Every positive list of that length has an ascent among its first three entries.
- For a pair with nonconsecutive indices, use ascending order. An ascending positive pair consists of two consecutive fresh indices.
- For a pair with consecutive indices, use descending order. A descending positive pair starts with a fresh index and ends with a pending one. The failure that certified the pending path lies strictly between those indices, which precludes consecutive indices.

Hence every cycle under this construction must use an incoming edge from a trace ending in a terminal singleton which also occurs as a positive list. This isolates singleton aliasing but leaves the all-budget question open. For one allowed success, each failure drops one path from the next mandatory list, so list length strictly decreases. With at least p allowed successes, increasing singleton calls achieve the pointwise lower bound of p positions and give an acyclic union.

Paper derivation only. Inference cost unknown.
