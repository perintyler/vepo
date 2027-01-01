# Which workloads admit one cut?

Saved a5b72af9cf9de0262daf3da8d8404d04566e2ddc07d6da04543efe14a954b9e6, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence bafbd663a0c2a95d3b22078996c0fe9c922eaad8c2525bb7116e78c1fe2635ca.

For a finite weighted table with positive total mass, each row R identifies the sites with useful discoveries. Fit the F583 opening by minimizing |S|/m + 5 times the weighted fraction of rows missed. Build a graph joining sites occurring together in any positive-mass row.

The objective on **every** selection can be represented by a nonnegative directed s-t cut, after independently complementing any fixed subset of variables and minimizing over auxiliary labels, exactly when this graph is bipartite. This is an application of [Kolmogorov and Zabih's cut representation theory](https://hdl.handle.net/1813/5842). It tests the stated representation, without characterizing all polynomial algorithms.

## Proof and constructive escapes

Cut costs are submodular on source-side indicators, since each nonnegative directed arc is. Partial minimization preserves submodularity by applying its inequality to minimizing extensions, then bounding the meet and join from below. With all other selection bits zero, the mixed difference F(00)+F(11)−F(10)−F(01) is five times the positive mass fraction containing both sites. Every edge therefore requires exactly one endpoint complemented, since otherwise the sign stays positive at that fixing.

Conversely bipartiteness leaves no row of size three or more. Complement one color. Each pair penalty becomes c y_i(1−y_j) for the switched endpoint i and the other j, a directed arc. Use terminal edges for unary charges and a constant for empty rows. Given h sites whose deletion makes the graph bipartite, enumerate their 2^h assignments, drop already covered rows and solve the residual cuts. A star with three leaves has a strict bad single-flip local minimum at all leaves, costing three times the central solution, despite admitting a cut.

If rows are intervals in one order, even a complete graph can be tractable. Insert sentinels before and after. Each missed nonempty interval is strictly inside one gap between successive chosen sites or sentinels. Charge the edge across that gap all such missed weight plus the cost of its right endpoint when real. A shortest path on this ordered acyclic graph optimizes the objective. Add empty weight separately. A table of endpoint weights with cumulative sums computes all gap charges in quadratic time after loading interval endpoints. Sol independently obtained both results.

Python3.13.12 -B offline.py checks every family of nonempty masks on three sites with an empty row added. 56 of 128 admit switching. The 64 families of intervals in the fixed order give the same minimum by paths and exhaustive selection. 551520 inclusive units. Inference unknown. Next connect representation to the interaction order needed to identify optimal actions.
