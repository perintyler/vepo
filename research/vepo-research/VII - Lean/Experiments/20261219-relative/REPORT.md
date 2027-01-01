# Exact fixed-list price for a relational task

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Machine checked

Hyperedge.matching characterizes existence at budget k for one visible whole-reply loss, one active private label and the Round 2 ordered observer Target.observe. Require each label feasible. Choose a selected subset of size n with complement U admitting one common answer. Count h selected labels that cannot be answered jointly with U. Among the others let p be the maximum number of disjoint pairs each jointly answerable with U. Minimize over the choices of U

    max(ceiling((n+h)/2), ceiling((2n-p)/3), 2 if h>0 else 0).

The minimum must be at most k. No admissible U means failure, including the empty-domain case with no possible decoder output. For necessity use the actual untested labels. A single hit allows ambiguity with U after one loss. Two single hits on the same request allow ambiguity with both labels at once. Conflicts.compress and Matching.formula charge the resulting constraints. Conversely Conflicts.build constructs the list. Any ambiguous cell can contain at most two tested labels, both from the one erased request, and must then admit an answer with U. This is an existential formula without a polynomial optimization claim.

The three pairwise compatible two-element sets on three answers cost two requests. A global pairwise conflict graph would incorrectly predict zero. The joint Sol challenge stressed the whole surviving cell. A separate Sol review checked the empty case and classical selection. Costs unknown.

Compare [Tuncel et al. on zero-error coding with a maximum distortion criterion](https://scl.ece.ucsb.edu/sites/default/files/publications/d02_1_0.pdf#page=1) for acceptable reproductions and [Hamming](https://zoo.cs.yale.edu/classes/cs323/doc/Hamming.pdf) for coordinate distance. Here each symbol is a legal ordered observation on a specific depth-three family. One common output must work for every member of a surviving cell. No novelty or runtime claim.

## Finite evidence

hyperedges_control.py compares direct transcript cells to the subset criterion and the one-loss optimum to the relative matching price. It enumerates all 495 multisets through four labels of subsets of three outputs, including 165 infeasible profiles, and checks 1,185 list and loss combinations with independent graph responses for the canonical questions. The native disposable fixture checks parent distances, lexical ranking and absence. The one-switch promise, lost replies and arbitrary acceptable-output relation are mathematical assumptions. This establishes no general Rust correspondence.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3347 from e16342ebcac5afc9f430f307e71a4beaa6457b01b5ddb0b841e5f715c91eff0a to 9cd79d583e981399eb8cc3c99a5d6bf611363bf6cc8f92789641764ce2dd1dd0. Sync and all 707 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 594 modules, 2,819 theorems. Dependencies overlap, propext 2,670, Classical.choice 2,450, Quot.sound 2,543, axiom-free 147. Hyperedges, relative, localedges and edgedag share a guarded revision and clean replay. The two controls ran in fresh temporary Lean storage with hyperedges_control.run then rewire_control.run, both build=True. Separate replay below.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-relative/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/hyperedges_control.py
    CHECK_CHANGED_FILES="$(vepo ls 9cd79d583e981399eb8cc3c99a5d6bf611363bf6cc8f92789641764ce2dd1dd0 research/lean)" vepo check

Next return to local edits on unit graphs.
