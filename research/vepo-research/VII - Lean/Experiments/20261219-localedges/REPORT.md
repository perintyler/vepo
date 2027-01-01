# One outgoing rewrite fixes contributing distances

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Machine checked

Rewire.Route interprets directed unit walks including length zero. Near is attained minimum length. One permits replacing the entire outgoing set at one vertex y and allows identity. Fix a destination c. Compare the two sets of path lengths at y by whether every path can be matched by a path no longer on the other side. At least one direction holds, even with absence. Rewire.column lifts that direction to every start by induction up to the changed vertex. It may differ across destinations.

Rewire.single needs only the same winning ID and finite total on one word. A sum unchanged under pointwise inequalities forces every summand unchanged, including repetitions. No DAG, global equivalence or bound on the vertex set enters this local argument. Rewire.preserve carries the result through arbitrary finite chains of Pure steps. Pure records Round 2 winning ID and sum or absence on every visible word of length at least two. Rewire.future uses the bounded unit history theorem full to admit steps justified by the separated-extension observer. The result constrains participating source-to-winner distances. Other distances can vary.

Compare [Ramalingam and Reps on incremental shortest paths](https://www.sciencedirect.com/science/article/pii/S0196677496900462) at the abstract level and [Mouawad et al. on reconfiguration](https://arxiv.org/pdf/1404.3801). The condition here is preservation of a lexical minimizing ID and its attained total on repeated-input words. This is an extension of our earlier table edit study to actual directed unit relations. No novelty claim.

## Finite evidence

rewire_control.py uses an independent shortest path traversal. It checks 5,376 outgoing changes among all three-vertex directed relations, including loops, and 2,044 words of lengths two through ten on the DAG example. Changing row 3 alone gives total 5 at ID 0 on [3,4]. Row 4 alone gives total 6 at ID 1. A draft Lean evaluation needed an explicit pair type. The disposable native fixture checks parent relations, lexical rank and maximal absence. Synthetic rewrites, dense IDs and the quantified extension model have no general Rust verification.

Sol suggested the common-direction argument and private paths. An independent Sol type audit checked both results, including isolated IDs beyond the cut. Costs unknown.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3347 from e16342ebcac5afc9f430f307e71a4beaa6457b01b5ddb0b841e5f715c91eff0a to 9cd79d583e981399eb8cc3c99a5d6bf611363bf6cc8f92789641764ce2dd1dd0. Sync and all 707 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 594 modules, 2,819 theorems. Dependencies overlap, propext 2,670, Classical.choice 2,450, Quot.sound 2,543, axiom-free 147. Hyperedges, relative, localedges and edgedag share a guarded revision and clean replay. The two controls ran in fresh temporary Lean storage with hyperedges_control.run then rewire_control.run, both build=True. Separate replay below.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-localedges/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/rewire_control.py
    CHECK_CHANGED_FILES="$(vepo ls 9cd79d583e981399eb8cc3c99a5d6bf611363bf6cc8f92789641764ce2dd1dd0 research/lean)" vepo check

Next find a sharp DAG obstruction.
