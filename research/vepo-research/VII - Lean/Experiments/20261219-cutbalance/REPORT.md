# A cut after one consistent change of coordinates

19 December 2026. Round 16 Possibility SHA-256 48e947695e01865b4cf47f3090cc7525fdd966213a634144ddde898183636656, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02.

## Machine checked

CutModel.switchLaw characterizes a single exact cut after one independent XOR choice per free quotient variable. Take the grouped file prices from cutmodel. Ignore loops and zero aggregate mixed differences. A positive difference requires opposite flip bits, a negative one equal bits. Balanced means every closed walk, allowed in either direction on these edges, has even positive count. This is necessary and sufficient, including for disconnected graphs. A triangle of positive differences fails. Replacing any one by a negative makes it feasible.

CutParity proves the closed-walk theorem by transporting parity from one chosen point in each component. The executable route in CutFuse and CutSolve uses representatives. Each variable equals one free bit XOR a phase. An equation joins two representatives with the required offset or checks consistency within a single class. Solutions proves that the output parameterizes exactly all valid flip masks. The procedure does not enumerate masks. CutPrepare.prepare chooses the all-false setting of the remaining free bits. Reject proves failure iff no permitted encoding exists, even with auxiliary minimization. Prepared proves pointwise equality for the resulting net at all visible and auxiliary assignments. Decode converts a minimizing cut to an optimal original assignment and conversely. These functions return a compiler result, with no min-cut implementation, rejection witness or runtime bound.

Sol challenged consistency across occurrences and suggested the mixed-sign triangle. Separate Sol type review confirmed the range, fixed flip mask and decoder quantifiers. Each bit is independent after quotienting. Additional legal-mask constraints would require new analysis.

## Shared checks and limits

signed_cut_control.py runs Lean 4.37.1 on all 729 signed simple patterns on four vertices, all 81 tables over −1,0,1 alone and with an oppositely oriented term and a loop, cancellation and a triangle. It tests each unchanged and with each value of bit 0 fixed. Of 2,679 cases, 2,126 compile. Python exhausts all flip masks, checking mixed differences directly from assignment values, and compares all 16 prices of each returned network including its offset. The triangle batch also matches direct LF-record edit distances with the two replacements verified using SequenceMatcher. Independent minimization of overlapping covers for all 64 unsigned simple graphs finds 41 requiring one region, 22 requiring two and one requiring four. These checks exercise the released mathematical model with concrete line lists. No compiler extraction, Vepo solver correspondence, native cut implementation, runtime or hardness result. Costs unknown.

This combines [Kolmogorov and Zabih, Theorems 4.1 and 6.1](https://www.robots.ox.ac.uk/~cvrg/trinity2005/kolmogorov_zabih_pami04.pdf) with signed switching as in [Zaslavsky, Proposition 4.1](https://people.math.binghamton.edu/zaslav/Tpapers/petersen.pdf#page=8). A positive mixed difference is a negative sign in the balance convention. The contribution here is checked composition on the released equality quotient, including overlapping file terms. No literature priority claim.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3406 from e240f22c3b949044088d771f0070a4ff542d4626a26ca02a25f8dd54eb6f90b2 to 5130ecda9abcab37c8c6ae3759a19fbba13daf67beb0735f5d74cae42f02e0c8. Sync and all 868 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 740 modules, 3,363 theorems. Dependencies overlap, propext 3,174, Classical.choice 2,926, Quot.sound 3,036, 186 axiom-free.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-cutbalance/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/signed_cut_control.py
    CHECK_CHANGED_FILES="$(vepo ls 5130ecda9abcab37c8c6ae3759a19fbba13daf67beb0735f5d74cae42f02e0c8 research/lean)" vepo check

Next condition a subset of variables.
