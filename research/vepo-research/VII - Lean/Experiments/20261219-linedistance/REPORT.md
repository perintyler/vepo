# The worst violation equals the minimum repair

19 December 2026. Round 16 Possibility SHA-256 48e947695e01865b4cf47f3090cc7525fdd966213a634144ddde898183636656, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02. Round 16 Computation SHA-256 4f3198a708ea654140cfadc7f2929ef50a991451c60f6c7114faa1987db65b6c.

## Machine checked

Fix loopless ordered lots (i,j,n,w) with natural document counts and −3n≤w≤n. Include both ends of every lot on a duplicate-free vertex list. For signed v the deficit is minus the minimum cut slack from linehall. Transport.nearest and distanceLaw prove that this equals the least sum of absolute changes from v to a volume realized by any family of the prescribed LF documents. Only listed coordinates enter the distance. Outside values of v are irrelevant to these two statements.

Every unit change to a vertex coefficient can raise any given slack by at most one, since that coordinate enters the left and right capacities with opposite signs. Conversely recover generalizes the ticket induction to a possibly negative common floor on all slacks. Capacity increases with total cost at most minus the floor suffice. Applying the earlier reconstruction with these extra capacities allows charges above or below the requested volume by at most the purchased slack. This avoids assuming independent repairs for the different violating sets. Sol proposed an alternative flow and clamping argument.

## Executable consequence and controls

Transport.optimal requires v zero outside the list. The correct function tries single-coordinate unit steps until a step improves the deficit and repeats for the original deficit many steps. A move toward an existing nearest volume guarantees progress. It returns an optimal volume with short documents proved to exist. This can take multiple cuts. A fresh Sol distinguished this existence claim from a document generator.

distance_control.py made 3,492,556 direct volume comparisons for the 3,272 requests. The first repair sample reached 68. We broadened the selection to exercise exactly 100 repairs, checking actual membership and distance. The path control permits moving a charge between the two lots at the shared vertex. No change of interactions, file counts or topology is priced here.

Round 16 supplies the two choices per site and insertion/deletion prices. We use the standard LF shape AGB, AGDMM, CMMGB, CMMGDMM from preceding experiments. The fixed quotas and inverse price problem are additional here. [Ford and Fulkerson](https://web.eecs.umich.edu/~pettie/matching/Ford-Fulkerson-hitchcock-problem-1957.pdf) give the transportation method. [Lam and Postnikov](https://arxiv.org/pdf/math/0501246) study the lattice geometry of difference bounds and [Foldes and Hammer](https://www.jucs.org/jucs_6_1/monotone_horn_and_quadratic/Foldes_S.pdf) treat quadratic Boolean functions. Our specific link runs from LF tables through integral pair bounds and shared budgets to target files. No claim of a new general flow method or verification of native equality extraction. No timings. Costs unknown.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3454 from f0a3e72a80e07994c9b7c180a1f315b41aa1d8344c30e1a0e2b1eab2fc1906b3 to b38ce212a9fde81fe6544e80c88c7384708db7da422829fefad9b541ca22925e. Sync and all 983 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 840 modules, 3,701 theorems. Dependencies overlap, propext 3,498, Classical.choice 3,205, Quot.sound 3,334, 199 axiom-free.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-linedistance/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/distance_control.py
    CHECK_CHANGED_FILES="$(vepo ls b38ce212a9fde81fe6544e80c88c7384708db7da422829fefad9b541ca22925e research/lean)" vepo check

Next construct actual documents for repaired prices.
