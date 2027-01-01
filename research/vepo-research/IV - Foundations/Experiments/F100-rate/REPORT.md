# Rate of return to setup messages under adaptive verification

A uniformly random balanced sign vector X on n even names describes the first batch (negative means selected). A signal with at most M values is released before the fault set is chosen. On each posterior every fault set of size at least two must have probability at most p=n/(2(n−1)) of exactly one hit. As before, scan the complement unless there is one hit. Let Y be the balanced sign vector of a setup choice determined by the signal. Define normalized gain

    V = E[X·Y] √(n−1)/n.

The expected number of aligned paths is n/4+nV/(4√(n−1)).

**Theorem.** For all sufficiently large even n, uniformly for integers 1≤M≤n^(1/5),

    1 − max V = Θ(M^−2).

Thus b fixed-length bits give a gap of order 4^(−b) in this range. The theorem gives an exponent and does not assert an exact factor of four for each consecutive pair of optima. By F98 the unrestricted gap is O(1/n), negligible here. Constants are absolute and the sufficient panel size in this proof is not optimized.

## Converse

On every posterior all pair separations equal p by averaging, so Z=X·Y √(n−1)/n has conditional second moment one. Thus loss is E(Z−1)²/2. For any fixed setup, the uniform balanced overlap distribution has masses C(n/2,j)²/C(n,n/2), maximized at the center and O(n^−1/2) by Stirling. A window |Z−1|≤t has probability O(t+n^−1/2). Union over the M candidate setups with t a sufficiently small constant times 1/M leaves probability at least 1/2 outside. This holds even for randomized signals. A randomized setup can always be replaced by a best conditional choice.

## Achieving the rate

Take L a power of two with 2(L−1)≤M and L comparable to M. For bounded M the no-signal policy suffices after enlarging the constant, so assume L large. Write n=N+r, N=Lh, 0≤r<L. Use h names per binary group z and leave r even extra names. For nonzero binary labels a form the orthogonal contrasts

    Z_a = √((n−1)/(nN)) Σ_(z,i) X_(z,i) χ_a(z),     χ_a(z)=(−1)^(a·z).

The sum excludes the extra names. Unconditionally E Z_a²=1. Use either of the two selectors below, resolving ties uniformly.

* Select the largest magnitude ≤1. If none exists use the smallest.
* Select the smallest magnitude ≥1. If none exists use the largest.

Mix the two selectors with a probability chosen in advance so that the selected squared magnitude has expectation exactly one. The existence of this mixture with small loss is proved below. Send the selected label a and the sign of Z_a, with a fair sign at zero. Use as setup that character multiplied by the sign on the N names, and a fixed balanced pattern on the extras. By symmetry of the extra names,

    V = √(N/n) E |Z_selected|.

## Pair protection

Linear changes of group coordinates permute nonzero labels transitively, so the selected label is uniform and its squared magnitude has conditional expectation one given that label. Global reversal shows the sign disclosure does not affect any even moment. The stabilizer of a acts transitively on the other nonzero labels, and conditional expectation of the total energy equals its unconditional value by symmetry. Thus every contrast has conditional second moment one. Translations force mixed second moments of different characters to vanish. They also kill products of nonconstant contrasts with any extra coordinate or the constant contrast. Moments of the latter coordinates alone are unchanged by label conditioning, again by transitivity. Invert the transform to get the same conditional second moments of group sums as unconditionally. Exchangeability inside each group and fixed diagonal give all coordinate pair moments. This argument also covers r=0.

## Higher counts

Sol character_rates independently established the symmetry argument and a stronger concentration principle. Given the label and sign, translations in the kernel of a and permutations within groups preserve the posterior. For any indicator on at most four non-extra coordinates, average the indicator over this symmetry group. Flipping a single coordinate changes the average by at most 8/N since each specified position has orbit size N/2. Under independent fair signs the averaged indicator has its independent mean and exponentially small tails for any fixed deviation by bounded differences. Conditioning on balance and the specific signal costs at most O(L√n) in probability, so its posterior mean differs by o(1), uniformly over choices. This applies even for L up to n without extras.

With extras, condition first on their exact signs. Their marginal law given the signal is still the original hypergeometric law. Indeed conditional on those signs the label is uniform, and translations interchange the two signs of each contrast. With |Σ extra signs|≤L≤n^(1/5), the required total among the N names still has probability Ω(n^−1/2) under independent signs by Stirling. The same argument now applies to the non-extra positions of a mixed test, and any four extra positions are asymptotically independent fair signs. Thus triple hit probabilities tend uniformly to 3/8 and quadruple probabilities to 1/4. Sets of size ≥5 follow from the pair moments as in F98. This is an eventual guarantee.

## Window estimates

Here are quantitative details to justify using a growing menu. Put K=L−1. For either one-sided window of width t at magnitude one (below or above), 1/K≤t≤1/2, let π be its probability for the magnitude of a standard normal. Then π is comparable to t. For j≤6 distinct contrasts the joint probability of belonging to the window differs from π^j by at most

    C n^−1/2 t^(j−1).                                      (1)

We give the lattice argument since an ordinary weak limit for each fixed K would not suffice. Partition groups by the j character values. Their joint pattern set has R≤64 equally large cells since these values are the image of a binary linear map. Even with linear dependencies the j nonconstant characters are orthogonal. Condition on the extra signs, fixing total u on the N names with |u|≤n^(1/5). Write H=N/R and B_i for cell sign totals. On Σ B_i=u their mass is

    ∏ C(H,(H+B_i)/2) / C(N,(N+u)/2).

Use y_i=(B_i−u/R)/√H in the zero-sum Euclidean hyperplane. Lattice volume is √R (2/√H)^(R−1), by the basis of differences with the last coordinate. The mass per unit volume equals the standard Gaussian density there plus a pointwise error bounded by

    C n^−1/2 (1+||y||^6) exp(−c||y||²).

Indeed on ||y||≤n^(1/20), Stirling expansion of each binomial gives its normal approximation times 1+O((1+|B_i/√H|⁴)/H), and similarly in the denominator. The shift cancels since Σ B_i²/H=||y||²+u²/N. Outside that region the binomial tail bound exp(−B_i²/(2H)) times polynomial factors from the denominator and volume suffices after reducing c. Spreading each mass uniformly over its centered fundamental cell changes the Gaussian comparison by at most the same envelope by differentiation, since cell diameter is O(n^−1/2). All constants may depend on the fixed upper bound 64.

The projections onto the j orthonormal character axes are the Z_a up to the common factor √((n−1)/n). The union of fixed-sign boxes for the windows has bounded coordinates on those axes, each of width t. Thickening or shrinking each boundary by O(n^−1/2) covers the lattice displacement and rescaling. The Gaussian boundary mass is O(n^−1/2 t^(j−1)), while integrating the error envelope costs O(n^−1/2 t^j). These estimates use t≥1/K≫n^−1/2. This proves (1) uniformly even after averaging over the extras.

## Calibration and loss

Let W be the count in that window. For a binomial(K,π) variable the sixth moment about Kπ is O((Kt)^3) since in the centered expansion every surviving index occurs at least twice. Comparing the first six factorial moments using (1) gives

    P(W=0) ≤ E(W−Kπ)^6/(Kπ)^6 ≤ C[(Kt)^−3 + n^−1/2/t].

In detail, a term with j distinct indices among i factors of W has discrepancy O(K^j n^−1/2 t^(j−1)), multiplied by O((Kt)^(6−i)). Since i≥j and Kt≥1, division yields the second bound. Integrating against 2t through 1/2 and including the initial interval [0,1/K] costs O(K^−2+n^−1/2). If the half-width window is empty, the selected squared distance from one is at most (1+max |Z_a|)². The contrasts have uniform Gaussian tail bounds by the same cell estimate at j=1. Thus the sixteenth moment of 1+max |Z_a| is O(log^8(2K)) by the union bound and integration. Hölder bounds the empty-window contribution by

    O(log(2K) (K^−3+n^−1/2)^(7/8)) = o(K^−2)

for K→∞ and K≤n^(1/5). Consequently each selector gives expected squared distance O(K^−2).

For a sufficiently small constant d>0, with probability at least 1/2 no magnitude lies within d/K of one. This follows from the one-dimensional lattice bound, which also holds at width d/K. Except on the rare half-width miss, the below rule then has squared magnitude ≤1−d/K and the above rule ≥1+d/K. On the rest of each successful half-width event their deviations have the same respective signs. Contributions of the half-width miss to the expected squared magnitude and its deviation from one are o(K^−2) by the preceding estimate. Thus the two means bracket one. Interpolating exactly gives E|Z_selected|²=1 and 1−E|Z_selected|=O(K^−2). The factor √(N/n) costs O(L/n), completing the proof.

## Prior art and finite warning

Compare [Suresh et al.](https://arxiv.org/pdf/1611.00429) on randomized rotations and quantization for distributed mean estimation. The rate resembles high-resolution scalar quantization, but the choice here is among correlated path directions. Enforcing the price of an adaptive fault choice requires exact conditional second moments, then additional one-sided higher-order inequalities. No claim of universal optimal constants or efficient calibration on large panels.

Python 3.13.12, python3.13 -B verify.py. Exact group-count enumeration, conditioning on a representative label and sign, using hypergeometric profiles up to size four. All eight panels satisfied the moment requirements. L=4 at n=12,14 **failed** on triples, with risks 45/77 and 1359/2431 respectively. Panels 16,24,26,32,34 passed at L=4, as did n=16 at L=8. The latter achieved normalized gain about .908 using 14 messages. These tests distinguish calibration from full safety. They are not an estimate of the asymptotic threshold. Charged 152320 under 180000. Manifest 2726fd0ab9009118ef62885bd8af4aff2362364ff0f4bdebc08e203b4b453eda. No timing or inference estimate. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved b364fe6a7e67d5bce4a3d3a4e7584c61e454582a901feea7952ce95005b8b509, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

Next, can one guarantee safe disclosure from successive refinements, where each message has value at a different time and replaces part of an audit's private randomness?

