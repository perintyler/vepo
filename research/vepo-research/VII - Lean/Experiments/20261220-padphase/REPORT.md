# 271. A smaller correction for switched phases

20 December 2026 UTC. Round 16 Algebra SHA-256 385031d1c34ed61b8be12ad5701e1b7511dda6334ad0d6b47978e50de0715ae8, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02.

## Model and sources

EndTrim uses false for A={0,00} and true for B={00,01}. Emit words as lists of Boolean bits in site order, allowing each menu occurrence an independent choice. Deficit d counts short A sites. The fixed output length is twice the site count less d. A pair (i,j) records left and right pad deficits. Different explanations of one word can have different pairs. Compare the release sections on pinning and parity. For equal capacity 2q and d=2q the original counts F(1,0), F(0,1), F(0,0), F(1,1) correspond to amount with remaining capacities (2q−1,2q), (2q,2q−1), (2q,2q), (2q−1,2q−1). The signed difference U is signed at predecessor capacities.

[Karp, Luby and Madras](https://www.math.cmu.edu/~af1p/Teaching/MCC17/Papers/KLM.pdf#page=4) treat union cardinalities for overlapping sets in approximation. Here we count unions exactly for specific bit masks, distinguishing common words from common derivations. For coefficient packing compare [Harvey, §§1 and 3](https://arxiv.org/pdf/0712.4046) on Kronecker substitution. The question here is how to make the menu count itself evaluate the polynomial. [Godsil and Rooney](https://arxiv.org/pdf/1502.00965#page=7) concern the Sidon embedding used upstream. No priority or new graph theorem is asserted.

Fresh Sol statement critique and independent type audits covered M269–273. Costs unknown. TRIMS.md records the new derivation. This abstract counting problem has no native solver correspondence test in this group. No Rust behavior, runtime guarantee for brute-force enumeration or formal #P reduction follows.

## Machine checked

Set d=2q with q positive. Pattern records the mask exposed by shortening particular A sites. patterns proves both directions of the semantics. Below permits only subsets of true positions. cubeSize, meetLaw and common give counts and intersections. overlap uses both extremes with every marker long. All its true positions occupy a grid of P−q candidate cells, where P is the middle site count. first finds the first shortened internal marker.

For Guards, require a prefix of q+g B sites. After each marker at zero-based p require g B sites, p≥q and p+g+q≤P. No palindrome, marker ruler or extra end slack is assumed. phaseLoss uses the first run if the left offset i is odd. Otherwise the first short marker switches the run immediately following it. Starting from the entire grid, the intersection loses at least g positions in either case. Charging against already free slots instead would need separate justification.

retain selects both extremes while excluding interior even-left all-long derivations, exactly V. deviation is V−U. sandwich covers every extra word. In coverLimit the number of marker patterns is 2^D for D markers. For fixed pattern and left deficit the right deficit is forced. Thus totalError proves

    0 ≤ V−U ≤ (2q+1) 2^(P−q−g+D).

This saves a factor of 2q+1. The auditor confirmed the interpretation. There were 126 comparisons to the executable cover, 79 nonzero corrections and 19 guarded parameter choices. The auditor also challenged a relaxation omitting isolation. For B^19 AA B^19, g=10, q=3, the overlap has 33 free bits. Set bit 37 in coordinates relative to the latest middle start. This defeats both interior long even offsets. Shortening the adjacent markers with i=0,j=4 still admits that whole subcube. Thus at least 2^32 extra words exceed 7·2^29. The control verifies the mask relations. The release explicitly isolates markers, so this attacks a weakening only.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3630 from e15d9eb73ef80951b48b949e8a6bc949597777003144c8e2ad0f3853c545a1a6 to 9c5aa1571ce6211ee83d2a00e2537ebcbaec25591ddc8c4c512fd71a34b3523a. Sync and all 1720 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,420 modules and 5,672 named theorems. Overlapping counts include propext 5,408, Classical.choice 4,894, Quot.sound 5,134. 258 axiom-free. Five controls passed after fresh build of 127 modules. The TRIMS.md example gave 282 sites, length 560 and decoded U=1.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-padphase/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/end_phase_control.py
    CHECK_CHANGED_FILES="$(vepo ls 9c5aa1571ce6211ee83d2a00e2537ebcbaec25591ddc8c4c512fd71a34b3523a research/lean)" vepo check

    python3.13 -B research/lean/end_controls.py

Next separate losses within one marker pattern.
