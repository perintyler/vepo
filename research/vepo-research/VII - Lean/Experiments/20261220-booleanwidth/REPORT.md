# Boolean cut widths through degree two

20 December 2026 UTC. Release checked 19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

Round 2 Foundations F05 leaves Boolean attainment unclaimed. Applying [Nisan and Szegedy, §2](https://web.vu.lt/mif/s.jukna/boolean/Nisan-Szegedy.pdf) via booleandegree gives a sharp upper bound here. The witnesses and the change of domain of coefficients are checked independently. Costs unknown. This result concerns full Boolean tables with rational linear decoders. It imposes no claim on native capacity, factorization over the two-element field or general communication cost.

## Machine checked

Quadratic.universal gives the exact worst-case feature budget at each split into p and q bits. The constant-one table forces one feature. This suffices at degree bounds zero and one, even if either side is empty. At degree bound two the necessary and sufficient budget is 2^min(p,q,2). One bit per side can realize the complement of AND. With at least two bits per side, gate on a two-by-two bit split has rows 1110, 0100, 0010, 0111 in increasing binary order. OrderTwo checks that all higher coefficients vanish. Triangular eliminates a feature per pivot with rows and columns both reordered to 01,10,00,11. Enlarge adds unused outer bits while preserving the degree bound and transferring any smaller decoder back to the original table. Equality supplies witnesses for all sizes. The zero table in isolation still admits zero features.

Gap and separation show why the released range qualification matters. At degree one and split 1,1 rational outputs can need two coordinates. At degree two and split 3,3 rational outputs can need five while Boolean outputs require at most four. The rational examples use Cut.exactPrice. All feature counts here charge for intercepts.

## Challenges and controls

The Sol challenge supplied a signed witness. With signs u,v and s,t on the two sides, the acceptance condition is uv+us+vt−st=2. The fresh type audit confirmed the padding directions, triangular minor, universal quantifiers and the quantified gap. quadratic_control.py checks the direct sign table against Lean, 75 budget evaluations and the exact rational ranks of all 314 tables of degree at most two through four inputs for every split. All 45 worst-case prices match. Ordinary AND alone has rank one, so changing the two-bit witness to plain AND would miss the lower bound. Above degree two the influence estimate remains only an upper bound.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3509 from bd23ddfcef0f65410193497332408253cd4dd8752038e10a6ff21643c0eef1f3 to 31f2311f699c61b04bf0f1f48cda6cb713b558873bed69e98ee5783987cbfb16. Sync and all 1123 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 965 modules, 4,230 theorems. Dependencies overlap, propext 4,008, Classical.choice 3,639, Quot.sound 3,808, 218 axiom-free. Both controls ran in the shared log.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-booleanwidth/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/quadratic_control.py
    CHECK_CHANGED_FILES="$(vepo ls 31f2311f699c61b04bf0f1f48cda6cb713b558873bed69e98ee5783987cbfb16 research/lean)" vepo check

Next test rank with independent and coupled acquisition status and replay the joint fixture.
