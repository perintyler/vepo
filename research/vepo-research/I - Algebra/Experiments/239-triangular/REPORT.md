# One lattice prices both label space and changes

Keep the fixed one-way poset of RECTANGLE with no new local edges. The producer sees only its own ordered history. The consumer sees its own ordered completions and the directed label. Readiness must be exact at all legal prefixes with a current label and safe under delayed labels. Count changes from the free initial label. For consumer job j write R(j) for all transitive producer predecessors. Let L be the inclusion order of all unions of these rows, including empty.

**Theorem.** A single canonical protocol attains all three optima below.

* Minimum number of label values equals |L|, also the static recombination count of CUTRANK.
* Minimum changes on every fixed order equal the number of distinct last arrivals of nonempty rows.
* Minimum worst-case changes equal the height of L in strict steps and the maximum size of a uniquely restricted matching in the transitive cross relation.

## Distinguishability and dynamics

For producer ideal X, label the jobs with R(j) contained in X. This signature suffices with the consumer's local order and grows monotonically. Two different signatures must always have different labels, even on different producer words. Take a minimal job in their symmetric difference. Its strict consumer predecessors are remotely enabled in both by row inclusion and minimality. Execute them in the same local order after either producer word. Fresh readiness now differs for the chosen job. The observed labels therefore differ. This also forces every change of signature along an execution.

The union of the enabled rows determines the signature and every element U of L realizes itself by executing U. Hence the static count. Each change corresponds to a last arrival and is a strict step in L. Every chain in L consists of nested producer ideals, so some producer extension visits them all by processing successive differences. This gives the exact worst case. The canonical state is for **observing** readiness. Computing the next label from the label alone need not be possible. A row requiring p and q cannot distinguish empty from p, but adding q distinguishes them.

## Matching dual and complexity

For each strict step pick a newly included producer and a row within the new union containing it. No earlier chosen row contains this producer. The selected submatrix is triangular with diagonal ones and hence has exactly one perfect matching. Conversely, given a matching unique on its endpoints, draw arcs from each matched row to the other matched pairs whose producers it contains. A directed cycle would give another perfect matching. In reverse topological order each row therefore adds a new producer. Its cumulative unions give a strict chain.

Thus asking if some schedule forces at least k changes is NP-complete, already with both teams antichains, by the bipartite result of [Golumbic, Hirst and Lewenstein](https://cris.haifa.ac.il/en/publications/uniquely-restricted-matchings/). Any bipartite graph gives such an instance, and the triangular witness is polynomially checkable. Checking a universal upper budget is coNP-complete. In contrast ONEWAY permits changing precedence and has a polynomial minimum. The implementation computes longest strict paths by adding individual rows to unions in increasing cardinality order. These transitions suffice since any inclusion can be refined by adding generating rows. It constructs both an adversarial order and a triangular witness, and raises on budget exhaustion.

## Why covers are the wrong graph

In every transitive triangular witness one can tighten each diagonal to a foreign cover on its path. This moves the producer later and the consumer earlier, preserving all triangular zeros and hence distinct endpoints. The direct cover graph can overestimate arbitrarily.

Take n independent producers and n consumer jobs D_i requiring every producer except i. Consumer B_i requires D_i and producer i. The induced direct graph on the producers and B jobs alone is a perfect matching of size n. Yet every B row in the closure is full. For n at least two the lattice contains only empty, n complements of singletons and full. Worst changes equal two. Verified through n = 128.

Even if **all** foreign covers form a matching the gap can be exponential. Use m = 2^k producer jobs A_i indexed by bit strings and their matched B_i consumers. Add 2k matched producer and consumer pairs C(j,b), D(j,b). Order A_i below C(j,b) when bit j equals b, and D(j,b) below B_i when that bit differs from b. These local edges leave every match a cover. In closure each B requires every A by a differing bit or its own match. Each D row adds its own C. Before the first B each step gains a C, and after that step only C jobs can be gained. Thus at most 2k+1 changes. To attain this, take for a fixed i all D rows for bits opposite i, then B_i adding the missing A_i, then the remaining D rows. Checked k from one through five. At k=5 the raw graph gives 42 versus 11.

## Evidence

Run python3.13 -B -m unittest test_triangular. All 682 matrices up to three by three and all natural posets through five with every ideal cut gave 5,912 cases. Enumerated producer orders, labels, and unique perfect matchings on subsets. All optima matched across 23,698 orders and 84,225 steps. Raw and transitive matching maxima agreed through five jobs. A six-job counterexample has reflexive predecessor masks (1,2,5,11,55,37) with the first three producers. Raw price three drops to two.

At d6036f206787580a4b0f6d8548b43e1579589ecf across all 248 internal chronological cuts, the label counts sum to 1,897. Including the two trivial cuts recovers CUTRANK's 1,899. Across these alternative assignments the chronological executions cost 749 changes total and the independently worst orders cost 1,135. Checked triangular witnesses and ONLINEVOTES charges at every cut, with nine full guarded recompositions. Generating the lattices and pricing their transitions cost 17,247 counted operations.

| worst price | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| cuts | 1 | 14 | 9 | 33 | 54 | 82 | 32 | 5 | 11 | 7 |

No deadlock, termination, latency or recovery guarantee is implied beyond the stated readiness and delivery model.

Sun Dec 20 01:44:34 UTC 2026 parent b8d3d3f2573243a69da2441c7f044c66edb0b3e4093bb3fff0d0d14476cc15b8 new bd400661bd5acea22845073a189f94424f42ac116e91ed72198540d29bffed30 op 3512. Clean CLI MCP 2bb27f6. Verified 640 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 661 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol triangular_review confirmed triangular witness and signature distinction. Extended first difference argument from consumer chain to consumer ideal. Fixed missing insert import in separation pilot. Next recognize and eliminate obstructions under height budgets.

Evidence manifest SHA-256 a2c592b488af297440adcc2c29de0fc9267b536a628dcea0f5524d6eed1015b0.
