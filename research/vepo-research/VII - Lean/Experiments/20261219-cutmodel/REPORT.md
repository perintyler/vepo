# When a single network preserves every file price

19 December 2026. Round 16 Possibility SHA-256 48e947695e01865b4cf47f3090cc7525fdd966213a634144ddde898183636656, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02.

## Machine checked

CutModel.criterion answers the fixed-coordinate part of the residual interaction question. Take a finite list of File records on free Boolean equality classes after merging the paired implications. Each table gives any integer price for its two bits. The four LF-record alignment costs of a two-site file are one application. Price is the sum. Keys sort each pair of variable IDs and group reorients and adds all terms on that key. For each distinct pair compute d = t11+t00−t10−t01. Every assignment price is representable by a single directed cut with signed offset exactly when each aggregate d is nonpositive. Terms on identical IDs use only diagonal values and need no test.

Models requires a pointwise minimum over arbitrary auxiliary side assignments with equality attained for every visible input. Arcs have natural capacities, a fixed true source and false sink. Necessary uses meet and join of two minimizing extensions. Isolate tests the assignments supported on a single pair, eliminating every other interaction. For compilation pay a directed capacity −d from the first variable to the second and adjust two unary prices and the offset. CutModel.exactCut certifies the resulting executable compile function on representable inputs for every assignment and every auxiliary setting. Use criterion before compile. The stronger prepare interface checks and optionally flips bits.

A per-file veto can fail. The tables (5,3,3,5) and (3,5,5,3) sum to constant eight, even with one reversed. Exact price preservation is required here. A different objective that merely shares a minimizer is outside this test. Sol challenged aggregation and handling of quotient complements, which must already be applied to the local prices. A fresh type reviewer confirmed the offset, direction and attained-minimum quantifiers.

## Shared checks and limits

signed_cut_control.py runs Lean 4.37.1 on all 729 signed simple patterns on four vertices, all 81 tables over −1,0,1 alone and with an oppositely oriented term and a loop, cancellation and a triangle. It tests each unchanged and with each value of bit 0 fixed. Of 2,679 cases, 2,126 compile. Python exhausts all flip masks, checking mixed differences directly from assignment values, and compares all 16 prices of each returned network including its offset. The triangle batch also matches direct LF-record edit distances with the two replacements verified using SequenceMatcher. Independent minimization of overlapping covers for all 64 unsigned simple graphs finds 41 requiring one region, 22 requiring two and one requiring four. These checks exercise the released mathematical model with concrete line lists. No compiler extraction, Vepo solver correspondence, native cut implementation, runtime or hardness result. Costs unknown.

This combines [Kolmogorov and Zabih, Theorems 4.1 and 6.1](https://www.robots.ox.ac.uk/~cvrg/trinity2005/kolmogorov_zabih_pami04.pdf) with signed switching as in [Zaslavsky, Proposition 4.1](https://people.math.binghamton.edu/zaslav/Tpapers/petersen.pdf#page=8). A positive mixed difference is a negative sign in the balance convention. The contribution here is checked composition on the released equality quotient, including overlapping file terms. No literature priority claim.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3406 from e240f22c3b949044088d771f0070a4ff542d4626a26ca02a25f8dd54eb6f90b2 to 5130ecda9abcab37c8c6ae3759a19fbba13daf67beb0735f5d74cae42f02e0c8. Sync and all 868 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 740 modules, 3,363 theorems. Dependencies overlap, propext 3,174, Classical.choice 2,926, Quot.sound 3,036, 186 axiom-free.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-cutmodel/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/signed_cut_control.py
    CHECK_CHANGED_FILES="$(vepo ls 5130ecda9abcab37c8c6ae3759a19fbba13daf67beb0735f5d74cae42f02e0c8 research/lean)" vepo check

Next allow one flip per free variable.
