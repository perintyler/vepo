# 273. A single count for the mixed trim statistic

20 December 2026 UTC. Round 16 Algebra SHA-256 385031d1c34ed61b8be12ad5701e1b7511dda6334ad0d6b47978e50de0715ae8, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02.

## Model and sources

EndTrim uses false for A={0,00} and true for B={00,01}. Emit words as lists of Boolean bits in site order, allowing each menu occurrence an independent choice. Deficit d counts short A sites. The fixed output length is twice the site count less d. A pair (i,j) records left and right pad deficits. Different explanations of one word can have different pairs. Compare the release sections on pinning and parity. For equal capacity 2q and d=2q the original counts F(1,0), F(0,1), F(0,0), F(1,1) correspond to amount with remaining capacities (2q−1,2q), (2q,2q−1), (2q,2q), (2q−1,2q−1). The signed difference U is signed at predecessor capacities.

[Karp, Luby and Madras](https://www.math.cmu.edu/~af1p/Teaching/MCC17/Papers/KLM.pdf#page=4) treat union cardinalities for overlapping sets in approximation. Here we count unions exactly for specific bit masks, distinguishing common words from common derivations. For coefficient packing compare [Harvey, §§1 and 3](https://arxiv.org/pdf/0712.4046) on Kronecker substitution. The question here is how to make the menu count itself evaluate the polynomial. [Godsil and Rooney](https://arxiv.org/pdf/1502.00965#page=7) concern the Sidon embedding used upstream. No priority or new graph theorem is asserted.

Fresh Sol statement critique and independent type audits covered M269–273. Costs unknown. TRIMS.md records the new derivation. This abstract counting problem has no native solver correspondence test in this group. No Rust behavior, runtime guarantee for brute-force enumeration or formal #P reduction follows.

## Machine checked

For a fixed word restrict pad pairs to a right interval and form three left interval indicators via EndTrim.Tags.tag. Tag s permits a left deficit from s through s+d−2. tagRule proves a linear combination of the coefficients in TRIMS.md detects exactly left deficits {0,d}, provided d≥3. isolate takes the full right range less both restrictions, eliminating the possible false positives. valueLaw and projection prove the aggregate equals signed. At this checkpoint the encoding and decoder are separate mathematical and finite results.

## Construction and independent challenge

See TRIMS.md for the full argument. Insert two B runs among the left pads and one on the right. Use the low three signed digits in a sufficiently large radix. This would substitute one count for the three queries used in Round 16 because the subsequent reduction uses only their signed statistic. This implication depends on the released hardness argument. Neither practical cost nor parsimonious reduction is asserted.

Run python3.13 -B search.py here to repeat the exploratory linear system on relative offsets and translations. It found a conflict with one run per side and solutions with two on one side. Checking weights pointwise removed the need to assume a fixed shortening contour. A separate critic independently derived the left polynomial. Its left-only argument did not exclude extra words with no (0,d) explanation. For M=B^10 ABABA B^10 and d=4 the control constructs a specific word with pairs exactly (0,2),(4,0). This disproves left-only identification with U or set containment in V. It does not alone compare aggregate sizes. The right run resolves the ambiguity. A second reviewer checked all multiplicities and the fixed-slice argument.

The independent parser compared 55 counts at d in {4,5,6}, including two positive U cases, with the predicted polynomial and literal trims. The initial short middles all had U=0. Adding two longer controls detected positive results. The deliberately wrong base failed 49 times. The final 223,311 parser subset visits are deterministic operation counts. No practical bound on automaton size follows.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3630 from e15d9eb73ef80951b48b949e8a6bc949597777003144c8e2ad0f3853c545a1a6 to 9c5aa1571ce6211ee83d2a00e2537ebcbaec25591ddc8c4c512fd71a34b3523a. Sync and all 1720 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,420 modules and 5,672 named theorems. Overlapping counts include propext 5,408, Classical.choice 4,894, Quot.sound 5,134. 258 axiom-free. Five controls passed after fresh build of 127 modules. The TRIMS.md example gave 282 sites, length 560 and decoded U=1.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-padquery/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/end_query_control.py
    CHECK_CHANGED_FILES="$(vepo ls 9c5aa1571ce6211ee83d2a00e2537ebcbaec25591ddc8c4c512fd71a34b3523a research/lean)" vepo check

    python3.13 -B research/lean/end_controls.py

Next finish kernel checking the physical encoding and signed digit recovery.
