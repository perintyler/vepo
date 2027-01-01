# The six by six counterexample is optimal

20 December 2026 UTC. Release checked 19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

Round 2 Foundations F05 concerns fixed probes for distinguishing continuation profiles. Follow-up to profileproduct, which separated minimum size from an inclusion-least batch. Inputs here are two independent co-singleton systems with truth. The pass bit is the conjunction of both tests. A test on either coordinate can be truth, so a single-coordinate query is allowed. Each index at least as large as the corresponding dimension represents truth. The negated bit is a rook hit, matching the row or column. Rook.grid requires the answer word to determine the hidden pair. List length counts repeated and useless probes. No domination requirement. Fixed worst-case identification only. No runtime or native claim. Costs unknown.

[Goddard and Wash, §2](https://people.computing.clemson.edu/~goddard/papers/idCodeProduct.pdf) treat identifying codes on the Cartesian product of two cliques. The closed neighborhoods there correspond to joint hits and every vertex must be covered. Here we allow one-sided tests and permit an all-miss word. We compare costs with this distinction in force. No novelty claim.

## Machine checked

Rook.minimum and product give min(⌊3n/2⌋, max(0,2n−2)) for every square of side n, including the empty square. For n≥3 the value agrees with the ordinary identifying-code bound. Six.nine gives the witness of length nine in the original mask family. Rook.nineBest proves no shorter one works.

Charge each joint query one unit to each endpoint. Charge a single-coordinate query two units to that endpoint. Two rows confined to the same column collide there, and two isolated matched pairs collide on crossed states. Hence among active rows of charge one the neighbors are distinct, with at most one of charge one when all columns are active. A blank row makes all others cost at least two. Transfer, weights, blankBound and budget give the lower bound. Use all diagonal hits and one oriented hit per consecutive disjoint pair to break the exchange of coordinates. For n<3 use pure axes and omit one index per side.

Sol independently suggested a component count. Square type review passed before the counting lemmas were generalized. A fresh audit of the generalized sources confirmed the list budget and truth assumptions. The first square draft of the counting modules is retained separately. The common control in rookrectangle compiles the Lean constructors, checks responses directly by conjunction and verifies every deletion fails even after duplicating the survivors and adding truth. The diagonal-only promise needs at most five tests on six states, so independence matters.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3479 from 3eedc1f2ea676ef0d63a4e1fee8136d283a6200e2fa6370ed17cbb4a47d03666 to a9fb959a62bd2ff7cf0c6819f1338de334df514dc9890c7f4397e9ad6ab00014. Sync and all 1052 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 903 modules, 3,953 theorems. Dependencies overlap, propext 3740, Classical.choice 3406, Quot.sound 3559, axiom-free 209.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-rook/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/rook_control.py
    CHECK_CHANGED_FILES="$(vepo ls a9fb959a62bd2ff7cf0c6819f1338de334df514dc9890c7f4397e9ad6ab00014 research/lean)" vepo check

Next generalize the bound to unequal axes.
