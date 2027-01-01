# Exactly 93 fixed versus 87 adaptive checks

On the 021 acquisition game it takes **93** probes in the smallest single batch guaranteeing a trillion mutually independent choices after any two negative answers. Six probes are saved by the optimal adaptive policy of repair62. Measuring keys only, the policies trade that difference for sequential dependence. No native latency or parse speedup is claimed. The historical four-negative trace is outside the promise. No parser labels are used in optimization.

Private 64fa4b651045adefa999f468403527c931f3f2b807fb38b441e239f18ae0edc5 on d6036f206787580a4b0f6d8548b43e1579589ecf. Git 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b + d6036f206787580a4b0f6d8548b43e1579589ecf → 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94. Same frozen menus as minimax59 and support63. Lexical constraints and maximum edit distance 12263, with a free baseline of 12243. Only measured path-projection evidence under this contract is covered.

## Quantifying failures while preserving recourse

By support63 only 129 optional choices on 24 paths need consideration. The union avoids every rectangle. Some optimal batch uses a prefix of the sorted prices on each path, since a replacement by a cheaper option works under corresponding transposed failures. At fixed local failure count j, deleting the first j purchased options minimizes the available count at every local price simultaneously. These reductions preserve the optimum but do not count all labeled batches.

Compile a decision diagram for pairs (k,j) of local purchases and failures. Each prefix maintains a Pareto list of (remaining edits e, required suffix size v), initially (20,10^12). At a local price c with x available values including free offers, replace this by (e−c,ceil(v/x)). Enumerate the distinct price thresholds. Discard labels needing more volume than the exact all-available suffix optimum, or with no more budget and no smaller requirement than another. The list represents the disjunction of every possible local price allocation made so far. Keeping the disjunction is critical, since the allocation may depend on future failures. At the end accept if any label remains. Memoize these transitions and merge isomorphic nodes by level.

Now translate each paired node with a remaining failure allowance f into a node over k alone. Its kth child is the intersection of translated children (k,j) at allowance f−j for j from zero through min(k,f). Their intersection requires a common suffix of purchases, while keeping price decisions separate by outcome. Induction gives exactly the batches that survive every allowed pattern. Memoized pairwise intersection is [Bryant's Apply](https://aima.eecs.berkeley.edu/~russell/classes/cs289/f04/readings/Bryant%3A1986.pdf) on finite-domain ordered diagrams. Compute minimum total purchases and number of accepted count vectors by a final pass. This combines [recoverable selection](https://www.sciencedirect.com/science/article/pii/S0166218X17304006) with file budgets and universal independent products. Both stages can require exponential space.

## Evidence and controls

|Allowed negatives|Minimum purchases|Accepted price-prefix vectors|
|---|---:|---:|
|0|74|1059124494712|
|1|82|35582254736|
|2|93|570753024|

Domain size 658108519211335680 distinct purchase count vectors, after symmetry and dominance, distinct from complete software states and from actual work. Three orderings agreed. Smallest files first took 4559 compiled frontier states, 11481 cumulative frontier labels, 2397 pre-quantification nodes, 3618 new post-quantification nodes including intermediate intersections, 94633 outgoing entries and 306964 local label-threshold pairs. Lexical order took 17745 frontier states and 63641 intersection subproblems. Earlier projection cost 3470301 convolution pairs and source preparation was separate.

Three reverse-deletion greedy runs ended at 95,95,99. The independent integer budget verifier checked all 105 distinct worst allocations of two losses including same-file failures per optimum witness. All three gave minimum volume 1066623344640 or higher. Sol batch64 advised verifying every scenario with an integer solver and allowing independent recourse. Tiny seed 6401, 110 cases, 16183 attack checks and 22077 explicit price assignments compared arbitrary labeled subsets and failures, prefix counts and optimal witness, all agreed.

CPython 3.13.12. Replay bash "$E/replay.sh" for E naming batch64. Syntax and components tested. Evidence 0f6cfe17b33583d49c1073f25a69b374335d2468924443c363ddee9aeaae3b75, support63 59c5d3d95ba2fc4b961a41a2c13af919f6eb3ac8e2e16893d27258a896e83640 and repair62 4944a647e05ef734e6daabf92d3a8a4773a040be3268e7d081b31e0d708a1bc5.

Next make the menu reduction and robust batch solver usable from pinned source bytes. Test whether all projections can be extracted in one pass.
