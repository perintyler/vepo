# Exact cost of a cut through a polynomial

20 December 2026 UTC. Release checked 19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

Round 2 Foundations F05, Sharp link to degree. The matching argument relates to term rank and systems of distinct representatives in [Edmonds (1967)](https://nvlpubs.nist.gov/nistpubs/jres/71B/jresv71Bn4p241_A1b.pdf). This verification specializes to a threshold on the sum of two natural weights. It builds the matching and the shared feature representation directly, without importing general matching or matrix rank results. Independent reconstruction of the released rank bound. No novelty claim. Costs unknown.

## Machine checked

Staircase.matching pairs distinct labels from each list when the sum of their weights is at most d. For lists with no repeated labels, threshold proves feasibility at size k is equivalent to every cut j from 0 through d+1 having at least k available labels. Count left weights below j plus right weights w with j+w≤d. Equal weights are allowed. PairUp removes a kth smallest left label and a light enough right label. At every smaller or equal threshold only one counted label can be lost. For higher thresholds enough left labels remain. The cover bound works even with repeated labels. A fresh Sol challenge independently proposed pairing reversed sorted prefixes.

Staircase.cost asks for at most k arbitrary rational features of the row, with each column in their linear span on the listed rows. This is ordinary rational column rank at most k by the spanning-set definition. No free intercept. At a threshold, use unit features on cheap rows and one feature per retained column. Sharp realizes the matching with a partial permutation matrix, and independence eliminates a feature per matched row. The type auditor confirmed the different label hypotheses for upper and lower bounds.

Multilinear.degreeLE is existence of rational multilinear subset coefficients of weight at most d, on all words of length p+q. Cut.table evaluates on concatenated assignments to p and q bits. Support transfers degree to the allowed coefficient positions. ChangeBasis proves equivalence of feature budgets in both directions by transporting feature lists and recombining columns. ExactPrice bounds every table and constructs one function attaining the minimum of the threshold counts, with Pascal counts for each weight. The witness is rational valued. The second auditor stressed that a rational function presented as a quotient need not have this multilinear degree. For example 1/(1+x+y) has a nonzero mixed coefficient on the two-bit cube. Restricted promises, Boolean attainment, online storage and native behavior require further hypotheses.

## Controls

cut_price_control.py compares a direct matching search on 9,800 small weighted cases with the formula, then checks exact fractional elimination and inverse differences on 250 cube constructions against Lean, including empty bit groups. A draft elimination loop kept reading an old row after replacing the working vector. The final version indexes the updated vector and the controls were rerun. Saturating natural subtraction in the right weight test can overcount at j=d+1. At d=0 one zero-weight row and two zero-weight columns would incorrectly give two instead of one. The Lean condition uses addition. No Rust counterpart is asserted for these abstract tables.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3502 from e22d5d9f2b397db38880bb70915ab84c742c2421ef1066db606037e03aaeba36 to bd23ddfcef0f65410193497332408253cd4dd8752038e10a6ff21643c0eef1f3. Sync and all 1106 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 950 modules, 4,169 theorems. Dependencies overlap, propext 3,948, Classical.choice 3,585, Quot.sound 3,753, 217 axiom-free.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261220-cutprice/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/cut_price_control.py
    CHECK_CHANGED_FILES="$(vepo ls bd23ddfcef0f65410193497332408253cd4dd8752038e10a6ff21643c0eef1f3 research/lean)" vepo check

Next test how much width remains for Boolean outputs.
