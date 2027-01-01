# 241. Sharp label counts and a prescribed tree

20 December 2026 UTC. Round 16 Possibility SHA-256 48e947695e01865b4cf47f3090cc7525fdd966213a634144ddde898183636656, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02. 

Possibility asks how to derive local factors without enumerating masks in long files. Map LF records injectively to CutModel.Records.Word letters. A Residual.Site reads one free Boolean index and chooses one of two words. Identical choices model fixed text. Concatenate selected words in file order and allow a decision index to recur. The target and file boundaries are fixed. Energy is unit insertion/deletion distance, source length plus target length less twice the longest common subsequence score, certified by Alignment.costLaw. All assignments of the free indices are allowed after equating copies.

After the first cut attempt, a solver may specialize decisions and try again. PairwiseCost.Ready is the base class. A leaf needs a sum of integer tables of two original variables and a switched cut. M227–231 prove the executable criterion. The input is one such modeled file with arbitrary shared choices. For an engineer-facing account see ADAPTIVE.md.

Compare [Samer and Szeider, Backdoor Trees, 2008](https://ac.tuwien.ac.at/files/pub/SamerSzeider08b.pdf) for binary branching to tractable classes in SAT, including the leaf-count view of fixed sets. Related work extends strong backdoors to [valued CSP](https://arxiv.org/abs/1612.05733). Here membership is semantic for the entire residual energy. Branches may use different decompositions and different flips. The goal is the exact attainable relationship between worst-case query depth and fixed-set cardinality for this leaf criterion. No component splits or preprocessing outside the leaf test are assumed. The generic tree-count argument is elementary. The file realizations and certified transformations are the focus. No claim of priority.

These are formal and finite model tests. Native Vepo readback is separate in M217 and M242. No native extraction or optimization, timing, or runtime guarantee. Costs unknown.

## Machine checked

SupportGap.fixedLaw replaces the single route of M240 by the entire query set for universal success. exact proves the two optima for the constructed family on a duplicate-free support list. They are the original depth and node count, each capped at support length minus two with truncated subtraction. A deepest path exists and every query can be reached because query labels are globally distinct. A successful competing plan must fix that full path or leave at most two free labels. shift preserves the tests under doubling plus an integer constant. template uses M222 to realize the exact criterion and optima by a modeled file.

For feasible depth d and fixed size n, spectrum permits semantic support in the first m labels iff n≤max(0,m−2). physicalSpectrum proves the corresponding range bound on actual site labels, including complemented literals and the zero separator, using the empty file at m=0. A second Sol audit identified that a range theorem alone did not state minimum cardinality for sparse labels. The additional labelBound uses semantic support on the deduplicated physical list. minimumLabels gives both an equality witness and the universal cardinality bound n+2 for n positive, zero otherwise. A follow-up audit confirmed this. Neither construction bounds the size of this truth-table layout in terms of the short layout in M237.

A fresh Sol challenge supported the path criterion and a separate audit covered the semantic spectrum. The five-bit control used a bounded coefficient variant of M239, scaling by nine since the eight unit corner contributions have total absolute size at most eight. All 768 changes were nonzero. Of all 243 partial assignments, 196 passed and 47 failed, matching the exact route rule. The independent optima were two and three.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3618 from 3f92a9629debf29288e85634755b8a079be4020675b4a39c931e2f95ecff53ce to fb831398ad91027b8f1e27474bab8dbdfa55a32a60600b7fb26686917d0f630b. Sync and all 1596 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,332 modules and 5,390 named theorems. Overlapping counts include propext 5,140, Classical.choice 4,655, Quot.sound 4,884. 245 axiom-free. Both batches of five controls passed fresh shared dependency builds of 162 and 175 modules. LABELS.md returned 8, 20, 2 and the 32-entry table. TRIPLES.md returned 10 and some (3,12).

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-fewbits/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/adaptive_label_control.py
    CHECK_CHANGED_FILES="$(vepo ls fb831398ad91027b8f1e27474bab8dbdfa55a32a60600b7fb26686917d0f630b research/lean)" vepo check

    python3.13 -B research/lean/label_controls.py
    python3.13 -B research/lean/triple_controls.py

Next give an explicit five-bit file.
