# 282. Direct extraction with three signed errors

20 December 2026 UTC. Round 16 Algebra SHA-256 385031d1c34ed61b8be12ad5701e1b7511dda6334ad0d6b47978e50de0715ae8, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02.

## Model and sources

EndTrim uses false for A={0,00} and true for B={00,01}. Emit words as lists of Boolean bits in site order, allowing each menu occurrence an independent choice. Deficit d counts short A sites. The fixed output length is twice the site count less d. A pair (i,j) records left and right pad deficits. Different explanations of one word can have different pairs. Compare the release sections on pinning and parity. For equal capacity 2q and d=2q the original counts F(1,0), F(0,1), F(0,0), F(1,1) correspond to amount with remaining capacities (2q−1,2q), (2q,2q−1), (2q,2q), (2q−1,2q−1). The signed difference U is signed at predecessor capacities.

[Karp, Luby and Madras](https://www.math.cmu.edu/~af1p/Teaching/MCC17/Papers/KLM.pdf#page=4) treat union cardinalities for overlapping sets in approximation. Here we count unions exactly for specific bit masks, distinguishing common words from common derivations. For coefficient packing compare [Harvey, §§1 and 3](https://arxiv.org/pdf/0712.4046) on Kronecker substitution. The question here is how to make the menu count itself evaluate the polynomial. [Godsil and Rooney](https://arxiv.org/pdf/1502.00965#page=7) concern the Sidon embedding used upstream. No priority or new graph theorem is asserted.

For finite inclusion–exclusion compare [Naiman and Wynn, 1997](https://projecteuclid.org/journals/annals-of-statistics/volume-25/issue-5/Abstract-tubes-improved-inclusion-exclusion-identities-and-inequalities-and-importance/10.1214/aos/1069362380.pdf#page=1), abstract on improved bounds. We use elementary Bonferroni bounds. The independent contribution here is their formal integration into a direct decoder with signed residuals. No assertion of novel inequalities.

In EndTrim.Layers the release's P becomes ms.length. Write P below for the common width ms.length−q. D counts A in ms. K is a replication parameter. Deficit is 2q. The two endpoints are required explanations and shifts lists interior indices 1 through q−1. Layer j adds j interior shifts, hence release k=j+2. Write h(j)=(j+2)(j+1)/2. LAYERS.md gives the full arithmetic.

Fresh Sol challenge independently found the signed bias, the unit-width obstruction, the zero-interior exception to graph doubling and the danger of modulus wrap. A separate fresh Sol type audit confirmed the orientation and bounds, emphasizing the conditional intersection law and the distinction between arbitrary error intervals and realizable menu errors. Costs unknown. The controls exercise Lean arithmetic and combinatorics. No production counting operation is implicated. None of these six results establishes an unconditional graph reduction, complexity classification, practical file sizes or Rust correspondence.

## Machine checked and bounded controls

LayerScalar through LayerRule. scalar assumes a target m in [0,M), an oriented truncation Y and a last layer Z. Require WM dividing Y−Z, 0≤Z−mW≤H, 0≤Y−(−1)^n V≤J, 0≤V−U≤C, and H+J+C<W. Recover m by adding J for odd n or J+C for even n to (−1)^n U, then dividing and reducing as in M281. The resulting residual lies in [0,H+J+C]. layerRule discharges the scalar conditions from individual divisibilities, exact complete prices, upper bounds on incomplete prices and on the next layer, a noise bound and room for the layer count. This is sufficient. It allows loose bounds and does not claim joint attainability.

All 23,760 combinations in the bounded integer test decoded correctly. Always adding W/2 failed on 3,780 of them. This control allows variable charge sizes beyond the later quarter budgets. The result leaves the released small-error rounding argument intact. Corrected explicit integer types in the draft control.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3634 from 38c7cd7ca52ddb575ae297803549bff083b5273b25fcf0efed3b441e1d973d0d to fd66797e8b367f4069a6b5418c8fce3110d80c41fec7a1f21ee8295fda8259e5. Sync and all 1775 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,459 modules and 5,803 named theorems. Overlapping counts include propext 5,536, Classical.choice 5,011, Quot.sound 5,248. 260 axiom-free. The six headline results use all three standard axioms. Six controls passed after a fresh build of 166 modules.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-shiftprice/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/layer_scalar_control.py
    CHECK_CHANGED_FILES="$(vepo ls fd66797e8b367f4069a6b5418c8fce3110d80c41fec7a1f21ee8295fda8259e5 research/lean)" vepo check

    python3.13 -B research/lean/layer_controls.py

Next instantiate the intersection prices.
