# When an unbounded history is easier than a single choice

For explicit alternatives, checking all future k-position tests on every input can be coNP-complete even on permutations that swap at most three disjoint pairs (39-routing). Permit **arbitrary repetition in any order**, including empty, of an explicit permutation library instead. For fixed k there is a polynomial comparison procedure, even if the generated group is enormous. Moreover agreement about which tuples can occur already implies agreement about their probabilities under uniform group elements.

Use n input positions and q≥2 symbols. Output i from permutation p reads input p(i). Every concrete input, choice of ≤k positions and relation on their output symbols is allowed. Observe the universal test on final states only. Ignore resource failures, history length, action identity and correlations between clients' choices. Equal projected sets imply interchangeability before and after independent copy/constant transformations, by the pullback argument in 39. Uniform sampling of elements differs from choosing words or random walk steps.

## Exact invariant

A configuration consists of up to q−1 disjoint, separately named nonempty blocks of total size at most k. Two libraries agree precisely when their groups have the same orbit partitions on these configurations. Renaming the blocks permits one size ordering per integer partition, retaining distinct names even for equal sizes.

For necessity, name the target blocks by different letters on an input, using a reserved letter elsewhere. Request those letters on source blocks of the same respective sizes. This is feasible exactly when some element takes the blocks to their targets. Conversely a uniform group element sends each configuration uniformly onto its orbit by translation of fibers. Thus for any input, probabilities of all tests specifying a tuple without the reserved letter are fixed. At each remaining coordinate expand the reserved-letter indicator as one minus the sum of the other indicators. Every resulting expectation uses the same orbit data, so all probabilities agree. Uniform elements give every possible tuple positive probability, proving the reverse implication. Fresh Sol orbit_review independently obtained the argument.

For binary data this amounts to orbits of subsets through size k. With at least k+1 letters it includes all ordered k-tuples of distinct positions when k≤n. Compare [orbit equivalence on sets](https://boa.unimib.it/retrieve/handle/10281/29044/38439/ShortRelationGroups070711.pdf) and [Wielandt closures on tuples](https://www.pdmi.ras.ru/~inp/ccNOTES.pdf). The partial colorings interpolate between the two and give explicit separating inputs. No priority claim. Rotations on three positions already match the full symmetric group for binary inputs even at width three. At three letters width two separates the two groups.

## Constructive optimization

For each shape build the directed action graph on configurations, one edge per generator per vertex. Finite powers supply inverses, so connected components are orbits. To compare libraries, check whether any generator of one crosses a component of the other, in either direction. Such an edge gives the witness above. There are O_k(n^k) configurations for fixed k independent of larger q. Work is linear in this count times the number of generators, up to factors depending on k and input validation.

Choose a sublibrary preserving these components. The decrease in total component count from the empty library is monotone submodular. Each generator adds a batch of graph edges, and each edge can join two components only if its endpoints were still separated. Thus the incremental gain cannot increase on enlarging a library. If the total decrease required is R>0 and optimum uses d generators, at deficit r some remaining generator has gain at least r/d. Greedy therefore takes at most d(1+ln R) steps, by charging each unit of deficit at most d/r and summing. The prototype recomputes components per candidate and removes remaining redundancies. It does not promise minimum cardinality.

Indeed the minimum decision is NP-complete for every fixed k≥1 and q≥2, even with commuting generators of orders dividing six. Reduce coverable Set Cover. For each universe element create k binary pairs. Supply k−1 adjacent double flips within its pairs. Give each such generator its own disjoint 3-cycle on otherwise unused positions. Each is mandatory since only it moves those positions. Cubes isolate the double flips, squares generate the private cyclic factors. An optional generator for a set flips the first pair of each element it contains. The budget adds the mandatory count to the cover budget.

Double flips generate every even pattern per element. If some element is uncovered, testing one position per pair with a binary input distinguishing the two ends detects a missing odd pattern. Conversely ≤k tested positions can touch all k pairs of at most one element. Supply its desired parity by a covering generator. Even corrections realize every specified flip on that element and every partial pattern elsewhere by using an unobserved pair for parity. Private cycles remain independent. This proves equivalence exactly for covers. Membership follows from the comparison algorithm.

## Evidence

All subgroups through four positions, binary and ternary inputs at every positive width through n, 3,574 pair/settings checked against 212,107 tuple evaluations. Both exact normalized frequencies and supports agreed with the orbit criterion. Every separating witness replayed. Three unit tests include pruning and malformed generators. 120 additional generator cover trials including omitted private tags matched. At width one on 101 positions, 100 nontrivial rotations reduced to one generator. This last control is an easy transitive case. Inference costs unknown.

Clean CLI/MCP 2bb27f6 on Git d6036f206787580a4b0f6d8548b43e1579589ecf. Guarded Delta 9b7cc2ae55ba43e33dfe996e70bc48cae549374fc471230badd097869fafebb0 to c7a1f6efa9700448d4980ae42deb2d11b91bddcfa17bb6bc6da9047e28b57315 op 3135. Three additions, explicit sync and MCP digests, CLI modes and bytes including 107 prior overlays verified. Path-scoped configured formatting passed with host lock advisory. No Rust tests selected. Direct Python 3.13.12 tests passed. Usage shows one historical read/not_found. From Slot with AU this directory, assertions enabled

    export PYTHONPATH="$PWD/research/delta-algebra"
    python3.13 -B -P -m unittest -v test_orbit_plan
    python3.13 -B -P "$AU/gadgets.py" | diff - "$AU/gadgets.txt"

Next ask whether probability comparison remains easy when support comparison is hard, and whether a weighted family has a small equivalent representation.

Evidence manifest SHA-256 25802ffe0aaa08f88bedf0efe9670d7c7eba9657df163645d57b26a84af6095e.
