# Fixed probe costs add and linear widths multiply under different hypotheses

20 December 2026 UTC. Release checked on 19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

Round 2 Foundations F05 distinguishes deterministic row keys, shared rational linear coordinates and identifying probes on a common continuation domain. The tests here are Boolean columns represented by their supports on a common state type X. The top-level questions are independent of how a verdict is obtained. Do not fold acquisition failure into a successful bit. [Ganter, §5](https://ceur-ws.org/Vol-959/paper21.pdf) recalls the unique meet-irreducible generators of a closure system. [Rota, §3](https://webhomes.maths.ed.ac.uk/~v1ranick/papers/rota1.pdf) gives zeta invertibility for partially ordered sets. Here we test exactly when those structural methods price actual observation tasks. No native or timing claim. Costs unknown.

## Machine checked

Shared.Profiles.Rect forms the Cartesian product of two state sets. Each allowed test is the conjunction of a left and a right test. There is no synchronization constraint. When both lists contain truth, factor shows that the complete conjunction profile is equivalent to the ordered pair of separate profiles.

Adds proves exact minimum fixed-batch size equal to the sum of the two least-family sizes for nonempty state sets and truth probes on both sides. Require actual inclusion-least identifying families, represented without duplicates. Lift their probes using the other side's truth. For the lower bound necessity only needs two lists of forced supports. A forced support has a private pair. At every opposite state some chosen test must use that support with a true companion. Either a pure test occurs or at least two mixed tests are necessary since no single nonuniversal companion covers the domain. Charge two units per pure test and one at each endpoint of each mixed test. This lower bound allows repetitions.

Multiplies proves a rational homogeneous width of exactly the product of the counts of distinct live supports when both factors have least positive profiles. Nonempty rectangles have unique projections. The pair of least positive profiles gives the least profile for the conjunction. Truth probes and least identifying families are unnecessary here.

## Strict failure and controls

Sol proposed six states per side with truth and every test that excludes exactly one state. These have multiple minimum batches and no least batch. Thus the example challenges the weaker minimum-cardinality version. Six.five, attained and noLeast verify these facts. Partition indices into consecutive pairs, using the three rectangles indexed (0,0),(0,1),(1,1) within each matched block. Six.nine proves these nine tests identify all 36 ordered pairs, below five plus five. A fresh audit correctly noted that the exact joint minimum remains open in this step. rectangle_control.py checks 18,854 product selections across 196 cases admitting least batches and exact ranks on all 225 nonempty domain pairs with two labeled tests plus truth per side. Only six states remain on the diagonal restriction of the six-state example. Do not extrapolate independent counts to that domain.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3473 from 280a6fce5c46d0cf49a1615dab599406513e87c5fd75954995f46483a2b12905 to 3eedc1f2ea676ef0d63a4e1fee8136d283a6200e2fa6370ed17cbb4a47d03666. Sync and all 1041 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 893 modules, 3,912 theorems. Dependencies overlap, propext 3700, Classical.choice 3373, Quot.sound 3520, axiom-free 208.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-profileproduct/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/rectangle_control.py
    CHECK_CHANGED_FILES="$(vepo ls 3eedc1f2ea676ef0d63a4e1fee8136d283a6200e2fa6370ed17cbb4a47d03666 research/lean)" vepo check

Next determine the exact co-singleton product minimum.
