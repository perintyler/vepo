# Two simultaneous rewrites can be necessary

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Machine checked

Rewire.Example.two gives two unit DAGs substitutable for the full ordered Round 2 observer under legal separated futures. Only outgoing rows 3 and 4 change. No finite chain of equivalent one-row changes connects them, even through cycles and extra hidden vertices. Thus two is sharp on this pair.

The parent lists have support below 18, all other natural IDs isolated, visible inputs 3 and 4. ordered gives a decreasing height bound, paths enumerates walks, and shared reduces mixed common destinations to 0,1,2. The distance pairs at 0 change from (3,3) to (2,4). At 1 and 2 they stay (1,5) and (5,1). Homogeneous words have zero-cost self winners. lookupCore transfers mixed scores to the earlier Atomic.star comparison for arbitrary multiplicities. equal lifts to substitution by full. On [3,4] all three sums tie at six so ID 0 wins lexically. The first distance to 0 changes from three to two, contradicting preserve. This refutes sufficiency of future equivalence for local connectivity.

Compare [Ramalingam and Reps on incremental shortest paths](https://www.sciencedirect.com/science/article/pii/S0196677496900462) at the abstract level and [Mouawad et al. on reconfiguration](https://arxiv.org/pdf/1404.3801). The condition here is preservation of a lexical minimizing ID and its attained total on repeated-input words. This is an extension of our earlier table edit study to actual directed unit relations. No novelty claim.

## Finite evidence

rewire_control.py uses an independent shortest path traversal. It checks 5,376 outgoing changes among all three-vertex directed relations, including loops, and 2,044 words of lengths two through ten on the DAG example. Changing row 3 alone gives total 5 at ID 0 on [3,4]. Row 4 alone gives total 6 at ID 1. A draft Lean evaluation needed an explicit pair type. The disposable native fixture checks parent relations, lexical rank and maximal absence. Synthetic rewrites, dense IDs and the quantified extension model have no general Rust verification.

Sol suggested the common-direction argument and private paths. An independent Sol type audit checked both results, including isolated IDs beyond the cut. Costs unknown.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3347 from e16342ebcac5afc9f430f307e71a4beaa6457b01b5ddb0b841e5f715c91eff0a to 9cd79d583e981399eb8cc3c99a5d6bf611363bf6cc8f92789641764ce2dd1dd0. Sync and all 707 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 594 modules, 2,819 theorems. Dependencies overlap, propext 2,670, Classical.choice 2,450, Quot.sound 2,543, axiom-free 147. Hyperedges, relative, localedges and edgedag share a guarded revision and clean replay. The two controls ran in fresh temporary Lean storage with hyperedges_control.run then rewire_control.run, both build=True. Separate replay below.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-edgedag/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/rewire_control.py
    CHECK_CHANGED_FILES="$(vepo ls 9cd79d583e981399eb8cc3c99a5d6bf611363bf6cc8f92789641764ce2dd1dd0 research/lean)" vepo check

Next characterize connectivity via marked distances.
