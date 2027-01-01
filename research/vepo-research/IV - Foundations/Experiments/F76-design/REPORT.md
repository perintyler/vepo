# Choosing productive measurements before seeing any values

Action i reads a_i y+b_i z, a scalar with known rational rows, target vector y and arbitrary nuisance z. All values are exact. The score v(S) counts independent linear target combinations identified by a chosen set S. It measures identifiable dimension, without weighting the different directions or accounting for noise. F75 gives

    v(S) = rank([a b]_S) − rank(b_S).

Indeed the target space is obtained by canceling nuisance coordinates. This is a difference of ranks for a linear [matroid perspective](https://people.inf.ethz.ch/fukudak/conf/fim06/pres/LasVergnas/06TPMM5.pdf). Under a uniform finite-field model, each dimension contributes exactly log₂(field size) bits since the two ranks determine reply entropy and reply entropy conditional on y. No uniform rational prior is assumed.

## Exact design and a diagnostic

For each independent choice I of nuisance rows with size t≤k, let C be every action with b_i in their span. Then

    optimum at k actions = max_I min(k−t, v(C)).

Every candidate batch has such a nuisance basis and lies in its closure C. Conversely the full rows indexed by I are independent. Extend them by full rows from C until reaching size k or spanning C. This achieves the stated score. Include the empty basis. The procedure is polynomial for bounded nuisance rank with an exponent depending on that rank. Adaptive choices cannot improve the attainable dimension since every path is itself a batch.

The score is submodular exactly when there is a single linear map taking each nonzero b_i to a_i. Necessity follows because every action with nonzero b_i has zero standalone gain. Under diminishing returns none can ever help. Thus all cancellations among those actions alone have zero target contribution, giving a well-defined linear map. Conversely if it exists, only actions with b_i=0 contribute, reducing to their row rank. A zero singleton score need not justify rejection. With budget two, a greedy rule picking z₂ first from z₂,z₁,y+z₁ obtains zero instead of one. Sol rank_design independently supplied this example and the criterion, correcting an initial weaker test modulo all pure rows. These statements concern individual scalar actions. A grouped action can already contain both useful rows.

## One unknown offset per environment

Let each b_i be a unit vector naming an environment. Within group G let U_G span differences of target rows from any one reference row. For opened groups J, put F(J)=dim Σ_(G∈J) U_G. It is monotone and submodular by the dimension formula. With k actions the optimal value is

    p = max over |J|≤k of min(k−|J|, F(J)).

Buy one reference in each group and enough independent differences by reading their other endpoints. This is the estimable-contrast geometry of [block designs](https://webspace.maths.qmul.ac.uk/l.h.soicher/designtheory.org/library/preprints/saturatedblockdesigns.pdf) with arbitrary target rows and a budget shared by references and additional readings. Sol also observed the simpler guarantee p/2 by purchasing independent same-group pairs.

**Algorithm.** Order groups greedily by largest increase in F. Evaluate every prefix using the displayed minimum, including the empty one. Materialize the best prefix's readings as above. This uses standard [greedy submodular maximization](https://thibaut.horel.org/submodularity/papers/nemhauser1978.pdf) on the groups. The following guarantee uses integer rank and trades extra groups against fewer target dimensions.

**Theorem.** The result m satisfies both

    m ≥ 3p/4,                 m ≥ p−floor(5p/36+1/2).

Both the uniform ratio and the limiting ratio 31/36 are sharp for this rule under adversarial tie order.

Take an optimal set of g groups, so k≥p+g. Assume d=p−m≥1. At prefixes of length at most j=g+d−1 the reading budget still allows m+1 dimensions. Hence F≤m on each. Enough groups exist, since exhausting the groups sooner would give F≥p. At residual x=p−F>0, greedy reduces x by at least ceil(x/g), by averaging the joint gain of the optimal groups. Let

    I(u) = integral from 0 to u of 1/ceil(t/g) dt.

Each of the first j steps decreases I by at least one. Thus g+d−1≤I(p)−I(d). If d≤g then I(d)=d. The concave function I has supporting line g+5u/18 at u=3g since its adjacent slopes are 1/3 and 1/4 and I(3g)=11g/6. This gives 2d≤5p/18+1. If d>g, the integral difference is at most g log(p/d) and the left side is at least 2g. Hence d/p≤exp(−2)<5/36. Finally the rounded bound forces d=0 for p≤3 and d≤1 for p=4. For p≥5 it implies d≤p/4.

**Sharp examples.** Represent coverage sets by groups with one zero reference row and one coordinate row per element. For two disjoint optimal pairs, add an earlier decoy pair containing one element of each. At k=6 greedy obtains three and optimum four. For g a multiple of twelve use g disjoint optimal triples and k=4g. First offer g/3 decoy triples taking the first element from each consecutive three groups. Then offer g/2 pairs taking the second element from each consecutive two groups. Ties favor this order. Greedy now has 2g coordinates after 5g/6 openings. Each further group adds one. The best prefix balances 2g+t with 4g−5g/6−t at t=7g/12, giving 31g/12 versus optimum 3g. These are bounds on this algorithm, with no computational hardness claim.

## Evidence

Python 3.13.12, seed 76, python3.13 -B corrected.py. First comparison failed because a helper enumerated stale entries of a tuple replaced during elimination. Preserved it, corrected indexing and added a two-row control. Reduced retry grid under reserve. Exhaustive subset comparisons at all budgets on 60 small generated menus, 30 per mode. Verified the diminishing returns criterion and the nuisance basis formula. Checked the rounded greedy recurrence on 16290 integer pairs through p=180 and the sharp examples at g=2,12,24,36. First allowance 125000 conservatively charged, corrected 48324 under 60000. Manifest f90bb7ee41d6cfa583c32f9a4a67d3caf5b83415eb749bcc8b8c01c82f924563. No source change, timing or inference estimate. Thread 01a28d3f-a562-7c10-a64b-fa6c984a0347. Owner /Users/tyler/repos/vepo, Slot /Users/tyler/.vepo/slots.noindex/vepo/slot-27, ref vfr-1219-foundations, saved 7cef53406ff0f776217b0536a50334cb9a3187412115ea9cb2deabc852658003, Git base d6036f206787580a4b0f6d8548b43e1579589ecf. CLI and MCP clean 2bb27f6 at launch, observed upstream main 2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320. Historical controls unchanged. Experiments are in this private program directory.

Next implement pre-dispatch selection with explicit linear certificates, then determine how simultaneous readings or bounded errors affect value.
