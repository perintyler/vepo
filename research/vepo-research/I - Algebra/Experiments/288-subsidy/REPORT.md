# Independent checks with a shared worst-case budget

Consider m independent nonconstant decision problems with local unit probes and a designated accepting input in each. Require a probe in each problem whose designated answer alone certifies success. Compute conjunction exactly. Worst-case work W and designated work E count probes. In the batch version, minimize rounds **on the designated input**. Off that input, total work stays bounded but the number of rounds may be larger. Compare [direct sums for deterministic decision trees](https://www.sciencedirect.com/science/article/pii/S0020019010002383) and [parallel decision trees in noisy computation](https://theoryofcomputing.org/articles/v006a006/). Here probes are exact.

## Exact composition

For each task let w be its optimal worst cost and e its least designated cost at that optimum. Call a task loose if e<w. Write B for the sum of w. Then the complete lower envelope is

| Worst budget | Minimum designated work |
|---|---:|
| Below B | infeasible |
| B with no loose tasks | B |
| B with a loose task | m−1 + smallest e among loose tasks |
| At least B+1 | m |

Residual worst costs add while each task admits acceptance, by the local adversary of CUSHION. Follow the designated transcript with initial budget B. Until the first strict saving, each query is locally worst-optimal. Otherwise on a viable answer the sum of residual costs exceeds the remaining budget. Residual costs drop by exactly one at each such step until a query drops the sum by two or more. With no such event the designated transcript costs B. At the first event say the affected task has used t probes. These local queries can start a worst-optimal standalone policy. Use optimal continuations on deviations. On the designated path, if it is still unresolved, use its one-probe certificate next. On a deviation from that certificate the previous residual policy still fits because at least one unit has been saved. Thus this task is loose, with e at most t plus one if unresolved. The joint transcript needs at least that many probes in the task for this particular prefix, and at least one in every other task. This proves the bound without requiring contiguous execution. Sol subsidy288 independently derived this event argument, including the extra probe for an unresolved event.

For attainment run the qualifying task with smallest e first. On its designated transcript there is at least one spare probe. Spend one on the next task's certificate. On success the spare remains because at least one ordinary probe has been replaced. On deviation revert to ordinary optimal policies for all unfinished tasks. One unit of initial extra budget allows starting immediately with certificates.

## Exact batch schedule at m designated probes

Every component must receive precisely one probe on this path. Call a certificate free if it can start an optimal local policy (e=1). Otherwise it costs one extra worst-case probe. Indeed every nonfree certificate has some answer retaining full local difficulty. Restricting the domain never increases optimal depth. For a free certificate choose an optimal one whose hardest viable answer costs w−1 more, taking success itself when w=1.

At each designated batch, at most the current spare budget of nonfree certificates can be launched. An adversary combines the hardest viable answers independently and the remaining work adds. This condition also suffices, reverting to optimal residual policies after any deviation. On designated answers the spare increases by the sum of w−1 over the batch. Schedule all free certificates immediately and fill the paid slots in descending w order. Moving an available certificate earlier into an unused slot cannot decrease any later spare budget. Swapping a larger gain forward across a smaller one can only increase intermediate budgets, with identical budget after both. Hence waves minimizes designated batches, returning None when m probes are impossible.

## Git transaction

Subsidy.compile(scripts) combines BULK and CUSHION. On successful compilation use execute(index) or validate(index, extra) for the guard and batch trace. Default execution falls back to ordinary certified verification if the m-probe endpoint is infeasible. For an internal top-level directory only its own count can certify success from empty in one probe, by comparing a file at the directory with a descendant conflict. A mixed node is free. At a sharing node, a padded count forces the full child sum. Stars are tight. The supported unary root of cost three has a length-three chain, where a count of one still requires three probes by LOCATE. Other unary prices are left unresolved.

On d6036f206787580a4b0f6d8548b43e1579589ecf the simultaneous optima are **499 worst and 18 empty probes**. Two batches of 11 and 7 attain them. A single empty batch requires worst budget 506 and suffices there. The dense host attained those worst costs. Including eager writes gives 949 operations on empty and 1430 on dense at minimum worst budget. The 946 singleton conflicts rejected without writes in 11 to 75 probes. The trace records only the initial certificate batches, with no elapsed-time inference.

Run python3.13 -B -m unittest test_subsidy. Literal interleaved decision trees matched the formula on 180 two-task products from 128 finite tasks in 170,935 states including local solutions. Exhaustive grouping matched greedy on 3,696 schedule instances. Next quantify how much parallel validation remains possible under adversarial answers.

Sun Dec 20 04:47:12 UTC 2026 parent 40d78ab5a5c6c7cfee946871271b7a2d1fe0bace13d7065292237a3ce5cf0c19 new ce9860b184a2707bf6e2c706cb55f433e397732c6bec4fe97a3219e655b77981 op 3589. Clean CLI MCP 2bb27f6. Verified 787 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 793 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol subsidy288 derived the first-saving argument independently. Next require two rounds on every host.

Evidence manifest SHA-256 295731c4ce684970e50e52b3fecc5ba882ce7b173decdbe0a0c3f1476bc04e2f.
