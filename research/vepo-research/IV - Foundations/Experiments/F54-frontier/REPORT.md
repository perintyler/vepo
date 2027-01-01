# Same number of probes, linear versus logarithmic waves

Take verified R16 Computation's ordered one-byte predicate observer with explicit menus, occurrence indices and fixed output length. A stable hidden tree returns the full trace and terminal label. A wave probes one independently sampled witness at every still unvisited sibling prefix. The sampling law is chosen before launch. Assume private draws and a fixed observer.

**A family with k texts and k traces can need Ω(k) expected waves under uniform balanced histories, yet O(log k) under uniform distinct texts.** Both laws require exactly k calls without being told k. This is a cost of the sampling rule, not a minimax lower bound for that instance. In particular the F53 sweep could terminate immediately if the distinct count were known to equal k and the texts were listed.

## Working scheduler

See research/foundations/frontier.py and FRONTIER.md. Each graph path is one sampling unit. A byte-labeled acyclic graph with empty transitions represents histories. The optional subset construction with empty closure represents distinct texts. At each pending prefix, restrict the graph by intersecting its unary masks at each coordinate. A suffix count at each node supplies a uniform path by rank. For the text mode, restrict the original graph to the selected bytes and take rank zero to recover a real occurrence witness. No source acquisition is waived.

For each returned trace score every byte arc by the first disagreement with that trace, using its length as sentinel. The minimum on a path is the first divergent test because the earlier answers agree. R16's maximum-of-minima passes toward both ends detect all possible minima. A score r is achieved iff some arc of score r has a prefix and suffix both attaining at least r. Ignore divergences before the pending prefix. At each attainable remaining first difference keep the common decisions through its predecessor and flip this one. The resulting prefixes partition all other reachable leaves in the old subtree by their first difference. Probe each once in the next wave. Thus the total number of created prefixes including the root is exactly the number of leaves for nonempty input. No infeasible sibling is sampled. This is why resampling needs only a constant number of graph passes per observed leaf **in aggregate**. The implementation additionally copies prefixes, sorts divergence positions, processes the byte alphabet per test and uses exact integer arithmetic.

Each batch requires one ordered reply per request. The scheduler checks the full trace against the selected input and the exposed prefix. Unavailable, incomplete or contradictory observations must stop collection. The implementation does not authorize extrapolating the tree promise to a native parser. Determinization has an explicit state limit, checked before the first dispatch. The history graph may itself be large, and no memory guarantee follows just from bounding states. Compare [Arenas et al. on NFA word counting and sampling](https://marceloarenas.cl/publications/jacm21.pdf). The distinction here is how two path measures alter the actual number of feedback waves. Neither a general exact polynomial distinct sampler nor a runtime improvement is claimed.

For any positive leaf weights w, sampling proportionally gives E sum w² 3^D=(sum w)² where D is discovery wave minus one. At each branch, with weight fractions p,q, use p²(1+2q)+q²(1+2p)=1 and induction. In particular the expected maximum wave is at most 1+2 log₃(total weight / minimum weight). With occurrence counts the minimum is at least one, but total weight can be exponentially larger than the text count.

## A compact obstruction

Put n menus {a,aa} on each side of a fixed b and condition on length 3n+1. There are n+1 texts. Index by j long pads on the left. The marker is at zero-based position n+j and the history weight is w_j=binom(n,j)². Test those marker positions from j=n down to 1, stopping at the first hit and otherwise identifying j=0. Exposed off-path siblings are single leaves.

The wave of the final default leaf has exact mean

    sum_{j=0}^n w_j / (w_0+…+w_j).

This is one plus the expected number of times the probe goes into the singleton branch while descending toward the default. The maximum is between this wave and one later for any final singleton cleanup. For 1≤j≤n/4 the ratio w_(j−1)/w_j≤1/9. Each of these terms is at least 8/9. Under the text law all weights are one and the mean is harmonic. Sol alias_law independently gave the equal-pad example with a center-out ordering and a geometric tail argument. With n² left pads and n right, still requiring exactly n long choices, the weights become binom(n²,j)binom(n,j). At n=256, expected terminal waves in these three cases were 101.599, 6.128 and 252.835 respectively, computed by exact rational sums.

## Checks

350 deterministic tiny cases including 223 empty. Explicit enumerations found 583 feasible histories, 305 distinct texts and 246 traces. Rank enumeration and attainable divergence sets matched. Both schedulers returned all 246 labels exactly once per reachable trace across these cases, preserving real occurrence vectors. Small marker graphs had exact conditional counts per offset. At n=16 the single seeded runs used eight and six waves respectively. These are illustrative draws. Aggregate 40577 charges including reserve under 190000. Seed 54, replay python3.13 -B verify.py in evidence folder. Manifest 85f5daaa19c6019bd9665801622eeac2e184916428b0f41a41c999d7d30edf0c.

Saved 37f2a34cb6413b75a35116cfd085634ff2a8e87b272d5bf9d427bd247926665f, parent 4beb0b6841329c8672ba8690a325da6690aa46909c2c8a353ff695712aa10a62, Git d6036f206787580a4b0f6d8548b43e1579589ecf clean 2bb27f6 Python 3.13.12. Scoped configured check selected formatting only. Saved syntax, 66 direct Python tests and example passed. No elapsed-time or inference estimate.

Next test how much approximation to the sampling law can be tolerated without giving up the expected wave guarantee.

