# Optimal uniform price error and the masks that witness it

19 December 2026. Round 16 Possibility SHA-256 48e947695e01865b4cf47f3090cc7525fdd966213a634144ddde898183636656, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02. Round 16 Computation SHA-256 4f3198a708ea654140cfadc7f2929ef50a991451c60f6c7114faa1987db65b6c.

## Machine checked

Keep the loopless ordered lots, quotas n and per-lot couplings in [−3n,n] fixed. Include all endpoints in a duplicate-free vertex list. For each independent bit assignment x, the target is twice the selected vertex sum at requested volume v minus twice the selected coupling sum. The documents realize volume w. Let d be the listed L1 distance from v to w, and let c be the all-false price plus the listed sum of w−v. Transport.fixed proves that after subtracting integer offset z from actual prices, the maximum absolute discrepancy is exactly d+|z−c|. Select all positive deviations, then all negative deviations. These assignments attain c+d and c−d before shifting. Every other assignment lies between.

For a fixed family, restricted characterizes exactly when restricting the bit assignments preserves the lower bound d for every offset and every integral error threshold. Both extreme residuals must still be attained, possibly by the same mask. Losing either permits a unit shift and smaller radius because all price differences advance in even steps. Quantifying over integer thresholds includes the empty restriction. Sol suggested testing this condition. A separate fresh Sol reviewed the types.

The minimax theorem equates existence of any valid family and offset within k with deficit ≤ k. No target length cap is imposed on competing families. With v zero outside the list, bestPrices proves render returns a volume, targets of length ≤8 and a common offset attaining this optimum.

## Controls

render_control.py checks 100 generated families including per-mask prices recomputed from symbols, the midpoint, shifted and zero offsets and removal of an extreme when the range is nonzero. Allowing couplings to vary would change the claim. For the residual 2(a+b−kab) the optimal radii at k=0,2,−1 are 2,1,3 at the same unary differences. Restricted-family optimal synthesis, anchored offsets and choosing the graph remain open.

Round 16 supplies the two choices per site and insertion/deletion prices. We use the standard LF shape AGB, AGDMM, CMMGB, CMMGDMM from preceding experiments. The fixed quotas and inverse price problem are additional here. [Ford and Fulkerson](https://web.eecs.umich.edu/~pettie/matching/Ford-Fulkerson-hitchcock-problem-1957.pdf) give the transportation method. [Lam and Postnikov](https://arxiv.org/pdf/math/0501246) study the lattice geometry of difference bounds and [Foldes and Hammer](https://www.jucs.org/jucs_6_1/monotone_horn_and_quadratic/Foldes_S.pdf) treat quadratic Boolean functions. Our specific link runs from LF tables through integral pair bounds and shared budgets to target files. No claim of a new general flow method or verification of native equality extraction. No timings. Costs unknown.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3454 from f0a3e72a80e07994c9b7c180a1f315b41aa1d8344c30e1a0e2b1eab2fc1906b3 to b38ce212a9fde81fe6544e80c88c7384708db7da422829fefad9b541ca22925e. Sync and all 983 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 840 modules, 3,701 theorems. Dependencies overlap, propext 3,498, Classical.choice 3,205, Quot.sound 3,334, 199 axiom-free.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-lineerror/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/render_control.py
    CHECK_CHANGED_FILES="$(vepo ls b38ce212a9fde81fe6544e80c88c7384708db7da422829fefad9b541ca22925e research/lean)" vepo check

Next return to Round 2 literal stopping on nonreflexive rows.
