# Exact fixed-sample cost for two candidates

20 December 2026 UTC. Round 16 Foundations SHA-256 552c1b2a0b794b2d839af7e0ce43fc42b2931e5555c1b725e524a4a128f5ffe1, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02.

Foundations ends with the cost of estimating D_(b+1)−D_b, where D_b is expected distinct output count in b independent uniform draws of balanced history positions with replacement. Compare [Mossel and Ohannessian, Definition 5 and Lemma 8](https://arxiv.org/pdf/1503.03613#page=5) on coupling distributions for relative estimation of random missing mass. The present target is deterministic expected missing mass at a specified horizon. The estimator can see exact multiplicities and occurrence identities. We use the released report's common transcript idea. No general priority or implementation claim. Costs unknown.

Compare [Kaufmann, Cappé and Garivier (2016), Lemma 1](https://www.jmlr.org/papers/volume17/kaufman16a/kaufman16a.pdf#page=7) on sample lower bounds via a stopped likelihood ratio under mutual absolute continuity, and [Wald and Wolfowitz (1948), §§1–2](https://www.barkerstats.com/PDFs/COVID/%24AllfilesMax/perm_Wald_SPRT_Optimality.pdf#page=1) on optimizing expected draws in sequential tests of simple hypotheses. The present proof counts finite words over report positions. It allows revealing events of positive probability on one side only. There is no use of absolute continuity or a general optimal stopping theorem.

## Machine checked

Occupancy.Marginal.Stop.Sharp.fixedDecision. Two known populations of the same positive size T. Every report shared across the two has equal multiplicity. Denote the shared count, with multiplicities, by s. Each side has at least one accepted output. A common estimator using n iid reports and an independent nonempty uniform finite seed list chosen by the estimator can attain per-side failure ≤f/g, f≥0 and g>0 integers, iff either one output satisfies both sides or

    g s^n ≤ 2 f T^n.

Use the first distinguishing report if present. Otherwise a fair guess between two valid outputs succeeds on half the common event in each population. failFair counts failures. The matching lower uses coupling from M173. At zero draws the zeroth powers are both one. Zero overlap identifies the candidate in one draw, and total overlap prevents error below half for disjoint targets. The count identities also cover T=0, where normalization at positive n is meaningless.

fixedIndexed and fixedCounted use the original succeeds predicate at failure 1/3 for marginal scores at arbitrary b, with and without zero-based indices. Both include exact multiplicity. The candidate pair can be built into the procedure. No claim that all pairs can use the same estimator.

Sol supplied the fair fallback and sharp threshold as part of the joint M181–182 challenge, also observing that a finite cap may suffice for the expected optimum. A separate type review checked boundary cases including zero volume. pair_fixed_control.py compared 127672 seeded samples, two equality cases, and Lean fallback behavior. No cost for computing an individual report is included.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3563 from 57355a0399197cac1928f2559ff1577c563376b4aba1b62e8b4b8aa458797faf to 1a2099dfa6a21c751aea72e6484565b29fc40773fc9f949153a1c98211836b2c. Sync and all 1307 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,122 modules and 4,692 named theorems. Overlapping counts propext 4462, Classical.choice 4070, Quot.sound 4249. 225 axiom-free. Four controls passed in shared logs.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-pairfixed/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/pair_fixed_control.py
    CHECK_CHANGED_FILES="$(vepo ls 1a2099dfa6a21c751aea72e6484565b29fc40773fc9f949153a1c98211836b2c research/lean)" vepo check

Next combine a deadline and an expected budget.
