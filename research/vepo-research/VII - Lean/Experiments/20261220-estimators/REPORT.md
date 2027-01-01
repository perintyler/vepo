# A decision procedure for arbitrary finite candidates

20 December 2026 UTC. Round 16 Foundations SHA-256 552c1b2a0b794b2d839af7e0ce43fc42b2931e5555c1b725e524a4a128f5ffe1, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02.

Foundations ends with the cost of estimating D_(b+1)−D_b, where D_b is expected distinct output count in b independent uniform draws of balanced history positions with replacement. Compare [Mossel and Ohannessian, Definition 5 and Lemma 8](https://arxiv.org/pdf/1503.03613#page=5) on coupling distributions for relative estimation of random missing mass. The present target is deterministic expected missing mass at a specified horizon. The estimator can see exact multiplicities and occurrence identities. We use the released report's common transcript idea. No general priority or implementation claim. Costs unknown.

Compare [Asadi Kangarshahi and Guillén i Fàbregas (2023), Minimum probability of error of list M-ary hypothesis testing, §3](https://doi.org/10.1093/imaiai/iaad001) for average error when a response can select several hypotheses. Here the guarantee must hold on every candidate and the prior is not fixed. Acceptance is determined by the output. A list of hypotheses that accept an output need not range over all subsets.

## Machine checked

Occupancy.Marginal.Stop.Many.Tables. In the fixed ordered sample problem, reports can have arbitrary overlaps and repeated values with different multiplicities. Choose a finite known candidate list. Each candidate specifies a population of reports and a target. One estimator works on n independent draws with replacement and an independent nonempty uniformly sampled list of seed entries chosen by the estimator. It sees only the reports and the seed. It must achieve failure ≤f/g per candidate for inclusive quarter relative error, with f≥0, g>0 for the probability interpretation.

checkLaw proves equivalence to an executable decision. Enumerate deterministic tables over the union of all observed draw sequences, deleting duplicate keys but retaining frequencies in the constraints. It suffices to allow zero and the lower endpoint 3t/4 of every target t. For any answer accepted somewhere, the greatest lower endpoint of the accepting intervals preserves all of those acceptances. It can add new ones. The test handles zero targets. Every table has a default answer off the finite domain. Seed entries are columns of a mixture. M186 supplies the integer alternative, compare [von Stengel, Zero-Sum Games and Linear Programming Duality, §4, Ville’s theorem (21)](https://arxiv.org/pdf/2205.11196#page=9).

criterion also characterizes acceptance by every multiset of candidate indices having a deterministic response table with nonnegative total payoff. Payoff is f times the number of ordered occurrence tuples minus g times the number on which the answer fails. For unequal population sizes the prior weights are on counts. To encode normalized rational probability weights one must divide by each positive volume before clearing denominators. Zero-volume rows impose no constraint. With zero draws there is one empty observation sequence. Tables.minimax handles other acceptance predicates under a supplied finite list preserving all old acceptances.

indexedLaw and rawLaw specialize to the scaled marginal gain at any b, with occurrence position and multiplicity, or word alone, and failure 1/3. Equal population sizes give a common conversion back to marginal units. If sizes differ the theorem as stated estimates the scaled numbers. No bound for unknown infinite candidate families, a prescribed number of seed entries, adaptive policies or efficient execution. The table set and elimination system can grow rapidly.

Sol challenged the endpoint reduction, prior interpretation and seed granularity. Fresh type audit confirmed the finite domain, count-scale caveat and degenerate volumes. estimator_control.py checked 13 cases with six positive and seven negative decisions including asymmetric raw sampling, indexed sampling, zero draws, inclusion at a touching endpoint, and three-way guessing. These tests exercise Lean's decision procedure. No native Vepo solver was assumed.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3569 from 1a2099dfa6a21c751aea72e6484565b29fc40773fc9f949153a1c98211836b2c to 12a3b8861c2fad5dbadc09a28e9ae8b2b43d28398aa08e3622041168a994aac0. Sync and all 1334 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,145 modules and 4,749 named theorems. Overlapping counts propext 4517, Classical.choice 4121, Quot.sound 4302. 227 axiom-free. Four controls passed in shared logs.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-estimators/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/estimator_control.py
    CHECK_CHANGED_FILES="$(vepo ls 12a3b8861c2fad5dbadc09a28e9ae8b2b43d28398aa08e3622041168a994aac0 research/lean)" vepo check

Next avoid table enumeration with an allocation criterion for indexed reports.
