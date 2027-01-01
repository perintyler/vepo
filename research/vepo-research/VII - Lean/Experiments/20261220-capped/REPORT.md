# A hard deadline and a mean budget together

20 December 2026 UTC. Round 16 Foundations SHA-256 552c1b2a0b794b2d839af7e0ce43fc42b2931e5555c1b725e524a4a128f5ffe1, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02.

Foundations ends with the cost of estimating D_(b+1)−D_b, where D_b is expected distinct output count in b independent uniform draws of balanced history positions with replacement. Compare [Mossel and Ohannessian, Definition 5 and Lemma 8](https://arxiv.org/pdf/1503.03613#page=5) on coupling distributions for relative estimation of random missing mass. The present target is deterministic expected missing mass at a specified horizon. The estimator can see exact multiplicities and occurrence identities. We use the released report's common transcript idea. No general priority or implementation claim. Costs unknown.

Compare [Kaufmann, Cappé and Garivier (2016), Lemma 1](https://www.jmlr.org/papers/volume17/kaufman16a/kaufman16a.pdf#page=7) on sample lower bounds via a stopped likelihood ratio under mutual absolute continuity, and [Wald and Wolfowitz (1948), §§1–2](https://www.barkerstats.com/PDFs/COVID/%24AllfilesMax/perm_Wald_SPRT_Optimality.pdf#page=1) on optimizing expected draws in sequential tests of simple hypotheses. The present proof counts finite words over report positions. It allows revealing events of positive probability on one side only. There is no use of absolute continuity or a general optimal stopping theorem.

## Machine checked

Occupancy.Marginal.Stop.Sharp.Cap.criterion. For two known populations of equal T>0, shared reports with equal multiplicities, s shared positions and u=T−s, require at least one acceptable output per side. Use one policy for both, with a freely chosen independent nonempty finite uniform seed. A deadline n, per-side failure at most δ=f/g with 0≤2f<g and per-side mean draws at most C=r/d for r≥0,d>0 are feasible together iff there is a jointly accepted output, or both

    g s^n ≤ 2 f T^n
    d(g−2f) T ≤ g u r.

An answer immediately after the last draw counts. Exhaustion without an answer is failure. Failure-path work counts and unused suffixes contribute nothing. This is a single prescribed deadline. No seed-length, bit complexity or tail guarantee beyond n.

Necessity combines the common event with the horizon work bound from M178. For sufficiency use 2f T^n−g s^n pairs of immediate guesses and (g−2f)T^n pairs of capped searches, one fallback guess per side in each pair. Each search stops at the first identifying report or answers at exhaustion. blockCount gives per-side error δ and expected work (1−2δ)T/u on the disjoint branch. The construction works at the smallest feasible n. At T=u, δ=1/3, one draw is a sufficient cap, though the mean can be one third.

coincide identifies this feasibility at δ=1/3 with the conjunction of M182 fixed n feasibility and M181 uncapped expected feasibility. The two separate witnesses may differ. marginalCap specializes general confidence to indexed reports and the scaled marginal, at inclusive relative error 1/4. No family-wide policy is implied.

Sol first used the one-side failure allowance in place of the sum, then corrected the threshold to 2/3 for the probability of a blind guess at failure 1/3. The Lean proof uses both side bounds. Fresh type audit confirmed the quantifiers. cap_joint_control.py checked 482 feasible side cases and 239 insufficient caps, including 28 zero-blind-weight configurations among feasible parameters and 168208 transcripts. It exercised Lean deadline fallback and work. No Rust sampler claim.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3563 from 57355a0399197cac1928f2559ff1577c563376b4aba1b62e8b4b8aa458797faf to 1a2099dfa6a21c751aea72e6484565b29fc40773fc9f949153a1c98211836b2c. Sync and all 1307 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,122 modules and 4,692 named theorems. Overlapping counts propext 4462, Classical.choice 4070, Quot.sound 4249. 225 axiom-free. Four controls passed in shared logs.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-capped/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/cap_joint_control.py
    CHECK_CHANGED_FILES="$(vepo ls 1a2099dfa6a21c751aea72e6484565b29fc40773fc9f949153a1c98211836b2c research/lean)" vepo check

Next challenge the extrapolation from pairs to several populations.
