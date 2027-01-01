# A third required success changes the price of feedback by a factor of n

Saved 017e3d52cd8026593a0dfaf9e33f8126035c4c5f572ccc6bcb3379d12c7c746b, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence a097322cf310855099d2a3c1ec17b5fa23d0aa62d9037479ea924bda76d65f7a. Consider a three-success gate, n−1 distinct inspections, known arbitrary workload and b rounds of unlimited simultaneous probes. The excess of the best b-round policy over the informed sequential optimum in the worst workload is Θ(1/b) whenever 1≤b<floor(n/2). The upper bound holds through n−1. For a two-success gate and 2≤b<n−1 the corresponding scale is 1/(bn) by F347. The statistical penalty for N complete iid histories then adds up to constant factors by F345 and F350.

## Exact obstruction

Under this threshold, the resolved active pairs form exactly a spanning tree that admits a rooting of height ≤b. Follow the all-zero branch and let parent of each nonroot index be the omission on its singleton. A resolved pair must have exactly one inspected success, which forces the other active index to be that parent. Conversely any such parent pair is resolved. As in F347 all parent times are strictly later, with the root left out of the zero schedule. Conversely schedule by descending depths, and on a sole first positive replace its parent with the root at the parent's later slot. This realizes precisely those resolved pairs. With a worker limit the same proof gives the depth-count feasibility test of F347 using [Hu's scheduling](https://peterhuistyping.github.io/CPU_Scheduling_Review/Sched/SMP-1961-USA_Hu-ParallelSequencingAssembly.pdf), minimizing over roots when only the pair set is prescribed.

Give equal probability to the n−1 consecutive pairs of one path. The fully adaptive optimum is zero. Sol path352 proved that the exact minimum number of lost edges is at least

    max(0, ceil((n−2)/(2b−1)) − 1).

Indeed deleting lost edges leaves consecutive components. The component containing the root has at most 2b+1 vertices. Every other component has at most 2b−1, since its closest vertex to the root has depth at least one. To attain the bound partition the path into the minimum number of segments of these sizes, root the first at a center and attach the other segment centers to that root. The resulting height is at most b. Dividing by n−1 gives Ω(1/b) throughout the stated strict range. Beyond that range the path alone no longer forces any penalty.

## Matching upper bound

For b≥2 start with a sequential optimum's resolved-pair tree, root it anywhere, and put q=b−1. Choose a random residue modulo q of original depth and redirect every nonroot vertex at that residue to the root. The new height is at most q. Any previously resolved pair survives with probability at least 1−1/q. Realize the new tree in q rounds as above.

Hold a uniform random index i back, independent of this procedure, simulating any query to i as zero. When the simulated plan ends with omission j, if j=i stop. Otherwise in one last round inspect j if already at least two real successes are visible, and inspect i if fewer. When i is truly zero this preserves the simulated loss on every active pair and resolves every active triple. F345's reserve argument works for batched simulation because a fictitious outcome is used only at batch boundaries. The extra risk is at most 1/q+3/n. One round has the trivial unit bound. This proof leaves open the sharp order very near full feedback and in the presence of a binding worker limit.

## Checks

Python3.13 -B offline.py reproduces first.txt. Every rooted tree through n=6 by parent vector enumeration agreed with the tight path formula after minimization. For path policies through width eleven exercised every residue, budget from two through n−1, active pair or triple and reserved index. 518018 structural units with one replay reserved within 1800000. Inference unknown. Next investigate whether an appropriate rooted spanning-tree transformation preserves this rate under full worker utilization.
