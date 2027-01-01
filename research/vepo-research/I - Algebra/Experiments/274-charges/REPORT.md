# Repeated-file optima outside the work and span frontier

Consider all complete paths on the trimmed 264 Git DAG under the final guard and tree observer of ANCESTRAL. A path's file count vector n costs Q(n)=sum_f choose(n_f,2). We want every minimizer, allowing histories dominated in the previous two metrics. Each file in an edge mask contributes one touch.

## Pruning certificate

Let d(v) be the coordinatewise minimum of prefix counts at v. Its coordinates need not come from one path. For edge e=(u,v) with mask vector a_e, put z_e=d(u)+a_e−d(v). It is nonnegative. Along any path n=b+sum z_e with b=d(sink). Also try b=0 and z=a. Expand the score into

* constant Q(b)
* local charges Q(z_e)+b·z_e
* one dot product z_e·z_j per ordered occurrence e before j.

Charge each cross term to its later edge j. For that edge compute the minimum possible total of its incoming charges over all prefixes to its tail by shortest path with weights z_e·z_j. Sum these lower bounds and the local terms. This gives an additive underestimate on **each** path. Repeat in reverse to charge earlier edges. For each of the four weightings use forward and backward distances to obtain a lower bound on every path forced through a given edge. Evaluate the actual cost of each unconstrained shortest witness to improve the incumbent. Remove an edge only if some forced lower bound strictly exceeds the incumbent. Trim dead arcs and repeat. Induction preserves every minimizing path even if the loop stops early.

This is a specialization of [Gilmore–Lawler bounding for quadratic shortest paths](https://arxiv.org/abs/1802.02426). The implementation uses nonnegative file-count potentials, both assignments of pair terms and exact residual compilation after filtering. Sol prices274 suggested joint charges and the following tests. No optimality claim for the bound itself.

* Choosing a row then a column of a square file grid costs one. The joint charge proves it. Any affine separable supporting-price bound valid on all nonnegative integer counts gives at most zero on the uniform path mixture. Its coordinate means lie in [0,1] where an independent mixture of zero-one counts costs zero.
* For each edge of a triangle use two files, one per bit. At each vertex touch the incident files corresponding to its chosen bit. The cost counts monochromatic edges, with optimum one. Each vertex's own interactions can be avoided separately, so all four bounds are zero. Mean count one also defeats supporting prices.

## Results

Run python3.13 -B -m unittest test_charges. Across 256 seeded DAGs and the triangle, checked 15,196 forced bounds against 3,603 explicit paths. All minimizers survived. Retained 819 of 3,799 arcs.

For d6036f206787580a4b0f6d8548b43e1579589ecf the input has 575 edges and 182,110,318,508,714,400 histories. Starting with the earlier optimum 16,310 on the work and span frontier, the first four lower bounds were 16,277 and 16,109 on raw counts, then 16,295 and 16,292 after potential extraction. Shortest witnesses improved the upper bound to 16,296. After strict pruning and trimming, only 203 edges and 32 histories remained. All four lower bounds reached 16,296 on the second pass. The two passes used 405,187 inner arc relaxations excluding setup, outer shortest paths and final checks.

Width-one RESIDUAL compilation and an explicit scan agreed that all 32 survivors attain this unrestricted optimum. Work is 5,790 for all of them. Span is 4,772 for 24 and 4,851 for eight. The previous work and span pair (5,790,4,762) dominates both. A prefilter to the previous frontier therefore loses every global optimum of this additional metric. At unchanged work, ten units of span suffice to reduce the repeated-file score by fourteen. These are counts from the frozen workflow, with no measured wall-time implication.

Next compute and certify the full joint frontier, including intermediate compromises.

Sun Dec 20 03:45:52 UTC 2026 parent fce7bb597de2b45c2a2cbb40302388f300caaa4f3d3e47d3c2c580c77c9925b0 new 25baadef72ba65fcd359b2436690a0d02857abdbe44d263bb7d8fc15093f12b8 op 3568. Clean CLI MCP 2bb27f6. Verified 745 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 764 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol prices274 supplied the joint bound and adversarial instances. panel.py reads 264. Next full three-cost frontier.

Evidence manifest SHA-256 248304b2d32e95d4158736a350692a9d19036f440fe6b72c57db4668ec7cf498.
