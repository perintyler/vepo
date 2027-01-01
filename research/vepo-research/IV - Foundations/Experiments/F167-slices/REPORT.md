# Two waves separate at four layers

Each node of a binary DAG is an independent arbitrary unknown function of the bits supplied by its parents. Roots are unknown constants. We require every actual output by the end of two batches. A fixed assignment gives each node just one batch and evaluates all its then possible arguments. Measure the worst total itself, preserving correlations. Partial first-batch probes improve on every fixed assignment already at depth four, with unit prices. At depth at most three they cannot, even with positive vertex prices. Depth counts vertices.

## Three layers

Sol two_join supplied this argument. Move all roots to the first batch since they must be queried. Defer sinks to the last batch since their replies cannot help recover other outputs. Isolated roots need only one query. All remaining vertices have only roots as parents and only sinks as children.

At a given root assignment let H consist of the intermediate nodes whose true entries were among the first requests. A sink must be evaluated on all combinations of bits at its intermediate parents outside H, since those bits remain independently undetermined. The fixed plan advancing H in full and deferring the other intermediate nodes has the same sink cost for every root assignment. At intermediate i with price c_i, table size N_i and k_i first requests, the original cost minus this fixed cost is at least c_i(k_i−N_i 1{i∈H}). These differences average to zero over independent uniform root bits. The optimum fixed cost is at most the average cost of these fixed plans, hence at most the unrestricted worst case.

## Four layers

Use seven roots. The first three encode a selector x with eight possible values. The second layer contains a single bit y depending on all seven roots. The third layer has six relays, each with input (x,y). One final node consumes the six relay outputs. All prices equal one.

For each x, first-batch relay requests are specified by two masks A_x and B_x of relays queried at y=0 and y=1 respectively. For a single x put a=|A|, b=|B| and d=a+b. If y is still unknown the relay output vector ranges over the union of two subcubes. Their maximum union size is

    U(A,B) = 2^{6−a} + 2^{6−b} − 1{A∩B empty} · 2^{6−a−b}.

When the masks overlap, choose conflicting answers on one shared coordinate, making the cubes disjoint. Otherwise their intersection always has the indicated size. The unknown truth table entries can realize every vector in these cubes.

The exact minimum total is

    7 + 1 + 12 + min_{A,B} [7d + U(A,B)] = 76.

For sufficiency, use the same masks at all x, query the roots and those masked entries first. Next query y at its realized argument, the still missing relay entries at both values of y for the known x, and the sink on the cube union. The relay cost is 8d+(12−d). Disjoint two-element masks give d=4 and U=28. My first candidate used disjoint triples with U=15 and total 77. Search identified the cheaper choice.

For necessity write h for early requests to y. Let J contain selectors for which some full root tuple was missed there. If J is empty then h≥128. Otherwise h≥16(8−|J|)≥12(8−|J|). For any x in J choose a missed root tuple. The last batch must cover y there, all twelve relay entries at x between the two batches, and the complete union at the sink. The first requests to the relays can receive answers attaining U. For each possible omitted input an indistinguishable completion can change its required output. Early requests to the sink cannot lower the number of different entries that must be covered. Thus beyond the baseline of 20 the worst cost is at least

    h + Σ_x d_x + max_{x∈J}(U_x−d_x).

The first two terms are at least eight times the mean d_x on J since d_x≤12. Average the last term on J as well. The result is at least the claimed minimum.

For fixed assignments the same lower bound restricts A=B, since a relay either evaluates all its entries early or none. The minimum extra cost then is 58, attained by three common coordinates. Thus the optimal fixed cost is 78. Both prices use actual worst-case totals. This is a strict two-wave difference without any statistical prior.

## Checks

Run python3.13 -B check.py. For six relays the test materializes both subcubes with opposite answers, verifies each of the 4096 mask pairs and finds 90 minimizing choices. Also checks four coordinates with cost coefficient two. Count 104608 structural units. Inference costs unknown. Related [Cook et al. on tree evaluation](https://arxiv.org/abs/1005.2642) distinguish queries made on true inputs from those on other arguments. Here the objective is the price across two batches with shared ancestors. The saving comes from forcing overlap of possible downstream arguments, independent of what the speculative results say.

Saved 7f9aaf7aa856df152396b632665f0168e6460c5502efb3f738a980afb74d8737, base d6036f206787580a4b0f6d8548b43e1579589ecf. No Slot edit. EVIDENCE.sha256 digest a01420072a329b1168047de854dddea8dcc53c99a00ca4921d08582c25ab4167.

Next determine whether it is necessary to represent possible input relations explicitly, or if a small certificate of overlap suffices to choose and verify a speculative plan.
