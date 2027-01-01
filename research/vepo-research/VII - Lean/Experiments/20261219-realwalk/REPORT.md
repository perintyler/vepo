# Exact obstruction to staying realizable

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Machine checked

Geometry.criterion applies to two metric tables on the same visible rows and all columns below B. A Series of single-cell edits and in-box agreements preserving the Round 2 separated-future observer, with metric intermediates, exists iff the endpoints are substitutable, agree on every marked entry of the first, and agree on presence versus absence in every column for each source in a nontrivial visible strongly connected component. Geometry.acyclicCriterion removes the third condition when visible reach at the first endpoint is antisymmetric. Every intermediate can then be kept antisymmetric. Realization supplies separate faithful graph witnesses for these tables. No graph edit schedule or shortest table path is inferred.

Necessity follows from the earlier single-cell invariant and the fact that mutually reachable sources always agree on reachability of every destination. They cannot switch that status one cell at a time. Sufficiency uses the coordinatewise maximum with absence greatest. Visible distances and winning contributions are fixed. From each endpoint remove newly absent entries first, in increasing order of the number of reachable visible labels. A strict reachable successor has smaller rank. The component condition rules out ties from mutual reach for these removals. Raise the remaining finite values one threshold at a time, allowing any order within a threshold. Positivity on distinct visible inputs gives the unit slack needed for these partial updates. Reverse the other endpoint path.

A fresh Sol identified the component obstruction but suggested raising each finite value directly in target order. For two visible inputs one unit apart each way, a hidden column can rise from (1,1) to (4,4) without ever winning. Either first jump violates a triangle. The threshold construction fixes this. Here the absent set is successor-closed. Independent Sol type review confirmed the criterion and per-table scope. Costs unknown.

Compare [Chen and Tan on realizing directed quasimetrics](https://arxiv.org/pdf/2410.19246) for full terminal distances in a restricted planar class. Here only listed source rows are given and the graph is unrestricted directed unit length, with auxiliary vertices counted as possible observer destinations. The distance construction draws on standard shortest path closure and subdivision. The observer requirement and reconfiguration constraints are separate. See also [reconfiguration of satisfying assignments](https://arxiv.org/pdf/1404.3801) for Hamming adjacency. No novelty or runtime claim.

## Finite evidence

metric_control.py tests 225 two-source, three-target profiles with inter-source costs one, two or absent and hidden costs one through four or absent. Exactly 153 pass the triangle test and agree with independent shortest paths in the constructed graph. It checks DAG status and winners on all length two through ten probes up to permutation. Independent searches over metric tables with the same visible distances check 2,757 ordered pairs, including 96 with coincident probe answers and marks but a reachability obstruction. Lean slot, rank-based removal and finite cost stages are separately evaluated. These finite probes do not replace the universal proofs. Native disposable fixture checks parents, lexical rank and maximal absence. No general graph-mutation correspondence to Rust.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3365 from cb8c5486bed70ea91c3a80579e4cb34ca08f9e2b9ded479bd1ebbf0338530f66 to e2f4efb31558b45b6886eb70950a608d93267f1b3cf37839e0b3aef6d896e6b5. Sync and all 754 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 636 modules and 2,981 theorems. Dependencies overlap, propext 2,816, Classical.choice 2,592, Quot.sound 2,689, axiom-free 163. Realization and realwalk share a guarded revision and clean replay.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-realwalk/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/metric_control.py
    CHECK_CHANGED_FILES="$(vepo ls e2f4efb31558b45b6886eb70950a608d93267f1b3cf37839e0b3aef6d896e6b5 research/lean)" vepo check

Next measure the width required by component changes.
