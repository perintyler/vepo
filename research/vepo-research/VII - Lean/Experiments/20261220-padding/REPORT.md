# Negative certificates and the exact price of binary padding

20 December 2026 UTC. Release checked 19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

Round 2 Foundations F05, New probe result. Comparator.Grid stores each coordinate maximum, one less than its level count. Hidden points are independent, every probe is a threshold on each coordinate and returns the conjunction of all answers. An operand zero gives a universal threshold. Access is exact, deterministic, adaptive and worst case. [Mozes, Onak and Weimann, §1](https://scispace.com/pdf/finding-an-optimal-tree-searching-strategy-in-linear-time-2522c8qcdm.pdf) describe the related poset search model and analyze trees. Here the posets are products of chains. Study of the abstract oracle only. No runtime claims. Costs unknown.

## Machine checked

Padding.both takes two arbitrary Boolean oracles and permits all conjunctions on their independent product. Fix a state x of the first factor. A negative certificate is a list of probes false at x that rules out every distinct rival satisfying all probes true at x. If its length is always at least n, subtract shows any depth k solver has k≥n and yields a solver of depth k−n on the second factor, provided that factor has a state.

On each trace, the first operands that fail at x form such a certificate. A rival evading the list with the same second input receives the same answers and reaches the same leaf. Prune contracts the failed tests, since they always report false on this slice. This gives the exact accounting. With universal queries on both sides and a depth n solver for the first, exactSum gives the reverse implication by composition. Compare [Jain, Klauck and Santha](https://arxiv.org/pdf/1004.0105). Allowing mixed queries invalidates automatic addition, as shown by fringe. The certificate supplies a sufficient sharpness condition.

Extend proves each prepended binary coordinate costs exactly one extra call on every comparator grid. PaddedCube has depth n+8 against n+7 information bits. The general result requires no finite-state bound. Sol and the type auditor confirmed the contraction and the nonempty second-side hypothesis.

## Controls

fringe_control.py verified 1,929 Lean traces across the two-axis cases and the five-cube with zero, one or two extra binary coordinates. Independent minimax recursion checked 225 tiny product systems with truth. The lower bound met the separate upper bound on 209 of them. There were 4,054 distinct recursion subproblems across systems. The controls are deterministic and assertion based. They do not assert sharpness of the certificate alone on every system.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3496 from dcabfe0c1f1bb752ce9e2cc38ed3087af6f9791e1951b6aa92cc4660ca25b194 to e22d5d9f2b397db38880bb70915ab84c742c2421ef1066db606037e03aaeba36. Sync and all 1095 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 940 modules, 4,121 theorems. Dependencies overlap, propext 3900, Classical.choice 3539, Quot.sound 3705, axiom-free 217.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-padding/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/fringe_control.py
    CHECK_CHANGED_FILES="$(vepo ls e22d5d9f2b397db38880bb70915ab84c742c2421ef1066db606037e03aaeba36 research/lean)" vepo check

Next verify the top multilinear coefficient for a single boundary.
