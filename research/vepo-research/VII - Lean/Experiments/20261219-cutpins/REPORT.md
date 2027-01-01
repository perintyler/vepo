# What remains after some decisions are fixed

19 December 2026. Round 16 Possibility SHA-256 48e947695e01865b4cf47f3090cc7525fdd966213a634144ddde898183636656, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02.

## Machine checked

CutModel.pinLaw answers the two-site residual question. Pins D substitute fixed values from v in the free quotient. Restrict clamps the corresponding table arguments while keeping the keys. Survive proves equality of sign relations after deletion. Each aggregate interaction between two still-free variables is unchanged. Any interaction at a pinned variable vanishes. Thus switchability is independent of the pinned values. One successful restriction certifies feasibility of compilation for all values on that same set. The networks and costs can differ across those restrictions.

CutLines imports the existing Pins.Lines.table on a common subsequence and unmatched LF records, with an old line or one new line plus two markers on each side of a gap. RecordPrice identifies the released total, and interaction gives mixed difference four per occurrence after orienting duplicate and reversed pairs. LineLaw specializes the criterion to bipartiteness on surviving nonloop edges. Self-pairs are constant in the line instance. The disabled or enabled triangle in CutTriangle.gated is a sum of three-bit terms with a common gate. Pinning just that gate works precisely for false. This blocks extension of value independence to arbitrary longer files without additional structure. The example is a higher-arity energy, with no claim of LF realization of its gate.

Sol proposed the gated obstruction. Separate type review confirmed pinLaw, the free variable and nonloop assumptions, and the gated domain. The deletion parameter is the vertex frustration number of [Zaslavsky, section 9](https://people.math.binghamton.edu/zaslav/Tpapers/petersen.pdf#page=21). Here it governs exact representation of residual prices over the free equality quotient.

## Shared checks and limits

signed_cut_control.py runs Lean 4.37.1 on all 729 signed simple patterns on four vertices, all 81 tables over −1,0,1 alone and with an oppositely oriented term and a loop, cancellation and a triangle. It tests each unchanged and with each value of bit 0 fixed. Of 2,679 cases, 2,126 compile. Python exhausts all flip masks, checking mixed differences directly from assignment values, and compares all 16 prices of each returned network including its offset. The triangle batch also matches direct LF-record edit distances with the two replacements verified using SequenceMatcher. Independent minimization of overlapping covers for all 64 unsigned simple graphs finds 41 requiring one region, 22 requiring two and one requiring four. These checks exercise the released mathematical model with concrete line lists. No compiler extraction, Vepo solver correspondence, native cut implementation, runtime or hardness result. Costs unknown.

This combines [Kolmogorov and Zabih, Theorems 4.1 and 6.1](https://www.robots.ox.ac.uk/~cvrg/trinity2005/kolmogorov_zabih_pami04.pdf) with signed switching as in [Zaslavsky, Proposition 4.1](https://people.math.binghamton.edu/zaslav/Tpapers/petersen.pdf#page=8). A positive mixed difference is a negative sign in the balance convention. The contribution here is checked composition on the released equality quotient, including overlapping file terms. No literature priority claim.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3406 from e240f22c3b949044088d771f0070a4ff542d4626a26ca02a25f8dd54eb6f90b2 to 5130ecda9abcab37c8c6ae3759a19fbba13daf67beb0735f5d74cae42f02e0c8. Sync and all 868 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 740 modules, 3,363 theorems. Dependencies overlap, propext 3,174, Classical.choice 2,926, Quot.sound 3,036, 186 axiom-free.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-cutpins/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/signed_cut_control.py
    CHECK_CHANGED_FILES="$(vepo ls 5130ecda9abcab37c8c6ae3759a19fbba13daf67beb0735f5d74cae42f02e0c8 research/lean)" vepo check

Next count the minimum cover by such restrictions.
