# Exact reachability by removing unusable local configurations

Saved 017e3d52cd8026593a0dfaf9e33f8126035c4c5f572ccc6bcb3379d12c7c746b, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence a582716fd2deb7434bfa7250412e0cabce42929d81102b60f15f2d2dc58f37d1.

## Abstract result

Consider finitely many modules with a fixed sink. Each module has an explicit undirected graph of local configurations. Each configuration delegates to one other module or the sink. There may be several configurations with the same target. A global selection is valid if all delegations reach the sink. A transition changes one local configuration along an allowed edge, keeping validity. The reachable component from a valid start can be represented exactly by one subset per module, together with the original validity condition. Compute it as follows.

1. Start with every choice. At module i delete each choice i→j for which j cannot reach the sink in the union of remaining arcs avoiding i. Retain only the connected component of the initial choice among the survivors at i.
2. Repeat to stability. Each strict round removes a choice. A valid destination is reachable exactly when every entry survives.

This is polynomial in explicit local input size even when the product is exponential. Necessity follows inductively. Every reachable state's suffix from j avoids i, and every transition projects to either no change or a local edge. This argument also permits valid concurrent moves whose individual projections are allowed, since the sufficiency proof uses single-module moves.

**Escape lemma.** At stability let D be the current subtree of x, including x. Suppose y in D other than x has a route in the surviving union to outside D avoiding x. We can route y out of D by moves only in D minus x. Use induction on subtree size. Install a simple such route backwards from its first point outside D. For the next vertex z, follow a connected local path to its desired choice. If a step z→w would create a cycle, w is a current descendant of z. Stability supplies a path from w to the sink avoiding z. Escape w from the current subtree of z by induction and then take the step. That subtree is strictly smaller than D since outside pointers remain unchanged and x still points outward (or is the sink). The already installed suffix reaches outside D without z, so is outside this smaller subtree. Thus it stays fixed. This proves the lemma, including the vacuous singleton base.

To finish, process a target selection from the sink outward. Use local paths and the escape lemma whenever a desired step would cycle. Finished vertices never depend on an unfinished one. This proves sufficiency. The decision procedure gives no polynomial bound here on the length of the constructed sequence.

## Weighted verification

In the F356 model fix a root. Let t be the largest edge weight of an MST. Partition vertices by connectivity strictly below t. Every MST spans each such block internally at minimum cost and joins the blocks by a tree of weight-t edges, by the cut exchange argument. Restrict parent arrays to each block, including the unique external pointer, or root symbol for the root block. The root block always delegates to a dummy sink. Local configurations are all distinct projected states from optima, joined when Hamming distance is ≤K. A valid selection glues to an optimum as the block trees have fixed minimum cost and the external pointers give a quotient tree.

**Corollary.** All fixed-root optima communicate at cap K exactly when each maximal proper block projection is connected. All projected states are feasible by definition. Global moves at cap K project to allowed local moves, and each single-block move respects K. The pruning algorithm solves pairwise reachability too. Enumerating block interiors can still cost exponentially in block size. The proposed fully recursive polynomial bound in original graph size remains open. For K=1 there is a simpler exact test. Each vertex's outgoing weight must agree across both endpoints, since changing one entry preserves total cost. Conversely install the target parents in increasing depth, preserving each weight. Sol ports358 contributed this test and independently supplied the escape proof.

[Existing spanning arborescence reconfiguration](https://arxiv.org/pdf/2107.03092) permits arbitrary single-arc replacements subject to validity. The new ingredient here is arbitrary local transition graphs, including temporary detours, and iterative removal of unusable states. [Minimum arborescence contraction](https://courses.grainger.illinois.edu/CS586/sp2022/main.pdf) is background for tight sets. No claim of literature priority.

## Validation

Python3.13.12 -B offline.py reproduces first.txt. Every ternary pair weighting on n=2,3,4 for root zero and all relevant caps. Six four-vertex weightings are disconnected even with K=2. In the abstract directed model, every local graph pattern on three choices for each of three modules at every valid start gave 8192 comparisons to explicit reachability. No mismatch. Up to four fixed-point passes including confirmation. 64464 units with replay, counting candidate tables, weighting scans, connectivity settings and pruning rounds. Inference unknown. Next test whether short reachability decisions conceal long required migrations.
