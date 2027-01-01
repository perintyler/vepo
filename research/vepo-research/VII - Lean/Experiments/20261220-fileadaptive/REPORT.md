# 232. Executable minimum depth and global optimization

20 December 2026 UTC. Round 16 Possibility SHA-256 48e947695e01865b4cf47f3090cc7525fdd966213a634144ddde898183636656, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02. 

Possibility asks how to derive local factors without enumerating masks in long files. Map LF records injectively to CutModel.Records.Word letters. A Residual.Site reads one free Boolean index and chooses one of two words. Identical choices model fixed text. Concatenate selected words in file order and allow a decision index to recur. The target and file boundaries are fixed. Energy is unit insertion/deletion distance, source length plus target length less twice the longest common subsequence score, certified by Alignment.costLaw. All assignments of the free indices are allowed after equating copies.

After the first cut attempt, a solver may specialize decisions and try again. PairwiseCost.Ready is the base class. A leaf needs a sum of integer tables of two original variables and a switched cut. M227–231 prove the executable criterion. The input is one such modeled file with arbitrary shared choices. For an engineer-facing account see ADAPTIVE.md.

Compare [Samer and Szeider, Backdoor Trees, 2008](https://ac.tuwien.ac.at/files/pub/SamerSzeider08b.pdf) for binary branching to tractable classes in SAT, including the leaf-count view of fixed sets. Related work extends strong backdoors to [valued CSP](https://arxiv.org/abs/1612.05733). Here membership is semantic for the entire residual energy. Branches may use different decompositions and different flips. The goal is the exact attainable relationship between worst-case query depth and fixed-set cardinality for this leaf criterion. No component splits or preprocessing outside the leaf test are assumed. The generic tree-count argument is elementary. The file realizations and certified transformations are the focus. No claim of priority.

These are formal and finite model tests. Native Vepo readback was separate in M217. No native extraction or optimization, timing, or runtime guarantee. Costs unknown.

## Machine checked

In AdaptivePlan the leaf of a Plan requires Ready. Both children of a query must be valid after specializing all occurrences of its label. branchLaw proves the exact file transformation. evaluateLaw verifies proposed trees. AdaptivePlay.playLaw proves a global optimizer for every accepted plan by restoring each queried bit to its respective child optimum and comparing their original prices. Neither child can be discarded merely from learning its sibling cost. A rejected plan carries no guarantee.

AdaptiveDepth.withinLaw identifies Within with existence of an allowed valid tree under a depth cap. AdaptiveDraw.drawLaw decides it by recursion. AdaptiveLeast.leastLaw proves that the returned tree has minimum worst-case depth among all allowed valid trees and that play is globally optimal. total supplies existence when all site indices are allowed. M233 closes the failure direction for arbitrary lists. The search can revisit a coordinate. Its first specialization stays in force while both children are checked. Duplicates still count in depth.

The earlier Sol pinning challenge proposed a small adaptive separation. A separate Sol audit confirmed the successful-return and full-list claims and repeated-query caveat. Finite controls computed 168 restricted optima by independent recursion on truth tables. All matched, including 148 returned global minimizers at depths zero through two. The cubic in PAIRWISE.md fails at the root and works after one pin.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3614 via 2b518867256358adefb11ac6d51fd155e6d1ca0959bcddc87aa6e7781e9a73bf then 3615 from b2b1d45076aa5a56589b14004780054d08be514987547d06ade7c2cb7d799c30 to 3f92a9629debf29288e85634755b8a079be4020675b4a39c931e2f95ecff53ce. Sync and all 1554 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,304 modules and 5,275 named theorems. Overlapping counts include propext 5,027, Classical.choice 4,555 and Quot.sound 4,772. 243 axiom-free. Six controls passed from a fresh shared dependency build of 147 modules. ADAPTIVE.md gave false, some 1 and some 2. The first replay compiled everything but the prior audit.py assumed one physical line per axiom list. See 20261220-compacttree/RECOVERY.md and wrapped.log for the failure on Sharp.localBill. Two declarations reproduced it. The corrected parser checks entire reports in order, accepted the original log and rejected six malformed or unsafe controls. The second op changed only audit.py. Clean replay and all checks repeated. Use older saved revisions when checking the earlier audit.py digest. An exploratory vepo ls --json flag was unsupported. Reads and path comparisons used supported commands.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-fileadaptive/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/adaptive_plan_control.py
    CHECK_CHANGED_FILES="$(vepo ls 3f92a9629debf29288e85634755b8a079be4020675b4a39c931e2f95ecff53ce research/lean)" vepo check

    python3.13 -B research/lean/adaptive_controls.py

Next test the allowed-list criterion and quadratic equality.
