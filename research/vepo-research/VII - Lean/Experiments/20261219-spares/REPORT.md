# An indispensable spare ID

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Machine checked

Rewire.frozenColumn takes one marked distance n and a Track at cut n+1. For every natural source the entire shortest-distance column into that target stays fixed, including absence. Rewire.visits proves that a shortest walk of length n occupies all n+1 available IDs. Rewire.through only needs a shortest walk via the changed vertex in the original graph and the same shortest length afterwards to exclude any improvement at that vertex. An earlier arrival at the changed vertex can always be retained. Lift the resulting inequality to all starts, use symmetry, then iterate. A changed row outside the cut has no effect.

Spares.pureEnds applies when the visible IDs are two endpoints, the second a sink in both graphs and the finite distance between them the same. The mixed word fixes that sink and all repetitions contribute their own lengths. Spares.sharp compares 0→1→2→3 and 0→2→1→3 with visible 0 and 3. The full separated-future observer agrees. The distance from 1 into 3 changes from two to one, impossible on any track below four, even with cycles. Spares.schedule certifies seven outgoing rewrites keeping all intermediate graphs acyclic with ID 4 available. One spare is necessary and sufficient for this pair. No minimal move count or general one-spare claim.

The first Sol provided the seven moves but claimed the old internal arc must be removed to reverse the path. Retaining that arc gives a cycle and preserves distance three. This challenged the proof and led to the stronger saturated-column argument, supported by a second Sol. Independent Sol type review confirmed the bounds and sink hypotheses. Costs unknown.

Compare [incremental shortest paths](https://www.sciencedirect.com/science/article/pii/S0196677496900462) at abstract level and [reconfiguration](https://arxiv.org/pdf/1404.3801). Our question adds the Round 2 lexical observer across all multiplicities to the intermediate-state constraint. No claim of novelty, shortest schedule or computation time.

## Finite evidence

spare_control.py checks 2,112 saturated graphs at cuts three and four, grouped by agreement off one outgoing row, including every loop and backwards-edge choice for each shortest order. It reads the Lean schedule and verifies the seven changes, acyclicity and the cyclic countercontrol. The disposable native fixture checks parent relations, lexical rank and maximal absence. Arbitrary graph edits and visible naming are model assumptions.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3357 from c49435ccfcf4a16f8f749aaca52b3ffe3766e0a264f83e4b240576f2da29d71d to 640b7697608d81bc90a2b20df71e503bb320196820241cfcca61885dff00f9a7. Sync and all 730 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 614 modules and 2,897 theorems. Dependencies overlap, propext 2,736, Classical.choice 2,516, Quot.sound 2,609, axiom-free 159. Spares and toggles share a guarded revision and a clean replay. The controls ran separately.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-spares/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/spare_control.py
    CHECK_CHANGED_FILES="$(vepo ls 640b7697608d81bc90a2b20df71e503bb320196820241cfcca61885dff00f9a7 research/lean)" vepo check

Next serialize row changes.
