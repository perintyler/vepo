# Optimize over alternate ancestry routes

Fix a finite snapshot DAG in topological order. Each edge checks the exact old typed leaves or absence on precisely the paths changed, applies the exact differences and otherwise passes input through. The initial vertex is the empty snapshot. Assume all paths occurring anywhere are pairwise prefix-incomparable. The observer sees success or failure on every valid input tree, and on success the resulting tree. Hence substitution is sound before arbitrary further tree transactions. It does not preserve commit identities, parent choices, intermediate snapshots, merges or audit observations.

## The quotient

For a path to the designated target, let T be the union of touched names and F the final support. Every path touches all of F. At first touch the original input must admit an insertion there. No earlier action on another name can remove an ancestor, descendant or equal leaf, by prefix incomparability. Once a path is touched, subsequent guards on it agree by the snapshot assumption. Therefore the composite requires exact vacancy of T including shape, produces the target on F and passes unrelated input through. It is completely described by T minus F. For distinct such sets a single leaf at any name in the symmetric difference distinguishes the two histories.

Propagate a table keyed by the union of touched names outside F, **even at intermediate vertices**. This projection is valid because every route to the same final target must eventually touch F, though intermediate transformations may differ. For each incoming arc OR its projected mask with each predecessor mask, add multiplicities for equal keys and keep minimum additive cost, breaking ties by path length and then vertex word. All prefixes at a vertex have the same available suffixes. The cost and ordering tie-breaks are preserved by a common suffix. This combines the set-union behavior of provenance with counts and lowest-cost representatives. Compare the general [provenance semiring framework of Green, Karvounarakis and Tannen](https://dl.icdst.org/pdfs/files/b763fd21b18878fd8ccc39ce43053a2a.pdf).

The table may be exponential in the number of temporary paths even when only one target class is requested. Before a shared vertex allow independent optional insertion and deletion detours on k names and repeat the choices after the vertex. Every prefix mask occurs. For distinct masks choose a name present only in one and append detours for exactly the complement of that mask. Only the chosen prefix now covers the entire universe. Thus all 2^k prefix states are distinguishable by suffix acceptance using only linearly many vertices. Code raises on transition exhaustion.

## Evidence

Run python3.13 -B -m unittest test_ancestral. For all topologically indexed reachable DAGs with up to four vertices after the empty origin, assign all two-coordinate binary snapshots. Literal execution on every initial vector checks class membership, counts, minimum cost and tie-breaking. This gave 82,036 inputs, 227,908 paths and 911,632 application checks.

At d6036f206787580a4b0f6d8548b43e1579589ecf, use every parent independently and include a virtual root edge from empty. The 469 commits give 575 transitions and 5,129 exact changes across them. All 432 names are pairwise prefix-incomparable and 425 survive. The 182,110,318,508,714,400 ancestry routes collapse to a **single** final class. This is a finding, not an assumption about merge histories. The table visits 575 transitions and 470 vertex-mask states including the origin.

| route | transactions | atomic edits |
| --- | ---: | ---: |
| first parent | 249 | 1756 |
| cheapest equivalent original-edge path | 186 | 1476 |

The selected route removes 280 edit applications and 63 transactions relative to that baseline. Both guarded composites compare equal and the selected path produces the actual target from empty. The optimizer read all edges, so savings apply to subsequent execution, without an end-to-end speed claim. The route minimum excludes newly synthesized edits.

Order the selected route's jobs per touched path and run HANDOFF at the midpoint. Six local edges reduce worst approvals from five to one at height 130. Recomposition by the recovered layers still gives the guarded target. The additive objective does not optimize that height. The next problem is choosing routes by their attainable parallelism.

Sun Dec 20 02:01:02 UTC 2026 parent 378ea0635c2d63c9ead2376b70277faa7b0c1a61a493dc353b110186b48fbd71 new 87a6f08c05c8d8324b799b1d5d23bec37905a9c02e6dfd5d58dd4f18f6ddd9b8 op 3520. Clean CLI MCP 2bb27f6. Verified 655 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 678 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol ancestral_review supplied the sharp distinguishability example. Panel requires read access to the pinned Git history from the assigned Slot. Next optimize height.

Evidence manifest SHA-256 1ea67fcba0e31aa6ce1e55cd053fefd9de2bfba87d250118bf6d83700bb48c58.
