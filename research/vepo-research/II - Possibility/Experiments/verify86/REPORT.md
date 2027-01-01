# A replayable minimax coverage curve over two trillion source maps

Private 0b214981bc7f98acf622517dd5e319930f99316d9961f782a2eeeeecb360f25b from 47650ffd9df5d5892f7174117123b3fcc514c5cfbd9752b462e9d043ec575ddb on Git d6036f206787580a4b0f6d8548b43e1579589ecf. Guarded op 3216. Full ID MCP, explicit Slot 23 sync, named log, CLI comparisons and all six nonexecutable disk copies agree. Git 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b + d6036f206787580a4b0f6d8548b43e1579589ecf → 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94. Conditional on all positive optional answers as in DISPATCH.md, product b86fc4720e1e573b607214f972d8aaae862d50c67921450d9caeda7454c122bf contains 2028876595200 byte maps, with absence modeled as empty bytes.

A dictionary is a nonempty set of whole sources from this product. Every query source needs an exact trace match on all except at most k roots, with anchors chosen independently per root. Each root is a function spelling. Follow calls by terminal spelling transitively, recording per-path bags of function bytes including duplicates and absences. The certified minimum number of anchors at each breakpoint holds until the next breakpoint, ending at k=2831.

    k     0         2       6       14      17      19     22     23     24     25
    min   116121600 7257600 3628800 1814400 1451520 967680 846720 725760 604800 483840
    k     26     33     45     46     47     48     49     2335  2336 2342
    min   362880 241920 175392 136584 124992 121464 120960 60481 2    1

At zero misses a common anchor per query requires 76082872320 rows. At 49 misses a fixed ignored set cannot reach the optimum since 67 mandatory projections require more than 120960 rows. Compare [Sarkar et al., partial covering arrays](https://arxiv.org/abs/1605.02131). Here the coverage guarantee is per complete source, with unequal and conditional partitions. No novelty claim. No Rust binding, build or speed inference. A lookup operation may be far cheaper than an anchor. These numbers measure coverage and exclude compilation and runtime.

## Proof

REUSE.md details the structural proof. Equal bags determine outgoing names, checked across all provider alternatives. Propagate only changing names back along mandatory and possible edges. The resulting product partitions sandwich the exact trace. They agree on 2828 roots. For three gated roots active replies reveal the common cell and root bag. Sol proof86 independently verified the mixed assignment argument for clamped mandatory projections. It requires a full product. A correlated input invalidates that step.

Through k=20 more than k mandatory projections refine each claimed primary partition. One row per cell suffices using ignored primary digits to vary values within a block and hit secondary classes. Through k=2334 each common cell is necessary by 2334 shared roots and an active QA name. The 67 strict refinements reduce inside cells to unary and 21 joint terms. Eight cell types suffice. Charge all joint terms and sum unary minimax misses, aligning local lists. For up to seven rows exhaustive one-coordinate multisets prove an adversary can force this sum and every joint miss together. At eight rows only the upper bound is needed. Forcing a missing joint pair fails at eight, checked directly. QA absences can be supplied with no extra rows. At 2335 the active layer half plus one absence is required and sufficient, then two complementary rows suffice until all 2342 nonconstant roots may miss.

## Work

Two cached passes and a live CLI pass on the saved code (461 source read/list commands in the latter). Same breakpoints. The second added two baseline counters. Per final pass, 282 file projections plus two controls, 1538055 named nodes including controls, 23 flagged projections, 5921 functions, 119194 recognized calls, 460588 parent visits, 347 cover search nodes and 13720 queried multisets. Parser recovery and collisions are intrinsic to this observer. No whole alternative enumeration. Unit tests include all three-vertex digraphs, multiplicity and adversarial controls. 69 Python tests passed. Configured six-path check passed formatting only with host Cargo.lock warning. Earlier unscoped nested lease failures remain separate. Clean CLI and MCP 2bb27f6 matched main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR73 525bb7d41dd6ce97710304d7ec1aea943620d320. No tool change.

From Slot run bash "$E/replay.sh" for E naming verify86, optionally passing the obligations11 cache. Requires Python 3.13, cc and the pinned cached crates. Stages exercised separately, wrapper syntax checked. Evidence 08550c28dda01070e42632372b1b36a06bad74613ca0ebb62dac1fce456bcf4c. Next remove the specially selected product and measure projection structure on unrestricted whole-file pairs across histories.
