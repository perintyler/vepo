# Future notice prices from partially chosen schedules

RECHAIN reduces optimal readiness after local refinement to minimizing foreign covers of owner chains. Can that price be optimized incrementally while choosing an order? Yes. The charge for each job is permanent when appended. The needed history can be restricted to the boundary of the original foreign covers.

## A right congruence with dominance

At an ideal S of the original poset P let B consist of sources of original foreign covers with source in S and target outside. For each b in B retain its **reflexive** predecessor set in the already chained prefix intersected with B. Also retain this row for the last job of each owner, empty if none. The owner's identity indexes its row and the identity of that last job can be forgotten.

Append a legal job j. Its generating predecessors are the last job of its owner and the set E of its original foreign cover parents. Original local parents are already included via the chain. Each member of E is a port in B. Let U be the union of the owner's tip row and every incoming parent's row after removing that parent's own bit. Then precisely E minus U are foreign covers into j. In fact, an intermediate vertex must lead to some other generating predecessor. Future appends cannot alter any relation among old jobs.

The new row is U union E union {j}, projected onto the new boundary. Replace the owner's tip, project retained rows, drop expired sources, and include j's row if j becomes a port. Only j can be a new port, and no old row needs its bit. Thus at the same S, equal rows imply identical incremental charge sequences for **all** common continuations. Moreover entrywise larger rows produce no greater next charge and the updates preserve inclusion. Keep only nondominated states, preferring lower past cost and larger rows. This dominance concerns cost minimization, with no claim about height or preserving every tied order.

The approach is related to [frontier-based search](https://github.com/junkawahara/frontier). The moving boundary here is indexed by the chosen ideal, with reachability through earlier local decisions as state. For b ports and k teams at most 2 to the power b(b+k) row patterns are possible per ideal. This crude bound still allows exponential growth, as does the number of ideals. Code keeps a witness path separately and uses full-width masks. Within consecutive blocks of a reference schedule the algorithm permits all legal permutations, retaining state **across** block boundaries. Limits on transitions or dominance checks raise an exception.

## Evidence

Run python3.13 -B -m unittest test_cutprice. Every naturally labeled poset through four jobs with all team partitions, plus 75 seeded larger instances through seven. Across 715 designs, 12,207 full orders and 69,847 transitions, each incremental charge matched independent closure and cover enumeration. Full and constrained minima matched brute force. The solver discarded 5,961 states across 19,783 transitions.

On d6036f206787580a4b0f6d8548b43e1579589ecf use chronological blocks. Rechecked chain price and guarded composition on each of 24 returned schedules. The unrestricted pilot on two bands exceeded 30,000 transitions. Subsequent unrestricted runs deferred. The other columns describe the eight-job search.

| teams | assignment | chronological | blocks 4 | blocks 8 | moves | pruned | peak level | peak ports |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | bands | 1 | 1 | 1 | 2308 | 1126 | 20 | 7 |
| 2 | random | 97 | 94 | 92 | 3676 | 1863 | 58 | 10 |
| 4 | bands | 4 | 4 | 3 | 2310 | 1126 | 20 | 7 |
| 4 | random | 174 | 167 | 158 | 5636 | 3096 | 142 | 11 |
| 8 | bands | 8 | 8 | 7 | 2678 | 1311 | 43 | 7 |
| 8 | random | 217 | 213 | 209 | 3022 | 1638 | 51 | 11 |
| 16 | bands | 17 | 16 | 15 | 7008 | 3708 | 146 | 11 |
| 16 | random | 247 | 246 | 244 | 3629 | 1896 | 60 | 12 |

The total falls from 765 to 749 to 729. A post hoc certificate proves all four banded optima even without the block restriction. In each original graph the undirected quotient on teams is connected, checked directly. Every original cover must remain reachable, so contracting owners in any refined cover graph still gives a connected graph. At least k−1 foreign edges are necessary, and RECHAIN converts this into a notice lower bound. The random assignments still lack unrestricted certificates. All ownerships are modeled and repeating the search on a different reference order may change the constrained answers.

Sun Dec 20 01:31:28 UTC 2026 parent ae3afc3f07d2fb3f13b63637ac93fa229fd5e83c1d99925171d71f0302b53583 new fe0cba2ab65ace9dc2c4b0c0b67cc466784189eb23eaa728f3328594619e17b6 op 3506. Clean CLI MCP 2bb27f6. Verified 628 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 649 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol cutprice_review proved local predecessor elimination and dominance. Unrestricted pilot capped. Owner quotient connectivity verifies four global optima. Next derive a closed solution in an important two-team case.

Evidence manifest SHA-256 eb5733863f7dacd10e4b064326577736120da5c8f0a15b971a29f0740eddd1a1.
