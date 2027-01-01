# Expected cost with no prescribed deadline

20 December 2026 UTC. Round 16 Foundations SHA-256 552c1b2a0b794b2d839af7e0ce43fc42b2931e5555c1b725e524a4a128f5ffe1, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02.

Foundations ends with the cost of estimating D_(b+1)−D_b, where D_b is expected distinct output count in b independent uniform draws of balanced history positions with replacement. Compare [Mossel and Ohannessian, Definition 5 and Lemma 8](https://arxiv.org/pdf/1503.03613#page=5) on coupling distributions for relative estimation of random missing mass. The present target is deterministic expected missing mass at a specified horizon. The estimator can see exact multiplicities and occurrence identities. We use the released report's common transcript idea. No general priority or implementation claim. Costs unknown.

Compare [Kaufmann, Cappé and Garivier (2016), Lemma 1](https://www.jmlr.org/papers/volume17/kaufman16a/kaufman16a.pdf#page=7) on sample lower bounds via a stopped likelihood ratio under mutual absolute continuity, and [Wald and Wolfowitz (1948), §§1–2](https://www.barkerstats.com/PDFs/COVID/%24AllfilesMax/perm_Wald_SPRT_Optimality.pdf#page=1) on optimizing expected draws in sequential tests of simple hypotheses. The present proof counts finite words over report positions. It allows revealing events of positive probability on one side only. There is no use of absolute continuity or a general optimal stopping theorem.

## Machine checked

In Occupancy.Marginal.Stop, eventual requires for every positive integer j that all sufficiently large finite horizons deliver a correct answer with probability at least (2j−1)/(3j). One policy and one independent nonempty finite uniform seed list are used throughout. within bounds unconditional expected draws through every finite horizon by a rational r/d with d>0. No almost sure termination assumption. Nonreturn receives no success. Draws on unsuccessful paths count. These are finite inequalities throughout, avoiding any exchange of limits.

eitherSide applies to disjoint acceptance sets and T>0 observations per population with a common list of T−u reports. If both eventual success requirements hold, any such budget on either side satisfies Td≤3ur. uncapped applies M178 at a common large horizon with j=2Td+1, using integrality to rule out any strict violation. Thus adaptivity cannot avoid the required expected work on either side.

sequential uses M177 at T≥64, w_i=(T−i)^b and w_1≥64w_2. There are two length-filtered binary menus with the same T histories, word support, collision and attained maximum multiplicity four. At inclusive 1/4 relative accuracy for the marginal scaled by T^(b+1), eventual success on both forces Ld≤240r for a nonnegative budget r/d on either, with L=min(T,floor(w_1/w_4)). A sample gives word, zero-based occurrence position in the filtered enumeration, and multiplicity. The estimator can depend on the pair and common information. This is a sample-only statement.

adaptiveUpper works at all b on every list with T≥64 and multiplicities at most four. transfer embeds the fixed estimator by reversing stored histories at the deadline, proving both finite success for all horizons at least the sample count and bounded work at all horizons. Policy budget 48L, singleton seed. Together with the M177 early bound on L these give the same worst-case order for expected draws plus one as for fixed draws. No bit or runtime bound.

Sol challenged consistency across deadlines. A fresh type review confirmed the finite-seed scope, either-side lower and late condition. random_cost_control.py checked 42 fixed and unresolved cases and four actual Lean policy outputs. A first test expected a flat triple where Lean printed a pair containing a pair. Corrected that comparison before saving and replayed all cases. No Vepo implementation conclusion.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3558 from 96656e650e2a9d4867cc82f577d8a6c166bb221ef1f32f4f475c04cf1ba9d183 to 57355a0399197cac1928f2559ff1577c563376b4aba1b62e8b4b8aa458797faf. Sync and all 1279 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,098 modules and 4,640 named theorems. Overlapping counts propext 4410, Classical.choice 4018, Quot.sound 4197. 225 axiom-free. Both controls passed in shared logs.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-randomcost/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/random_cost_control.py
    CHECK_CHANGED_FILES="$(vepo ls 57355a0399197cac1928f2559ff1577c563376b4aba1b62e8b4b8aa458797faf research/lean)" vepo check

Next test sharpness when the two candidates are known.
