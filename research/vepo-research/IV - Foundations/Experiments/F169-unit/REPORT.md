# A two-wave separation with unit costs and binary gates

Use two batches of queries to independent arbitrary binary functions, each taking at most two input bits. Every query costs one, every actual output is required. On a DAG of 58 vertices the exact optimal adaptive worst cost is **118**. The best fixed whole-node assignment costs **119**.

## A tree that prices early disclosure

A module starts with 2b independent roots paired into b binary functions. Combine those b outputs by any full binary tree of b−1 gates. The module has 4b−1 vertices. Its baseline 7b−4 is achievable by probing all roots and the b−1 combining tables in full first, then one entry per bottom gate. Its final bit is still unknown before the second batch. Probing all vertices completely in batch one instead costs 10b−4.

For a matching lower estimate put roots in batch one and sample them uniformly. Each internal gate is provisionally the sum of its inputs modulo two plus an independent uniform offset. The protocol must work for arbitrary functions. Use this distribution to generate replies, never as a promise available for deductions. Call a vertex ready if the first transcript determines its output. Otherwise either value remains possible. Disjoint subtrees admit independent completions. A gate with any unready input remains unready since the sampled function changes when that input is flipped, even on a fully queried table. With ready inputs it is ready precisely when their actual entry was probed. The random offset ensures each ready output is uniform conditional on readiness.

For any first batch the expected module cost is at least

    7b − 4 + 3b Pr(final bit ready).

For b=1, k first gate probes give probability k/4 and total expected cost 3+3k/4. At a combining gate let l,r denote child readiness probabilities. With k first probes its output has readiness probability lrk/4. Its expected possible domain size is A=(2−l)(2−r). The expected cost at that gate is at least A+k(1−A/4), since each input position belongs to this domain with probability A/4. Add the inductive bounds for the two modules with a and b−a bottom gates. Subtract the claimed bound. The difference is affine separately in l,r, so its minimum on the square occurs at a corner. At (0,0) it is zero. With just the size-a side ready it is 3a−2+k/2≥0 and symmetrically on the other side. With both ready it is 3(b−1)(1−k/4)≥0. This proves the bound at all sizes.

## The 58 vertices

Take two disjoint b=6 modules, output bits y,z. Their baselines total 76. Add one independent root x and three functions F(x,y), P(y,z), Q(y,z). Finally add eight separate terminals, two on each of (P,Q), (P,F), (Q,F), one on each of (P,z), (Q,z). Duplicate terminal inputs have separate arbitrary tables. This gives 46+1+3+8 vertices.

Terminal probes can wait. After a first transcript each still possible input must be covered by the end, since altering an unqueried entry on a suitable completion changes a required output. Sol unit_binary independently gave this observation and the resulting rule that a vertex with all arguments still possible can be probed in full at no extra cost on that branch.

If neither module is ready, P and Q must each cost four. Grant all their replies before the second batch even if the protocol only probed part. This can only lower the necessary terminal price. For the selected x let k be the number of F entries queried there. With all (y,z) possible, maximum total terminal costs at k=0,1,2 are 32,30,30. With no F constraint take P=y and Q=y plus z modulo two. If k≥1, earning over 30 requires all four (P,Q) pairs. Their partitions must therefore include either the y or z partition, since there are only three balanced binary partitions. A z partition loses two at the paired z job. A y partition loses at least two against F since one y has fixed F. Taking P=z and Q=y plus z modulo two, with F=y on queried rows, attains 30.

Let a,b' be F's two counts for x=0,1. Its total cost given x is two plus the count on the opposite slice. Averaging over uniform x, the cost of the three functions and eight terminals is at least

    10 + [a+b'+V(a)+V(b')]/2,    V=(32,30,30).

This is at least 41, or 42 for fixed whole-node plans. Equality holds on both selectors at counts (1,1) or (0,0) respectively.

If exactly one module is ready, the cost of these eleven nodes is at least 24 in expectation. Return the remaining unknown bit at P and Q. Each table costs at least two. With z ready, at selected count k choose F=y on queried rows. Terminal costs are 24−4k. F costs two plus the opposite count, so averaging gives at least 30−3(a+b')/2≥24 including P,Q. With y ready, the required F input is uniform over four positions. If h entries were probed early the mean F cost is 1+3h/4 and terminal cost at least 24−8h/4, again totaling at least 24. If both are ready the eleven nodes cost at least eleven.

Every ready module contributes an expected premium of 18 times its readiness probability. Thus in the average lower bound even one ready bit brings the core charge plus premium to at least 42, and two give at least 47. The module bound is unconditional. Adding it to the conditional core estimates by total expectation avoids assuming a per-transcript premium. All chosen replies are jointly consistent. This proves totals 76+1+41 and 76+1+42. For matching strategies use the baseline module schedules, advance x and both P,Q tables, and use the indicated F counts first. Final dispatch covers each missing entry and all terminal possibilities. On arbitrary functions the remaining module outputs can only be less uncertain.

## Verification and limits

Run python3.13 -B check.py and certify.py. Exact arithmetic enumerated tree price and probability pairs through b=4, all readiness corners for splits through b=6, and the core under all F masks with adversarial replies. Totals 49111+300 structural units. The argument builds on the function tree model of [Cook et al.](https://arxiv.org/abs/1005.2642) but prices disclosure across batches, including queries to wrong inputs. Inference costs unknown. Saved 7f9aaf7aa856df152396b632665f0168e6460c5502efb3f738a980afb74d8737, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. No Slot edits. EVIDENCE.sha256 digest ca33e97278bf4520a28456291bdbbcdaa0a0bbad2c36befdda042baa2a22a939.

Next ask whether forbidding reuse of an intermediate output, while allowing many independent inputs to meet, restores exact static schedules at every deadline.
