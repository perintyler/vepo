# Preflight capacity of a job order

Use ATTACHED.md. Group the new files by introducing job and retain the transitive order among these jobs, including consequences through omitted jobs. Group i has size m_i. Select k_i independent prechecks in this group for persistent reuse before introduction. Compute the least number of labels for each possible sum of k_i. Files within one group are symmetric for this objective.

## Move retention earlier

For comparable jobs a < b, if k_a < m_a and k_b > 0, moving one selected file from b to a cannot increase the mask count. Fix the mask outside both groups. The feasible patterns of membership in the underlying completed job ideal are a subset of 00,10,11 independent of how many files are selected in a,b.

When available, 00 contributes 2^(k_a+k_b) masks, unchanged. If available, 10 adds 2^k_b masks disjoint from 00 before the move because a is not fully selected. After the move it adds at most half as many. Pattern 11 can add at most one extra mask, compensated by this decrease. If 10 is absent the full pair could not previously coincide with 00. This proves the exchange on each fiber. Iteration terminates since the sum of selected files' positions decreases. Hence an optimum exists where any positive retention requires every preceding group fully retained. Weighted rewards can invalidate this pruning.

## Counts with forced predecessors

At a prefix store one count per possible requirement D imposed by the suffix. These are unions of predecessor sets of future jobs restricted to the prefix. Count distinct prefix masks containing all files of D. At a topological cut these sets are precisely the neighborhood unions in the comparability graph across that cut, whose log cardinality is the [Boolean cut dimension of Bui-Xuan, Telle and Vatshelle](https://www-npa.lip6.fr/~buixuan/files/BTV_boolw.pdf).

Generate the sets backwards. For the next job i and a requirement D after i, let v count before i. If i is forced, take v(D minus i), as all its predecessors are already forced. Otherwise use

    2^k_i v(D) + [k_i < m_i] v(D union predecessors(i)).

The first term adds any subset of selected checks. The second adds a complete group by performing i. This is new precisely when some file was unselected. When a prefix mask already contains all predecessor files, it permits completing those predecessor jobs without enlarging the mask, since they form an ideal. Thus there is no hidden feasibility condition.

For each retained total and set of future jobs prohibited by the exchange rule, keep only coordinatewise minimal count vectors. Every future update is nonnegative linear. Store the chosen counts in mixed radices to recover witnesses. The final vector has just the unrestricted count. forced.capacity limits transitions, candidate vectors, requirements and dominance comparisons. The number of nondominated vectors need not be small merely because the cut dimension is small.

## Evidence

Run python3.13 -B -m unittest test_forced. Verified 778 tiny order and size cases via explicit mask sets, covering 22,047 selections and 24,009 comparable exchanges. Both the initial and exchange-pruned sweeps matched exact optima.

The initial Git sweep exceeded 50,000 candidate vectors at a layer. Under the same limits, using the exchange rule, the 92 groups at d6036f206787580a4b0f6d8548b43e1579589ecf needed at most six requirement coordinates. Peak retained vectors 5,978, transitions 139,662, dominance comparisons 610,997. Computed all 433 capacities and independently checked 15 witness selections by the induced order ranker.

| report bits | maximum preflight checks retained |
| ---: | ---: |
| 13 | 6 |
| 14 | 9 |
| 15 | 11 |
| 16 | 12 |
| 20 | 18 |
| 24 | 23 |
| 32 | 31 |
| 432 | 432 |

At six checks the least label count is 7,792. ATTACHED's 8,176-label solution also fits 13 bits and optimized a different tie. For every t from 20 to 431 the minimum width is t+1 bits. The 2^t check subsets are distinct and a file outside the selection needs at least one more mask. Conversely adding one selected check at most doubles the family by adjoining one Boolean generator, so once one bit of overhead is reached, **any** nested continuation keeps that overhead until the last file. This is a capacity statement. It does not ensure the added checks save much recovery work.

Sat Dec 19 22:41:28 UTC 2026 parent 28ffd714f52954f1009f306542947add3d80a7cde459f4b01a21893ad0746bb1 new 36a5cdda28c8722d3070d9d3a9dc91bf7d8fbbd5076cf21535d916f96c2f5836 op 3425. Clean CLI MCP 2bb27f6. Verified 484 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 502 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol forced_review supplied comparable exchange and verified recurrence. Next price ability to downgrade without rereading the original completed ideal.

Evidence manifest SHA-256 6c328773e6cf139ab9a7898d50a35b2925b7dc10a33da9fce16f4952724050e3.
