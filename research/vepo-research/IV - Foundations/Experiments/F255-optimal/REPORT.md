# The optimal common law for independent histories at minimum budget

Take m=2^d labeled free actions, d≥1, and at least two ordered checkpoints. Each of d+1 independent agents samples one binary cut from the same law, executing each action either before all checkpoints or after all of them. By F251 and F254 universal connectivity certification given passing histories is equivalent to distinct columns up to complement. At this minimum number of rows, the largest success probability is exactly

    G_d = ∏_{j=1}^d (1−2^(−j)).

It tends to about 0.289. Up to action relabeling, fixed signs on actions and the irrelevant choice of overall sign on each sampled row, the only optimal law is uniform on the Walsh rows (all parities of a d-bit name). Thus independence plus a common policy imposes a reliability cost even with the best action labels. Distinct assigned roles can instead deterministically choose a constant row and each of the d name digits. The theorem excludes intermediate-gap schedules and feedback.

## Two extremal recursions

Use ±1 rows, identifying a row with its negative since success does not depend on its sign. In the auxiliary problem F_d, take d iid rows, requiring all columns distinct without quotienting by column complement. Each of the 2^d binary patterns must then occur once. Every successful row is balanced and every pair orthogonal. In the original problem multiply each column by its first sign. The remaining d rows must then succeed in the auxiliary problem. Consequently every pair of sampled original rows must be orthogonal as well.

The success probability is a multilinear polynomial in atom weights since a repeated atom prevents success. This holds for F₁ too, where only one row is used. A maximum exists. If two support atoms cannot co-occur in a success, shifting their combined weight to one or the other leaves a linear objective on that segment, and at a maximum both endpoints also maximize it. This is the standard [hypergraph Lagrangian support reduction](https://alessandracaraceni.altervista.org/MyWordpress/wp-content/uploads/2014/05/Hypergraph_Lagrangians.pdf). Thus an optimizer of minimum support uses pairwise orthogonal rows. Atoms never used in success cannot have mass for a positive optimum. The auxiliary support is in the balanced subspace and has size at most m−1. The original support has size at most m.

For probabilities padded with zeros to n entries and 1≤k≤n−1,

    ∑ p_i(1−p_i)^k ≤ (1−1/n)^k,

with equality only at uniform weights. The function x(1−x)^k is strictly concave up to 1/(k+1) and then decreases. Its tangent at 1/n has nonnegative slope and majorizes the function on the entire interval. Sum the tangent inequalities. Sol law255 independently confirmed this step and both conditional recursions.

In F_d, d≥2, condition on the first row i and exclude repetitions of i in the remaining d−1 draws. The conditional rows are still iid. Their restrictions to either one of the halves of row i must give a successful instance of F_{d−1}. Hence

    F₁ = 1,
    F_d ≤ (1−1/(2^d−1))^(d−1) F_{d−1}.

Uniform nonzero parity rows attain equality. Given the first nonzero linear form, all remaining nonzero forms other than that one restrict two-to-one to the nonzero forms on its kernel. Separation there implies separation on the other half by translation. Thus F_d equals the probability that d independently sampled nonzero forms are independent, namely ∏_{i=0}^{d−1}(m−2^i)/(m−1)^d.

In G_d, condition likewise on the first atom and no repeats of it. Multiply by the first row to normalize signs, giving iid rows for F_d. Hence G_d≤(1−1/m)^d F_d, the claimed product. Uniform sampling of all parity rows, including the constant, attains equality because multiplication by the first row translates the remaining choices to uniform nonzero parity rows under the conditioning.

## Rigidity

Every optimizer with orthogonal support uses a full basis and uniform weights, by the strict tangent inequality (F₁ is immediate). In fact every optimizer has orthogonal support. Otherwise choose one of minimum support among the nonorthogonal optimizers. Merge a nonorthogonal pair in either direction. Both endpoints are now orthogonal optima by minimality. Their bases share all but one line in the same ambient space, which uniquely determines the remaining line. That contradicts distinct atoms.

In F_d equality in the averaging step implies equality after conditioning on each first atom a. In either half, the restrictions of all other atoms are uniform on an optimal support of size m/2−1, so each projected line has exactly two preimages. Take any b other than a and its partner c on the positive half. Orient c to agree there with b. Orthogonality forces c to disagree everywhere on the negative half. Thus c=a·b pointwise, up to overall sign. Adjoin the constant line to the basis and normalize all rows to be positive at one fixed action. They now form a group under pointwise product, of size 2^d and exponent two. Choose d generating basis rows. Their d signs on each action give distinct names since two identical names would produce identical columns in a square orthogonal matrix. Every row is a parity in those names. For G_d normalize by one support atom, then use the F_d characterization for the remaining atoms and undo the normalization. This proves the asserted form including all symmetries.

## Checks

Python 3.13 -B audit.py. Weight grids on four actions at denominators 4,8,12 each gave precisely two maximizing supports and value 3/8. All 30 balanced orthogonal bases on eight actions modulo row signs gave F₃=24/49 and adjoining the constant gave G₃=21/64. On 16 actions change the signs in the first four parity rows on the four columns having both low bits zero. Orthogonality persists, but success falls from 315/1024 to 225/1024. The square basis condition alone is insufficient. Aggregate 79115 structural cases. Inference unknown. Saved 4504f4f78106c2d1a4d98053e04aa7df3c3ca12eabd6b8de003028637c97d77c, base d6036f206787580a4b0f6d8548b43e1579589ecf. EVIDENCE.sha256 digest 1c216277570fc44a7d0b5951173c5aa040ca6dfd4d4a13c102412dfcc2eadf2c.

Next examine whether role diversity has an exact value at intermediate levels of coordination, from anonymous iid agents to distinct assigned digits.

