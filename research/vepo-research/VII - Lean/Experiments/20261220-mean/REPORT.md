# An upper bound at every marginal horizon

20 December 2026 UTC. Round 16 Foundations SHA-256 552c1b2a0b794b2d839af7e0ce43fc42b2931e5555c1b725e524a4a128f5ffe1, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02.

Foundations ends with the cost of estimating D_(b+1)−D_b, where D_b is expected distinct output count in b independent uniform draws of balanced history positions with replacement. Compare [Mossel and Ohannessian, Definition 5 and Lemma 8](https://arxiv.org/pdf/1503.03613#page=5) on coupling distributions for relative estimation of random missing mass. The present target is deterministic expected missing mass at a specified horizon. The estimator can see exact multiplicities and occurrence identities. We use the released report's common transcript idea. No general priority or implementation claim. Costs unknown.

## Machine checked

Occupancy.Marginal.Mean.upper. Let T>0 be known, with arbitrary natural batch size b. From n independent reports with replacement take T times the mean of (T−m)^b for observed multiplicities m. Divide the estimate by T^(b+1) for marginal units. For n≥max(1,48(T−1)), success at inclusive quarter relative accuracy is at least 2/3. This uses a deterministic function of the reports and a singleton seed. It matches the order of the late horizon sample lower bound from RareMenuLaw.

For nonnegative integer position weights with sum S and square sum Q, exactMoment evaluates the sum of squared deviations over all ordered samples. varianceLaw suffices whenever 48(TQ−S²)≤n S² for positive n. At zero target every possible observation has weight zero. Otherwise each bad transcript has absolute scaled deviation greater than nS/4, which gives the result by counting. Q≤S² gives the universal bound. The proof is an integer version of the standard second moment argument. No claim on bit cost or exact optimal constants.

Sol independently obtained the variance inequality and suggested the T−1 refinement. Fresh type review confirmed scaled units, seed and success conditions. mean_control.py checked 150 exact small-sample cases, including 40 zero targets and 43 insufficient short budgets. Also checked Lean estimate outputs against direct integer calculations. No assumption on a Vepo random generator was tested.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3547 from 8a9eff77993ba914f0c41720e003fbf854c7d9bbc118a7f05532f4859e352121 to 76c720f5d68e4c65455aff8bdbfc440a628251c64e0eea786e05af65fc699339. Sync and all 1243 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,066 modules and 4,561 named theorems. Overlapping counts propext 4332, Classical.choice 3945, Quot.sound 4123. 224 axiom-free. All three controls passed in shared logs.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-mean/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/mean_control.py
    CHECK_CHANGED_FILES="$(vepo ls 76c720f5d68e4c65455aff8bdbfc440a628251c64e0eea786e05af65fc699339 research/lean)" vepo check

Next characterize the batch size dependence of the fixed confidence bounds.
