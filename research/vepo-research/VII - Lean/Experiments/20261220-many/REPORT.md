# When one estimator must serve several populations

20 December 2026 UTC. Round 16 Foundations SHA-256 552c1b2a0b794b2d839af7e0ce43fc42b2931e5555c1b725e524a4a128f5ffe1, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02.

Foundations ends with the cost of estimating D_(b+1)−D_b, where D_b is expected distinct output count in b independent uniform draws of balanced history positions with replacement. Compare [Mossel and Ohannessian, Definition 5 and Lemma 8](https://arxiv.org/pdf/1503.03613#page=5) on coupling distributions for relative estimation of random missing mass. The present target is deterministic expected missing mass at a specified horizon. The estimator can see exact multiplicities and occurrence identities. We use the released report's common transcript idea. No general priority or implementation claim. Costs unknown.

Compare [Asadi Kangarshahi and Guillén i Fàbregas (2023), Minimum probability of error of list M-ary hypothesis testing, §3](https://doi.org/10.1093/imaiai/iaad001) for average error when a response can select several hypotheses. Here the guarantee must hold on every candidate and the prior is not fixed. Acceptance is determined by the output. A list of hypotheses that accept an output need not range over all subsets.

## Machine checked

Occupancy.Marginal.Stop.Many.exact. Take a nonempty list of K distinct indices, each with T>0 equally likely reports counting multiplicities. Draw n times independently with replacement. Use any common estimator with a freely chosen independent nonempty uniform finite seed list. Each candidate has a known accepted answer and no answer can serve two candidates. Suppose the observation lists are permutations of a single common list of size s followed by private lists. A single tag must recognize common values and return one correct answer per candidate on all its private values.

Then failure ≤f/g per candidate, g>0, is attainable iff

    g(K−1)s^n ≤ K f T^n.

This includes n=0 and K=1. The integer count version does not require positivity of T or f. Zero volume cannot support a probability interpretation. charge sums failures on common words. There at least K−1 candidates reject any answer. guessEach picks a uniform fallback from one answer per candidate. A private observation suffices to answer directly. The law covers subfamilies by varying the list.

More generally necessary needs neither disjointness nor the tag. Replace K−1 by a lower bound c on the number of rejections of every output over the listed indices. For sufficiency law also assumes reveals and an evenGuess list whose uniform error is at most c/K on every candidate. Lack of balanced guesses or ambiguity among purported private outcomes may obstruct equality.

Sol identified the subset and weighted-prior tests, motivating M186–187. Independent type audit confirmed the fixed-n scope, repeats and tag hypotheses. many_cost_control.py checked 1200 finite cases with list-valued guesses and 42750 weighted checks, plus Lean fallback outputs. No runtime, Vepo sampling or adaptive-policy claim.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3569 from 1a2099dfa6a21c751aea72e6484565b29fc40773fc9f949153a1c98211836b2c to 12a3b8861c2fad5dbadc09a28e9ae8b2b43d28398aa08e3622041168a994aac0. Sync and all 1334 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,145 modules and 4,749 named theorems. Overlapping counts propext 4517, Classical.choice 4121, Quot.sound 4302. 227 axiom-free. Four controls passed in shared logs.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-many/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/many_cost_control.py
    CHECK_CHANGED_FILES="$(vepo ls 12a3b8861c2fad5dbadc09a28e9ae8b2b43d28398aa08e3622041168a994aac0 research/lean)" vepo check

Next construct a three-menu separation.
