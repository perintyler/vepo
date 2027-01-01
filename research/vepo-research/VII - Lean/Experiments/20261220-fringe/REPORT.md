# A joint probe beats separate bisection

20 December 2026 UTC. Release checked 19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

Round 2 Foundations F05, New probe result. Comparator.Grid stores each coordinate maximum, one less than its level count. Hidden points are independent, every probe is a threshold on each coordinate and returns the conjunction of all answers. An operand zero gives a universal threshold. Access is exact, deterministic, adaptive and worst case. [Mozes, Onak and Weimann, §1](https://scispace.com/pdf/finding-an-optimal-tree-searching-strategy-in-linear-time-2522c8qcdm.pdf) describe the related poset search model and analyze trees. Here the posets are products of chains. Study of the abstract oracle only. No runtime claims. Costs unknown.

## Machine checked

Fringe.price gives exact depth a+b+1 on (2^a+1) by (2^b+1) whenever a≥1 and b≥2. The original a≤b restriction is unnecessary. Test whether both coordinates lie below their maxima. The interior is a product of powers of two and takes a+b further calls. Outside it, test the second coordinate alone against its maximum. If below, the first coordinate is already known and b more calls suffice. Otherwise the second is known and the first costs at most a+1. Counting states proves optimality.

Mixed proves something stronger than the existence of a saving plan. Every strategy attaining that budget must actually use a test with both operands nonzero on at least one realized trace. If all reachable queries test at most one coordinate, restrict the strategy to those queries. Keep the larger remaining half on that coordinate. A product with more than 2^a and 2^b possibilities on its sides still requires a+1 and b+1 single-axis calls along some path. This recovers the relevant direct sum phenomenon of [Jain, Klauck and Santha](https://arxiv.org/pdf/1004.0105) while allowing a separate oracle with mixed probes.

Sol independently gave the interior strategy and the adversary. Its warning against asserting that every opening is mixed is important. The audit confirmed that the conclusion is existential over paths and positions. On 3 by 5 only a mixed first query can avoid a branch of at least nine states. The formula does not apply on 3 by 3 where depth three cannot encode all nine states. fringe_control.py checked all Lean readouts through their full profiles and compared trace lengths with the direct case analysis on 12 rectangles through a,b=4, including a>b. The same harness covers fivecube and padding.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3496 from dcabfe0c1f1bb752ce9e2cc38ed3087af6f9791e1951b6aa92cc4660ca25b194 to e22d5d9f2b397db38880bb70915ab84c742c2421ef1066db606037e03aaeba36. Sync and all 1095 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 940 modules, 4,121 theorems. Dependencies overlap, propext 3900, Classical.choice 3539, Quot.sound 3705, axiom-free 217.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-fringe/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/fringe_control.py
    CHECK_CHANGED_FILES="$(vepo ls e22d5d9f2b397db38880bb70915ab84c742c2421ef1066db606037e03aaeba36 research/lean)" vepo check

Next test whether information alone prices larger products.
