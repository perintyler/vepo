# Sparse integral refutations and a checker for history answers

19 December 2026. Round 2 Algebra SHA-256 9ac8ff23115483807a22451fae29c05a95a4827fc8b3976b766a95c36a35d9b1, Foundations 9f88c83504cce7c4dd848f8d26c701dfae9f304bebb2782b331a484459224970, verified manifest 125041dfad6b24c8efe66290bb6ea7b06b45449e4d6fd8e17b9f9c8021438e4f.

## Checked result

Counts.Dual.farkas and alternative give a theorem of alternatives for finite signed integer matrices A with d columns, natural demands b and natural unknowns. Either Ax ≥ b has a natural solution or a natural row weight vector y satisfies yA ≤ 0 and yb ≥ 1. Exactly one is possible. For K≥1 bounding the magnitudes in A, an infeasible system admits such a y with at most d+1 nonzero positions and every weight at most floor(sqrt((d K²)^d)). The bound is independent of demand size. Positions count list occurrences, even with duplicate names. Dimension zero is allowed with the conventional zeroth power one.

DualSharp.lean, Counts.Dual.Sharp.full and existsFull, establish sharp support on every list of distinct column names. Require the total to be positive and impose −xᵢ ≥ 0 separately on each coordinate. The total row must receive positive weight and every other row must receive at least as much. Unit weights suffice. This leaves tightness of the magnitude estimate open.

## Proof and application

* DualDerive lifts an infeasible terminal inequality through scaled Fourier–Motzkin elimination as a derivation using input rows and nonnegative integral combinations. DualWeights records those combinations as one weight list. DualLaw proves exclusion by expanding dot products in the opposite order. Demand nonnegativity permits clearing denominators. With signed demands the pair 2x≥1, −2x≥−1 is infeasible over naturals but feasible at ½, so this alternative cannot extend verbatim.
* SparseRows uses the active rows from milestone 48. If columns outnumber constraints, at least one nonnegativity bound is tight since a nonzero determinant excludes duplicate rows. Remove that coordinate and repeat. SparseWeights restores positions and bounds the surviving primal counts by the determinant estimate in dimension min(rows,columns) for K bounding coefficients and demands.
* On the dual there are d+1 inequalities. DualPositive moves a positively weighted row with positive demand to the front. DualSmall uses that weight as the positive scale and bounds a ray in the remaining homogeneous coefficient constraints. This avoids an additional dimension and removes b from the numerical estimate. DualBound transports back through the permutation and inserts zeros.
* DualCheck.verify and check are executable dot-product checks. They accept noncanonical lengths with the dot convention of zero padding and ignoring a surplus. Brief fixes the length for the bounded existence result. The finder is sound and available for the correct bit, with no size or runtime guarantee on the particular returned vector.
* HistoryReceipt.claim and finite apply this to milestone 49's one-query reduction of Round 2 Foundations substitution with Algebra's lexical scores, missing comparisons, multiplicities and separated extensions. Substitution requires visible reach equality and an infeasible tagged advantage system. Inequality admits a primal vector or, for reach disagreement, an empty list checked directly by recomputing the mismatch. The history certificate uses the dimensions of the compiled system. Construct the form with matrix from Valid and Listed data under a common Bound, or input from the finite tables. Verification of a supplied form cannot attest that it came from a given repository. No solver is used by verify. No claim of byte-format validation, storage authenticity or a concrete distinguishing extension in the vector.

The algebraic alternative is classical. Compare [Dvorak and Kolmogorov's field-based Lean development](https://arxiv.org/pdf/2409.08119) and [Isabelle's Farkas formalization](https://isa-afp.org/browser_info/current/AFP/Farkas/document.pdf). Here the integer elimination proof uses only Lean Std and gives explicit sparse natural certificates, a demand-independent dual bound and an application to both history answers. No priority claim.

## Independent pressure and checks

A fresh Sol proposed the slack-variable and Cramer argument and an attempted sharp example with rows eᵢ and −1. That example fails because the last row alone refutes feasibility. Reversing all coefficient signs gives the checked family above. A different Sol read the eleven drafts and two dependencies and separately confirmed the sqCap definition. The review identified the noncanonical length semantics, the construction boundary and the distinction between bounded existence and finder output. Costs unknown.

dual_control.py exhausts all 729 two-by-two systems with ternary signed coefficients and demands in 0..2. Independent enumeration through eight in each coordinate suffices by the earlier bound. It checks both finder paths and each returned vector directly. 309 feasible, 420 infeasible. The sharp family passed dimensions zero through eight and rejected one missing weight at four. The native chain replay supplies sorted IDs and stored parent relations. A hand-written 43-entry dual witnesses identical full tables. In a single-target projection a perturbed cost has a primal witness. Removing a reachable ID exercises the empty reach receipt. The checker rejected corrupted weights, incorrect bits, a wrong source and an invalid extra reach payload. The perturbations are synthetic table controls. No implementation proof follows.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3268 from 06f19ce0e5dee9dd871dd51342ff58b0d443c81f47c03af9102977fc233b24be to bd0c93416d0c0a14bc93be2c9ec6b463195f1266d8c09c1f3336bb94129b9074. Sync and all 474 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 395 modules, 2,049 theorems. Dependencies overlap, propext 1,927, Classical.choice 1,741, Quot.sound 1,821, 120 axiom-free.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 2
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-farkas/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/dual_control.py
    CHECK_CHANGED_FILES="$(vepo ls bd0c93416d0c0a14bc93be2c9ec6b463195f1266d8c09c1f3336bb94129b9074 research/lean)" vepo check

Next test if requiring nonempty repeated words consumes an extra support slot, and derive a target-count bound for history comparisons.
