# Every possible cheapest failure, before seeing any payload

Use two arbitrary flat layouts with public arm lengths as in FLAT.md.
Names may repeat without bound. Observe equality of the complete
output words at a mask. Each enabled name has an integer price.
Minimize total price of a disagreement, breaking ties by the integer
bit mask with the first cost key least significant. Negative prices
are allowed. This can minimize emitted length after subtracting its
constant part. The same result holds for any translation-invariant
total order on additive cost vectors with a final unique mask tie.

Use Choices to specify a nonempty finite family. A leaf fixes an
entire scope. either takes union on an identical scope, permitting
overlapping alternatives. both takes the Cartesian product on disjoint
scopes. Reuse nodes as a DAG, with the root covering the cost keys.
weight builds an inclusive cardinality constraint. Check the probes
returned by cheapest in order. The first failure is the true first
failure among **all** feasible histories. If all pass, equality holds
throughout the family. With exact_support enabled these are exactly
the masks that can ever be first for some fixed payload.

## Proof

For each prefix before testing name i use the column x_i times
the prefix power of t. Together with 1 these span all local letter
coefficients by the prefix recurrence in FLAT.md. Remove fixed
monomial scales and divide prefix slopes by their gcd g. As there,
at t equal to the positive g-th root of 2 the reduced columns are
integers. Every column is a product of one scalar per bit, including
activation by its own bit. The evaluation of every per-symbol position
difference is a linear form on these rows over the reals. Its vanishing
for every symbol detects equality by uniqueness of the binary expansion
within each residue class. This also detects unequal lengths since
every trailing position belongs to some symbol. We need the cheapest
length conflict, so a global unequal-length exit would be unsound.

Start leaves with the coordinatewise products of their local factors.
At every node retain original candidate rows in increasing cost and
tie order exactly when independent of those already retained. For OR
merge the sorted child lists. For AND take all coordinatewise products
of one retained row from each child, using a heap to enumerate in order.

Inductive invariant: each possible row lies in the rational span of
retained rows no later than itself. At a union this follows from the
child containing it. At a product expand both child representations
by bilinearity. Feasibility is preserved by disjoint scopes, and both
price and mask tie key add, so every resulting candidate is no later.
Greedy elimination preserves the invariant locally. If a row violates
any linear form then some retained row no later must violate it. Thus
the earliest offending mask is present. Independent Sol weighted also
noted that rank is a worst-case lower bound if the forms are arbitrary.
They are restricted by word structure here.

## Exact support

Sweep the root basis in order. A comparison imposes interval equalities
between stored slots. For equal length retain it iff adding these edges
decreases the number of orbits under earlier equalities (ORBIT.md).
Then coloring one earlier component differently gives a concrete
filling satisfying every earlier comparison and failing this one.
Stop after retaining the first unequal length, which must fail even
on an all-constant filling. Earlier omitted basis probes are implied
by those kept. Earlier nonbasis probes pass by the cost-filtered span
invariant. Conversely no discarded probe can be the first failure.
The final sequence is uniquely minimal by inclusion among lists
required to **contain** the actual first failing mask for every filling.
This does not assert optimality for inferring an answer without probing
the witness, nor minimum cost for merely certifying equality.

With c distinct columns including the constant (at most named stages
plus one), each table stores at most c rows. Binary products consider
at most c² candidates, each with O(c²) elimination work. Union work
also depends on fan-in. Integer bit growth for primitive residuals is
as in FLAT.md. The exact width cap raises before large shifts. Orbit
pruning adds at most c polynomial-size interval problems. The cost
of finding a small circuit for an arbitrary policy is outside the bound.

Compare [Darwiche and Marquis](https://arxiv.org/abs/1106.1819)
on smoothness and decomposability, and [Bodlaender et al.](https://arxiv.org/abs/1211.1505)
on weighted representative sets. Here the tensor factors come from
repeated edit positions. Pruning by word equations sharpens the rank
guarantee to the exact support of first failures.
