# Exact identification and linear prices for independent thresholds

20 December 2026 UTC. Release checked 19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

Round 2 Foundations F05, One construction, three prices. [Rota, §3](https://webhomes.maths.ed.ac.uk/~v1ranick/papers/rota1.pdf) gives the incidence algebra method. Reversing the queries turns the comparator table into the zeta matrix of a product of chains. Here ProfileBasis and ProfileWidth yield pointwise lower bounds with an explicit identifying set. This verifies and extends the released equal power-of-two price formulas. No native or timing claim. Costs unknown.

## Machine checked

Comparator.Grid ds is a tuple whose coordinate with parameter m takes values 0 through m inclusive. Thus ds records maxima, one less than the respective level counts. The empty tuple has one possible value. A probe has the same type as a state. Pass is the conjunction of x+y<m+1 in each coordinate. Count, allStates and rows give the exact number of distinct rows, the product of the level counts. The reversed value witnesses the least positive row of each axis threshold. The maximum state is bare. A pair on opposite sides of a threshold witnesses that its nonzero axis probe is forced.

Forced proves a fixed list recovers every state iff it includes every nonzero axis probe. Optimum gives the resulting sum of maxima. LinearPrice and freeConstant show that arbitrary shared rational features with homogeneous linear decoding need exactly the product of level counts. With an uncharged constant feature the minimum drops by one. Prices instantiates all four formulas for 2k coordinates each with 2^b levels, including zero k or b. A fresh Sol auditor confirmed the scope. This step assumes the comparator law and fixed access. See literalgrid for the file construction and bisection for adaptive costs.

## Controls

The critic independently confirmed the adjacent-pair witness and suggested checking the smaller axis-only column rank. comparator_control.py checked all essential probes by deletion, the full rank and the axis-plus-truth rank using exact fractions over 34 grids with 3,922 cells. The independent 4 by 4 table has rank 16 and restricting hidden tuples to the diagonal gives rank 4. These results require the stated domain. They say nothing about bit encoding costs for features.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3484 from a9fb959a62bd2ff7cf0c6819f1338de334df514dc9890c7f4397e9ad6ab00014 to 4307b1756b1751feb39640b506889f5070c5fde33fe93e53a34015e375c16326. Sync and all 1066 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 914 modules, 4,013 theorems. Dependencies overlap, propext 3798, Classical.choice 3449, Quot.sound 3610, axiom-free 211.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-comparator/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/comparator_control.py
    CHECK_CHANGED_FILES="$(vepo ls 4307b1756b1751feb39640b506889f5070c5fde33fe93e53a34015e375c16326 research/lean)" vepo check

Next verify the physical literal construction.
