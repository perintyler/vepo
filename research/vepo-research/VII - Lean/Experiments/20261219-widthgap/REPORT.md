# An unbounded gap between edit budgets

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Machine checked

For every positive m use visible IDs below m. Both graphs have all directed arcs among visible IDs, including self-loops. Add all arcs from the visible IDs to hidden target m in one endpoint only. Geometry.Width.Gap.realization and corresponds link the explicit graph and table definitions on all columns below m+1. The diagonal costs zero. An available hidden candidate costs the word length, while visible ID zero costs no more and wins any tie against m. Removing the hidden target leaves all marked entries unchanged. pair certifies full Round 2 substitution and stability.

Gap.separation gives an unrestricted single-cell table walk and a single-edge toggle path in the original cut, but a metric table road has to change at least m cells simultaneously. Width m suffices. Every visible row lies in the same mutual-reach component. At m=1 all widths are one. The graph construction uses cycles. No analogous unbounded DAG gap follows from it.

The independent Sol challenge identified the simultaneous presence loss when the final edge goes away. The Sol type audit confirmed the loops and the scope of the width result. Toggle path length and unrestricted table walk length are not specified by separation. Costs unknown.

Compare [directed distance realization](https://arxiv.org/pdf/2410.19246) and [reconfiguration under Hamming adjacency](https://arxiv.org/pdf/1404.3801). Here the adjacency threshold counts changed entries of a partial directed distance table, subject to individual graph realization and the Round 2 future observer. Auxiliary IDs outside the table are allowed. No novelty or runtime claim.

## Finite checks

component_width_control.py compares independent bounded searches on three-source tables with four visible relations and one hidden column. It checks probe-equivalent endpoints with equal marks for repeated words through length seven. Minimum widths zero through three occur respectively 48, 460, 72 and 16 times. Lean exports the gap graphs, distance tables and component counts with duplicated inputs at m from zero through eight. A separate traversal checks 36 single-edge and table changes and probes lengths two through four. The disposable native fixture checks parent relationships, rank and maximal absence. Rewrites and distances in synthetic models do not certify Rust.

The first guarded batch rejected the existing width_control.py as intended. The original prior-experiment control remained unchanged. RECOVERY.md in widthgap records the ID and path verification. Retried under component_width_control.py and added a saved-path precheck. No work was lost.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3370 from e2f4efb31558b45b6886eb70950a608d93267f1b3cf37839e0b3aef6d896e6b5 to 0f17ff5dced546102ac2fe1b00e7c5d3795db6ab3d0762b3747ab5420be1edcc. Sync and all 765 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 646 modules and 3,021 theorems. Dependencies overlap, propext 2,856, Classical.choice 2,627, Quot.sound 2,728, axiom-free 163. Componentwidth and widthgap share a guarded revision and clean replay.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-widthgap/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/component_width_control.py
    CHECK_CHANGED_FILES="$(vepo ls 0f17ff5dced546102ac2fe1b00e7c5d3795db6ab3d0762b3747ab5420be1edcc research/lean)" vepo check

Next solve the moving marked case.
