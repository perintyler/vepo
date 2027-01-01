# Integral allocation with arbitrary compatibility

20 December 2026 UTC. Round 16 Foundations SHA-256 552c1b2a0b794b2d839af7e0ce43fc42b2931e5555c1b725e524a4a128f5ffe1, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02.

Foundations ends with the cost of estimating D_(b+1)−D_b, where D_b is expected distinct output count in b independent uniform draws of balanced history positions with replacement. Compare [Mossel and Ohannessian, Definition 5 and Lemma 8](https://arxiv.org/pdf/1503.03613#page=5) on coupling distributions for relative estimation of random missing mass. The present target is deterministic expected missing mass at a specified horizon. The estimator can see exact multiplicities and occurrence identities. We use the released report's common transcript idea. No general priority or implementation claim. Costs unknown.

Compare [Asadi Kangarshahi and Guillén i Fàbregas (2023), Minimum probability of error of list M-ary hypothesis testing, §3](https://doi.org/10.1093/imaiai/iaad001) for average error when a response can select several hypotheses. Here the guarantee must hold on every candidate and the prior is not fixed. Acceptance is determined by the output. A list of hypotheses that accept an output need not range over all subsets.

The allocation method is a version of [Hall, On Representatives of Subsets (1935), Theorem 1](https://deltadbu.github.io/UCAS_algorithm_course/Lectures/Hall1935.pdf#page=2). Hall's unit-demand representatives can also handle positive integer demands by cloning. Here we use a direct proof and study how reports, seeds and candidate overlap constrain demands.

## Machine checked

Occupancy.Hall.hall proves that distinct demands is and distinct resources xs admit an allocation iff every subset of demands needs at most the number of resources touching it. Each demand i has an integer lower bound need i. A resource x touches i when R i x. served allows at most one choice per resource. Incompatible, unlisted and absent choices give no credit. Additional service is allowed. Nonpositive demands are automatically satisfied. A single shared resource cannot meet two unit demands even though both singleton tests pass.

necessary needs only uniqueness on the demand side. For sufficiency, remove one resource. If all inequalities still hold, recurse. Otherwise each deficient subset is short by exactly one. By submodularity of supply and modularity of demand, intersections of deficient subsets are deficient. The finite core argument finds a compatible demand in all deficient subsets. Decrement it, recurse and assign the removed resource there. The picking function is on resource values. Two occurrences of the same value cannot be independently assigned. testLaw verifies the Boolean subset checker for decidable edges under both distinctness assumptions.

Sol independently suggested induction on positive need. Fresh type review noted uniqueness and scope of the choice function. The later power-test review also covered the checker. hall_resource_control.py compared 1600 small problems against explicit assignments, including 724 feasible ones. No runtime, witness extraction or native Vepo allocation claim.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3577 from 12a3b8861c2fad5dbadc09a28e9ae8b2b43d28398aa08e3622041168a994aac0 to 6f2ebf449e449f090b2612026e3a50f8596b1295a6dc7216311dfc45bfe11742. Sync and all 1360 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,167 modules and 4,808 named theorems. Overlapping counts propext 4575, Classical.choice 4173 and Quot.sound 4359. 228 axiom-free. Four controls passed in shared logs.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-hall/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/hall_resource_control.py
    CHECK_CHANGED_FILES="$(vepo ls 6f2ebf449e449f090b2612026e3a50f8596b1295a6dc7216311dfc45bfe11742 research/lean)" vepo check

Next apply to estimating from distinct reports.
