# Exact anonymous estimation with simulated occurrence tags

20 December 2026 UTC. Round 16 Foundations SHA-256 552c1b2a0b794b2d839af7e0ce43fc42b2931e5555c1b725e524a4a128f5ffe1, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02.

Foundations ends with the cost of estimating D_(b+1)−D_b, where D_b is expected distinct output count in b independent uniform draws of balanced history positions with replacement. Compare [Mossel and Ohannessian, Definition 5 and Lemma 8](https://arxiv.org/pdf/1503.03613#page=5) on coupling distributions for relative estimation of random missing mass. The present target is deterministic expected missing mass at a specified horizon. The estimator can see exact multiplicities and occurrence identities. We use the released report's common transcript idea. No general priority or implementation claim. Costs unknown.

Compare [Asadi Kangarshahi and Guillén i Fàbregas (2023), Minimum probability of error of list M-ary hypothesis testing, §3](https://doi.org/10.1093/imaiai/iaad001) for average error when a response can select several hypotheses. Here the guarantee must hold on every candidate and the prior is not fixed. Acceptance is determined by the output. A list of hypotheses that accept an output need not range over all subsets.

The allocation method is a version of [Hall, On Representatives of Subsets (1935), Theorem 1](https://deltadbu.github.io/UCAS_algorithm_course/Lectures/Hall1935.pdf#page=2). Hall's unit-demand representatives can also handle positive integer demands by cloning. Here we use a direct proof and study how reports, seeds and candidate overlap constrain demands.

## Machine checked

Occupancy.Hall.Seed.Anonymous. criterion handles a list of distinct candidates. Each supplies an observation multiset. For each shared observation x assume the same absolute count m(x) in every list where x appears. Require disjoint acceptance predicates, an accepted answer per candidate, a default, g>0 and D>0 a common multiple of observed m(x). For success threshold a/g, existence of any estimator with an independent uniform nonempty finite seed list is equivalent to the M189 Hall inequalities on labeled reports (x,j) for 0≤j<m(x). It is also equivalent to existence with Dg seed positions. The estimator sees x and a seed position. It receives no actual index.

Erasing synthetic labels restores the original multiset. Conversely simulate enumerates the m(x)g label and seed pairs and repeats the list D/m(x) times. uniform proves the exact score identity for each report, preserve scales wins by D. The Hall witness uses g entries before lifting. The result only asserts existence at the threshold and makes no minimality claim. M190 has a feasible example at two entries that fails with three. The bound here gives eighteen.

power treats n ordered independent draws with replacement. Each transcript has multiplicity equal to the product of its letter counts. Divisibility by D^n gives D^n g seed entries. countedSeeds specializes to word and multiplicity, quarter-relative acceptance around the scaled marginal, pairwise disjoint intervals and success 2/3. The scale is the LCM of the reported counts. Empty observation lists at positive n have vacuous inequalities. There is one empty transcript at zero draws. A common population size gives the same conversion from all scaled targets to marginal gains.

Sol independently proposed simulating occurrence labels. The type audit confirmed scope including degenerate rows and distinguished threshold feasibility from preserving an arbitrary policy. anonymous_control.py checked 144 simulated responses, eight transcript sizes and both an empty and a nonempty scale. No claim of small bit cost or native implementation.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3584 from 6f2ebf449e449f090b2612026e3a50f8596b1295a6dc7216311dfc45bfe11742 to 8fbacee05a36077bda19de246c3d358a31a419312e5c2023efa6a16fa20b261f. Sync and all 1387 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,189 modules and 4,863 named theorems. Overlapping counts propext 4630, Classical.choice 4222 and Quot.sound 4411. 228 axiom-free. Five controls passed in shared logs. The one rejected empty edit before this revision is documented in 20261220-intersections/RECOVERY.md.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-anonymous/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/anonymous_control.py
    CHECK_CHANGED_FILES="$(vepo ls 8fbacee05a36077bda19de246c3d358a31a419312e5c2023efa6a16fa20b261f research/lean)" vepo check

Next remove explicit transcript enumeration.
