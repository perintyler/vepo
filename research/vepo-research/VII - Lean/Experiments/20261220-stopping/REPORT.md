# Charging draws to distinguish two populations

20 December 2026 UTC. Round 16 Foundations SHA-256 552c1b2a0b794b2d839af7e0ce43fc42b2931e5555c1b725e524a4a128f5ffe1, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02.

Foundations ends with the cost of estimating D_(b+1)−D_b, where D_b is expected distinct output count in b independent uniform draws of balanced history positions with replacement. Compare [Mossel and Ohannessian, Definition 5 and Lemma 8](https://arxiv.org/pdf/1503.03613#page=5) on coupling distributions for relative estimation of random missing mass. The present target is deterministic expected missing mass at a specified horizon. The estimator can see exact multiplicities and occurrence identities. We use the released report's common transcript idea. No general priority or implementation claim. Costs unknown.

Compare [Kaufmann, Cappé and Garivier (2016), Lemma 1](https://www.jmlr.org/papers/volume17/kaufman16a/kaufman16a.pdf#page=7) on sample lower bounds via a stopped likelihood ratio under mutual absolute continuity, and [Wald and Wolfowitz (1948), §§1–2](https://www.barkerstats.com/PDFs/COVID/%24AllfilesMax/perm_Wald_SPRT_Optimality.pdf#page=1) on optimizing expected draws in sequential tests of simple hypotheses. The present proof counts finite words over report positions. It allows revealing events of positive probability on one side only. There is no use of absolute continuity or a general optimal stopping theorem.

## Machine checked

Occupancy.Marginal.Stop.twoSides. Suppose two populations of T>0 positions share a list of T−u identical reports. They may differ on the u remaining positions, whose reports need not be distinct or perfectly discriminating. The common list describes a partition of positions, without any assumption that it occurs first in a draw sequence. Draw with replacement and choose a seed independently and uniformly from the same nonempty finite list, allowing repeats. At every decision the same function on the seed and report history, newest first, either asks for another draw or returns an answer. At the horizon H it can still return. An unanswered request there counts as no success. Draws on failed paths count.

For disjoint acceptance predicates let p and q be the unconditional probabilities of delivering an accepted answer on the respective populations by H. Let A and B count expected draws through H. Then T(p+q−1) ≤ u min(A,B). Thus if p and q are at least 2/3, each side separately needs T/(3u) expected draws for u>0. If u=0 this success is impossible. No assumption of a positive minimum number of draws.

run, delivered and cost implement the finite decision process. finite proves the count inequality by induction on the remaining horizon at an arbitrary history. At a return the two success indicators sum to at most one. At a request charge the private outcomes to this draw and recurse on shared outcomes, retaining the unconditional work. horizon sums over seed entries. The formal inequality also holds for zero mass or empty seed lists, where normalization would be invalid.

Sol challenged stopping and saturation and a fresh type review checked conditioning and truncation. stopping_control.py checked 82944 weighted depth-two trees including 3264 positive equalities and Lean costs for a first-revealing-report example. No run used Vepo as a sampling oracle. No infinite probability space in the proof.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3558 from 96656e650e2a9d4867cc82f577d8a6c166bb221ef1f32f4f475c04cf1ba9d183 to 57355a0399197cac1928f2559ff1577c563376b4aba1b62e8b4b8aa458797faf. Sync and all 1279 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,098 modules and 4,640 named theorems. Overlapping counts propext 4410, Classical.choice 4018, Quot.sound 4197. 225 axiom-free. Both controls passed in shared logs.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-stopping/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/stopping_control.py
    CHECK_CHANGED_FILES="$(vepo ls 57355a0399197cac1928f2559ff1577c563376b4aba1b62e8b4b8aa458797faf research/lean)" vepo check

Next remove the prescribed deadline.
