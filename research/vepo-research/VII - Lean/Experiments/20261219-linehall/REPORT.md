# One cut decides exact file feasibility

19 December 2026. Round 16 Possibility SHA-256 48e947695e01865b4cf47f3090cc7525fdd966213a634144ddde898183636656, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02. Round 16 Computation SHA-256 4f3198a708ea654140cfadc7f2929ef50a991451c60f6c7114faa1987db65b6c.

## Machine checked

A ticket has two ports, one left and one right, and a natural supply to distribute integrally between them. Either share can be zero. Copies of the same ticket count separately. For a subset of left ports and a subset of right ports, subtract all supply with both ends selected from the sum of selected signed capacities. Transport.splitLaw proves allocation iff the minimum of this slack is nonnegative. Require distinct indices in the port list, all endpoints present and nonnegative capacities outside the list. A negative capacity is detected even if the opposite side is empty. The empty selection gives zero.

For sufficiency remove a unit and debit one of its two ports. If both choices fail, each has a tight set containing that endpoint and excluding its mate. The contained supply is supermodular, and crossing this particular ticket makes the union plus intersection inequality strict. The two tight sets cannot coexist. Induct and put the unit back. Sol independently proposed this argument. Necessity sums the two shares at selected ports.

Transport.strongest certifies the actual slack and minimizing masks returned by test. The network represents −wxy by a constant −w and two capacity-w arcs from source to x and x to y for source-side bits. Signed unary prices use offsets. One verified flow optimization suffices. This returns a violating subset on failure. Constructing files is separate.

## Application and controls

Transport.singleCut combines this with Allocation.documentLaw. For loopless ordered lots (i,j,n,w), n natural and −3n≤w≤n, fix exactly n documents with interaction sum w per lot, allowing parallel lots, zero quotas and odd cycles. List all endpoints without repetition in vs. Request v must vanish outside vs. The lots realize v exactly iff decideBudget has nonnegative margin. Vertex capacities are v minus the sum of lower bounds and the sum of upper bounds minus v. Each oriented ticket per lot has supply max(0,upper−lower−3n). A fresh Sol checked the scope and preconditions. margin_control.py compared direct price sums, exhaustive subset slack and returned minimum with its masks across 3,272 requests on eight graphs, 3,002 feasible. The path redistribution test guards against fixing charges independently.

Round 16 supplies the two choices per site and insertion/deletion prices. We use the standard LF shape AGB, AGDMM, CMMGB, CMMGDMM from preceding experiments. The fixed quotas and inverse price problem are additional here. [Ford and Fulkerson](https://web.eecs.umich.edu/~pettie/matching/Ford-Fulkerson-hitchcock-problem-1957.pdf) give the transportation method. [Lam and Postnikov](https://arxiv.org/pdf/math/0501246) study the lattice geometry of difference bounds and [Foldes and Hammer](https://www.jucs.org/jucs_6_1/monotone_horn_and_quadratic/Foldes_S.pdf) treat quadratic Boolean functions. Our specific link runs from LF tables through integral pair bounds and shared budgets to target files. No claim of a new general flow method or verification of native equality extraction. No timings. Costs unknown.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3454 from f0a3e72a80e07994c9b7c180a1f315b41aa1d8344c30e1a0e2b1eab2fc1906b3 to b38ce212a9fde81fe6544e80c88c7384708db7da422829fefad9b541ca22925e. Sync and all 983 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 840 modules, 3,701 theorems. Dependencies overlap, propext 3,498, Classical.choice 3,205, Quot.sound 3,334, 199 axiom-free.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-linehall/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/margin_control.py
    CHECK_CHANGED_FILES="$(vepo ls b38ce212a9fde81fe6544e80c88c7384708db7da422829fefad9b541ca22925e research/lean)" vepo check

Next interpret margin as minimum repair distance.
