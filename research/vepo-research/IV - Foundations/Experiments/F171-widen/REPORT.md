# A wide interface can create value for adaptivity without any reuse

Take disjoint function trees as in F170. Every output is consumed by at most one other function. Tables are independently arbitrary, all actual states required, and a batch is simultaneous. Allow varying finite output widths ≥2 and positive fixed per-entry prices. A fixed schedule assigns one batch to each table, covering every input possible given earlier replies.

**At two waves a fixed plan is always optimal. At three waves a fixed plan can cost strictly more.** The example below is asymptotic. It uses a very large arity and no claim of a practical size threshold.

## Two waves

For any first batch assign every completely covered table to batch one and the rest to batch two. The fixed price charges each later table the product of the possible output counts from its children. Recursively a late child can supply its full alphabet, and an early child supplies at most the smaller of its output width and the product of its children's counts.

The adversary attains all these counts and keeps a missing input possible at every later table. Select a missing tuple for each later table. Require its child sets to include the corresponding coordinates. A later table can deliver any possible output, since the selected tuple is reachable and its answer is free. At an early table choose the image of the child product to have the prescribed maximal size and contain any required symbol. These choices are consistent from the leaves up, with one constraint from above per table. No sharing is essential. Every possible missing entry must then be probed in the final batch. Counting the prior queries gives the stated fixed lower bound.

## A coloring lemma

Write N=2^k, L=N/8, q=3L and δ=8/(35·24⁴)=1/1451520. For every sufficiently large k and every mapping of the k-cube to q colors there are **three coordinates** such that fixing those coordinates in any of the eight ways leaves at most (1−δ)L different colors.

For each triple of coordinates choose the three-bit pattern maximizing the number of colors visible on that face. By the [finite hypergraph Ramsey theorem](https://fanchung.ucsd.edu/epbk/ramsey.pdf) there are 840 coordinates with identical chosen patterns on every ordered-by-index triple once k is sufficiently large. Split the 840 into seven successive blocks of b=120. A word is typical if in each block both bit frequencies are between 3/8 and 5/8. The binomial tail and union bound leave at least 7N/8 typical words.

Within each color form disjoint triples of typical words, discarding at most two per color. This yields at least (7N/8−2q)/3=N/24 triples of words. In each block one pair of a given triple agrees in at least b/3 positions, since at least two bits agree in every position. Its counts of joint zeros and joint ones differ by at most b/4 by typicality. Each is therefore at least b/24. The same pair works in at least three of the seven blocks. Choosing one coordinate in each of these three blocks gives at least (b/24)³ coordinate triples on whose designated faces both words occur. This uses the homogeneous prescribed pattern and the availability of both common bit values.

On a given face, each such disjoint same-color pair contributes at least one to the deficit from L distinct colors. There are 35b³ triples of coordinates from distinct blocks. Averaging the deficits gives a maximum deficit of at least

    (N/24)(b/24)³ / (35b³) = δ L.

Since the designated pattern was the best on its triple, all eight corresponding faces have at least that deficit. This is an obstruction even when the adversary chooses the values of the fixed coordinates after seeing their identities. In contrast, a requirement that every small face be injective would only show that some particular set of fixed values loses rank.

## Making the choice economically useful

Use k disjoint arms of three stages each. An unknown leaf supplies one of M=k+1 states, a unary function maps M states to M, then a unary function maps M states to a bit. The k bits feed a single gate f with q outputs. A final unary consumer takes that output. Set w=3L/5, each arm entry price w/k, gate entry price δ/16 and final entry price one. These positive rational prices may all be scaled to integers.

The baseline for one query per arm stage totals 3w. Move the final consumer to the last batch without loss. Suppose d arms finish strictly before that batch in a fixed schedule. Each such arm must use at least one full M-entry table in the worst case, for a premium w. A three-stage chain cannot have three consecutive strict wave records in two waves. Take identity middle maps and surjective last arm maps. These choices force the charges simultaneously and keep every unfinished arm capable of both bits before the last batch. Completed arms can supply fixed bits. If f is earlier, choose it to maximize the image of the resulting face. Its earlier tabulation covers the entire face. If f is still pending every output is possible. Ignoring even the charge for f, fixed cost is at least

    3w + min_{0≤d≤k} [ d w + min(3L, 2^{k−d}) ] = 3w + 3w + L.

For d=0,1 the capped term is 3L. At d=2 the expression inside brackets is 3.2L, at d=3 it is 2.8L, and thereafter it increases because the marginal image reduction is at most L/2.

The adaptive schedule first reads every leaf and all of f. Choose the triple from the lemma by scanning face images. In batch two evaluate the middle stage of every arm and tabulate the last stage on all M inputs for just the three selected arms. In batch three query the remaining arm entries at their true inputs and evaluate the consumer on the image of the selected face. This costs at most

    3w + 3w + (1−δ)L + Nδ/16 = 6w + L − δL/2.

Thus even **paying for the entire table** there is a strict worst-case gain. The algorithm needs no probability distribution on actual code. The wide gate's representation creates a constraint on its possible behavior across alternative future tasks.

## Evidence and scope

Sol wide_formula proposed Ramsey homogenization for codimension two and q=N/4. The naive scheduling transfer fails there because leaving all arms uncertain is already as cheap at the consumer as the proposed fixed face. The new proof uses three coordinates, a quantitative collision count and arm prices that uniquely favor fixing three coordinates. Related [polychromatic cube coloring](https://davidoffner.wordpress.com/wp-content/uploads/2016/05/polychromatic.pdf) studies coverage over subcubes. Here for one direction every parallel face must have an image deficit.

Run python3.13 -B check.py. It verifies the binomial tail, common-coordinate bound, block pigeonhole calculation, normalization and illustrative price minima. It does not enumerate a Ramsey-size cube. Count 53800 structural units. Inference costs unknown. Saved 7f9aaf7aa856df152396b632665f0168e6460c5502efb3f738a980afb74d8737, base d6036f206787580a4b0f6d8548b43e1579589ecf. No Slot changes. EVIDENCE.sha256 digest 2241b19ff17f0876d9f754aa463ff074c56a65febee1230599e16ccb44bd5ad7.

Next replace the Ramsey threshold by a quantitative argument at tractable arity, or test whether small signatures always admit a universal worst case.
