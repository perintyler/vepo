# The exact price of independent teams at a cut

Prescribe the two teams. A is an ideal of a finite job order and B its complement. A state is any completed ideal with projections X and Y on A and B. Public values must allow arbitrary recombination of privately reachable projections with that value, producing another state of the same value. Private storage is unrestricted.

## The price

For each job in B form its set of predecessors in A. The number of distinct unions of these sets, including empty, is **exactly** the minimum number of public values. This is the neighborhood-union count in [Boolean-width](https://arxiv.org/abs/0903.4796) for the comparability graph across a topological cut.

For an ideal Y in B put D(Y) equal to the union of its predecessor sets in A. Arbitrary subsets give the same family of unions as ideals, since taking downward closure within B preserves the union. A pair of local ideals is compatible precisely when D(Y) is contained in X.

Send D(Y). This is a public join homomorphism and allows all recombinations at fixed value. For each distinct signature take a representative pair (D(Y),Y). No two of these pairs may share a public value because at least one crossed pair fails containment. Thus even static labels without a merge rule cannot improve the count.

Equivalently, the binary compatibility matrix has ordinary rank equal to the count over any field. Its distinct columns are indexed by signatures. Restrict the rows to these same ideals and order both by cardinality to obtain a triangular matrix with diagonal ones. This gives a rank check independent of the implementation.

Transitive closure matters. Immediate prerequisites can overestimate the count. Every full signature arises by closing a union of crossing cover prerequisites within A, using the last A vertex along a saturated chain. The opposite inequality need not hold. For interleaved teams the pair of directional signatures works but is not always minimal. A three-job chain with the middle job alone on one team yields three pair values. The single middle bit suffices and is necessary.

## Reordering

cutrank.family closes under adding each distinct row once. Cut stores the two masks and merges dense public labels by union of signatures. optimize walks the ideal lattice, minimizing peak count by the bottleneck recurrence, then minimizing the sum over paths satisfying that optimum, including both endpoints. Ties use job order. A one-pass lexicographic recurrence retaining one prefix per ideal could discard a higher-peak lower-sum prefix before a forced larger peak. The algorithm is exponential in general, with explicit budgets on ideals and candidate unions.

Run python3.13 -B -m unittest test_cutrank. Across 1,099 forward-edge DAGs through five jobs, tested 11,537 cuts against explicit matrix rank over the binary field and checked all pair merges and same-label recombinations. Compared schedules with 10,105 full topological sequences. In 586 orders changing the schedule can change the peak.

At d6036f206787580a4b0f6d8548b43e1579589ecf, all 250 chronological cuts took 18,491 candidate unions across the two models combined. The correct counts sum to 1,899, peak 19 after 195 jobs. Crossing cover unions sum to 13,485 and peak at 1,024 after 192 jobs. The latter overestimate on 233 cuts and tie on 17. At the 124-job cut the counts are 6 and 16 respectively. These count labels for each cut separately with known cut and private projections. They do not bound the total cost of running a distributed protocol. Schedule optimality on the full history is open here.

Sat Dec 19 23:24:07 UTC 2026 parent 972f44f55caaa3b1bb865e2604289f9ce28ba185931cbd611c068bb78e1446c0 new fad9a39f510bb787e89505aa99d82b7798952cf466fc8105bd5a057417d45cc4 op 3445. Clean CLI MCP 2bb27f6. Verified 517 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 535 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol cutrank_review confirmed bound and alternating counterexample. Next optimize the chronological schedule.

Evidence manifest SHA-256 cfb4832fef43ebd2c0d960246d01926f47757504d1c713d6e5e063060559da6a.
