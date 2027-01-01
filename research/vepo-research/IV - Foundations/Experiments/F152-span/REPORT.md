# How an apparently parallel workflow can require serial discovery

Let n unit jobs each reveal a bit. A guard for j specifies values of at most d other bits. Before starting j a worker must have observed all the specified bits or already seen a contradiction, for each guard. No speculation. The union graph of all predecessor arcs is acyclic. Write T(x) for time with unlimited workers and h(x) for the height in jobs of the concrete graph retaining only guards true on input x. Write T,H for the respective maxima over x.

**Theorem.** The largest possible T/H is Θ(n/log_d n) for 2≤d≤n. This holds even with at most one guard per target. A single realized input can have T(x)=n and h(x)=1. At width one the worst-case maxima agree. Unlimited intelligence cannot overcome delays in discovering which inputs matter in this model.

## Calculation and work bound

For known word x and guard P, its resolution time is the maximum completion time of its arguments if true, and the minimum completion time of its mismatching arguments otherwise. The job finishes one step after the maximum of its guard resolution times, with empty maxima zero. This computes exactly the earliest schedule, by induction in union order. Revealing everything eligible attains this without knowing x in advance.

For p workers any schedule filling available capacity from eligible work achieves

    time(x) ≤ n/p + (1−1/p) T(x).

Each round with idle capacity completes every eligible job. By induction, after r such rounds all jobs finishing by time r in the unlimited run have finished. Add the work of full rounds, observing each other round finishes at least one job. This recovers the form of [Graham's list bound](https://onlinelibrary.wiley.com/doi/abs/10.1002/j.1538-7305.1966.tb01709.x) with an information constraint. The fixed-word recurrence is related to [Gillies and Liu's AND/OR scheduling](https://epubs.siam.org/doi/10.1137/S0097539791218664). Here the observation delay can greatly exceed the critical path even maximized over all concrete graphs.

## Upper bound on the gap

Fix a word attaining T. For every job of finish time t>1 select one guard resolving at t−1. The union of these selected predecessor lists has indegree at most d. From the last job, a job of every finish time a from 1 through T is reachable backward in at most H−1 steps.

Indeed while at time t>a take the earliest topological predecessor in the chosen guard whose finish time is at least a. There is one since the guard resolves at t−1. Ranks decrease, so this reaches time a even if finish times sometimes increase along the walk. The selected guards on the walk can all be activated on a single word. Arguments of time below a agree with the original input because they did not resolve their guard before a. Among arguments of time at least a all those mentioned on each step rank at least as high as the chosen next vertex. Later steps use strictly earlier ranks and cannot conflict. Thus the walk is a concrete chain on some completion. The completion may depend on a.

Counting the backward search tree gives T≤1+d+⋯+d^(H−1). For d=1 combine this with T≥H. Otherwise H≥log_d T, and T≤n implies the claimed order (use monotonicity of t/ln t for t≥3 and handle smaller t separately).

## Matching constructions

Form a rooted tree with 2 to d children per internal node. A leaf emits one job. An internal node emits an entry r, its children in order with a single separator between consecutive children, then an exit. Every job except the very first requires its preceding bit to be one. For a separator before child i additionally require r and all child ends strictly before child i−1 to be zero. For the exit additionally require all child ends other than the last to be zero. All these requirements at a job belong to a single guard. Its size is at most d. On the zero word only the immediately preceding bit can falsify a guard. Hence the whole list is serial, with no active arc.

Consider a subtree of tree height b in edges. Any two guards at its top-level separators and exit conflict on the earlier separator's preceding child end. At most one of these guards is active. A path within the subtree starting at its entry visits at most one child. If it reaches the first child from r, r=1 disables every separator. If it enters a later child it must use the unique active separator. A path ending at the exit likewise visits at most one child, since no separator can have active incoming arcs when the exit guard holds. Such a path can start at an inactive separator. Each of these endpoint lengths is ≤2b+1 by induction.

A general concrete path can visit two children only by using a separator. Within the first it ends at the last job, and in the next it starts at the first. Besides these two segments its length includes the separator and possibly one earlier starting job. Therefore the total length is at most 2(2b−1)+2=4b. The one-child case follows by induction or the endpoint bounds, since coupling to an outside vertex uses a child endpoint. The initial guess 4b−1 failed for three children because of an inactive separator acting as the first job.

Choose L=floor((n+3)/4) leaves in a tree of height at most ceil(log_d L) by taking L leaves at that depth and contracting unary branches. With I internal vertices the emitted length is 2L+2I−1≤4L−3, hence Θ(n). Add isolated jobs to reach n. This proves the lower bound. Full binary trees already suffice for fixed width two.

## Review and tests

Sol span_gap independently obtained Ω(√n) from a chain of blocks that cannot be both traversed internally and crossed. A postorder construction in the pilot gave quadratic height in the tree depth. Entry and exit constraints improve this to linear. Run python3.13 -B fixed.py. A path search with compatible literal masks computes exact maximal concrete height. It agrees with direct enumeration on the smallest examples. The binary and higher-arity tests reach 311 jobs. An eight-job test enumerates inputs and four processor caps. check.py and first.txt preserve the failed height estimate. Charge ≤166338 structural units. Costs unknown.

Saved f5923902bc16cb51ab46e6a71b7ca5cd17bac52e9c3ed06061c714289bd303fb, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. No Slot change. EVIDENCE.sha256 digest 5bab9891f1d48152031136642a8e8271a754eb90af770c801366d18167bed115.

Next distinguish worst-case span from typical span and ask which representation changes make guard discovery cheap.
