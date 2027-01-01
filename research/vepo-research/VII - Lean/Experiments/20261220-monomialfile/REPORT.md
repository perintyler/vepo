# 248. A single file that rewards conjunctions

20 December 2026 UTC. Round 16 Possibility SHA-256 48e947695e01865b4cf47f3090cc7525fdd966213a634144ddde898183636656, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02. 

Possibility asks how to derive local factors without enumerating masks in long files. Map LF records injectively to CutModel.Records.Word letters. A Residual.Site reads one free Boolean index and chooses one of two words. Identical choices model fixed text. Concatenate selected words in file order and allow a decision index to recur. The target and file boundaries are fixed. Energy is unit insertion/deletion distance, source length plus target length less twice the longest common subsequence score, certified by Alignment.costLaw. All assignments of the free indices are allowed after equating copies.

After the first cut attempt, a solver may specialize decisions and try again. PairwiseCost.Ready is the base class. A leaf needs a sum of integer tables of two original variables and a switched cut. M227–231 prove the executable criterion. The input is one such modeled file with arbitrary shared choices. For an engineer-facing account see ADAPTIVE.md.

Compare [Backdoors to Tractable Valued CSP, §3](https://arxiv.org/pdf/1612.05733#page=6) for strong backdoors and bounded branching, and [Kolmogorov and Zabih, §§4–6](https://www.robots.ox.ac.uk/~cvrg/trinity2005/kolmogorov_zabih_pami04.pdf#page=6) for the graph-cut criterion. The base class here tests the complete cost after pinning. Interactions across different sites may cancel. A single file may use an arbitrary number of choices. Here we know the groups of labels in advance and ask which costs can be compiled in one alignment and what is lost by requiring pairwise terms. For the underlying auxiliary identity see [Freedman and Drineas, §2.4, equation (5)](https://legacy-sites.tlt.harvard.edu/~cs278/papers/freedman.pdf#page=5). The contribution here is to connect the classical construction to the exact query budgets for one family of ordered files. See REWARDS.md.

All examples use the ordered-site model. Earlier M242 separately checked LF storage and readback on a disposable Vepo fixture. No native solver, inference of unknown groups, runtime or priority claim. Costs unknown. A fresh Sol challenge and an independent Sol statement audit covered M248–252.

## Machine checked

RewardFile defines miss as zero when every listed decision is true and two otherwise. penalty adds over groups. recipe emits one clause per occurrence. Clause j fails just when this is the first false answer in its group. recipeLaw counts a failed group once even if a variable occurs several times. layout concatenates recipes. transfer proves the energy of goal and sites equals the bias of the resulting formula plus penalty. Empty groups are satisfied.

RewardSize.sizes proves the target has two letters per occurrence and a length-r group contributes r + r(r+1)/2 rendered letters. A general group incurs quadratic text. For triples both lengths are linear in the number of groups. No assumption of independent copies.

Twelve families including empty, repeated and overlapping groups gave 276 rendered assignments. Prefix alignment code in Python agreed with the Lean row calculation and the independent offset plus penalty, with offset the sum of r(r−1)/2. A repeated false label charges once per affected group. The reviewer confirmed the distinction between repeated labels within groups and overlap across groups.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3621 from fb831398ad91027b8f1e27474bab8dbdfa55a32a60600b7fb26686917d0f630b to 2ed0a0dc84b9cb4564f35dac4404522c60cbc3cf9294381197d5b3ed71136f59. Sync and all 1617 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,346 modules and 5,448 named theorems. Overlapping counts include propext 5,197, Classical.choice 4,707 and Quot.sound 4,939. 246 axiom-free. The five controls passed after a fresh build of 189 modules. REWARDS.md returned 12, 8, 6, 4 and 5.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-monomialfile/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/reward_file_control.py
    CHECK_CHANGED_FILES="$(vepo ls 2ed0a0dc84b9cb4564f35dac4404522c60cbc3cf9294381197d5b3ed71136f59 research/lean)" vepo check

    python3.13 -B research/lean/reward_controls.py

Next test exact pairwise restrictions.
