# 270. Binary menus, restoration and cancellation

20 December 2026 UTC. Round 16 Algebra SHA-256 385031d1c34ed61b8be12ad5701e1b7511dda6334ad0d6b47978e50de0715ae8, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02.

## Model and sources

EndTrim uses false for A={0,00} and true for B={00,01}. Emit words as lists of Boolean bits in site order, allowing each menu occurrence an independent choice. Deficit d counts short A sites. The fixed output length is twice the site count less d. A pair (i,j) records left and right pad deficits. Different explanations of one word can have different pairs. Compare the release sections on pinning and parity. For equal capacity 2q and d=2q the original counts F(1,0), F(0,1), F(0,0), F(1,1) correspond to amount with remaining capacities (2q−1,2q), (2q,2q−1), (2q,2q), (2q−1,2q−1). The signed difference U is signed at predecessor capacities.

[Karp, Luby and Madras](https://www.math.cmu.edu/~af1p/Teaching/MCC17/Papers/KLM.pdf#page=4) treat union cardinalities for overlapping sets in approximation. Here we count unions exactly for specific bit masks, distinguishing common words from common derivations. For coefficient packing compare [Harvey, §§1 and 3](https://arxiv.org/pdf/0712.4046) on Kronecker substitution. The question here is how to make the menu count itself evaluate the polynomial. [Godsil and Rooney](https://arxiv.org/pdf/1502.00965#page=7) concern the Sidon embedding used upstream. No priority or new graph theorem is asserted.

Fresh Sol statement critique and independent type audits covered M269–273. Costs unknown. TRIMS.md records the new derivation. This abstract counting problem has no native solver correspondence test in this group. No Rust behavior, runtime guarantee for brute-force enumeration or formal #P reduction follows.

## Machine checked

Emits is the ordered inductive semantics. splitLaw is both directions of splitting the site list and adding deficits. runLaw, textLaw and unique connect this semantics to enumeration and deduplication. For A-only pads, zeroLaw collapses choices to the deficit. trimLaw identifies exactly the words obtained by restoring zeros after arbitrary trims. restoreInj and trimCount preserve distinct cardinality. bothEnds establishes U as desired. Reversing site order fixes the first zero and reverses the tail. turn and involution give a bijection, hence threeCounts for palindromic middles.

strict excludes Point for d below the sum of pad capacities. With one A at each end and empty middle, d=2 gives signed −1. With the same ends and one A middle the signed result is 1 even at d=2. For BBB, ends of size two and d=3, signed is 1, correcting a preliminary zero guess. Both is impossible since neither extreme admits the required extra short A. With BAB, ends 1 and 2, d=3, EndCancel.cancellation proves equality by cancellation, with a nonempty Cross and a nonempty Point but no Both. The enumeration locates precisely the all-zero crossing and the word with ones at positions 2 and 6 for Point. This also checks the second independent reviewer's diagnosis.

The literal control compared 1,012 count pairs with Lean through four middle sites. It includes 198 symmetry cases, 136 unequal single-trim counts and 136 negative differences. The first draft needed an explicit Nat.testBit qualification for elaboration.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3630 from e15d9eb73ef80951b48b949e8a6bc949597777003144c8e2ad0f3853c545a1a6 to 9c5aa1571ce6211ee83d2a00e2537ebcbaec25591ddc8c4c512fd71a34b3523a. Sync and all 1720 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,420 modules and 5,672 named theorems. Overlapping counts include propext 5,408, Classical.choice 4,894, Quot.sound 5,134. 258 axiom-free. Five controls passed after fresh build of 127 modules. The TRIMS.md example gave 282 sites, length 560 and decoded U=1.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-padcounter/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/end_trim_control.py
    CHECK_CHANGED_FILES="$(vepo ls 9c5aa1571ce6211ee83d2a00e2537ebcbaec25591ddc8c4c512fd71a34b3523a research/lean)" vepo check

    python3.13 -B research/lean/end_controls.py

Next bound the effect of short markers.
