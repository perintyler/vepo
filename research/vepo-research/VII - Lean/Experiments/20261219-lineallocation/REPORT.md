# Shared vertex budgets by bipartite allocation

19 December 2026. Round 16 Possibility SHA-256 48e947695e01865b4cf47f3090cc7525fdd966213a634144ddde898183636656, verified manifest 74ffe160591c36943e37cb4fe773ac586f07955c36106b7466e0fcfdda3c1a02. Round 16 Computation SHA-256 4f3198a708ea654140cfadc7f2929ef50a991451c60f6c7114faa1987db65b6c.

## Machine checked

A lot specifies two distinct equality bits i,j, a number n of standard Round 16 documents and a fixed interaction parameter w with −3n≤w≤n. Each document consumes one occurrence at each endpoint. In the ordered relative price vector (2x,2y,2(x+y−w)), charge x to i and y to j, so bit i occupies the second argument. A signed integer request v gives the desired sum at every vertex. Lots may repeat and the graph may have odd cycles. Allocation.documentLaw proves that there exists an ordered block of exactly n file targets per lot meeting all requests iff the following integer allocation is possible. WriteFiles gives witnesses with each target length at most eight.

For a lot set L=max(−2n,w−2n), U=min(2n,w+2n), D=U−L and C=max(0,D−3n). Both contributions must belong to [L,U] with difference at most 3n in magnitude. A vertex has a left capacity v−sum L and a right capacity sum U−v. Create a supply C for each orientation of each lot. The i→j supply may split between the left capacity at i and the right capacity at j. Allocate both supplies fully with nonnegative remaining capacities.

For necessity an incidence x can accept min(C,x−L) on its left. The right capacity of the opposite endpoint accepts the remainder. For sufficiency a given split consuming a on the left and b on the right permits any contribution between L+a and U−b. This interval is nonempty since a+b≤2C≤D. Assemble uses the available slack at both endpoints to combine that interval with the rest of the graph. The proof works even when the two budgets have extra slack, useful for distance questions. This is the bipartite transportation formulation suggested by Sol in place of my proposed high/low classification. See [Ford and Fulkerson](https://web.eecs.umich.edu/~pettie/matching/Ford-Fulkerson-hitchcock-problem-1957.pdf) on the transportation method. The contribution here is the reduction from the LF feasibility bounds.

## Controls and scope

CheckLaw certifies the finite split enumerator for good lots, with both endpoints included and nonnegative budgets off the listed vertices. At the exact budgets v must vanish outside. A fresh Sol confirmed the orientation and hypotheses. allocation_control.py checks 3,272 requests on eight graphs, including odd cycles, a repeated pair and the empty case. It compares direct LF table sums, all forced-supply inequalities and Lean enumeration. All agree, 3,002 feasible. A path with w=1 on each edge has charges (0,3) and (−1,0) requiring more than one copy on the first edge separately. Moving the middle vertex charge to obtain (0,1),(1,0) gives the same totals with one file per edge.

No selection of an optimal graph or quota vector. No proof yet in this step of the forced-supply criterion. The file counts and interactions are inputs, and native equality extraction remains separate. Costs unknown.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, Git d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP 2bb27f6. Guarded op 3441 from d48fa184c416a3a55ac2bf94200e8a43b39bb0ee8444737972f7e6cdf665db5d to f0a3e72a80e07994c9b7c180a1f315b41aa1d8344c30e1a0e2b1eab2fc1906b3. Sync and all 955 paths verified at full ID by bytes and mode. No recurring Vepo failure in usage. Formatting passed with host lock advisory and no Rust tests selected. Lean 4.37.1 Std from the pinned wrapper, clean builds and axiom inventory in clean.log. 815 modules, 3,642 theorems. Dependencies overlap, propext 3,439, Classical.choice 3,157, Quot.sound 3,282, 199 axiom-free.

    set -eo pipefail
    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 16
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-lineallocation/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/allocation_control.py
    CHECK_CHANGED_FILES="$(vepo ls f0a3e72a80e07994c9b7c180a1f315b41aa1d8344c30e1a0e2b1eab2fc1906b3 research/lean)" vepo check

Next replace exhaustive splits by one minimum cut.
