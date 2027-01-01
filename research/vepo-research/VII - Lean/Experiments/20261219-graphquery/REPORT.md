# The scalar information gap on unit DAGs

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Machine checked

QueryDAG.optimum gives a finite unit-edge DAG family for each m>0. Visible inputs are the first m+3 labels. With one common full cache of winning words and the entire optimum total predicate supplied for free, the exact worst-case number of further scored visible-word comparisons is m for deterministic adaptive recovery of every minimizing label at input 0 among targets used at both 0 and its twin. Each query returns the one least lexical winner and its score, or an empty relation. Graph topology, private vertices as inputs, all co-winners as answers and future appends as queries lie outside this model. The research concerns the pure word comparisons used in the Round 2 characterization, with scores granted. This is not a bound on arbitrary native operations.

Ranked, paths and depth certify topological order, finite endpoint bounds and paths of length at most three, with exactly the displayed row relation on visible sources. Every visible source reaches its own private intermediate chain and the prescribed shared sinks. In a heterogeneous visible word only shared sinks can win. The twin projects to input zero. Each sink at the corresponding rank has its earlier scalar-family cost plus one per occurrence. GraphScores proves both directions of this translation. A homogeneous word picks its visible source at total zero. This covers the previously missing self-distance case.

QueryDAG.scalar shows equality of the free total predicate including absence. QueryDAG.insulated passes indistinguishability through the projection. In particular every word separating alternative i from baseline must project to a word won by i at baseline. The adaptive transcript bound applies again. The upper strategy asks [0,twin,i] for each private i. The words are visible and of length three.

## Common cache and validation

QueryDAG.certificate lifts each scalar-family witness by appending a copy in which occurrences of zero become occurrences of its twin. This retains the winner, covers both copies and transforms the score deterministically. Each diagonal supplies its own doubled singleton. The full book contains 2m+5 entries. QueryDAG.count gives exactly m+2 after retention for the two distinct inputs. QueryDAG.minima transports the minimizing labels precisely. The number of retained seeds is specific to this construction. There is no cache minimality claim here.

Compare [Bender et al. on common ancestors in DAGs](https://www3.cs.stonybrook.edu/~bender/pub/JALG05-daglca.pdf) and [Nisan's decision-tree sensitivity argument](https://epubs.siam.org/doi/10.1137/0220062). The objective here uses total distance with repetition and an oracle on fixed visible vertices. The additional work is realizing indistinguishable scores, complete common certificates and individually necessary winner observations on bounded-depth graphs. A fresh Sol critic flagged twin-only queries and hidden intermediate labels. The projection charges twin-only probes to their first-ranked baseline target. Intermediate chains are private to an input, so sharing a chain between several paths from that same input is harmless. A second Sol confirmed the strategy, alphabet and retained versus total book sizes. Costs unknown.

graph_control.py computes independent BFS distances on explicit edge lists through m=5, checks the common seeds, compares the signed decoder with the full minimizing set, and tests 1,450 words of lengths two and three. Each change affects only the alternative indexed by the projected winner. All alternatives are exposed. The disposable Vepo chain separately tests the decoder for a singleton. These synthetic DAGs are not claimed to have been produced by Vepo.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3308 from 83183dd57f42da36e9269f0cfdad51ab4cfc254657bc3b65f64380e71ebe3d0c to b0b7798d41227ae76d4d791fb54881500f381b6a8583b9baf9e6a1f73cc11649. Sync and all 563 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 470 modules, 2,404 theorems. Dependencies overlap, propext 2,270, Classical.choice 2,063, Quot.sound 2,151, 132 axiom-free.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-graphquery/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/graph_control.py
    CHECK_CHANGED_FILES="$(vepo ls b0b7798d41227ae76d4d791fb54881500f381b6a8583b9baf9e6a1f73cc11649 research/lean)" vepo check

Next find the sharp depth threshold for the query lower bound.
