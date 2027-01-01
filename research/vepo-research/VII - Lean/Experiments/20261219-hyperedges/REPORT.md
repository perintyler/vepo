# Recovery with several acceptable answers

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Machine checked

Start from Round 2 ordered observation with maximal reduction, both lexical choices and absence. Restrict histories to the depth-three switch family with the active label in 1..m. Target.observe implements that mathematical observer. HyperedgeDecoder transfers between the legal requests and PairOracle.oracle, two equality bits. The extension to output relations and visible losses is our model.

For any deterministic reply function and fixed list, count the positions nonconstant on S, for every subset S of the promised labels. Those positions must vanish from a common transcript. Erasing precisely those positions suffices, so a common transcript is possible iff the count is at most e. A total decoder exists iff every such S admits an answer allowed for all members. Necessity evaluates that transcript. Sufficiency uses its full compatible set and classical selection. The empty subset forces the answer type to be inhabited even for impossible logs. An impossible singleton prevents recovery at every budget.

Hyperedge.exactly counts each paired question touching S once when S has at least two elements. Smaller S only need the upper bound. The three answer sets {2,3}, {1,3}, {1,2} give a decisive failure of pairwise compatibility on the empty list. A fresh Sol flagged both the full intersection and the default for impossible logs. Independent Sol type review confirmed the treatment of malformed logs. Costs unknown.

Compare [Tuncel et al. on zero-error coding with a maximum distortion criterion](https://scl.ece.ucsb.edu/sites/default/files/publications/d02_1_0.pdf#page=1) for acceptable reproductions and [Hamming](https://zoo.cs.yale.edu/classes/cs323/doc/Hamming.pdf) for coordinate distance. Here each symbol is a legal ordered observation on a specific depth-three family. One common output must work for every member of a surviving cell. No novelty or runtime claim.

## Finite evidence

hyperedges_control.py compares direct transcript cells to the subset criterion and the one-loss optimum to the relative matching price. It enumerates all 495 multisets through four labels of subsets of three outputs, including 165 infeasible profiles, and checks 1,185 list and loss combinations with independent graph responses for the canonical questions. The native disposable fixture checks parent distances, lexical ranking and absence. The one-switch promise, lost replies and arbitrary acceptable-output relation are mathematical assumptions. This establishes no general Rust correspondence.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3347 from e16342ebcac5afc9f430f307e71a4beaa6457b01b5ddb0b841e5f715c91eff0a to 9cd79d583e981399eb8cc3c99a5d6bf611363bf6cc8f92789641764ce2dd1dd0. Sync and all 707 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 594 modules, 2,819 theorems. Dependencies overlap, propext 2,670, Classical.choice 2,450, Quot.sound 2,543, axiom-free 147. Hyperedges, relative, localedges and edgedag share a guarded revision and clean replay. The two controls ran in fresh temporary Lean storage with hyperedges_control.run then rewire_control.run, both build=True. Separate replay below.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-hyperedges/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/hyperedges_control.py
    CHECK_CHANGED_FILES="$(vepo ls 9cd79d583e981399eb8cc3c99a5d6bf611363bf6cc8f92789641764ce2dd1dd0 research/lean)" vepo check

Next price a one-loss relational task.
