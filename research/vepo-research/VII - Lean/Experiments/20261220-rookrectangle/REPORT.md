# Rectangles with one-sided probes

20 December 2026 UTC. Release checked 19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

Round 2 Foundations F05 concerns fixed probes for distinguishing continuation profiles. Follow-up to profileproduct, which separated minimum size from an inclusion-least batch. Inputs here are two independent co-singleton systems with truth. The pass bit is the conjunction of both tests. A test on either coordinate can be truth, so a single-coordinate query is allowed. Each index at least as large as the corresponding dimension represents truth. The negated bit is a rook hit, matching the row or column. Rook.grid requires the answer word to determine the hidden pair. List length counts repeated and useless probes. No domination requirement. Fixed worst-case identification only. No runtime or native claim. Costs unknown.

[Goddard and Wash, §2](https://people.computing.clemson.edu/~goddard/papers/idCodeProduct.pdf) treat identifying codes on the Cartesian product of two cliques. The closed neighborhoods there correspond to joint hits and every vertex must be covered. Here we allow one-sided tests and permit an all-miss word. We compare costs with this distinction in force. No novelty claim.

## Machine checked

Rook.best and Rook.rectangle prove the minimum is min(M+n−2, M+⌊n/2⌋) when M≥n≥1. The construction is either pure axes omitting the last row and column, or an optimal diagonal construction on the first n rows for n≥3 plus one pure probe per extra row. The pure probes identify extra rows, and a diagonal hit then identifies their column. Rook.valid, encode and readsLaw match numeric probes and the mask representation at equal lengths.

The larger side alone gives the weight lower bound if every row is active. With a blank row all M−1 remaining rows cost at least two each. If both sides have a blank this pays for the first alternative. If all columns are active and some column costs two or more the weight bound suffices for the second. The difficult case has all columns of charge one. Sol independently highlighted the excess needed there. Two columns confined to the same row collide. Each nonblank row therefore needs a pure probe or would be confined to one column and collide with the blank. Count those M−1 probes separately from n joint probes. Rook.allLight formalizes this case. The second reviewer confirmed exactness and the positive dimension hypothesis. The square theorem covers n=M=0 separately.

## Controls

rook_control.py verified 20 attainments including the empty square. It ruled out 558,520 subsets of size one below the optimum across 14 grids up to 5 by 4, excluding the always-true probe. Deleting repeated probes and truth loses no information, and adding probes preserves identification. At 20 by 3 only 21 suffice, below 2M−n. Removing one-sided probes from this witness breaks it. This does not contradict the ordinary code theorem. No claim about adaptivity or synchronized coordinates.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3479 from 3eedc1f2ea676ef0d63a4e1fee8136d283a6200e2fa6370ed17cbb4a47d03666 to a9fb959a62bd2ff7cf0c6819f1338de334df514dc9890c7f4397e9ad6ab00014. Sync and all 1052 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 903 modules, 3,953 theorems. Dependencies overlap, propext 3740, Classical.choice 3406, Quot.sound 3559, axiom-free 209.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-rookrectangle/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/rook_control.py
    CHECK_CHANGED_FILES="$(vepo ls a9fb959a62bd2ff7cf0c6819f1338de334df514dc9890c7f4397e9ad6ab00014 research/lean)" vepo check

Next test when a least identifying batch survives a product.
