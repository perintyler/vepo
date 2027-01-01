# Holding back a whole round at full utilization

Saved 017e3d52cd8026593a0dfaf9e33f8126035c4c5f572ccc6bcb3379d12c7c746b, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 6cde140733234d8661e5c6f254b3f62676db049386ffe4dbd9caff6789080ba4. F352 three-success gate with n=bP+1 checks. Every one of b batches must contain P probes on an unpadded full run. For P≥3 the path lower bound is Ω(1/b) for large b. Here prove O(1/√b) in general. The proposed matching upper bound remains open. Compare [Hu's assembly scheduling](https://peterhuistyping.github.io/CPU_Scheduling_Review/Sched/SMP-1961-USA_Hu-ParallelSequencingAssembly.pdf).

## Transfer by staged inspection

Suppose any tree on tP+1 vertices can be converted into a rooted tree schedulable with t full batches, dropping any particular original edge with probability ≤ρ(t,P). Then the worst excess over fully adaptive inspection at b=t+1 is at most ρ(t,P)+3P/n.

Take the original resolved-pair tree. Hold out P uniform indices and restrict the tree to remaining vertices. Connect components by arbitrary edges without deleting surviving edges, then convert the resulting tree. Inspect the remaining vertices except one by F352, using t full batches. If at least two successes have been seen, the final batch inspects the remaining real candidate and all but one held-out bit. Otherwise inspect the whole held-out set.

Conditional on no active held-out bit, every rank-three input resolves, and every original resolved pair still resolves if its edge survived. Outside those ranks there can be no loss. The probability of holding an active bit on the boundary is at most 3P/n. This also gives a transfer bound for any better tree transformation. It works even though no slots are vacant.

## Achievable conversion

Take q=floor(√t) and root the tree arbitrarily. Redirect one uniform residue class of original depths modulo q directly to the root (exclude root). Additionally redirect qP uniform nonroot vertices to the root. Each original edge is lost with probability at most 1/q+q/t. Height is at most q and at least qP vertices are at depth one. For d≥2 at most tP−qP vertices have depth ≥d. Thus every nonempty layer meets F347's exact deadline criterion. This proves the stated upper bound.

Sol tight353 described a sufficient construction for paths by cutting into components of size at most t and cyclically distributing their jobs. That method cannot give universal low loss because a double star can require removing most edges around one of its hubs. Breaking edges to meet a size quota can be unnecessary when the height is already low.

## Verification

Use PYTHONPATH="$PWD/research/foundations" python3.13 -B -P with offline.py, compare first.txt. Exact batch replay on all weight-two and weight-three inputs in a precharged prefix of 816 cases, including paths, stars and binary trees with varying worker counts through n=10, every residue, held-out sets and one fixed-seed redirection sample per set. The prefix stopped before width ten's third shape was complete. Checked optimal schedule count, no duplicated probes, no excess on triples outside the held-out set and preservation of surviving real edges. 798936 units per pass with one replay within 1800000. Inference unknown. Next seek a multiscale argument based on the cost of exposing many vertices close to the root.
