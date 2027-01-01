# Construct short targets with exact prices

19 December 2026. Round 16 Possibility SHA-256 48e947695e01865b4cf47f3090cc7525fdd966213a634144ddde898183636656, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02. Round 16 Computation SHA-256 4f3198a708ea654140cfadc7f2929ef50a991451c60f6c7114faa1987db65b6c.

## Machine checked

Fix loopless ordered lots (i,j,n,w) with natural quota n and −3n≤w≤n. List all endpoints without duplication. Require signed request v to vanish outside this list. For each lot, generate scans the integer pairs in [−2n,2n]². Keep the first pair that fits the local bounds and leaves a feasible suffix as checked by one minimum cut. Copies.make implements the pair with exactly n targets. At each step the existence of a remaining plan guarantees a successful scan. The default empty list at a failed scan could leave a partial prefix on inputs outside the guarantee.

Transport.exactPrice requires nonnegative cut margin. It proves that the generated targets realize v, have length at most eight each and obey objectiveLaw. For any assignment x, subtract the all-false price to obtain exactly twice the difference between the selected vertex sum and the sum of w on lots with both ends selected. In bill the first bit is j and the second i. The synthesis theorem covers arbitrary supported requests by correcting v first. synthesize returns an optimal volume in total absolute change and its actual targets. No bound on the number of cut calls independent of magnitudes.

## Controls

Sol supplied the three-vertex path with quota one and interaction zero per lot. At request (0,−2,2), assigning (0,0) on the first lot leaves (−2,2), whose difference exceeds three. Assigning (0,−1) and (−1,2) works. A fresh Sol checked the preconditions and orientation. The shared render_control.py includes this trap in 100 generation checks over eight graphs. It reads the actual returned target symbols, recomputes prices by subsequences on all assignments, and checks quota, length, interaction, baseline, repaired unary price and optimal distance. The exhaustive comparison with direct volume sets is bounded to 3,492,556 comparisons.

Round 16 supplies the two choices per site and insertion/deletion prices. We use the standard LF shape AGB, AGDMM, CMMGB, CMMGDMM from preceding experiments. The fixed quotas and inverse price problem are additional here. [Ford and Fulkerson](https://web.eecs.umich.edu/~pettie/matching/Ford-Fulkerson-hitchcock-problem-1957.pdf) give the transportation method. [Lam and Postnikov](https://arxiv.org/pdf/math/0501246) study the lattice geometry of difference bounds and [Foldes and Hammer](https://www.jucs.org/jucs_6_1/monotone_horn_and_quadratic/Foldes_S.pdf) treat quadratic Boolean functions. Our specific link runs from LF tables through integral pair bounds and shared budgets to target files. No claim of a new general flow method or verification of native equality extraction. No timings. Costs unknown.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3454 from f0a3e72a80e07994c9b7c180a1f315b41aa1d8344c30e1a0e2b1eab2fc1906b3 to b38ce212a9fde81fe6544e80c88c7384708db7da422829fefad9b541ca22925e. Sync and all 983 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 840 modules, 3,701 theorems. Dependencies overlap, propext 3,498, Classical.choice 3,205, Quot.sound 3,334, 199 axiom-free.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-linegenerate/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/render_control.py
    CHECK_CHANGED_FILES="$(vepo ls b38ce212a9fde81fe6544e80c88c7384708db7da422829fefad9b541ca22925e research/lean)" vepo check

Next transfer L1 guarantees to uniform errors.
