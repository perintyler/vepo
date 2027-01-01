# 279. A single query for the mixed trim count

20 December 2026 UTC. Round 16 Algebra SHA-256 385031d1c34ed61b8be12ad5701e1b7511dda6334ad0d6b47978e50de0715ae8, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02.

## Model and sources

EndTrim uses false for A={0,00} and true for B={00,01}. Emit words as lists of Boolean bits in site order, allowing each menu occurrence an independent choice. Deficit d counts short A sites. The fixed output length is twice the site count less d. A pair (i,j) records left and right pad deficits. Different explanations of one word can have different pairs. Compare the release sections on pinning and parity. For equal capacity 2q and d=2q the original counts F(1,0), F(0,1), F(0,0), F(1,1) correspond to amount with remaining capacities (2q−1,2q), (2q,2q−1), (2q,2q), (2q−1,2q−1). The signed difference U is signed at predecessor capacities.

[Karp, Luby and Madras](https://www.math.cmu.edu/~af1p/Teaching/MCC17/Papers/KLM.pdf#page=4) treat union cardinalities for overlapping sets in approximation. Here we count unions exactly for specific bit masks, distinguishing common words from common derivations. For coefficient packing compare [Harvey, §§1 and 3](https://arxiv.org/pdf/0712.4046) on Kronecker substitution. The question here is how to make the menu count itself evaluate the polynomial. [Godsil and Rooney](https://arxiv.org/pdf/1502.00965#page=7) concern the Sidon embedding used upstream. No priority or new graph theorem is asserted.

For this group use d pad sites per end and total deficit d≥4. In EndTrim.Tags, p,q,r denote the three inserted B run lengths. Here q has a different role from half the deficit in the release. The old relation original is explain with all three parameters d. Fixed site order and word equality are essential. No symmetry or marker placement conditions on the middle are required.

TRIMS.md gives the initial derivation. ONE.md describes the shorter verified construction. A fresh Sol challenger examined the cutoff and digit width. A separate Sol type audit covered the entire chain including the distinct-word bijection, parameter map and limits of the result. Costs unknown. All results concern the ordered mathematical model. M279 separately exercises LF storage. No native counting engine, empirical speed, parsimonious reduction or machine-checked #P theorem is claimed.

## Machine checked

For every middle M and every d≥4, oneCall recovers U from exactly the distinct answer for instanceWord at deficit d. extractCount allows any n for which 12 times the original total count is below 2^n and any final run of length at least 3n. The explicit instance has exactly 7P+2d+6 floor(log2 d)+31 sites for middle length P, at most 7(P+2d)+31 by sizeBound. See ONE.md for a worked query.

## Mathematical consequence and obligations

The verified Round 16 Algebra release uses the three counts only through U, then rounds and extracts a digit. Its instances have d=2q≥4. Substituting the proved identity yields a one-call polynomial-time reduction conditional on the remaining released argument. Writing the new sequence costs linear space and the count has at most one bit more than the site count. Computing the three low digits uses integer operations of polynomial bit cost. The Lean theorem states the exact identity and size bound. It does not yet formalize the endpoint graph bijection, marker placement, intersection spectrum, truncation arithmetic or complexity reduction. The independent auditor confirmed this limit.

## Implementation tested separately

The control wrote the generated menu lists for 40 cases and their deficits as LF records, using a guarded batch in a disposable Vepo repository after the history fixture. It checked all paths and exact readback at the returned full revision. First saved disposable ID fa007b890582cad599f7354bbfb9b5b407a2df14e850ae91451ee65045bf50ef. Later IDs are in group.log and controls.log. The independent automaton counted query and original trimmed words. Lean decoded all 40, including six positive answers, range zero to 225. Total 211,899 parser subset visits. No large graph was allocated.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3632 from 9c5aa1571ce6211ee83d2a00e2537ebcbaec25591ddc8c4c512fd71a34b3523a to 38c7cd7ca52ddb575ae297803549bff083b5273b25fcf0efed3b441e1d973d0d. Sync and all 1751 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,443 modules and 5,748 named theorems. Overlapping counts include propext 5,483, Classical.choice 4,963, Quot.sound 5,198. 259 axiom-free. Six controls passed after fresh build of 150 modules. ONE.md returned 100, 1 and 1. oneCall uses propext, Classical.choice and Quot.sound. Grouped disposable replay at b317f8d9d0a4a6db0feed6df2cd576e9f0f9f310b3872f70ebcaf2aea51423ea.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-tagone/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/tag_one_control.py
    CHECK_CHANGED_FILES="$(vepo ls 38c7cd7ca52ddb575ae297803549bff083b5273b25fcf0efed3b441e1d973d0d research/lean)" vepo check

    python3.13 -B research/lean/tag_controls.py

Next verify the remaining arithmetic and graph obligations independently.
