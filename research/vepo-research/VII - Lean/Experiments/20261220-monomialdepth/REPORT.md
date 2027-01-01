# 250. The cost of insisting on pairwise residuals

20 December 2026 UTC. Round 16 Possibility SHA-256 48e947695e01865b4cf47f3090cc7525fdd966213a634144ddde898183636656, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02. 

Possibility asks how to derive local factors without enumerating masks in long files. Map LF records injectively to CutModel.Records.Word letters. A Residual.Site reads one free Boolean index and chooses one of two words. Identical choices model fixed text. Concatenate selected words in file order and allow a decision index to recur. The target and file boundaries are fixed. Energy is unit insertion/deletion distance, source length plus target length less twice the longest common subsequence score, certified by Alignment.costLaw. All assignments of the free indices are allowed after equating copies.

After the first cut attempt, a solver may specialize decisions and try again. PairwiseCost.Ready is the base class. A leaf needs a sum of integer tables of two original variables and a switched cut. M227–231 prove the executable criterion. The input is one such modeled file with arbitrary shared choices. For an engineer-facing account see ADAPTIVE.md.

Compare [Backdoors to Tractable Valued CSP, §3](https://arxiv.org/pdf/1612.05733#page=6) for strong backdoors and bounded branching, and [Kolmogorov and Zabih, §§4–6](https://www.robots.ox.ac.uk/~cvrg/trinity2005/kolmogorov_zabih_pami04.pdf#page=6) for the graph-cut criterion. The base class here tests the complete cost after pinning. Interactions across different sites may cancel. A single file may use an arbitrary number of choices. Here we know the groups of labels in advance and ask which costs can be compiled in one alignment and what is lost by requiring pairwise terms. For the underlying auxiliary identity see [Freedman and Drineas, §2.4, equation (5)](https://legacy-sites.tlt.harvard.edu/~cs278/papers/freedman.pdf#page=5). The contribution here is to connect the classical construction to the exact query budgets for one family of ordered files. See REWARDS.md.

All examples use the ordered-site model. Earlier M242 separately checked LF storage and readback on a disposable Vepo fixture. No native solver, inference of unknown groups, runtime or priority claim. Costs unknown. A fresh Sol challenge and an independent Sol statement audit covered M248–252.

## Machine checked

RewardBudget.sameBudget equates adaptive depth and fixed pin feasibility at every budget and every allowed list. Follow all true answers. Every group must be reduced to at most two free labels along that path. Deduplicating these queries yields a sufficient fixed list. Conversely every fixed list gives a bounded-depth tree. If one may choose the values, chooseValues requires only one hit in each group with more than two distinct labels. Setting all chosen labels false suffices. The fresh challenger stressed this quantifier distinction.

RewardReduction.reduction specializes to any collection of triples, each with three distinct elements, and proves equivalence to a hitting set in the allowed list. The statement auditor confirmed arbitrary overlap between groups. linear gives lengths 6m and 9m for m triples. This is an explicit reduction. No Lean proof of a complexity-class lower bound or hardness of minimizing the original energy is claimed.

All 1,024 collections of distinct triples from five labels were checked against brute force hitting. Lean front at budget three suffices since any three labels leave at most two. We also recomputed optima on collections confined to four labels and on twelve general families. A six-way group gives one chosen pin versus four worst case. The draft iterator needed an explicit product type.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3621 from fb831398ad91027b8f1e27474bab8dbdfa55a32a60600b7fb26686917d0f630b to 2ed0a0dc84b9cb4564f35dac4404522c60cbc3cf9294381197d5b3ed71136f59. Sync and all 1617 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,346 modules and 5,448 named theorems. Overlapping counts include propext 5,197, Classical.choice 4,707 and Quot.sound 4,939. 246 axiom-free. The five controls passed after a fresh build of 189 modules. REWARDS.md returned 12, 8, 6, 4 and 5.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-monomialdepth/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/reward_cover_control.py
    CHECK_CHANGED_FILES="$(vepo ls 2ed0a0dc84b9cb4564f35dac4404522c60cbc3cf9294381197d5b3ed71136f59 research/lean)" vepo check

    python3.13 -B research/lean/reward_controls.py

Next compare with direct cuts.
