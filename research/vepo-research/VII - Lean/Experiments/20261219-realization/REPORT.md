# Which distance tables have faithful graphs?

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Machine checked

Geometry.realization assumes each listed input is below B. A table specifies optional natural shortest distances from those inputs to all targets below B. A faithful finite unit graph exists iff each diagonal is zero, no other entry is zero and triangles through listed intermediate IDs hold. A finite two-leg sum forces a finite direct distance no larger than that sum. Other entries outside the rectangle are unrestricted. Geometry.dagRealization requires in addition that distinct listed inputs never reach each other both ways.

Faithful demands exact nearest distances on that rectangle and Round 2 substitution with the restricted table row for all legal separated extensions, including ordered maxima, repeated words and absence. Necessity uses empty paths and concatenation. For sufficiency give each listed source a chain of length L, where L bounds finite entries. Exit to j at depth d−1 for every positive entry d. The helper ID at depth a is i+B*a. The graph cut is B+B*L. A walk projects to the original table at the endpoint residue with no greater cost from a listed start, by the triangle inequalities. The residue cannot be lexically larger. Every table entry retains its direct witness. Antisymmetry forces any closed walk to stay on one chain, which precludes a positive cycle.

Triangle.exampleLaw already shows why an observer-equivalent table may fail realization. A fresh Sol suggested path subdivision. Prefix sharing per source suffices. Independent Sol type audit checked that helpers count as possible winners and the cut may expand. Costs unknown.

Compare [Chen and Tan on realizing directed quasimetrics](https://arxiv.org/pdf/2410.19246) for full terminal distances in a restricted planar class. Here only listed source rows are given and the graph is unrestricted directed unit length, with auxiliary vertices counted as possible observer destinations. The distance construction draws on standard shortest path closure and subdivision. The observer requirement and reconfiguration constraints are separate. See also [reconfiguration of satisfying assignments](https://arxiv.org/pdf/1404.3801) for Hamming adjacency. No novelty or runtime claim.

## Finite evidence

metric_control.py tests 225 two-source, three-target profiles with inter-source costs one, two or absent and hidden costs one through four or absent. Exactly 153 pass the triangle test and agree with independent shortest paths in the constructed graph. It checks DAG status and winners on all length two through ten probes up to permutation. Independent searches over metric tables with the same visible distances check 2,757 ordered pairs, including 96 with coincident probe answers and marks but a reachability obstruction. Lean slot, rank-based removal and finite cost stages are separately evaluated. These finite probes do not replace the universal proofs. Native disposable fixture checks parents, lexical rank and maximal absence. No general graph-mutation correspondence to Rust.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3365 from cb8c5486bed70ea91c3a80579e4cb34ca08f9e2b9ded479bd1ebbf0338530f66 to e2f4efb31558b45b6886eb70950a608d93267f1b3cf37839e0b3aef6d896e6b5. Sync and all 754 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 636 modules and 2,981 theorems. Dependencies overlap, propext 2,816, Classical.choice 2,592, Quot.sound 2,689, axiom-free 163. Realization and realwalk share a guarded revision and clean replay.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-realization/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/metric_control.py
    CHECK_CHANGED_FILES="$(vepo ls e2f4efb31558b45b6886eb70950a608d93267f1b3cf37839e0b3aef6d896e6b5 research/lean)" vepo check

Next characterize realizable table walks.
