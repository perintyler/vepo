# 291. A conditional graph decoder and a distance list

20 December 2026 UTC. Round 16 Algebra SHA-256 385031d1c34ed61b8be12ad5701e1b7511dda6334ad0d6b47978e50de0715ae8, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02.

## Model and sources

EndTrim uses false for A={0,00} and true for B={00,01}. Emit words as lists of Boolean bits in site order, allowing each menu occurrence an independent choice. Deficit d counts short A sites. The fixed output length is twice the site count less d. A pair (i,j) records left and right pad deficits. Different explanations of one word can have different pairs. Compare the release sections on pinning and parity. For equal capacity 2q and d=2q the original counts F(1,0), F(0,1), F(0,0), F(1,1) correspond to amount with remaining capacities (2q−1,2q), (2q,2q−1), (2q,2q), (2q−1,2q−1). The signed difference U is signed at predecessor capacities.

[Karp, Luby and Madras](https://www.math.cmu.edu/~af1p/Teaching/MCC17/Papers/KLM.pdf#page=4) treat union cardinalities for overlapping sets in approximation. Here we count unions exactly for specific bit masks, distinguishing common words from common derivations. For coefficient packing compare [Harvey, §§1 and 3](https://arxiv.org/pdf/0712.4046) on Kronecker substitution. The question here is how to make the menu count itself evaluate the polynomial. [Godsil and Rooney](https://arxiv.org/pdf/1502.00965#page=7) concern the Sidon embedding used upstream. No priority or new graph theorem is asserted.

For finite inclusion–exclusion compare [Naiman and Wynn, 1997](https://projecteuclid.org/journals/annals-of-statistics/volume-25/issue-5/Abstract-tubes-improved-inclusion-exclusion-identities-and-inequalities-and-importance/10.1214/aos/1069362380.pdf#page=1), abstract on improved bounds. We use elementary Bonferroni bounds. The independent contribution here is their formal integration into a direct decoder with signed residuals. No assertion of novel inequalities.

In EndTrim.Layers the release's P becomes ms.length. Write P below for the common width ms.length−q. D counts A in ms. K is a replication parameter. Deficit is 2q. The two endpoints are required explanations and shifts lists interior indices 1 through q−1. Layer j adds j interior shifts, hence release k=j+2. Write h(j)=(j+2)(j+1)/2. LAYERS.md gives the full arithmetic.

Graph convention in EndTrim.Layers.Graph. The release vertex count is m here. Use n for the desired clique size, vertices 0 through m−1 and a relation G inspected only in increasing order. Each increasing clique represents one subset. The ruler is the release polynomial. Replace 4(1+max r) by L=4(m+1)³, including the empty graph. Set s=L(g+1), q=10s, a(i)=4s+(g+1)r(i) and other(i)=q−a(i). The allowed gaps are q, a(i), other(i) and a(j)−a(i) for i<j<m with G i j. See GRAPH.md.

Independent Sol challenge identified the fixed empty selection, the vacuous above-range case, minimum allowed spacing and the need for an explicit g to claim a polynomial construction. The type reviewer confirmed the two-way graph transport and that Layout remains conditional. A further Sol audit checked the executable distance list and its exact scope. All costs unknown. Small deterministic mathematical tests here have no corresponding native Vepo graph operation. Nothing here certifies a production implementation, a running time or a full complexity classification.

## Machine checked and bounded controls

GraphDecoder, GraphRaw and GraphDistances. For 1≤n≤m and Layout, graph recovers cliques m n G from the distinct count at deficit 2q for single. Here t=m+4, g=64t⁵. Layout still requires exact marker count, Guards and the intersection Model. In particular the theorem supplies no witness middle yet.

For Boolean input E use G i j iff E i j is true. distanceLaw and uniqueDistances certify exactly one list occurrence per allowed value. rawSize bounds the pre-deduplication length by h(m), and distanceCap proves twice the final length at most (m+4)². Hence K copies of each distance use at most D markers in pairs. This is capacity only. The final Sol reviewer explicitly checked this distinction.

The control confirmed all 76 small graph lists and budgets without constructing large words. Replacing the capacity factor (m+4)² by m² failed for all 76. The worked three-vertex path in GRAPH.md illustrates the boundary cases.

The private module collision guard rejected the draft name GraphQuery before any project file was copied. This name already belongs to the query DAG library. Renamed the new unit GraphDecoder and rebuilt its dependents. The existing source was preserved.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3636 from fd66797e8b367f4069a6b5418c8fce3110d80c41fec7a1f21ee8295fda8259e5 to 859b7a192c0383b908b06b5a7a639b7d917a4a6b5b7e834c9ad68f32754eb361. Sync and all 1799 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 1,475 modules and 5,856 named theorems. Overlapping counts include propext 5,588, Classical.choice 5,058, Quot.sound 5,298. 261 axiom-free. See clean.log for each declaration. Six controls passed after a fresh build of 182 modules.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-shiftgraph/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/graph_query_control.py
    CHECK_CHANGED_FILES="$(vepo ls 859b7a192c0383b908b06b5a7a639b7d917a4a6b5b7e834c9ad68f32754eb361 research/lean)" vepo check

    python3.13 -B research/lean/graph_controls.py

Next prove the word intersection law from marker geometry.
