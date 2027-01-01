# One missing dependency. When does identification almost pay for acquisition?

Let M be the number of distinct nonempty path sets that a single stable object failure could hide. No loss is also possible. A query selects any subset of the paths and returns all their arbitrary stable named payloads if every path is readable, otherwise one anonymous erasure. Recover the missing set and all readable labels. Distinct objects with the same footprint need never be distinguished. This is an abstraction requiring a known footprint map. A native missing-object message does not supply this map by itself.

**If every pair of footprints is nested or disjoint, adaptive cost is between ceil(log2(M+1)) and that number plus one.** For a full binary tree of height h≥2 with one footprint at every node (all descendant leaves), the exact cost is h+2 adaptive and 2h fixed. With arbitrary crossings, even one circular interval of loss can require a linear number.

## Longest paths and alphabetic coding

Fixing all payloads to zero gives the binary information lower bound. In the inclusion forest of nonempty effects, continue each internal node down a tallest child, decomposing the nodes into disjoint chains ending at minimal sets. A chain below a side branch is strictly shorter than its ancestor chain. Sort by decreasing chain length. A prefix therefore contains all ancestor chains of every included chain.

To ask whether the lost set is in a prefix, query all paths outside the union of sets in the remaining chains. Those remaining sets cannot trigger erasure. Each included chain has a nonempty bottom disjoint from all remaining sets, so a loss anywhere on that chain triggers erasure. Including residual paths permits internal nodes with elements in no child and also paths outside the forest.

Give each chain of length r an aligned block of size 2^ceil(log2(r+1))≤2r and append one position for absence. Nonincreasing powers of two align automatically by cumulative sums. The total W is ≤2M+1. Binary search using prefix probes locates a block of size w in at most ceil(log2 W)−log2 w probes. Think of the blocks as prefixes inside a padded binary address space. Absence requires a successful probe of all paths to separate it from the last chain, collecting all labels. With M=0 use one direct query.

In a known chain order losses by inclusion, then append one dummy largest index. Query the complement of loss j to ask whether the true index is at most j. A binary search uses at most log2 w probes. Each true j is separated from its successor by testing pivot j, hence its complete readable complement is acquired. Empty complements are free. The dummy ensures the largest loss has this witness whenever needed. The specialized implementation also shortens chains, singleton families and small direct sweeps. For background compare [Hu and Tucker's alphabetic codes](https://epubs.siam.org/doi/abs/10.1137/0121057). Here ordering itself must be implemented by legal disjunctions and the terminal search must deliver payloads.

## Binary trees

There are n=2^h leaves and 2n possible states counting absence. Suppose h+1 adaptive probes suffice. On all-zero payloads the decision tree must be perfect. Each pair of sibling terminal losses must be comparable by inclusion. If incomparable, the final erasing answer would leave unread some required path in the other loss but outside the true one. It could not have been read earlier in their common transcript. Flipping its payload proves impossibility.

Thus no final pair can have two singleton losses. There are exactly n singleton states, forcing one per pair. Every earlier subtree has equally many singletons and nonsingletons. A first erasure must cover exactly n/2 leaves and n nodes including all ancestors of the selected leaves. Their binary trie has 2p−1+u nodes for p selected leaves and u one-child nodes. Hence u=1. Omitting exactly half the full-depth leaves with a single one-child node forces it to be the root. The first query is a whole half.

Following erasure, a second erasure must cover n/4 leaves of that half and n/2 candidate nodes. One is the root. The trie inside the half would then have 2(n/4)−1 nodes and no one-child node. This is impossible since all its leaves have full depth yet only half the leaves of that half were selected. Thus h+2 is necessary, matching the chain bound. The argument requires h≥2. For height one two singleton probes suffice.

For fixed probes every leaf needs a query including it but avoiding each of its h ancestor sibling subtrees. They are necessary by independent payload flips. Each query covers at most n/2 of these nh requirements. If it meets both halves, apply induction separately with no contribution at the root. If confined to one half, the root contributes the number selected. Below it, each maximal empty child next to a nonempty child contributes at most its own size by equal subtree sizes. These empty children are disjoint and unselected, giving the bound. For sufficiency use both literals of each binary address position. For any readable leaf outside a lost subtree, some prefix bit differs and its corresponding probe returns that leaf. Missing paths are exactly those never returned.

## Controls and limits

Increasing prefixes as loss sets require n fixed probes on n leaves. Each adjacent pair of states needs a probe with that specific minimum index. Adaptive threshold search takes ceil(log2(n+1)) when all prefixes including the full loss are allowed. For any M distinct ordinary interval losses, sorting by left endpoint and allocating a power-of-two block per distinct start with r possible ends costs ≤2r slots per group before alignment. Rounding each offset up to a multiple of its own block size wastes less than its size. Append absence. Thus ≤ceil(log2(4M+1)) adaptive probes suffice. Prefix path queries locate the start group and the same chain search collects labels. This interval extension is analytic only.

In contrast, the n complements of singletons are each unions of at most two intervals, even one circular interval. Add full loss. On its all-erasure path every singleton probe is necessary to distinguish the state in which that one path is readable. Thus n probes are necessary and sufficient despite only n+2 states including absence. Stability and the one-object premise do not control the geometry. The Director's retained result separately requires care about the horizon over which labels are considered available.

## Checks

A fresh Sol challenger supplied the fixed charging argument and the final-pair obstruction. The lead and reviewer extended the trie count and the reviewer confirmed the chain construction. A dynamic program over feasible losses and unread paths compared the compiler on all 16,010 laminar families over one through five paths (42,440 memo states). The initial program wasted one query on the two-leaf tree. Specialized controls repaired this. The final plan was optimal in 7,322 families, one over in 8,688. Full trees through 256 leaves matched h+2 for h≥2. No actual native failure was injected. Unknown inference costs.

Python 3.13.12, clean CLI/MCP 2bb27f6, Git d6036f206787580a4b0f6d8548b43e1579589ecf. Saved 76c9776cbc90b85c8d093b5a0d05c2b211daa3267d85845933eff82708288e1b from f5c6823f5dba68d1d22b85989b3b2e829b2c0ff28d5138c71dd2da8f92cd7a94. Scoped cargo fmt, native syntax and twenty-one Python tests passed. No Rust tests selected. In Experiments/F17-outages verify manifest 05c99ad3713fa44f84ab4f607c8f8df69b3a05ab400f630dc6bd69abd73298b7 and run with pipe failure propagation

    shasum -a 256 -c EVIDENCE.sha256
    python3.13 -B test_outages.py -v
    python3.13 -B replay.py | diff - final.txt

Next quantify how much extra synchronization is necessary to reduce the path-volume overhead of the logarithmic strategy.
