# Exact capacity curve for independent branches meeting without reuse

Each vertex applies an arbitrary unknown function to the outputs of its children. Leaves are unknown constants. Different child subtrees are disjoint, so no vertex feeds two consumers. Every output has m≥2 possible states. The price c_v for one table query at v is positive. All realized outputs must be known within R deterministic adaptive batches.

For any integer wave labels r_v∈[1,R], let d_v be the number of children whose entire subtree has maximum label at least r_v. Then the exact minimax price is

    min_r Σ_v c_v m^{d_v}.

It is attained by evaluating every vertex in its own designated wave on all then possible argument tuples. It is discretely convex in R. The exact fixed-label optimum also holds with node-specific output widths m_v≥2 that can only decrease toward the consumer. The formula then uses a product of widths. The savings algorithm and convexity proof below are for common m.

## Why adaptivity cannot beat the labels

The upper bound follows by forward propagation. At v's batch, any child subtree with all labels strictly earlier is completely known. Charge the entire alphabet for each other child. With unequal widths use the product of the latter children's widths.

The adversary calls a gate live if it has a still unqueried reachable entry. Call a subtree closed if it contains no live gate. Maintain the following facts before each batch.

* Every closed subtree has a fixed output. Every other subtree can still produce every output symbol, by some completion of the transcript.
* At any gate in an unclosed subtree, all prior replies on possible inputs agree with addition of the arguments modulo the output width. The empty sum is zero.

These hold initially. Freeze the incoming batch requests and mark for retirement each live gate for which the requests together with old replies cover its entire possible input set at the start of the wave. That set is the product of the child possibilities. Predict which subtrees will close by removing the marked gates. We show all unmarked live gates will still have holes, and each newly closing subtree can deliver **any prescribed output** without violating disclosures. Prescriptions come only from above and each subtree has at most one consumer.

Consider a newly closing subtree with prescribed output y.

* If its top gate is retiring, choose any previously unanswered reachable tuple. This batch must include it. Newly closing children can realize the corresponding coordinates, and previously closed children already have the prescribed coordinates by reachability. Answer the chosen entry with y.
* If its top gate retired earlier, some child must be newly closing. The gate's possible rows already carry modular sums. By changing the desired value of one newly closing child, one can attain y because that child's alphabet is at least as large as the output alphabet.

In either case realize these instructions recursively. Disjointness prevents collisions. At an unclosed subtree whose top gate remains live, choose one reachable tuple untouched even by this batch and prescribe its coordinates for the newly closing children. Other unclosed children can still attain their coordinates. Thus the hole remains reachable. At an unclosed subtree whose top gate is no longer live, there is some unclosed child, so addition still covers the entire output alphabet. Fill all other newly requested rows by the provisional modular rule. Requests outside reachable domains can never become relevant later. This defines all answers jointly, by a downward choice of prescriptions and an upward check of possibilities.

A live gate at termination would allow two different required outputs. Charge each gate at least all the reachable entries present just before its retirement wave. These products are precisely the costs of the labels given by actual retirement times, since a child subtree is unclosed exactly when some vertex there has yet to retire. This proves necessity. Sol join_tree independently proved the two-wave case and identified the obstacle of previously fixed offsets. The recursive prescription above works even through an already fully revealed gate.

## Price recursion and diminishing marginal value

Let V_v(t) be the optimal cost of v's subtree with t waves, V_v(0)=∞. A top gate can always move to the last permitted wave. Allow a set L of children the entire t waves, requiring every other child to finish by t−1. Charge c_v m^{|L|}. If an allowed child finishes earlier the bound remains valid, and any labeling is priced exactly by taking the children that actually use the last wave. Therefore

    V_v(t) = Σ_i V_i(t) + B_v(t)
    B_v(t) = min_L [ c_v m^{|L|} + Σ_{i outside L} Δ_i(t) ],
    Δ_i(t) = V_i(t−1)−V_i(t).

Sort the child savings descending as δ₁≥…≥δ_d. For fixed cardinality take the largest savings. The increasing costs p_j=c_v(m−1)m^{j−1} of adding late children then give

    B_v(t) = c_v + Σ_j min(δ_j,p_j).

At t=1 every child saving is infinite and B_v(1)=c_v m^d. The recurrence computes all prices in O(R Σ_v (1+d(v) log(1+d(v)))) numerical operations for child counts d(v).

By induction child savings decrease weakly in t, so B_v(t) does too. Moreover B_v(t)−B_v(t+1) is at most the sum of the child saving decreases, by evaluating the same minimizing subset at both arguments (use the minimizer at t+1 for the upper bound). For t≥2 this gives

    Δ_v(t) ≥ Σ_i Δ_i(t) ≥ Δ_v(t+1).

Leaves have constant price and infinite first saving. Thus the full curve is discretely convex.

## Exact example

For a perfect d-ary tree with d≥2, height h edges, unit prices and n vertices, the cost is

    n + (m^d−1) Σ_{j=0}^{h−R} d^j

with an empty sum zero. For R≤h each child saves at least m^d−1 by using the last wave instead of stopping one earlier, by induction or infinity at R=1. This covers even the final incremental price (m−1)m^{d−1}. All children can therefore use R waves and the top gate tabulates its whole table. With h+1 waves every gate needs one entry. The excess work above n shrinks geometrically with the deadline. On 15 binary gates including leaves, m=2 gives 36,24,18,15.

This distinguishes merging independent branches from the opposite orientation in F163, where shared inputs enable coordinated bets. The [tree evaluation model](https://www.cs.toronto.edu/~sacook/homepage/pebbles2.pdf) also uses arbitrary function tables. Our objective is total table queries at a fixed feedback depth with every output required.

## Evidence

Run python3.13 -B adversary.py and curve.py. Seeds 170 and 171. The adversary maintained the invariants in 280 adaptive traces, changing 680 provisional answers on newly closed gates. Sorted prices matched brute force on 120 small cases. Larger examples checked convexity and eventual serial cost. Charge 39639+213300 structural units. Inference costs unknown. Saved 7f9aaf7aa856df152396b632665f0168e6460c5502efb3f738a980afb74d8737, base d6036f206787580a4b0f6d8548b43e1579589ecf. No Slot changes. EVIDENCE.sha256 digest cde39a08aff5987e3a8116636f9d11e7976831523cc8b03ee6275ba719e123e2.

Next test whether widening an output alphabet can create adaptive value even without reuse.
