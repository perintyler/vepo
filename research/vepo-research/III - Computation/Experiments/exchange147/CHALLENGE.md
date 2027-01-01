2026-12-19T18:25:52Z

# The saturated fixed-budget law fails with growing budgets

Inference usage unknown. Paper analysis using the compressed fallback and schedule in one146. No executions or external comparisons.

Fix a in (0,1), use base-two logarithms, and take k=2. Write r for the least number of log iterations that take p to at most 2. There is a deterministic policy with R=2r and at most 2^(p−s) physical calls whose mean submitted positions are at most

    (p/2)[log p − log r] + O_a(p).

Consequently even clipping the iterated-log correction to a bounded value after saturation does not give a uniformly accurate O(p) estimate at budgets of order log* p. The counterexample uses an unbounded number of repeats beyond a reserve of about log* p. It leaves open the uniform law within that reserve and the dependence on the split at growing budgets.

## Reserve construction

Use the first S=s+2 positions as in one146. If that probe succeeds, use its original retry branch. That branch has mean contribution at most p²2^(−S). If the probe fails, an exposed prefix and a known loss are available. All subsequent discovery probes request a contiguous block of fresh positions followed by that loss. On a fresh failure the exposed prefix ends at the fresh loss. On a repeat the entire block is exposed. A clipped repeat exposes the whole remaining suffix. Finish ordinary discovery by collecting outstanding healthy paths in the two fixed index halves. Invoke the one146 compressed fallback from the exposed prefix when the repeat budget is exhausted and fresh positions remain. Its conditional cost is at most C_a p g where g=ceil(S/(b−1)) and b=floor(log(p/s)−2 log log(p/s)−4). The fallback needs two successes and zero further repeats.

Let H₀=C_a g, enlarged if needed, and H_j=log H_(j−1)+C for a sufficiently large fixed C. From any exposed prefix with u remaining fresh statuses, j available repeats can suffice for conditional mean at most

    (u/2) log p + p H_j.

The base case uses the fallback immediately. For the step from j−1 to j, use width w=ceil(log(p H_(j−1)))+2 fresh positions per probe, clipped, until a repeat or the end of discovery. A repeat with fresh positions remaining hands off to the j−1 policy. There are at most p probes and each full-width probe has conditional repeat probability 2^(−w). A clipped repeat ends discovery. The probability of handoff is therefore at most 1/(4 H_(j−1)).

Set u′ to the fresh count at handoff and zero on completion. Every fresh failure consumes a newly exposed loss. The mean number of such losses is E[u−u′]/2, because whether the next fresh status is exposed is decided before seeing that status. The phase submits at most w+1 positions per loss and has at most one repeat in addition to these losses. Thus its mean discovery cost is at most (w+1)E[u−u′]/2+w+1. Add at most 2p for terminal delivery and add E[u′] log p/2+p/4 from the recursive bound. Since H₀=O_a(p), one can enlarge C to absorb these terms and the (w+1−log p)E[u−u′]/2 surcharge in p H_j uniformly for all j. Finitely many small p are irrelevant.

To see H_r=O_a(1), choose K with H₀≤Kp and K−1≥C+log K. For t≥2, log(Kt)+C≤K log t. Induction until the first log iterate of p at most 2 gives H_r≤2K.

## Spending a growing budget before the reserve

After the initial failure and before the reserve, use width w₀=ceil(log(4p/r)) and allow r repeats. Invoke the reserve only if r repeats have occurred and fresh positions remain. Then all r repeats occurred on full-width requests. Among at most p such attempts, the conditional repeat probability is at most r/(4p). For any r prescribed attempt numbers the probability that all repeat is at most (r/(4p))^r, including adaptively terminated traces. A union bound gives handoff probability at most (e/4)^r.

With u′ now the fresh count at this handoff, or zero on completion, the leading discovery term is at most (w₀+1)E[u−u′]/2, with ≤r(w₀+1)=o(p) additional positions for repeats. Terminal delivery adds at most 2p. The reserve contributes E[u′] log p/2 plus O_a(p) times the handoff probability. Relative to charging (w₀+1)/2 per fresh status from start to finish, the remaining baseline surcharge is O(p log r)(e/4)^r=O(p). The initial probe costs S≤p, and u≤p. The mean bound follows.

## Dictionary and order

Each sentinel probe list is specified by the prefix length, the known sentinel position, and the stage width. All probes yielding fresh statuses advance the prefix, so all sentinel requests can be scheduled in increasing prefix length and bucketed by exact list with polynomial overhead. A repeat on a clipped probe ends discovery. The terminal fixed-half lists add at most 2·2^ceil(p/2) physical calls. Delay fallback discovery until after sentinel discovery and schedule it by prefix length as in one146, at most (p+1)2^m physical calls for its code region m. Merge final retries from the initial-success and compressed-fallback branches in decreasing list length as in one146. The corresponding lists either omit the first S positions or retain a code center on the first m positions, so together they contribute at most 2·2^(p−S). Here m=o(p) by the one146 parameter formulas. The polynomial, fixed-half and fallback discovery contributions are o(2^(p−s)). Thus the physical dictionary bound holds eventually. The initial-success branch spends at most two successes, sentinel phases spend only repeated errors as extras, and the terminal collection or compressed fallback spends at most two successes.
