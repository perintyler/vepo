# Why 125 possible states need eight threshold probes

20 December 2026 UTC. Release checked 19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

Round 2 Foundations F05, New probe result. Comparator.Grid stores each coordinate maximum, one less than its level count. Hidden points are independent, every probe is a threshold on each coordinate and returns the conjunction of all answers. An operand zero gives a universal threshold. Access is exact, deterministic, adaptive and worst case. [Mozes, Onak and Weimann, §1](https://scispace.com/pdf/finding-an-optimal-tree-searching-strategy-in-linear-time-2522c8qcdm.pdf) describe the related poset search model and analyze trees. Here the posets are products of chains. Study of the abstract oracle only. No runtime claims. Costs unknown.

## Machine checked

Comparator.Search.Cube.price proves exact depth eight on three independent axes of five levels. Seven bits have 128 words. A depth seven tree must split to at most 64 candidates on either branch. ProductCount computes the volume of a principal ideal. Opening shows that the only admissible first positive volume between 61 and 64 is the 4 by 4 by 4 cube. Its complement has 61 points. The next query must accept 29 to 32 of them. Intersecting ideals takes coordinatewise maxima in probe coordinates, so shellCount gives the difference between two products. Exclusion checks all 125 possible queries and rules out the needed split. Upper uses one full axis and the two-axis fringe algorithm.

The first counting draft hit Lean's reduction depth on the concrete shell length. A general partition identity avoids evaluating the full list in the proof. The finite arithmetic checks use ordinary kernel reduction via decide. Sol independently gave the volume obstruction, including a direct argument with extra binary axes. A second audit confirmed the tree model. The stronger binary extension is handled in padding.

## Control

fringe_control.py enumerated the possible second counts by testing points directly. The consecutive achievable values surrounding the gap were 27 and 36. It also recovered every hidden point via Lean and verified every trace length. Of the 125 states, 80 took the full eight calls. The 5 by 5 example from fringe reaches the information bound. No claim that every non-power-of-two geometry misses the bound.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3496 from dcabfe0c1f1bb752ce9e2cc38ed3087af6f9791e1951b6aa92cc4660ca25b194 to e22d5d9f2b397db38880bb70915ab84c742c2421ef1066db606037e03aaeba36. Sync and all 1095 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 940 modules, 4,121 theorems. Dependencies overlap, propext 3900, Classical.choice 3539, Quot.sound 3705, axiom-free 217.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-fivecube/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/fringe_control.py
    CHECK_CHANGED_FILES="$(vepo ls e22d5d9f2b397db38880bb70915ab84c742c2421ef1066db606037e03aaeba36 research/lean)" vepo check

Next test whether binary coordinates repair the information gap.
