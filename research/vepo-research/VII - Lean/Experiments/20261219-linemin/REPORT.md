# Minimum parallel copies for a prescribed pair price

19 December 2026. Round 16 Possibility SHA-256 48e947695e01865b4cf47f3090cc7525fdd966213a634144ddde898183636656, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02. Round 16 Computation SHA-256 4f3198a708ea654140cfadc7f2929ef50a991451c60f6c7114faa1987db65b6c.

## Machine checked

Take a fixed ordered pair of independent bits with one occurrence each per file in the Round 16 A/CMM, G, B/DMM shape. Targets may differ across files. Normalize an arbitrary integer table by subtracting its 00 entry from 01,10,11. CutModel.Copies.quota proves that n copies realize the table up to a common integer offset iff all three relative entries are even and n meets the following bounds.

Write the relative entries as 2x, 2y and 2(x+y−w). This uses w=d from lineimage, or −z in the plan. Then x,y,x−w,y−w each lie between −2n and 2n, |x−y|≤3n and −3n≤w≤n. Equivalently the minimum is

    max(0,w,ceil(max(|x|,|y|,|x−w|,|y−w|)/2),ceil(max(|x−y|,−w)/3)).

This includes zero copies. Addition gives necessity. For sufficiency every bound is a difference constraint between two of 0,x,y,w. At positive n, simultaneously round all four ratios down. Difference and residual show the rounded vector is legal for one copy and the remainder fits n−1. Pick supplies a target by kernel-checked table lookup. Compiler gives an executable minimum-length list with every word of length at most eight, or none exactly for impossibility. It need not minimize total target length. No bound on occurrences in the construction.

The constraints form a type A alcoved polytope in the sense of [Lam and Postnikov, section 2.3](https://arxiv.org/pdf/math/0501246). This is an elementary integer decomposition proof specialized to exact LF synthesis. Sol independently suggested rounding with all simultaneous shifts from 0 to n−1. Another Sol checked the quota and compiler types.

## Controls

copies_control.py checks all sums of the verified 68 relative vectors up to four copies against scaled inequalities. Counts from zero through four are 1,68,383,1142,2541. It checks compiler outputs on 362 inputs with direct subsequences, including odd entries, signed extremes and a larger table. I added explicit input types to a test lambda after the original projection failed to elaborate. The arithmetic proof was split at the two ceiling identities after a default heartbeat timeout. No timing, native synthesis or global minimality claim. Costs unknown.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3441 from d48fa184c416a3a55ac2bf94200e8a43b39bb0ee8444737972f7e6cdf665db5d to f0a3e72a80e07994c9b7c180a1f315b41aa1d8344c30e1a0e2b1eab2fc1906b3. Sync and all 955 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 815 modules, 3,642 theorems. Dependencies overlap, propext 3,439, Classical.choice 3,157, Quot.sound 3,282, 199 axiom-free.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-linemin/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/copies_control.py
    CHECK_CHANGED_FILES="$(vepo ls f0a3e72a80e07994c9b7c180a1f315b41aa1d8344c30e1a0e2b1eab2fc1906b3 research/lean)" vepo check

Next allow unary prices to move between pairs.
