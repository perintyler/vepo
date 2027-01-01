# A smaller exact state for short diagnostic orders

F277 reached its 60000-transition guard in six of twelve large controls with 12 initial probes and longest available explanations. Replacing raw ages by implied absolute deadlines finished all twelve under the same cap. This is an exact path-counting transformation. Each attempted transition can do more local work. The result compares structural counts only.

## Proof

Combine every chain edge and reported precedence into one DAG. A chain must first appear by rank w and must appear for the last time strictly after N−w. Every pair of successive appearances is separated by at most w. These three statements are equivalent to all full windows of length w meeting the chain. The same maximum difference is required on each reported edge. Clip w at N. Convert every positive cut at rank t into deadlines t on the last label of each nonempty chain prefix there, retaining the explicit cut check too.

Keep the consumed counts and an absolute deadline for each remaining action. Start from the constraints above and the upper bound N minus the number of distinct strict descendants. Along any mandatory arc x→y propagate the deadline of y minus one to x in reverse topological order. Every bound is necessary. At prefix length t, if the i-th smallest remaining deadline is below t+i reject the state. Even ignoring precedence there would be too few available ranks. Sol quotient278 verified the inclusive deadline boundary and emphasized that this is a necessary test for the full problem.

An eligible next action has all parents placed. At rank t placing it must respect the last-visit test and any positive cut. Deadlines for its children now become at most t+w. Remove its own bound before repeating propagation and the sorted test. The previous state guarantees all outstanding deadlines at least t. By induction a path is kept exactly when it passes these tests, which every valid word must pass. Every completed path respects all maximum differences and all window conditions. Two prefixes sharing counts and tightened deadlines therefore have identical legal continuations. The same forward and backward path sums as in F277 preserve support multiplicities.

The [single-machine precedence model of Lawler](https://doi.org/10.1287/mnsc.19.5.544) motivates thinking in deadlines. Here some deadlines start only on predecessor execution and the goal is to count all completions. We do not assume that an earliest-deadline schedule suffices.

## Controls

From Slot root run Python 3.13 -B -P on absolute trials.py, with PYTHONPATH containing first the original saved research/foundations directory, then this experiment directory. After a later code change use the frozen F277-interleaving directory as the original directory. The script reconstructs the twelve F277 seeds by advancing the RNG once for each of its 1216 small trials. Six original runs stop at 60000. All six completed controls and 200 further small controls agree in feasible words, support counts and unseen sets. New costs on the twelve large instances were 4406…16435. One formerly blocked case has 233621 legal words and 152 unseen prefix candidates. Further independent validation of the newly completed cases remains necessary.

Each small chain-count state can have no more distinct partial paths than ordered prefixes of permutations of the multiset 001122. Their nonempty counts by length are 3,9,24,54,90,90 before other constraints, bounding attempted transitions by 270. Total reservation 1548000, used 735129. Inference unknown. Saved b6a6b4a399e4acc431264da63ed6805049dfc92e2bd7ae39fe269fdb24fddf32, Git base d6036f206787580a4b0f6d8548b43e1579589ecf unchanged. EVIDENCE.sha256 digest b3684a410fea8d29cc4b6c57f665dafbb58574bc0ae107ff26417ff8303d9da2.

Next verify all large answers independently and integrate if the resource and correctness controls hold.
