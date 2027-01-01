# Indexed samples admit three seed entries, counted samples can fail

20 December 2026 UTC. Round 16 Foundations SHA-256 552c1b2a0b794b2d839af7e0ce43fc42b2931e5555c1b725e524a4a128f5ffe1, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02.

Foundations ends with the cost of estimating D_(b+1)−D_b, where D_b is expected distinct output count in b independent uniform draws of balanced history positions with replacement. Compare [Mossel and Ohannessian, Definition 5 and Lemma 8](https://arxiv.org/pdf/1503.03613#page=5) on coupling distributions for relative estimation of random missing mass. The present target is deterministic expected missing mass at a specified horizon. The estimator can see exact multiplicities and occurrence identities. We use the released report's common transcript idea. No general priority or implementation claim. Costs unknown.

Compare [Asadi Kangarshahi and Guillén i Fàbregas (2023), Minimum probability of error of list M-ary hypothesis testing, §3](https://doi.org/10.1093/imaiai/iaad001) for average error when a response can select several hypotheses. Here the guarantee must hold on every candidate and the prior is not fixed. Acceptance is determined by the output. A list of hypotheses that accept an output need not range over all subsets.

The allocation method is a version of [Hall, On Representatives of Subsets (1935), Theorem 1](https://deltadbu.github.io/UCAS_algorithm_course/Lectures/Hall1935.pdf#page=2). Hall's unit-demand representatives can also handle positive integer demands by cloning. Here we use a direct proof and study how reports, seeds and candidate overlap constrain demands.

## Machine checked

Occupancy.Hall.Seed.law. For distinct candidates with disjoint inclusive quarter-error intervals around gain, the M187 Boolean solver Tables.indexed returns true exactly when every subset has union size at least two thirds of the sum of its ordered sample counts. Equivalently, exactly three uniform seed positions suffice. Each candidate supplies a list of words. Each report gives the word, zero-based occurrence position and multiplicity, and the estimator sees n independent reports with replacement. Every ordered index tuple produces a different transcript within that candidate. The theorem uses the integer-scaled marginal gain at b, where equal population lengths give a common conversion. Empty sample spaces at positive n have zero constraint weight. Zero draws produce one empty transcript.

twoSeeds and noThree refute dropping positions. At b=3, lists [0,0,0,1,1] and [0,0,0,2,3] have scaled targets 78 and 152. With one draw, either a raw word or a word with multiplicity, two uniform seed entries allow success 7/10 on each by fair guessing on the common zero. Three entries including possible repeats allow at most five failures in fifteen per candidate. Thus at most one seed position can fail on zero per candidate. Disjoint answers require at least three combined failures there. This is a limitation of prescribed granularity. The same logic applies with the repeated (0,3) report. Position information lets a policy distinguish occurrence tuples.

The Sol challenge shared with M189 suggested a five-position example whose histograms actually agreed. Its coordinate count was incorrect. The dated plan records the replacement. A fresh type review checked the final scopes. After correcting draft harness quoting, indexed_seed_control.py confirmed no, yes, no, yes at lengths one to four for binary decisions on the shared report and verified indexed feasibility. No claim about a native sampling implementation.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3577 from 12a3b8861c2fad5dbadc09a28e9ae8b2b43d28398aa08e3622041168a994aac0 to 6f2ebf449e449f090b2612026e3a50f8596b1295a6dc7216311dfc45bfe11742. Sync and all 1360 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,167 modules and 4,808 named theorems. Overlapping counts propext 4575, Classical.choice 4173 and Quot.sound 4359. 228 axiom-free. Four controls passed in shared logs.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-indexed/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/indexed_seed_control.py
    CHECK_CHANGED_FILES="$(vepo ls 6f2ebf449e449f090b2612026e3a50f8596b1295a6dc7216311dfc45bfe11742 research/lean)" vepo check

Next avoid enumeration of all n-draw transcripts.
