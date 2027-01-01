# Serialize a local rewrite to single edges

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Machine checked

Rewire.serialize equates Track and Toggles at the same fixed numerical ID cut. A Track move changes at most one outgoing row and preserves substitution under the Round 2 separated future observer. A Toggles move must change exactly one directed edge and preserve that same observer. Closed requires every subgraph of the union of two admissible one-row neighbors to be admissible. It holds for all graphs and for DAGs. The statement makes no claim for arbitrary constraints on intermediate graphs.

For the union, lastExit splits a walk at its final departure from the changed row. The suffix is available in one endpoint. Rewire.unionColumn lifts the direction of comparison at the changed vertex to every start, separately per destination. Since both endpoints are subgraphs, the entire column equals one of the endpoint columns. This rules out new winners including lexical ties and handles absence. Rotating a nonempty cycle through the changed row would give a nonempty cycle in one endpoint. Add edges to the union one at a time, then reverse the other endpoint's additions. The between lemma controls every intermediate graph.

Rewire.edgeLaw transfers equality of marked triples to single-edge connectivity at cut B² for endpoints bounded by B, including the DAG condition if both are acyclic. A prior path at cut B is needed to infer connectivity there from serialization. No shortest schedule claim. Fresh Sol independently proposed the common-column formula. Sol type review confirmed the exact changed-edge and closure conditions. Costs unknown.

Compare [incremental shortest paths](https://www.sciencedirect.com/science/article/pii/S0196677496900462) at abstract level and [reconfiguration](https://arxiv.org/pdf/1404.3801). Our question adds the Round 2 lexical observer across all multiplicities to the intermediate-state constraint. No claim of novelty, shortest schedule or computation time.

## Finite evidence

toggle_control.py checks 5,425 pairs differing in one outgoing row through three vertices, 68 DAG pairs and 2,545 pairs with equal finite probes. The first up to two IDs are visible, lengths two through six up to permutation. In Spares.g1 to g2, deleting before adding loses the answer on [0,3]. The union of g0 and g7, which differ on multiple rows, changes its score from three to two. Native disposable control covers parents, rank and absence only. Theorems concern mathematical edge relations.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3357 from c49435ccfcf4a16f8f749aaca52b3ffe3766e0a264f83e4b240576f2da29d71d to 640b7697608d81bc90a2b20df71e503bb320196820241cfcca61885dff00f9a7. Sync and all 730 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 614 modules and 2,897 theorems. Dependencies overlap, propext 2,736, Classical.choice 2,516, Quot.sound 2,609, axiom-free 159. Spares and toggles share a guarded revision and a clean replay. The controls ran separately.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-toggles/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/toggle_control.py
    CHECK_CHANGED_FILES="$(vepo ls 640b7697608d81bc90a2b20df71e503bb320196820241cfcca61885dff00f9a7 research/lean)" vepo check

Next decide graph connectivity with a table planner.
