# Exact number of pinned regions for a cover by cuts

19 December 2026. Round 16 Possibility SHA-256 48e947695e01865b4cf47f3090cc7525fdd966213a634144ddde898183636656, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02.

## Machine checked

Let k be the minimum number of vertices whose deletion balances the signed interaction graph of the summed pair prices. CutModel.total establishes existence by descent. CutModel.optimal proves exactly 2^k regions are necessary and sufficient to cover the entire free equality quotient. Each region fixes finitely many distinct variable IDs to specified bits and admits one switched cut representing all its remaining prices. Overlap, different pin sets and extra unused coordinates are allowed. The count is for this cover model. Optimum-only coverage, pruning by a bound, arbitrary region shapes, or sharing networks across regions can change what is counted.

For the lower bound enumerate assignments on the concatenated list of all pins. Repeated coordinates are allowed in the sample. CutVolume.volume shows that a region with d distinct pins captures exactly a 2^(−d) fraction, even in that sample. Every good region pins at least k by pinLaw. Apply a finite union bound. For sufficiency fix one minimum deletion set and enumerate its assignments. CutBatch.batch gives executable preparation for any supplied balancing list. It counts list entries including repeats. Every branch compiles, all recoded inputs have exact original prices and every original input has a branch and a decoding. Consequently taking the lowest of the branch minima suffices. The theorem supplies neither an algorithm to find a smallest deletion set nor an implementation of the minimum cut step.

On a triangle of the released costs one pin suffices and no pins fail. The resulting two regions use a stronger test than the earlier six fixed-equal-edge certificates. The policies count different objects. Sol suggested the uniform volume proof. Separate Sol review confirmed the minimum and coverage scope. The deletion parameter is the vertex frustration number of [Zaslavsky, section 9](https://people.math.binghamton.edu/zaslav/Tpapers/petersen.pdf#page=21). Here it governs exact representation of residual prices over the free equality quotient.

## Shared checks and limits

signed_cut_control.py runs Lean 4.37.1 on all 729 signed simple patterns on four vertices, all 81 tables over −1,0,1 alone and with an oppositely oriented term and a loop, cancellation and a triangle. It tests each unchanged and with each value of bit 0 fixed. Of 2,679 cases, 2,126 compile. Python exhausts all flip masks, checking mixed differences directly from assignment values, and compares all 16 prices of each returned network including its offset. The triangle batch also matches direct LF-record edit distances with the two replacements verified using SequenceMatcher. Independent minimization of overlapping covers for all 64 unsigned simple graphs finds 41 requiring one region, 22 requiring two and one requiring four. These checks exercise the released mathematical model with concrete line lists. No compiler extraction, Vepo solver correspondence, native cut implementation, runtime or hardness result. Costs unknown.

This combines [Kolmogorov and Zabih, Theorems 4.1 and 6.1](https://www.robots.ox.ac.uk/~cvrg/trinity2005/kolmogorov_zabih_pami04.pdf) with signed switching as in [Zaslavsky, Proposition 4.1](https://people.math.binghamton.edu/zaslav/Tpapers/petersen.pdf#page=8). A positive mixed difference is a negative sign in the balance convention. The contribution here is checked composition on the released equality quotient, including overlapping file terms. No literature priority claim.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3406 from e240f22c3b949044088d771f0070a4ff542d4626a26ca02a25f8dd54eb6f90b2 to 5130ecda9abcab37c8c6ae3759a19fbba13daf67beb0735f5d74cae42f02e0c8. Sync and all 868 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 740 modules, 3,363 theorems. Dependencies overlap, propext 3,174, Classical.choice 2,926, Quot.sound 3,036, 186 axiom-free.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-cutcover/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/signed_cut_control.py
    CHECK_CHANGED_FILES="$(vepo ls 5130ecda9abcab37c8c6ae3759a19fbba13daf67beb0735f5d74cae42f02e0c8 research/lean)" vepo check

Next verify optimization of prepared networks.
