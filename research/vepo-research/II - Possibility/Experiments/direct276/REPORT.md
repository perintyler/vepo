# Direct symbolic reach saturated its node budget in B

Private 73f234bdf9d61ac24e499df73b5316f19b879db230c1df6f64981526923d7740. Same originals and first threshold as project275. Both methods use fixed252 with identical rule variable orders. B has 1728 residual maps and 29 effective variables. D has 32 maps and ten effective variables.

|Order|Projection B nodes built|B final nodes including constants|Direct B|Projection D nodes built|Direct D nodes built|
|---|---:|---:|---|---:|---:|
|Natural incidence|21503|1167|cap in layer 6|178|1347|
|Reverse|37008|1079|cap in layer 6|177|1377|
|Decreasing frequency across vertices|25530|504|cap in layer 6|178|1347|

Direct is a [symbolic fixed point](https://www.cs.cmu.edu/~emc/15-820A/reading/burch90symbolic.pdf) over vertex coordinates followed by rule bits. As suggested by Sol avoid constructing transitions. To expand cumulative reach by at most one coordinate, OR all children at the current vertex coordinate and union that result into each recursively expanded child. A skipped variable needs no expansion. At rule variables return the input unchanged. Intersect with legal vertices after each expansion. At convergence existentially abstract vertex coordinates of legal but unreached states and complement. Reduced diagrams matched node-for-node from the root on D. Direct B stopped on attempted allocation 200001, with no direct answer. This compares cumulative constructions with no diagram garbage collection. Alternative orders, saturation and interleaving may change results.

Projection B at one also charged 139968 neighborhood construction, 850084 guard selection and 41528 subsumption units. The node comparison excludes these costs and shared discovery. It shows a diagram space advantage at these orders. No elapsed-time conclusion.

For B we additionally tested every threshold on 256 seeded masks plus endpoints, singleton masks and complements. Explicit evaluation from residual cells matched all 316 vertex sets. Explicit root BFS on shared threshold adjacency agreed with all 1580 individual decision answers. Counts of connected probes at each threshold were 97,184,241,277,316. All weighted masses reproduced project275. These probes sample effect bits and are separate from the weighted population.

From Slot set E here and run bash "$E/replay.sh" passing transfer139, midpoint174 and history118 caches in order. One stage run, wrapper syntax checked. Evidence fc4d238e5c32f777e6c24f425f2c399cb58b4baf7e9346e0adbfce2dbbfbb48e. Next integrate the spectral query into the revision-backed compiler.
