# Failures add exactly, successful receipts can be shared

A finite system lists worlds, each a subset of paths with stable independent opaque labels. A request for any set succeeds with those labels iff all paths are live, else returns an anonymous erasure. Require complete acquisition of the live domain and its labels for every world. Parallel batches in r≥1 waves may depend on previous results. A product has disjoint paths and every Cartesian combination of worlds. Queries may mix any factors.

Let E_r be the minimum worst number of **erasures** with no charge for successes. Let Q_r charge all probes. For any finite list of systems,

    E_r(product) = sum_i E_r(i).

This is an exact law even for arbitrary live-set families. The corresponding law for Q_r fails. We give exact total costs for a class of branching systems with arbitrary sizes and any r. Compare the deterministic direct sum result of [Jain, Klauck and Santha](https://arxiv.org/abs/1004.0105) with individual input queries. Here a single probe can inspect arbitrarily many factors at once. The charging argument uses the conjunction oracle and the particular price on failures.

## Local adversaries

Fix arbitrary labels. As in F42, binary answers alone suffice for scheduling. A leaf must have received the entire live set since changing an unseen label preserves all observations. Keep the local transcript on each factor with the local candidate worlds and the labels hypothetically acquired there. Its value is the minimum worst additional erasures with the remaining waves. Values are zero at solved states and infinite at unsolved states with no waves left.

Given a global batch process factors in order. On each factor take local projections of probes not already killed by an earlier factor. Ignore empty local projections which always succeed. For this fixed projected batch some realizable local reply has

    number of local erasures + residual local value ≥ previous local value

by the minimax recurrence. Retain the corresponding local worlds and hypothetical receipts, counting even successes whose global probes might yet fail. Remove probes erased on this factor. That pays for the local inequality, each global erasure just once. Global replies are constant on the remaining product. No projected residual can be unsolvable in the remaining waves for a correct protocol. Indeed one can fix compatible worlds on all other factors, use the global continuation, and ignore any surplus local receipts. Equivalently, at termination every retained product world has received all labels globally, so each local transcript is solved as well. Telescoping proves the lower bound. Simultaneous independent schedules give the upper bound.

## A geometric adversary

A plain factor of height h has one world per leaf of a complete binary tree. Path v for each internal node is live exactly below its right child. A padded factor adds at least one private path at each leaf, with as many extras as desired, for example to give every domain size h+1. A request succeeds on a rooted subtree, everywhere or nowhere. On a product these sets are rectangles.

Write C(h,r)=(r+b)2^a−r for h=ar+b with 0≤b<r. This minimizes the sum of 2^d−1 over r nonnegative integer height drops totaling h by balancing the drops. Let P index padded factors. Then

    E_r = sum_i C(h_i,r)
    Q_r = E_r + max(1[P nonempty], number of i in P with h_i≥r).

For the lower bounds we strengthen the F42 rank argument. Given an arbitrary multiset of proper rooted subtree tests on a height h complete tree, there is an answer cell containing a compressed complete tree of height h−d with at least 2^d−1 negative answers. A compressed tree is embedded by retaining leaves and suppressing unary nodes. Restricting a subtree query to it preserves the query type.

Height zero is immediate. Count k_L,k_R tests in each half including those at the half root. Recurse within each half ignoring whole tests there, obtaining costs c_j=2^(d_j)−1 and negative counts f_j with c_j≤f_j≤k_j. If k_R≥c_L+1, take the left witness. Its drop increases by one and f_L+k_R≥2c_L+1. Likewise with sides reversed. Otherwise

    k_R ≤ c_L ≤ f_L ≤ k_L ≤ c_R ≤ f_R ≤ k_R.

All are equal. Both witnesses reject every test on their half. Join them under the root, gaining one height with a common all-negative transcript. Trim to the promised embedded tree. Sol product_cut independently gave this proof in the compact symmetric form.

As with local values, process factors in order and erase still-active rectangles on their first negative coordinate. Charge the drop in each factor to disjoint erasures. Retain the product of the embedded trees, and repeat wave by wave. At termination heights have to be zero. This proves the stated erasure lower bound.

## Price of the final receipt

Use the geometric adversary up to the last wave. In that wave process plain factors first, charging their final height drops to erasures. Ignore these killed probes. Each padded factor still at height H_i>0 has 2^H_i retained leaves. No private label of one can have been acquired while another remained possible. The remaining probes must supply at least one private label of each such factor everywhere on the retained product.

Draw independent uniform leaves on this product only for the following counting argument. Value a delivered private receipt on axis i at 2^H_i, counting at most one per probe per axis. If a probe requests private labels on a nonempty set J of these axes its expected value is at most

    (sum over J of 2^H_i) / (product over J of 2^H_i) ≤ 1,

since all factors are at least two and the sum is at most the product for two or more of them. Thus at least sum_i 2^H_i further probes are required. Each such axis pays its final balanced-cost summand plus one. Each padded axis of initial height h_i≥r that already reached zero paid at least C(h_i,r)+1 in earlier waves, since a drop of at least two could be split using the spare wave. Finally if any padded axis exists, the full erasure adversary alone forces one additional successful call since the domain cannot be empty.

For the matching schedule unroll each plain tree in balanced blocks by querying the internal nodes in that block. This covers its paths. For padded axes of height ≥r use balanced blocks with positive last block. In that final block query the full domain of each remaining leaf, one success guaranteed. Smaller padded axes can identify their leaf in h_i single steps before the last wave. Append all these now-known domains to every last-block request of one large padded axis. If none exists request them once together. This attains both formulas.

In particular n padded height-one factors cost 2n fixed probes but only n+1 with two waves. Separate two-wave optimization still costs 2n. For fixed r and large enough individual heights there is no saving. Both behaviors occur with independent worlds and every local live set of constant size. Cross-system failures carry no subtype information in this model.

## Tests

The strengthened one-dimensional rejection inequality held for 21457 batches including every edge subset through height three and multisets through size nine at height two. A separate brute-force program preserving actual receipts, using all intersections of possible domains as actions, checked ten products for each of one through three waves. Two padded height-one factors gave 4,3,3 and a plain height-two with padded height-one gave 5,4,4. Total 44529 charged events including reserve under 190000. No exhaustive test of the general erasure identity is asserted.

Replay python3.13 -B verify.py from evidence folder, Python 3.13.12. Manifest 33d6682162087530495e71827f64e1d61c7cc18014808c2352c27a4f254d7fdf. Unchanged 7e91f4ee34c074d57f009e387b5376fa4c246ae62143e6036ca4047f4d6a1bd3, base d6036f206787580a4b0f6d8548b43e1579589ecf clean 2bb27f6. Costs unknown, no native claims. Next compute the joint tradeoff of ordinary probe cost and erasures on arbitrary small families.

