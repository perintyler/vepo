# A one-draw test that fails on the third population

20 December 2026 UTC. Round 16 Foundations SHA-256 552c1b2a0b794b2d839af7e0ce43fc42b2931e5555c1b725e524a4a128f5ffe1, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02.

Foundations ends with the cost of estimating D_(b+1)−D_b, where D_b is expected distinct output count in b independent uniform draws of balanced history positions with replacement. Compare [Mossel and Ohannessian, Definition 5 and Lemma 8](https://arxiv.org/pdf/1503.03613#page=5) on coupling distributions for relative estimation of random missing mass. The present target is deterministic expected missing mass at a specified horizon. The estimator can see exact multiplicities and occurrence identities. We use the released report's common transcript idea. No general priority or implementation claim. Costs unknown.

Compare [Asadi Kangarshahi and Guillén i Fàbregas (2023), Minimum probability of error of list M-ary hypothesis testing, §3](https://doi.org/10.1093/imaiai/iaad001) for average error when a response can select several hypotheses. Here the guarantee must hold on every candidate and the prior is not fixed. Acceptance is determined by the output. A list of hypotheses that accept an output need not range over all subsets.

## Machine checked

Occupancy.Marginal.Stop.Many.Triple. In the released balanced menu model each of 60 sites can emit a 79-bit long alternative or one false bit. Exactly length 138 is retained, forcing one long choice. Three explicit populations share total count 60, support of 18 words, attained cap four and two-draw occupancy, hence collision. control gives squared count sum 216 in the numeric encoding. binary and publicStats prove the shared binary-menu facts. A draw reports word, its zero-based position in the filtered list and multiplicity.

The targets are the three expected marginals at b=240 scaled by 60^241. gaps verifies pairwise strict separation of their inclusive quarter-error intervals. For every nonempty duplicate-free subfamily of size K, family proves success ≥2/3 on every member with n independent draws and an independent finite uniform seed iff

    3(K−1) 40^n ≤ K 60^n.

separation gives one draw for each known pair, impossibility of one draw over the triple and feasibility with two. A pair-specific policy may use the identity of the pair. A single policy receives no candidate identifier. The three-way success values under the fair fallback are 5/9 for one draw and 19/27 for two. These follow from failure (2/3)(40/60)^n. A reviewer computed the latter success incorrectly as 23/27. Direct counts and the inequality give 19/27.

Ten shared quadruples provide the first 40 positions. The final 20 positions combine two blocks of counts (2,2,2,4) or (1,3,3,3), using zero, one and two blocks of the second kind. The middle case reverses its tail. Multiplicity parity distinguishes the outer cases. A label from the opposite block relative to the position identifies the middle one. readable checks this on all private records. transport proves both directions under injective relabeling. The proof uses the balanced enumeration theorem, avoiding expansion of 2^60 total histories. Sol proposed a smaller, partially overlapping construction. We retained this one to test the exact law for all subfamilies. An initial b=600 draft crossed Lean's default exponent threshold. The earlier b=240 witness passed unchanged compiler settings. A fresh Sol audit confirmed quantifiers and the sample threshold.

## Implementation tested

triple_menu_control.py reads Lean's 180 long alternatives, expands the balanced singleton choices independently and checks all one- and two-draw distributions for the first pair and triple. It stores all 180 words as separate lines in one disposable Vepo file. Content reads by saved ID and grep of all 18 words matched the positions, multiplicities and exact text. An absent pattern returned no matches. The saved fixture revision and Git base are in controls.log. A draft needed an explicit Boolean type in the Lean printer and normalization of indentation before the grep path. These were fixed before saving. No normalization of word contents. This confirms literal read and search behavior for the fixture. There is no native implementation claim for the probabilistic oracle.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3569 from 1a2099dfa6a21c751aea72e6484565b29fc40773fc9f949153a1c98211836b2c to 12a3b8861c2fad5dbadc09a28e9ae8b2b43d28398aa08e3622041168a994aac0. Sync and all 1334 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,145 modules and 4,749 named theorems. Overlapping counts propext 4517, Classical.choice 4121, Quot.sound 4302. 227 axiom-free. Four controls passed in shared logs.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-triple/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/triple_menu_control.py
    CHECK_CHANGED_FILES="$(vepo ls 12a3b8861c2fad5dbadc09a28e9ae8b2b43d28398aa08e3622041168a994aac0 research/lean)" vepo check

Next seek a general fixed-sample decision theorem.
