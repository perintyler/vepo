# How much inference can be spent before sharing observations?

Saved 72cf89dba1407f6d23dc1d395ffc4f569c39dbc54b7a6fb51792410085908543, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 758badd51b5f7211336f2915c42b987a9e27997b753e2d95fa1751561a89f1b5. Take d disjoint copies of the F365 single-exception architecture, m arms each, and prepare exactly one fallback per copy. All deadlines must hold. Equivalently identify one symbol per coordinate by equality tests. One test costs one probe. Probe in batches of fixed positive sizes B, total Q<m. All earlier batch results are shared. Within a batch permit prior coordination but no feedback. No advice.

**Theorem.** The maximum number L(d,B) of inputs solved is also m^d times the optimal uniform success probability and the randomized minimax probability. The optimum allocates each batch as evenly as possible over unresolved coordinates. For d≥2 it matches fully sequential success exactly when each batch of size greater than two ends within the first d probes. The fewest batches preserving sequential performance for positive Q is 1+ceil(max(0,Q−d)/2). For d=1 every schedule is optimal.

## Counting

Each leaf permits one correct guess and can always realize one. The all-negative option remains available at every coordinate since Q<m. Query fresh values only. For b probes allocated as x_1,...,x_d, the number of possible batch results resolving j coordinates is the coefficient e_j of z^j in the product of (1+x_i z). The values themselves do not affect remaining capacity. Thus

    L(d,(b,B)) = max_x Σ_j e_j(x) L(d−j,B),   L(d,())=L(0,B)=1.

Changing two allocations to be more equal at fixed sum increases their product, weakly increasing every coefficient. Sol pool366 independently proved this argument. Random independent symbol permutations equalize success on every input. The uniform upper bound therefore gives the minimax value as well.

One batch gives the product of 1+x_i at the balanced split. Sequential feedback gives S(d,Q)=Σ_{j=0}^d binom(Q,j), by Pascal recursion. This can be exponentially larger. At Q=2d the sequential count is at least 4^d/2 and one batch gives 3^d. Absolute success can still be small.

## Sharp latency

For k unresolved coordinates and a batch of b, e_j≤binom(b,j), counting j-subsets of probes aimed at distinct coordinates. Sequential capacity split after b probes has exactly these binomial coefficients for 0≤j≤k by convolution. A batch loses capacity already against a fully sequential suffix if 2≤k<b, since e_2 is strictly smaller. If k≥b or k≤1 no loss is necessary.

Before a batch with p earlier probes, at least d−p coordinates remain unresolved. If all earlier batches preserved capacity, every count from max(0,d−p) through d occurs with positive coefficient. Thus the first batch with b>2 and p+b>d encounters some k with 2≤k<b. Earlier suboptimal allocations cannot improve upon the balanced rule. This proves the criterion. To minimize latency use min(Q,d) probes initially and pairs thereafter. No schedule can place more than d probes up through the last batch larger than two, and if all batches are smaller their total is at most twice their count.

## Checks

Python3.13.12 -B offline.py reproduces first.txt. Enumerated all allocations and response masks at d=1..4, Q=1..7, all 508 compositions, of which 324 preserved capacity. 55078 units including replay. Inference unknown. [Lidbetter's search games](https://doi.org/10.1137/120893938) also study locating multiple objects. This setting fixes one per block, allows final guesses and optimizes success by a deadline. Next remove the no-exhaustion assumption and test whether feedback should favor the most uncertain coordinate.
