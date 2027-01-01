# A single bounded extension tests every history

19 December 2026. Rechecked Round 2 Algebra 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1 and Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Result

One extension, fixed across all queries and both histories, suffices to test full Round 2 substitutability by observing just winning IDs or absence. Let h be the number of visible labels, B a common strict upper bound on old ranks, and D an integer such that every attainable pure minimum on n inputs costs at most nD for n≥2.

* Use 2h+D+2 fresh vertices if querying only fresh inputs. Each structured test for a pure word of length n uses (D+2)n occurrences.
* Use 2h+D+1 fresh vertices if also retaining the original input word as a query in the extended graph. Each structured test then uses (D+1)n occurrences.

Every fresh vertex has at most two parents. The budget is independent of query arity. The tests still range over arbitrarily long words with repetitions. Neither graph size is asserted minimal. A common maximum shortest-path length from interface vertices suffices. This bounds numerical minima, without restricting longer detours.

## How the graph works

Fix K≥0. Take a new root B and a chain of K further vertices ending there. For each visible x append two children. Both name x. The short child also names B, and the long child names the far end of the chain. All threshold tests use both kinds. B is the only possible common fresh candidate.

For a pure word w of length n, use K+1 copies. At threshold s with 0≤s<nK give the first b occurrences long children, the rest short, where

    b = floor((K+1)s/K) + 1.

The range of s ensures K>0 and both kinds occur. After subtracting (K+1)n from every total, every old optimal score scales by K+1. The fresh root costs Kb, strictly between (K+1)s and (K+1)(s+1). Therefore the old winner survives exactly when the original score is at most s. Otherwise the fresh root wins, including on an infeasible word. No old versus fresh tie enters this test.

For K=D+1 every feasible score is visible. For K=D an all-root response could mean cost nD or infeasibility. The original query distinguishes them and supplies the winning ID at the cap, including D=0. A fresh Sol reviewer supplied this latter improvement. Another Sol audited the actual types, unbounded word quantification and exact cutoff. The audit identified that the inventory proof alone was only a listing bound. BankSize adds a proof of no duplicates given a duplicate-free visible list. Costs unknown.

## Lean map

Namespace Envelope.FixedProbe. WordScale.repeatedSum and unscale work on arbitrary relations of possible lengths. unscale takes a least attainable cost at a fixed candidate to lower-bound every sum on the repeated word. ProbeBank.lawful, binary, apart and inventory give the legal graph, degree, separation and size. BankSize.distinct gives exact cardinality for unique labels. BankRoutes and PortScores.mixed derive all common scores including offset and absence of other fresh competitors. StrictGrid.gap, inside, arity, freshOnly and charges give the strict comparison and admissible query. BankAnswer.observed and decode recover individual winners.

UniversalProbe.short is the exact statement without assuming a score cap. Responses agree iff the pure Best predicates agree strictly below K times the word length. sufficient and sharpBank use only Capped and Bound. FreshTests.complete equates comparison-only equivalence after all extensions with comparison-only equivalence on all fresh words in this one graph. FreshTests.fullTest, dualTest and UniversalProbe.universal additionally assume UnitRows to recover full substitution including ordered maxima and reduced winners. UnitRows requires zero visible self-cost and excludes other zero costs. The earlier reachability argument supplies the bridge. The model still requires old rows starting only at the common visible interface and all participating old IDs below B.

For comparison [distance-oracle graph reconstruction](https://arxiv.org/abs/2306.05979) studies recovering edges given pairwise distance answers. Here the target is the behavioral quotient under future appends. A fixed DAG transforms a minimum-sum winner oracle into a numerical threshold oracle. This sharpens the variable-graph argument in the release and prior Lean experiment. No general novelty claim.

## Independent checks

CPython 3.13.12 bank_control.py checks all 64 graphs consistent with a fixed topological order on four old vertices, with two visible and arities two through four. All 22,848 threshold checks passed, including 3,744 absent cases. On a fork with two unit distances the maximum score and infeasibility give identical strict mixed answers on that pair for K=1. Testing only long children sees the chain top instead of the intended root.

bank_fixture.py embeds the comparison graph in a disposable Vepo repository. The old branch has arm lengths 2,1,3 to a shared marker-1 ancestor. A separate marker-2 branch carries the four-edge chain. To build the six ports using actual compose calls these two branches retain a more distant shared base. This differs from an isolated root in the formal construction. BFS over recorded parent rows includes every competitor, including that base. It confirmed the 396 predicted raw comparisons for all two- and three-input words. These are independent reconstructions, not direct reported scores.

Two additional private leaves made the selected comparisons observable through composition. The short first and long second arm chose the old ancestor in BFS at seven. Both compose orders were clean with marker 0. The short first and long third chose the comparison root at eight. Both orders reported a revert/modification conflict. Marker bytes and parent sets were checked. This tests a payload-sensitive consequence of the construction. No proof covers content-address generation, arbitrary CLI graph realization, path arithmetic overflow, races, general merge behavior or direct occurrence preservation under native deduplication.

## Replay

Slot 29 vfr-1219-lean, owner ~/repos/vepo, Git d6036f206787580a4b0f6d8548b43e1579589ecf, CLI/MCP 2bb27f6. Guarded op 3201 from 52b30073bc305db2def6b7413c93ac064882dc04fc8d8f55c887572938d76623 to 42d3e7bd588ae4bf72b66075c770b32e86bcd883c637916f211e68952cec1b3f. Sync and verification of 262 paths by revision, bytes and mode. Configured cargo fmt passed with inherited host lock advisory. No Rust tests selected. No recurring Vepo failure in usage review.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-universal/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/bank_control.py
    python3.13 -B research/lean/bank_fixture.py
    CHECK_CHANGED_FILES="$(vepo ls 42d3e7bd588ae4bf72b66075c770b32e86bcd883c637916f211e68952cec1b3f research/lean)" vepo check

Next seek a sharp fresh-vertex lower bound on two visible arms with increasing depth.

Pinned Lean 4.37.1 (6be762c4573d467cf3159beda61a8e74cc269a36), Std. Clean audit checked 1,150 theorems in 215 modules. 89 axiom free, others within propext, Classical.choice and Quot.sound.
