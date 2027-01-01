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

## Evidence

Guarded op 3257 from 5b1e155ae29b424422bdffb3f6875ffeeae1939aeb2d837f774d719ed47d7d9b to 9a11b177e8f1dbfc02d90e80b135430e93210a8be38b6a3e0e7f460eb1fd4067. Clean CLI MCP 2bb27f6 matched upstream main, Slot Git d6036f206787580a4b0f6d8548b43e1579589ecf, owner setup HEAD 5a6883f9c53973679fff546aab445b7787c48655 per baseline, PR 73 head 525bb7d41dd6ce97710304d7ec1aea943620d320 unchanged. Sync and saved audit 203 retained and three new paths plus MCP digests. Scoped vepo check fmt only, lockfile advisory. Direct 172 tests passed. From the Slot with research/delta-algebra and providers of 87 on PYTHONPATH run python3.13 -B -P on oracle.py, scale.py, panel.py, late.py. Replays matched. Sol weighted independently validated the cost argument and suggested heap enumeration with an optional Gram-rank stop. Implemented heap and full-column stop. Telemetry 316 MCP and 13,977 CLI, known absent read only.

* Independent all-mask prefix partition oracle, all 1,296 pairs of two stages on six shapes with one sampled budget and pricing each, then 3,800 seeded edits, shuffles and explicit overlapping unions (seed 959). All 5,096 exact first-failure supports agreed. Verified 7,861 actual binary first witnesses in addition to immediate length failures. 29,003 feasible settings, rank sum 12,837, support 9,582. 172,164 candidate rows. Full basis can overestimate considerably, e.g. four optional positions on each side with all negative costs, first all-on test sufficient vs rank five.
* 32 decisions at exact weight 16, reversed unit-width layouts. 601,080,390 feasible settings, 1,290 circuit nodes, 27,982 candidate rows, 32 probes. 96 decisions in 24 all-or-none groups, 16,777,216 feasible, 95 nodes, 459 candidates, 25 probes. The latter still required 2,496,308 periodic overlap checks during orbit pruning. No timing claim.
* Per run on 71 Git cases of 87, 1,591 provider reads of 48,886,358 bytes. Exact floor(n/2) changes, cost sum of enabled line-count deltas. Split equivalent vs original, all equal, 187 probes of 778,768 feasible. Reversed layouts all failed on first probe of 194 planned. Cyclic three-name variant unrestricted, all failed on first of 209 planned out of 276. 68 direct all-mask validations in each cardinality group, three larger cases compared to rank-only probes and the structural split identity. All 71 cyclic compared directly. Unlike 71 and 88 the circuit enforces a policy during search. The isolated-face method in 94 uses antichains, while this handles arbitrary repeated names but inherits the width cap and requires a circuit.
* In the 65 cases with an accessible nonempty named arm, change one token on the split side whose earliest feasible mask is as late as possible. Independently sorted prices with that activation forced. All 65 failed at the exact predicted cost and tie, all on the final support probe (181 calls). Six cases had no such mutation. No extrapolation to general software, remote traffic or automated decision-making.
* Next maintain this earliest witness after arbitrary substitutions without rerunning the probes.

Evidence manifest SHA-256 68e3d1188b519a877c31f300810b5dd213d6453799fc247de48c7399f021aa88.
