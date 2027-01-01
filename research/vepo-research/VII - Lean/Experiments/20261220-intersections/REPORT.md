# Score pattern tables without expanding the ordered sample space

20 December 2026 UTC. Round 16 Foundations SHA-256 552c1b2a0b794b2d839af7e0ce43fc42b2931e5555c1b725e524a4a128f5ffe1, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02.

Foundations ends with the cost of estimating D_(b+1)−D_b, where D_b is expected distinct output count in b independent uniform draws of balanced history positions with replacement. Compare [Mossel and Ohannessian, Definition 5 and Lemma 8](https://arxiv.org/pdf/1503.03613#page=5) on coupling distributions for relative estimation of random missing mass. The present target is deterministic expected missing mass at a specified horizon. The estimator can see exact multiplicities and occurrence identities. We use the released report's common transcript idea. No general priority or implementation claim. Costs unknown.

Compare [Asadi Kangarshahi and Guillén i Fàbregas (2023), Minimum probability of error of list M-ary hypothesis testing, §3](https://doi.org/10.1093/imaiai/iaad001) for average error when a response can select several hypotheses. Here the guarantee must hold on every candidate and the prior is not fixed. Acceptance is determined by the output. A list of hypotheses that accept an output need not range over all subsets.

Compare [Blackwell, Comparison of Experiments (1951), §4, Theorem 3](https://digicoll.lib.berkeley.edu/record/112749/files/math_s2_article-08.pdf#page=3) on preserving risks by reduction to normalized likelihoods. For common multiplicities, a sampled word has the same count among all candidates supporting it and each candidate denominator is fixed. Thus the support determines normalized likelihoods. We specialize to integral counts, finite random seeds and a Lean decision procedure.

## Machine checked

Occupancy.Posterior.tallyLaw sums an arbitrary integer score of the supporting candidate list over n ordered iid draws with replacement, using integer counts. For the first candidate, first evaluate the remaining list without it. Add a correction on the alphabet restricted to reports in the first candidate. On that restricted alphabet use the score difference between including and excluding the candidate. With no candidates the result is alphabet length to the nth power times the empty-pattern score, including 0^0=1. weighted retains multiplicity in the sampled alphabet under restriction. Thus the score identity even covers incompatible counts among candidates.

equal gives unconditional equality of run with slow. runLaw equates those procedures with the M187 solver for g nonnegative and common report multiplicities. countedRun applies this algorithm at failure 1/3 to the scaled marginal with anonymous word and count. indexedRun equates the indexed version with Tables.indexed. Both handle overlapping quarter bands, even repeated targets. With different lengths the scaled units can differ. These results give no efficiency bound. The table set can be doubly exponential in the number of candidates and integer elimination is costly. The algorithm avoids explicit enumeration of ordered samples in scoring.

The shared Sol challenge suggested propagating masses over intersections. The implementation instead recurses on differences of scores. Independent review checked the distinction between unconditional scoring and conditional sufficiency. tally_control.py verified 120 explicit counts including unequal multiplicities, three decisions through 1000 draws and 81 touching-interval tables. No native Vepo estimator claim.

## Workflow recovery

The first attempted save used test stems without .py and left the edit process an empty batch. Vepo rejected it. Sync and log showed no new revision. RECOVERY.md records the small reproduction. Full paths and a nonempty unique staged batch passed before guarded retry. All five controls and the clean audit use the resulting revision.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3584 from 6f2ebf449e449f090b2612026e3a50f8596b1295a6dc7216311dfc45bfe11742 to 8fbacee05a36077bda19de246c3d358a31a419312e5c2023efa6a16fa20b261f. Sync and all 1387 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,189 modules and 4,863 named theorems. Overlapping counts propext 4630, Classical.choice 4222 and Quot.sound 4411. 228 axiom-free. Five controls passed in shared logs. The one rejected empty edit before this revision is documented in 20261220-intersections/RECOVERY.md.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-intersections/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/tally_control.py
    CHECK_CHANGED_FILES="$(vepo ls 8fbacee05a36077bda19de246c3d358a31a419312e5c2023efa6a16fa20b261f research/lean)" vepo check

Next characterize the exact factorization hypothesis.
