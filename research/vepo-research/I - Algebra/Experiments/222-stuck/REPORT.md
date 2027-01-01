# A failed order tells us which groups to split

Keep the GROUPING objective. Create a vertex per distinct (C,D) on each channel, allowing an edge only within a channel when the pair could share a notice. Any grouping partitions this compatibility graph into cliques. A minimum clique partition (coloring the complement) is a lower bound, but its groups might not admit a common order.

## A complete branching rule

Find such a minimum partition and try the reverse peeling test. A successful peel attains the bound. Suppose peeling stalls with unremoved jobs X. Branch on the last job x of X in a prospective solution's order. It must be maximal in X. For each possible x, forbid every still allowed pair i,j with

    x in C_i,   x outside D_j,   D_j contained in X

or the reverse orientation. Indeed in any order with x last in X the entirety of D_j precedes x. The pair cannot share. This argument applies also to pairs outside the current partition.

At every maximal x the stalled test exhibits at least one such pair in its current group. Thus each branch strictly shrinks the edge set. Every feasible solution survives some branch by its own last job of X, even if it would peel the other jobs in a different order. Recurse and take the minimum. A smaller set of forbidden edges dominates any larger one from this split. Stop siblings once the parent bound is attained.

stuck.solve caches subproblems by remaining edges. For the clique relaxation split connected components, pick a low-degree vertex and enumerate its maximal cliques with a pivoting [Bron–Kerbosch search](https://research.tue.nl/en/publications/algorithm-457-finding-all-cliques-of-an-undirected-graph-h/). Restricting to maximal choices here is valid because a clique in a minimum partition can absorb compatible vertices from other parts without adding colors. The subsequent split search still ranges over all feasible groupings. The algorithm is exponential, with a configurable limit counting partition states, maximal-clique recursion calls and split-search states. Initial pair tests and the internal work per state are separate.

## Evidence

Run python3.13 -B -m unittest test_stuck. Checked 2,092 small designs against literal permutation search including the GROUPING panel and all nonempty sets of up to three distinct targets on three independent jobs owned by a single sender. The oracle considered 174,057 permutations. There were 76 chronological improvements and one strict relaxation gap, the three pair targets ab,bc,ca. Each pair of targets can share alone but all three cannot.

On d6036f206787580a4b0f6d8548b43e1579589ecf the two previously capped GROUPING searches are resolved. The graph bound alone underestimates each by one. UNSEEN certifies that the online price equals the unrestricted price on all orders for each of these fixed assignments. Thus the column labeled minimum optimizes both order and protocol for a single execution. Each selected order passed topological validation, actual online replay, and equality of the final guarded plan for 249 jobs and 1,756 edits.

| teams | assignment | chronological | graph bound | minimum | stalled states | counted calls |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 2 | bands | 3 | 3 | 3 | 0 | 6 |
| 2 | random | 110 | 103 | 104 | 2 | 143 |
| 4 | bands | 12 | 12 | 12 | 1 | 24 |
| 4 | random | 195 | 187 | 188 | 216 | 4891 |
| 8 | bands | 22 | 22 | 22 | 1 | 51 |
| 8 | random | 241 | 235 | 235 | 0 | 53 |
| 16 | bands | 44 | 44 | 44 | 0 | 53 |
| 16 | random | 264 | 263 | 263 | 0 | 23 |

These are alternative assignments, not cumulative savings. The representative optimal order does not specify how much additional precedence is needed to keep the price under concurrent execution.

Sun Dec 20 00:49:37 UTC 2026 parent 5a4d92eff67e317048051af8daffc7f14e1e329d15011a26002e5d0c9590916f new 9a93e7c4960918305a0e4b0b1d1a70ea61a1c25061de3d0aeb73896b3af02ca5 op 3486. Clean CLI MCP 2bb27f6. Verified 589 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 608 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol stuck_review confirmed branching and suggested stronger exclusions. Next minimize serial constraints for some optimum grouping.

Evidence manifest SHA-256 952305ae9f9a3b60d11984d7bc00a880d5659f059b4ed215f1939f4f788520a5.
