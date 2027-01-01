# One block partition for all persistent budgets

Fix a multiset of block sizes and a sequence of nested first-write sets after independent prechecks. Use PERSISTENT.md. Activation time of a block is the number of stops before its first write. Assume a feasible partition P has both properties below.

* Its sorted activation times are coordinatewise no later than those of every competitor.
* It has the largest blocks at the earliest times, breaking ties suitably.

A successful LEADERS construction gives these properties for its prescribed equitable sizes and anchor constraints.

**Theorem.** For every persistent protocol on any competing partition with those sizes, P supports a protocol using no more labels and repeating no more guards at **every** stop. The protocol on P may depend on the competitor. This is simultaneous dominance of partitions, not a single selection of checks for all budgets.

First reduce to the canonical form of PERSISTENT. For a block of size m let r be the residual number of unremembered checks. It costs

    L(m,r) = 2^(m−r) + [r>0]

labels as a factor and contributes r guards at every stop before activation, zero afterwards. Sort the residual counts descending onto P. Feasibility follows by comparing each order statistic with that of the sizes. The number of activated blocks at each stop is at least as large and P removes the largest residuals first, so the residual sum at that stop cannot increase.

To compare label counts, take sizes m≥n and residuals r≥s initially assigned in opposite order. For s>0 the aligned product minus the inverted product is

    (2^m−2^n)(2^(−r)−2^(−s)) ≤ 0.

For r>s=0 the difference is 2^n−2^m, again nonpositive. Each swap preserves feasibility, so the entire product cannot increase. This is a Monge assignment after taking logarithms, with an exceptional zero term handled explicitly. See the assignment definitions in [Ćustić, Klinz and Woeginger](https://arxiv.org/abs/1405.5210). All-singleton partitions can always use zero residuals, so the sufficient hypotheses need not be necessary.

## One pass over the budget curve

universal.Frontier takes descending sizes and ascending times. Process blocks in order, multiplying label factors and adding time times residual. For each product retain a least-work prefix. In increasing product order keep only strict improvements in work. Every discarded option remains dominated under every possible common continuation. Store choices using mixed radices m+1. Binary search handles any integer label budget. On decoding sort the residuals. A strict improvement in either coordinate would contradict nondominance. The resulting mask codec uses the given partition in that order. Storage and transition caps raise OverflowError. Work curves can be large.

Run python3.13 -B -m unittest test_universal. Checked 45 size profiles up to four blocks, sizes at most four totaling at most nine files, including 9,145 assignments with all size orders, points of zero residual and seeded delays. All 6,879 label-budget queries matched direct enumeration.

## Joint optima under the fixed size profile

At d6036f206787580a4b0f6d8548b43e1579589ecf use the certified 133 blocks of LEADERS (100 triples, 33 quadruples, 1,428 required pairs). All 250 interruptions after preflight have equal weight. The exact tradeoff has 2,239 nondominated pairs, obtained in 518,479 transitions with a peak of 4,106 distinct products before pruning. All 300 bit budgets from 133 through 432 were queried. Reproduced the seven prior comparisons and checked four exact recoveries at each such budget.

| at most this many repeated guards in total | minimum whole bits |
| ---: | ---: |
| 20,000 | 161 |
| 10,000 | 216 |
| 1,000 | 306 |
| 100 | 407 |
| 1 | 432 |
| 0 | 432 |

The partition certificate survives reweighting the stops by any nonnegative weights. Recompute the selection with weighted times for that objective. The chosen protocol for total work can be worse on individual stops than an alternative on P. No optimization across other block sizes, additional dependencies, variable per-file costs, nonnested workloads or changing group membership is asserted.
