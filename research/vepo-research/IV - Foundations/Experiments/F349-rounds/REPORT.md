# Exact parallel verification on a small gate

Guarded update b2c3f26f0325c8ff3ffe47dd992678374733f28e88bf563f834baeabe62f0866 to 017e3d52cd8026593a0dfaf9e33f8126035c4c5f572ccc6bcb3379d12c7c746b, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 234a43de8d269df9924766571eefb221fc706acc433737b112c7c7413c21329c.

In research/foundations, round_optimum.py computes the empirical optimum for 2..12 checks, requiring two successes. Use ROUND_OPTIMUM.md and the batch substitution procedure in ROUND_PLAN.md. The solver benchmarks the approximation of F348. [Hu's rule](https://peterhuistyping.github.io/CPU_Scheduling_Review/Sched/SMP-1961-USA_Hu-ParallelSequencingAssembly.pdf) schedules a fixed tree. Here choose the tree itself under the available worker and round bounds.

The F347 correspondence permits reversed group construction. A singleton root starts the state without costing a probe. Its omission saves singleton weight. With built set S and b rounds remaining, for every nonempty subset G outside S of size ≤P leaving at most (b−1)P unused checks, candidate cost is

    Σ_(v in G) min_(u in S) w(v,u) + DP(S∪G,b−1).

The base at a full set is zero. Sol exact349 verified that the partition of S and parent degrees impose no further constraint. For every feasible schedule the reversed construction charges at most its cost. Conversely all selected edges form a tree since parent ranks strictly precede children in reverse time. This proves exactness including ties. A direct O(b n² 3^n) time bound follows by counting disjoint S,G and computing minima, with O(b n 2^n) words including witnesses. A one-round plan or a heuristic matching the unrestricted optimum already certifies the answer.

All saved bytes and modes verified and named Slot explicitly synced. Configured check passed Rust formatting only. Direct tests passed 326 including four new cases. 132 Python syntax paths clean. Guide example passed. Path workload from F348 has unrestricted optimum zero, exact two-worker two-round risk 1/11, fast risk 3/11.

From Slot use PYTHONPATH="$PWD/research/foundations" python3.13 -B -P with this directory's bounded.py, compare second.txt. An independent adaptive oracle enumerates batches and every possible observation branch, without using the tree correspondence. All 97 retained settings through six inputs agree, including row execution and strict improvements over repair in 31. The larger initial pass completed 114 cases before its transition guard during width seven. Preserve first.err and first.txt. Charge ≤880000 for the initial pass plus 348534 for each bounded run including one reserved replay within 1800000. Inference unknown. Next quantify the joint value of historical rows and more inspection workers.
