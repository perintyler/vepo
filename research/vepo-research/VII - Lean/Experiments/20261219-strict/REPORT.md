# A strict distance winner can lie above the unique lowest ancestor

Round 2 Algebra, SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1. Round 6 Algebra f999d3d73eb2282219722875a5fe41cb44761557b655c398a3d27f64b5dafbbd. Both manifest digests are in EVIDENCE.sha256. These releases specify minimum sum and then ID. This challenges interpreting that rule as selecting a lowest common ancestor.

## Checked from unit edges

[Grandoni et al., introduction](https://arxiv.org/abs/2007.08914) require a DAG lowest common ancestor to have no proper descendant also common to the inputs. This is the predicate Lowest on the ordered DAG here. **A unique lowest ancestor can lose even without ties, repetitions, high parent count or redundant parent edges.** Replacing a distance comparison with a lowest-ancestor query can change which marker conflicts.

Walks.lean enumerates all paths with a fuel bound. exactWalk and exactPairs prove path and summed-pair membership equivalent to the relational model for a strictly decreasing numbering. This is a small executable correctness oracle. It can enumerate exponentially many paths.

Older.lean has root 0, children 1 and 2, chain 5→4→3→1, join 6 with parents 2 and t, left 7→1 and right 8→6. Use t=1,4,5. order and legal give unit DAGs. irredundant checks the two-parent bound and shows every route to any direct parent has length one. raw proves both inputs survive maximal filtering. table describes all attainable sums. lowest identifies 1 as the only lowest common ancestor in each case. strict certifies that with t=1, vertex 1 wins 3 against 5. With t=5, vertex 0 wins 5 against 6. At t=4 the minima tie at 5 and the rank decides. Extra unused chain vertices in the graph do not change these comparisons.

## Exact stability test for repetitions

Repeated.criterion applies to any natural-valued old row relation, including missing entries and several paths per entry. Fix a baseline word of length at least two. Candidate c wins at every eligible word with the same support iff it wins the baseline and its minimum distance at each input is no greater than every common rival's at that input. The baseline win handles identical projections and lexical rank. lift builds a no-costlier sum. If totals tie, the reverse coordinatewise inequalities hold and the baseline settles the order. reverse shows that a strict violation at x can be exposed by prepending m+1 copies of x where m is any feasible total for the rival on the original word. The proof does not minimize the number of repetitions. It concerns raw words. Private children from the prior study can preserve the comparison through reduction.

Fresh Sol independently derived the coordinate condition and a seven-vertex obstruction using a repeated input. A different Sol confirmed type scope and the projection of the native cases. Costs unknown. Early proof arithmetic did not normalize constant branches and needed simplification. The clean replay is authoritative.

## Disposable native evidence

In strict.py each of four repositories shares root, two branches and the same left leaf across the three routes. The root marker is 0, vertex 1 and the joins have 1, left is 0 and right is 2. Both inputs list only marker. Parent rows and independently computed distances were checked. The projections use base, aa, bb, step, mid, far, join, left, right for 0 through 8 on the long route. The tie route uses tie for 4. The short route points directly from the join to aa. Additional unused vertices are ignored. Marker values and the unique lowest ancestor stay fixed, while intermediate revisions, provenance and endpoint IDs can change.

Short gave a revert/modification conflict in both orders in every repository. Long gave clean marker 2 in both orders in every repository. At equality the predicted ID order gave conflicts in zero of four pilot groups and one of four saved replay groups. All assertions passed, 48 terminal compositions over the two runs. Full IDs are in pilot.log and controls.log. Correspondence is to the reducer and distance routine in crates/vepo-core/src/store.rs lines 1487–1589. The CLI outcome is observed and its base inferred independently. No general Rust or merge correctness theorem, arbitrary hash control, same-ID instability or product policy recommendation follows.

frequency.py checked 4,352 two-candidate tables of width two and three with values 0,1,2 and absence. It found 2,592 stable winners, reversed the winner on all 342 unstable cases, and skipped 1,418 with no common candidate. Stable controls sampled all weights from 1,2,8.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, base d6036f206787580a4b0f6d8548b43e1579589ecf, CLI/MCP clean 2bb27f6. Op 3101 from d8e7f352961f71a91de10b36c8e1c73dd232e5334ea509b2045fddda8261dac5 to 0b00b85d8bc26c8e2204cda7e8120893a7df86f2f840e923ebb55dfd57ac9292. Verified all 63 paths by mode, bytes and full revision. Python 3.13. Scoped Vepo check ran cargo fmt only, with inherited host lockfile advisory and no Rust tests.

    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 6
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-strict/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/frequency.py
    python3.13 -B research/lean/strict.py
    CHECK_CHANGED_FILES="$(vepo ls 0b00b85d8bc26c8e2204cda7e8120893a7df86f2f840e923ebb55dfd57ac9292 research/lean)" vepo check

Lean 4.37.1 clean audit compiled 41 modules and checked 264 named theorems, 34 axiom-free, with 230 propext, 209 Quot.sound and 196 Classical.choice dependencies counted by theorem. Next investigate integer representatives and exact minimality in Round 8.
