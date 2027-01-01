# Probe the leading candidate, but context determines which investigation

Saved 72cf89dba1407f6d23dc1d395ffc4f569c39dbc54b7a6fb51792410085908543, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence cc069ffef7da05de2cdc52bdd6cb5dcbb0725645996badba40f29f3e3fcab740. F367 with independent arbitrary positive weights, sorted within each coordinate. A correct final vector earns one. Probes sequentially test individual equalities.

## Within-coordinate reduction

There is always an optimal choice testing a leading value of the selected coordinate. Fix a strategy beginning with a smaller candidate of weight b. In its positive branch use the optimal policy on all remaining coordinates, giving unnormalized mass V. On the negative branch condition on the leading candidate of weight a actually being true. The conditional mass W solved among the other coordinates is at most V, since simulating known answers costs no extra probes. Interchanging the candidate labels throughout the decision tree changes solved mass by (a−b)(V−W)≥0. Independence makes the weights on the other coordinates identical in both cases. Apply recursively. This extends the familiar [decreasing probability guess order](https://mural.maynoothuniversity.ie/id/eprint/1462/1/MaloneGuessworkIEEE.pdf) to interleaved probes and a fixed deadline.

## Between-coordinate obstruction

Even given the remaining horizon, no context-free strict ordering with fixed tie breaking picks an optimal first coordinate on every portfolio. Take weights A=(3,2,2), B=(8,6,5), C=(5,4). For A,B at one probe the respective solved masses are 40 and 42 of 133. With two probes they are 74 and 73. Add C while keeping two probes and the masses for A,B,C are 376,381,378 of 1197. Thus A has to precede B in the two-coordinate case and B precede A with C present. This reversal also holds for equal portfolio sizes by padding the first with an already known symbol, or by a sufficiently small positive perturbation to a near-deterministic binary symbol.

To verify the numbers normalize each leading weight to one. Let a_i,b_i be second and third normalized weights, using zero for absent entries. At one probe the multiplier is 1+a_i. At two probes let t be the largest rival second weight. Querying i yields

    1 + t + a_i + max(b_i,a_i t).

This follows by splitting on its leading value, using the one-probe rule on either branch. The Sol priority368 witness (5,3) versus (2,1,1) gives 24 versus 26 of 32. The higher immediate gain loses.

## Checks and limits

Python3.13.12 -B offline.py reproduces first.txt. All candidate values compared at every evaluated state. 4420 settings of two or three independent coordinates with binary or ternary integer weights in 1..3 and all positive informative horizons. In 26 settings every greedy first coordinate lost even with optimal continuation. 193510 structural units including replay. Inference unknown. This is an obstruction to universal local ranking, leaving open the shape of families where a local rule is exact.
