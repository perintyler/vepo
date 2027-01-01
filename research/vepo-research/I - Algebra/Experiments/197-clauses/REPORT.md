# Canonical independence for arbitrary public summaries

SEPARATORS removes publicly reported jobs from a dependency graph. A general public summary may report that at least one of several jobs happened, without identifying any particular job. Such a summary can both create and dissolve private dependencies.

Use finite ideal states and the local union rule in BROADCAST. Require every combination of reachable private labels at each public value to represent a unique ideal. The counting proof in SEPARATORS still applies. Each private label must be a bijective relabelling of a fixed part's projections within each fiber. Thus it suffices to find the finest partition making each fiber a Cartesian product.

## Input representation

Each public value of a join homomorphism has a largest representative D, obtained by union. The largest representatives form an intersection-closed family containing the full order. Indeed the map sending an ideal to its largest representative is extensive, monotone and idempotent. Monotonicity follows by joining a larger ideal with the smaller one's representative. Conversely any such family defines a public summary by taking the least containing representative. Its output join closes the ordinary union.

For each D take its immediate predecessors E in that family. Its fiber consists of the ideals contained in D that escape every E. Let L be the intersection of the fiber. Compute L without enumerating states.

    L = union over predecessors E of the intersection of ↓p over p in D minus E.

A job q is forced precisely when the largest subideal of D lacking q fails some escape test. That subideal is D minus the upward closure of q, giving the formula.

## Two kinds of edges

Construct one graph across all fibers. Its vertices are the jobs variable somewhere, the union of D minus L. For each fiber do both of the following.

* Connect comparable pairs within D minus L.
* For each predecessor E containing L, connect all minimal elements of D minus E to each other.

The connected components are exactly the finest blocks. In particular, this problem is polynomial in the explicit family size and job count. The family itself can be large. clauses.factors takes reflexive transitive down-set masks and validates the public family.

**Necessity.** If two comparable variable jobs are split, take the larger present from D and the smaller absent from a witness in the fiber. This breaks downward closure. For a predecessor containing L, write M for the minimal elements of D minus E. Suppose M meets multiple blocks. For each block choose a member m of M outside it. The ideal E plus m is in the fiber by immediacy. Taking each block's corresponding projection misses all of M, so no ideal in the fiber realizes the result.

**Sufficiency.** Recombined projections agree on forced and excluded jobs. The first edges enforce every remaining order constraint. Every predecessor missing a forced job is escaped automatically. For each other predecessor a single block owns its whole positive clause M. Its projection retains a member, ensuring escape. These checks imply membership in the fiber. Consequently the independent assignments are exactly the coarsenings of these blocks with adequate per-fiber capacities. This gives the [relational product factorization](https://arxiv.org/abs/0705.4442) simultaneously across public values without expanding their relations.

On two unrelated jobs a public OR forces one block because choosing both absent would contradict OR=true. On a parent and two children, publicly reporting OR of the children separates the parent from the children even though no single job is publicly determined. Deleting only determined vertices would fail in both directions.

## Evidence

Run python3.13 -B -m unittest test_clauses. Across all 75 forward-edge DAGs of one through four jobs enumerated 9,435 intersection-closed families and 149,408 bipartitions. Direct fiber projection found 84,452 valid partitions, agreeing throughout with the graph. Bipartitions suffice to separate any distinct proposed components.

At d6036f206787580a4b0f6d8548b43e1579589ecf, compare nested families of fiber maxima. Chronological families use the first j jobs at evenly spaced j, including empty and full. The principal family uses the down-sets of the 33 selected checkpoints, then full.

| public rule | values | private blocks | variable jobs | largest block | largest fiber |
| --- | ---: | ---: | ---: | ---: | ---: |
| 196 chain projection | 34 | 33 | 216 | 66 | 57,344 |
| chronological groups | 34 | 1 | 249 | 249 | 533,248 |
| each chronological job | 250 | 4 | 248 | 245 | 355,424 |
| principal down-sets | 34 | 1 | 249 | 249 | 682,135 |

The projection components matched independent Hasse deletion exactly. Even the finer chronological report leaves a fiber too large for two private bytes. Public alphabet size alone does not predict available independence.

Sat Dec 19 23:20:52 UTC 2026 parent 83945bea582da3cab3e2b87c87cf212a863c8fef607d7d9097244fd30dbe89b9 new 972f44f55caaa3b1bb865e2604289f9ce28ba185931cbd611c068bb78e1446c0 op 3442. Clean CLI MCP 2bb27f6. Verified 514 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 532 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol clauses_review independently established positive clause necessity. Next minimize public values for fixed teams.

Evidence manifest SHA-256 f15ee42a18b8e8b343f23fb27acf0c8dd33aacf9fae3bcd33698da6578e22686.
