# Sparse inputs determine weighted observations

19 December 2026. Verified Round 15 Algebra, Exact invariant and the generator test in Constructive optimization. algebra.md SHA-256 e8ead82a5da1ab24426b5ba066c209716d739f07aa5da2a9417093c620167bc2, manifest 92f12633cfeb48634958f35b924adb4c40a09f1d326c78e79c9dc5c48bec5edf.

## Machine-checked results

Fix any default symbol. Sparse means at most k sites differ from it. A nonempty finite list of edits samples an entry uniformly and independently of the input. Repeats encode weights. To compare the probabilities of every tuple through width k for copy and constant edits, **testing sparse inputs suffices**. The two lists need not be closed under composition. The cut is sharp at every positive k. Two lists of 2^(k−1) Boolean routes per side have identical full output multisets whenever even one input bit is false, yet only one side can produce all ones at the all-true input. This improves the test domain for exact probability comparison, without bounding dependence on k.

For uniform permutation groups on a finite set of sites with any alphabet containing the chosen default, all four criteria coincide.

1. Equal attainable tuples through width k on every input.
2. Equal attainable tuples through width k just on sparse inputs.
3. Identical sets of complete images of each sparse input.
4. Equal probabilities of all predicates on at most k output positions for every input.

A fifth criterion for generated groups checks just the generators. On each sparse input each generator must take it to a point reachable using the other library. Check both directions. Uniform sampling refers to distinct generated permutations. No claim concerns random words in generators or their lengths.

## Proof map

All files use namespace Menus.Orbit. File names before dots below identify sources. Within SparseSpan, Span consists of sums and differences of integer-valued functions, each term determined by ≤k fixed coordinates of its own. stepSpan takes the difference after setting one coordinate to two different values. Terms ignoring it vanish. Others drop to width k−1. interpolation inducts on k, showing every such difference vanishes if the function vanishes on sparse inputs. Finite support makes the function constant even if the index type is infinite. Its value at the default input fixes the constant. This is a discrete version of the low-order principle behind [Kuo, Sloan, Wasilkowski and Woźniakowski on anchored decompositions](https://web.maths.unsw.edu.au/~fkuo/pubs/ksww09-decomp.pdf). Here the cross-multiplied difference of two weighted counts supplies the function. No priority claim.

Balance.tally counts satisfying samples. Law and Weighted.sameAt use exact natural cross-products. Empty lists make the comparison vacuous. Probability interpretations always require nonempty lists. Rational mixtures can be encoded by repeating entries after clearing denominators, a mathematical interpretation outside the code. Weighted.sparseLaw allows any family of query predicates whose pullback along each deterministic transformation has a fixed support of size at most k per predicate and transformation. routeLaw instantiates the Round 14 selectors, literals and Views. ParityRoutes constructs lists by prepending a copied bit or false and tracking parity of the false instructions. A zero bit cancels the parity distinction by swapping halves of the lists. SparseSharp in namespace Parity proves fooled and sharp. The distinguishing event reads the full list of coordinates. This lower bound concerns maximum sparsity for general routes, leaving group sharpness and minimum test counts open.

Spots.Frame lists each site exactly once. A permutation rearranges the list, acts by precomposition, and conserves the number of nondefault positions. To recover a sparse output read just those positions. Any other output matching there cannot have additional marks. identify proves the two directions at a single input. The nondefault color classes are the named blocks of the release. Under precomposition they move by inverse image, leaving the orbit partition unchanged for groups. No ordering of equal-sized blocks is used.

ClosedOrbit.Closed requires nonempty distinct entries, site permutations and composition closure. Right translation injects the list into itself, hence permutes it. flatGroup derives constant multiplicities on each output orbit. Balance.flatLaw compares the two cross-counts of agreeing pairs to recover the normalized frequencies from flatness and shared support. OrbitLaw.enough requires flat output multiplicities only on sparse inputs and no closure. It extends equality by interpolation. Positivity gives the reverse for nonempty lists. orbitLaw, fullLaw and sparseSupport give the equivalences. Menus.tuple then identifies attainable tuples with the universal tests of the release. Generated.Built admits the empty word and arbitrary finite append. enumerate proves existence of a duplicate-free closed listing using a classical filter over a finite cover. OrbitEdges.edges proves the two-way criterion by lifting successive generator edges from the current sparse word. Existence of a listing supplies no executable complexity bound. The pruning approximation and hardness results remain outside scope.

## Independent checks and failure controls

A fresh Sol derived a block proof and the biased swap control. A separate Sol checked actual theorem types, the nonempty-list caveat, parity boundary and scope of the generated-list result. Costs unknown. orbit_control.py compared all six three-position groups at widths 0 through 3 over two alphabets, 168 pair/settings, including repeated and reversed positions. All five tests agreed. All 34,428 pair/settings for lists of one or two two-position routes passed exact rational comparisons. Every parity control through width seven passed.

Full binary support is unchanged when adding a transposition to the three rotations, but some frequencies change. The four distinct permutations lack closure. For input 100, adding the swap of the first two positions raises the probability of 010 from 1/3 to 1/2. Duplicating identity also breaks equality. These are bounded tests, independent of Lean. The model has no assumed Vepo permutation-sampling API and gives no empirical guarantee for native behavior.

## Replay

Slot 29, owner ~/repos/vepo, Git d6036f206787580a4b0f6d8548b43e1579589ecf, clean CLI/MCP 2bb27f6 at launch. Guarded vfr-1219-lean op 3162 from 497577c4f67bfb01fe059c6a7d21e411da1fe6c5fd1b52c6fd9dd24a3e3e9a7d to 59a605565cc47dd200fe5b7690116676c5ba6b81daa8c4da2fdcb20d9ade4baa. 151 paths checked against saved bytes, modes and full revision. Scoped cargo fmt passed with inherited lock advisory. No Rust tests selected.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 15
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-orbits/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/orbit_control.py
    CHECK_CHANGED_FILES="$(vepo ls 59a605565cc47dd200fe5b7690116676c5ba6b81daa8c4da2fdcb20d9ade4baa research/lean)" vepo check

Lean 4.37.1 clean check of 116 modules and 680 named theorems. 74 axiom-free. Overlapping counts propext 606, Quot.sound 562, Classical.choice 525. Main results use these standard axioms. Next investigate disjoint-trace enumeration in Round 15 Computation and the ordered variant of verified Round 16.
