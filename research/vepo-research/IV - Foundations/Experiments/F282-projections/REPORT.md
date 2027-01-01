# Exact positive verification work from implication classes

For two chains of lengths a,b and q validly formatted evidence rows, one can build a formula with O(ab) variables and O(ab+q) clauses. Under any satisfiable transcript, at each interior rank t let d(t) count distinct strongly connected components containing nonconstant, unforced A-count thresholds of that rank. Count only the positive literals. The exact number of additional probes required for a final parallel all-positive audit is

    Σ over t of (1+d(t)) minus the number of already observed interior passes.

Each possible prefix must be tested for the order in which it is true. All suffice. Counts at different ranks are distinct probes. When only identification is required, inference from negative replies can lower the cost.

## Compressed construction

Let Z(i,j) mean A_i precedes B_j. Its time interpretation is that A_i has occurred by i+j−1. The opposite literal states that B_j has occurred by then. Use triangular boundary constants for ranks too early or late. Impose Z(i,j)⇒Z(i,j+1) and Z(i,j)⇒Z(i−1,j) wherever defined. Any such table is a merge because each row starts with the B actions preceding that A, and these initial lengths are nondecreasing. The table specifies every action of the merge.

Fix both lower counts at a pass. Require each chain's first action by w, last after N−w, and each successive action within w of its predecessor. For a failure require the appropriate precedence literal and upper distance. As in F281, a distance upper bound from an action of index i on a chain with opposite length b' costs at most b'+1 implications, one for each possible occurrence time i through i+b'. Among cross-chain targets from the same action only the earliest target need be later than it, and only the latest target need meet the deadline. The others follow by chain order. This leaves O(ab) distance clauses in total even if almost every probe failed.

## Proof and reuse

Use the implication graph of [Aspvall, Plass and Tarjan](https://mathweb.ucsd.edu/~sbuss/CourseWeb/Math268_2007WS/2SAT.pdf). Assuming satisfiability, a literal is forced false exactly when it reaches its complement. A conjunction of required literals extends if their forward closures are consistent. Keep any existing model outside the variables fixed by the closure. A violation crossing the boundary would force an additional literal by implication or contraposition. A closure contradiction is witnessed by at most two starting literals, by tracing both sides of the contradiction back. Thus any set of individually feasible rank observations extends precisely when each pair extends, also an instance of [majority and binary projections](https://durham-repository.worktribe.com/output/1554984/majority-constraints-have-bounded-pathwidth-duality). Sol classes282 checked the singleton caveat and this extension argument.

At rank t write X_i for x(t)≥i. These are Z(i,t+1−i) or constants. Nesting gives paths X_(i+1)⇒X_i. Forced values bound the range at both ends. Between them, a cut requiring X_i and ¬X_(i+1) fails precisely when X_i reaches X_(i+1), by the closure argument. This is exactly equality of their components. Each component occupies a contiguous block, giving d(t)+1 attainable cuts including both ends, or a single value if no threshold is free. The implementation takes transitive closure on C components using bitsets, with O(C²) bits plus the graph and an O(C)-bit union per condensation arc as a safe upper bound. The linear formula size does not imply linear time for all forced tests.

An additional consequence is that the fewest complete orders representing all possible positives equals the chromatic number of the graph joining incompatible feasible observations. Each color is jointly feasible. This concerns representation by possible orders, separate from querying the hidden checker.

## Tests

Run python3.13 -B test.py here. Seed 282. The 1414 panels include maximal one-word and two-word transcripts and noisy controls from small input families. Exact supports and 291 contradictions agreed with full enumeration. All 57723 tested triples satisfied the compatibility criterion. At k=32 the two-word family gives 253 possible vectors, its interval approximation gives 2175, and an unconstrained merge of the same lengths gives 4223. The graph prototype consumes normalized constraints and assumes well-formed cross-chain explanations. 166780 charged units. Inference unknown. Saved e397d65f7ccef57a7f633feb59c58df802c5a49286f294288d813bcec84dd46b, base d6036f206787580a4b0f6d8548b43e1579589ecf. EVIDENCE.sha256 digest 6127340901ff5283fc1ace278b45fbc96703da74420273ec1c181869476fa68e.

Next integrate guarded two-chain support, then test whether there is any bound on the number of jointly conflicting observations in the three-chain case.
