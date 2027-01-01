# Degree bounds active inputs and linear cut width

20 December 2026 UTC. Release checked 19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

Round 2 Foundations F05 limits the sharp rank claim to rational-valued tables. This experiment asks how a Boolean range changes the answer. [Nisan and Szegedy, §2](https://web.vu.lt/mif/s.jukna/boolean/Nisan-Szegedy.pdf) bound relevant variables using influences. This is a formal reconstruction of that bound and a transfer to the homogeneous feature model of cutprice. We use recursion on restrictions and two parallelogram identities. Costs unknown. No performance or Rust correspondence claim.

## Machine checked

Multilinear.Influence.binary restricts f to 0 and 1 only at length n. DegreeLE is rational multilinear representability on all those words. BitLaw proves active n f i detects exactly the existence of an edge at coordinate i changing the value when i<n. A fresh audit flagged the range restriction. At n=0, active 0 f 0 can see off-domain values, but tally counts only indices below n.

For general rational values, estimate bounds the sum of squared changes over unoriented edges by 2d times the sum of squared values. The sum of the restrictions still has degree at most d, and their difference has degree at most d−1 for positive d. The zero case has zero difference. Lower proves a nonzero degree-at-most-d signal on n bits has at least 2^n/2^d nonzero entries, using the support of a difference or equality of the two branches. Centering Boolean values to ±1 converts each changing edge into four units of squared difference and fixes squared norm at 2^n. TotalEdges and contribution give junta, at most d times 2^(d−1) active bits, with zero allowed at degree zero. Centering is used only for this estimate.

CoeffHit and projections force every selected position in a nonzero coefficient into the active set. MaskBudget bounds Cut.width by two to the smaller active-side count using coordinate indicators on rows or retained columns. This holds even for rational signals. Budget for Boolean outputs gives 2^min(p,q,floor(d times 2^(d−1)/2)) shared rational features at every cut. The smaller of this and cutprice's bound applies. A second reviewer checked the indexing and width transfer. No sharpness assertion at high degrees.

## Independent checks

One critic suggested a different Fourier sparsity bound, left open here. Another identified the influence argument. A draft automated arithmetic proof on recursive goals stalled and was stopped. Isolating scalar identities let the kernel check the revised proof. influence_control.py verifies every Boolean table on zero through four inputs, 65,814 tables, by direct edges and integer differences. Maxima at exact degrees zero through four were 0,1,4,4,4 relevant inputs, and 32 examples also agreed with Lean execution. The sum of two bits is rational of degree one with both inputs relevant, falsifying the unrestricted version.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3509 from bd23ddfcef0f65410193497332408253cd4dd8752038e10a6ff21643c0eef1f3 to 31f2311f699c61b04bf0f1f48cda6cb713b558873bed69e98ee5783987cbfb16. Sync and all 1123 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 965 modules, 4,230 theorems. Dependencies overlap, propext 4,008, Classical.choice 3,639, Quot.sound 3,808, 218 axiom-free. Both controls ran in the shared log.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-booleandegree/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/influence_control.py
    CHECK_CHANGED_FILES="$(vepo ls 31f2311f699c61b04bf0f1f48cda6cb713b558873bed69e98ee5783987cbfb16 research/lean)" vepo check

Next test the sharpness of the Boolean cap at degrees zero through two.
