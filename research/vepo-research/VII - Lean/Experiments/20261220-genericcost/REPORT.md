# 239. Combining obstruction witnesses

20 December 2026 UTC. Round 16 Possibility SHA-256 48e947695e01865b4cf47f3090cc7525fdd966213a634144ddde898183636656, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02. 

Possibility asks how to derive local factors without enumerating masks in long files. Map LF records injectively to CutModel.Records.Word letters. A Residual.Site reads one free Boolean index and chooses one of two words. Identical choices model fixed text. Concatenate selected words in file order and allow a decision index to recur. The target and file boundaries are fixed. Energy is unit insertion/deletion distance, source length plus target length less twice the longest common subsequence score, certified by Alignment.costLaw. All assignments of the free indices are allowed after equating copies.

After the first cut attempt, a solver may specialize decisions and try again. PairwiseCost.Ready is the base class. A leaf needs a sum of integer tables of two original variables and a switched cut. M227–231 prove the executable criterion. The input is one such modeled file with arbitrary shared choices. For an engineer-facing account see ADAPTIVE.md.

Compare [Samer and Szeider, Backdoor Trees, 2008](https://ac.tuwien.ac.at/files/pub/SamerSzeider08b.pdf) for binary branching to tractable classes in SAT, including the leaf-count view of fixed sets. Related work extends strong backdoors to [valued CSP](https://arxiv.org/abs/1612.05733). Here membership is semantic for the entire residual energy. Branches may use different decompositions and different flips. The goal is the exact attainable relationship between worst-case query depth and fixed-set cardinality for this leaf criterion. No component splits or preprocessing outside the leaf test are assumed. The generic tree-count argument is elementary. The file realizations and certified transformations are the focus. No claim of priority.

These are formal and finite model tests. Native Vepo readback is separate in M217 and M242. No native extraction or optimization, timing, or runtime guarantee. Costs unknown.

## Machine checked

SupportGap.Test evaluates an energy in the integers and respects addition. simultaneous needs a class containing zero and closed under addition. For a finite test list, individual nonvanishing witnesses imply one member nonzero on the entire list. The reverse is immediate by reusing that member. If the current f vanishes on a new test, take a new witness g and form kf+g. Choosing k one larger than the sum of the absolute earlier evaluations on g prevents cancellation on any previous test. No field, subtraction closure or independence of tests is needed. The proof gives no small coefficient bound.

Family combines semantic support and Strong, meaning that on each path of the specified tree the leaf has a pairwise submodular energy without any flips. Addition preserves this stronger property. In contrast, permitting different flips before addition need not preserve switchability. The additive change test computes variation of a mixed difference when one more variable is toggled. specializeTest proves its vanishing on a free triple at a pairwise restriction.

The generic-witness approach was challenged by a fresh Sol reviewer who proposed avoiding finitely many hyperplanes. A separate source audit checked the use of fixed-tree leaves. A small scalar stress test passed all 121 integer pairs including ten nonzero direct cancellations and a deliberate zero pair. Draft Lean loop binders needed explicit Int.ofNat conversions before replay.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3618 from 3f92a9629debf29288e85634755b8a079be4020675b4a39c931e2f95ecff53ce to fb831398ad91027b8f1e27474bab8dbdfa55a32a60600b7fb26686917d0f630b. Sync and all 1596 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,332 modules and 5,390 named theorems. Overlapping counts include propext 5,140, Classical.choice 4,655, Quot.sound 4,884. 245 axiom-free. Both batches of five controls passed fresh shared dependency builds of 162 and 175 modules. LABELS.md returned 8, 20, 2 and the 32-entry table. TRIPLES.md returned 10 and some (3,12).

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-genericcost/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/adaptive_linear_control.py
    CHECK_CHANGED_FILES="$(vepo ls fb831398ad91027b8f1e27474bab8dbdfa55a32a60600b7fb26686917d0f630b research/lean)" vepo check

    python3.13 -B research/lean/label_controls.py
    python3.13 -B research/lean/triple_controls.py

Next construct individual path tests.
