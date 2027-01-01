# How many random seed entries suffice?

20 December 2026 UTC. Round 16 Foundations SHA-256 552c1b2a0b794b2d839af7e0ce43fc42b2931e5555c1b725e524a4a128f5ffe1, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02.

Foundations ends with the cost of estimating D_(b+1)−D_b, where D_b is expected distinct output count in b independent uniform draws of balanced history positions with replacement. Compare [Mossel and Ohannessian, Definition 5 and Lemma 8](https://arxiv.org/pdf/1503.03613#page=5) on coupling distributions for relative estimation of random missing mass. The present target is deterministic expected missing mass at a specified horizon. The estimator can see exact multiplicities and occurrence identities. We use the released report's common transcript idea. No general priority or implementation claim. Costs unknown.

Compare [Asadi Kangarshahi and Guillén i Fàbregas (2023), Minimum probability of error of list M-ary hypothesis testing, §3](https://doi.org/10.1093/imaiai/iaad001) for average error when a response can select several hypotheses. Here the guarantee must hold on every candidate and the prior is not fixed. Acceptance is determined by the output. A list of hypotheses that accept an output need not range over all subsets.

The allocation method is a version of [Hall, On Representatives of Subsets (1935), Theorem 1](https://deltadbu.github.io/UCAS_algorithm_course/Lectures/Hall1935.pdf#page=2). Hall's unit-demand representatives can also handle positive integer demands by cloning. Here we use a direct proof and study how reports, seeds and candidate overlap constrain demands.

## Machine checked

Occupancy.Hall.Seed.fixedSeed. Given distinct candidates, each with a duplicate-free observation list, one estimator sees an observation and an independent seed. The observation is uniform within the actual candidate's list and the seed is sampled uniformly over positions in any nonempty finite list, repetitions allowed. Supply one acceptable response per candidate, require pairwise disjoint acceptance sets and give a default response. For natural a,g with g positive the following are equivalent.

* Some such estimator achieves success at least a/g on every candidate.
* For every subset J, a times the sum of its observation counts is at most g times the number of distinct observations in its union.
* An estimator exists using exactly g seed entries numbered from zero.

Probabilities require nonempty populations. Empty rows impose a vacuous count constraint. keys uses Cache.pack on the identity key to retain one resource per observation, and tickets makes g separate resources for it. An arbitrary successful estimator gives the inequalities by counting accepted responses over the seed list. Disjointness is needed for this bound. construct uses M188 in the other direction and still works with overlapping answers. check is the executable subset test. The proof supplies existence using classical reasoning. No minimal seed-size or computational efficiency claim. M190 tests repeated observations.

Sol identified the same allocation principle, and a separate type review checked its quantifiers. seed_hall_control.py compared every binary support assignment to three candidates at threshold 2/3 against explicit three-entry response tables. Of 64 cases, 28 were feasible. This tests the abstract criterion only.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3577 from 12a3b8861c2fad5dbadc09a28e9ae8b2b43d28398aa08e3622041168a994aac0 to 6f2ebf449e449f090b2612026e3a50f8596b1295a6dc7216311dfc45bfe11742. Sync and all 1360 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,167 modules and 4,808 named theorems. Overlapping counts propext 4575, Classical.choice 4173 and Quot.sound 4359. 228 axiom-free. Four controls passed in shared logs.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-seed/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/seed_hall_control.py
    CHECK_CHANGED_FILES="$(vepo ls 6f2ebf449e449f090b2612026e3a50f8596b1295a6dc7216311dfc45bfe11742 research/lean)" vepo check

Next apply to indexed reports.
