# Marginal return and indistinguishable reports

20 December 2026 UTC. Round 16 Foundations SHA-256 552c1b2a0b794b2d839af7e0ce43fc42b2931e5555c1b725e524a4a128f5ffe1, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02.

Foundations ends with the cost of estimating D_(b+1)−D_b, where D_b is expected distinct output count in b independent uniform draws of balanced history positions with replacement. Compare [Mossel and Ohannessian, Definition 5 and Lemma 8](https://arxiv.org/pdf/1503.03613#page=5) on coupling distributions for relative estimation of random missing mass. The present target is deterministic expected missing mass at a specified horizon. The estimator can see exact multiplicities and occurrence identities. We use the released report's common transcript idea. No general priority or implementation claim. Costs unknown.

## Machine checked

In Occupancy.Marginal.gainLaw, occupancy sums the distinct count over all ordered batches, including multiplicity from repeated positions. With T histories, gain is occupancy at b+1 minus T times occupancy at b. For T positive divide by T^(b+1) to obtain the marginal. The proof prepends one draw and counts when it is absent in the remaining batch. Thus gain sums (T−m)^b over positions of output multiplicity m.

coupling counts the sum of failures on two report lists that share a prefix of length s. With n draws and an independent finite seed list that sum is at least the number of seed positions times s^n if the two acceptance predicates are disjoint. This includes randomized estimators via a uniform seed index and arbitrary finite rational mixtures via repetitions. necessary applies integer Bernoulli bounds to deduce T≤3nr for equal T and r=T−s. It requires positive T, nonempty seeds, the same estimator on both instances, success at least 2/3 on each, rational estimates in scaled units, and 5 times the lower target strictly below 3 times the higher. Endpoints at 25% relative error are accepted.

An independent Sol challenge stressed the strict inequality and fixed cap. A separate audit confirmed scaling and the absence of an expected stopping time claim. marginal_control.py verified 480 increment identities on small lists, Lean evaluations and tightness of the common transcript bound through five draws by randomizing when neither identifying tail appears. Masking different multiplicities requires an explicit construction.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3547 from 8a9eff77993ba914f0c41720e003fbf854c7d9bbc118a7f05532f4859e352121 to 76c720f5d68e4c65455aff8bdbfc440a628251c64e0eea786e05af65fc699339. Sync and all 1243 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,066 modules and 4,561 named theorems. Overlapping counts propext 4332, Classical.choice 3945, Quot.sound 4123. 224 axiom-free. All three controls passed in shared logs.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-marginal/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/marginal_control.py
    CHECK_CHANGED_FILES="$(vepo ls 76c720f5d68e4c65455aff8bdbfc440a628251c64e0eea786e05af65fc699339 research/lean)" vepo check

Next resolve the bounded ambiguity obstruction for balanced binary menus.
