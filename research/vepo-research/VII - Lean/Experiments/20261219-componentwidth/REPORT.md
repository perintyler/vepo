# The width of simultaneous presence changes

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Machine checked

Geometry.Width.Road requires metric states, substitution at every step and at most m distinct changed cells inside the listed rectangle per step. Active values may move along the path. MetricRealization supplies a separate faithful graph for each state. Width.needed requires that any cell switching between finite and absent belong to a visible strongly connected component of size at most m. This uses only a Road. Visible reach is invariant, so every row in that component changes presence at the same step. Each row is charged once even when the input list repeats labels.

Width.exactWidth proves sufficiency at positive budget for metric endpoints that are substitutable and agree on every marked entry. Pick a lost target entry of minimum reachable-source count, then erase its whole component for that target. Any reachable successor retaining access would belong to that component, by minimality. This preserves every triangle and all winning obligations and strictly decreases the remaining Hamming difference. Apply the same reasoning backwards for gains. Single-cell retuning connects equal presence profiles. Width.zero requires exact in-box agreement.

Sol originally challenged a broader finite-to-finite restriction. Clarification confirmed only presence changes incur the component charge. The independent type audit confirmed the endpoint hypotheses and width-zero boundary. This result does not price general moving marked endpoints. Costs unknown.

Compare [directed distance realization](https://arxiv.org/pdf/2410.19246) and [reconfiguration under Hamming adjacency](https://arxiv.org/pdf/1404.3801). Here the adjacency threshold counts changed entries of a partial directed distance table, subject to individual graph realization and the Round 2 future observer. Auxiliary IDs outside the table are allowed. No novelty or runtime claim.

## Finite checks

component_width_control.py compares independent bounded searches on three-source tables with four visible relations and one hidden column. It checks probe-equivalent endpoints with equal marks for repeated words through length seven. Minimum widths zero through three occur respectively 48, 460, 72 and 16 times. Lean exports the gap graphs, distance tables and component counts with duplicated inputs at m from zero through eight. A separate traversal checks 36 single-edge and table changes and probes lengths two through four. The disposable native fixture checks parent relationships, rank and maximal absence. Rewrites and distances in synthetic models do not certify Rust.

The first guarded batch rejected the existing width_control.py as intended. The original prior-experiment control remained unchanged. RECOVERY.md in widthgap records the ID and path verification. Retried under component_width_control.py and added a saved-path precheck. No work was lost.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3370 from e2f4efb31558b45b6886eb70950a608d93267f1b3cf37839e0b3aef6d896e6b5 to 0f17ff5dced546102ac2fe1b00e7c5d3795db6ab3d0762b3747ab5420be1edcc. Sync and all 765 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 646 modules and 3,021 theorems. Dependencies overlap, propext 2,856, Classical.choice 2,627, Quot.sound 2,728, axiom-free 163. Componentwidth and widthgap share a guarded revision and clean replay.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-componentwidth/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/component_width_control.py
    CHECK_CHANGED_FILES="$(vepo ls 0f17ff5dced546102ac2fe1b00e7c5d3795db6ab3d0762b3747ab5420be1edcc research/lean)" vepo check

Next exhibit the width gap.
