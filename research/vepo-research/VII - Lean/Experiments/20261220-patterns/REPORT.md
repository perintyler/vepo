# One randomized rule for overlapping answer sets

20 December 2026 UTC. Round 16 Foundations SHA-256 552c1b2a0b794b2d839af7e0ce43fc42b2931e5555c1b725e524a4a128f5ffe1, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02.

Foundations ends with the cost of estimating D_(b+1)−D_b, where D_b is expected distinct output count in b independent uniform draws of balanced history positions with replacement. Compare [Mossel and Ohannessian, Definition 5 and Lemma 8](https://arxiv.org/pdf/1503.03613#page=5) on coupling distributions for relative estimation of random missing mass. The present target is deterministic expected missing mass at a specified horizon. The estimator can see exact multiplicities and occurrence identities. We use the released report's common transcript idea. No general priority or implementation claim. Costs unknown.

Compare [Asadi Kangarshahi and Guillén i Fàbregas (2023), Minimum probability of error of list M-ary hypothesis testing, §3](https://doi.org/10.1093/imaiai/iaad001) for average error when a response can select several hypotheses. Here the guarantee must hold on every candidate and the prior is not fixed. Acceptance is determined by the output. A list of hypotheses that accept an output need not range over all subsets.

Compare [Blackwell, Comparison of Experiments (1951), §4, Theorem 3](https://digicoll.lib.berkeley.edu/record/112749/files/math_s2_article-08.pdf#page=3) on preserving risks by reduction to normalized likelihoods. For common multiplicities, a sampled word has the same count among all candidates supporting it and each candidate denominator is fixed. Thus the support determines normalized likelihoods. We specialize to integral counts, finite random seeds and a Lean decision procedure.

## Machine checked

Occupancy.Posterior.compress equates fits to limited under common report counts wherever present, nonnegative g, an adequate finite list of answers and a default. The estimator sees the ordered candidate sublist compatible with the whole sample and an independent finite uniform seed. It must meet the failure count constraint simultaneously for every candidate. No disjointness assumption is needed. The finite answer hypothesis means every response can be replaced by one in the list while keeping all previous acceptances. Patterns include every subset obtained by filtering the candidate list. decision converts the prior-by-prior policy result of M194 into a single mixture using the integer matrix alternative. No fixed denominator is asserted.

slowLaw compares the resulting executable Boolean procedure to the full table solver M187 for quarter intervals. The tables use zero and lower endpoints. This version still enumerates sampled sequences when scoring each table. The answer set at a touching endpoint includes both cases.

The shared Sol challenge supplied flip. Two populations with opposite counts 3 to 1 on the same two reports can be classified with one draw and at most 1/4 failure by reading the report (sees). Every report gives the same support pattern, so a pattern-only estimator fails the threshold (blind). It incurs four combined failures per seed position across the two populations. Fair guessing achieves worst failure 1/2. Independent type audit checked this distinction. pattern_control.py exercised three singleton decisions and sixteen two-candidate tables. It confirms the prior obstruction and the gap between a mixture and a pure rule. No Vepo policy claim.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3584 from 6f2ebf449e449f090b2612026e3a50f8596b1295a6dc7216311dfc45bfe11742 to 8fbacee05a36077bda19de246c3d358a31a419312e5c2023efa6a16fa20b261f. Sync and all 1387 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,189 modules and 4,863 named theorems. Overlapping counts propext 4630, Classical.choice 4222 and Quot.sound 4411. 228 axiom-free. Five controls passed in shared logs. The one rejected empty edit before this revision is documented in 20261220-intersections/RECOVERY.md.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-patterns/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/pattern_control.py
    CHECK_CHANGED_FILES="$(vepo ls 8fbacee05a36077bda19de246c3d358a31a419312e5c2023efa6a16fa20b261f research/lean)" vepo check

Next eliminate transcript enumeration from table scoring.
