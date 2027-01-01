# Exact expected cost for two distinguishable populations

20 December 2026 UTC. Round 16 Foundations SHA-256 552c1b2a0b794b2d839af7e0ce43fc42b2931e5555c1b725e524a4a128f5ffe1, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02.

Foundations ends with the cost of estimating D_(b+1)−D_b, where D_b is expected distinct output count in b independent uniform draws of balanced history positions with replacement. Compare [Mossel and Ohannessian, Definition 5 and Lemma 8](https://arxiv.org/pdf/1503.03613#page=5) on coupling distributions for relative estimation of random missing mass. The present target is deterministic expected missing mass at a specified horizon. The estimator can see exact multiplicities and occurrence identities. We use the released report's common transcript idea. No general priority or implementation claim. Costs unknown.

Compare [Kaufmann, Cappé and Garivier (2016), Lemma 1](https://www.jmlr.org/papers/volume17/kaufman16a/kaufman16a.pdf#page=7) on sample lower bounds via a stopped likelihood ratio under mutual absolute continuity, and [Wald and Wolfowitz (1948), §§1–2](https://www.barkerstats.com/PDFs/COVID/%24AllfilesMax/perm_Wald_SPRT_Optimality.pdf#page=1) on optimizing expected draws in sequential tests of simple hypotheses. The present proof counts finite words over report positions. It allows revealing events of positive probability on one side only. There is no use of absolute continuity or a general optimal stopping theorem.

## Machine checked

Occupancy.Marginal.Stop.Sharp.sharp. A common list of s reports, then equal-size private lists of u reports each. In each population independently draw reports uniformly with replacement from the T=s+u positions, T>0. There is a single tag function that recognizes common reports and returns a known valid answer for the appropriate population on private reports. Acceptance predicates are disjoint. The estimator knows the two candidates. Thus the three supports are disjoint, with repeats allowed within a part.

In the M179 finite-cutoff formulation with eventual success at least 2/3, an expected budget r/d on each population is feasible iff Td≤3ur, for integer r and positive integer d. When u=0 this is impossible. Otherwise the minimum cost is exactly T/(3u). This is a sharp certificate for this simple testing problem. No universal estimator over a larger class is implied.

M179 gives the lower bound even when only one side's budget is imposed. For the upper, mix two immediate guesses with one policy that waits for a private report, using three equiprobable seed entries. If q=s/T then at cutoff n, success is (2−q^n)/3 and expected cost is T(1−q^n)/(3u) by seekHits and seekCost for u>0. cutoff proves the required tail inequality by an integer version of Bernoulli's inequality. Success can approach 2/3 without reaching it at any finite time. The theorem permits a freely chosen finite uniform seed and zero draws. If u=T the optimum mean is 1/3, impossible without early guesses and unattainable by a deterministic policy that must either guess initially or always draw.

Sol independently derived the three-way rule and highlighted seed granularity. A fresh type review confirmed the support, zero-tail and supremum qualifications. sharp_stop_control.py checked 240 mixtures on 191508 seeded transcripts including unresolved runs, and compared Lean work totals. No native implementation test applies to this oracle.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3563 from 57355a0399197cac1928f2559ff1577c563376b4aba1b62e8b4b8aa458797faf to 1a2099dfa6a21c751aea72e6484565b29fc40773fc9f949153a1c98211836b2c. Sync and all 1307 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,122 modules and 4,692 named theorems. Overlapping counts propext 4462, Classical.choice 4070, Quot.sound 4249. 225 axiom-free. Four controls passed in shared logs.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-sharpstop/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/sharp_stop_control.py
    CHECK_CHANGED_FILES="$(vepo ls 1a2099dfa6a21c751aea72e6484565b29fc40773fc9f949153a1c98211836b2c research/lean)" vepo check

Next solve the two-candidate problem from observed report overlap.
