# Exactly when is an ancestor check redundant?

Use ELIDE's immutable snapshot DAG and scheduling rules. Jobs run atomically with a fixed internal order. For a particular proper ancestor predicate on insertion, ask whether it is true **whenever reached** on any successful execution prefix of any root-starting route. Hosts are arbitrary prefix-free trees. This is a pointwise assertion, stronger than just asking whether deletion could ever change final rejection. A later independent check could mask a mistake.

## Causal criterion

Fix an insertion of a/b checking that a is not a file. The same argument applies at any depth. Order jobs on the selected route by the transitive closure of earlier jobs overlapping later ones. The predicate is guaranteed precisely if either an earlier edit within its job touches a descendant of a, or on every route some strict predecessor in this order touches such a descendant.

A successful touch below a requires a vacant ancestor and nothing writes a. Conversely choose a prefix with no such causal predecessor. Starting with a single host leaf at a, schedule exactly the target job's strict predecessors in route order and then the job. No file outside the subtree conflicts with the host, since global prefix incomparability also rules out a job editing a proper ancestor of a. Exact diffs and retained per-file order ensure the earlier operations succeed. All prior tests at the insertion pass, including its own subtree vacancy. The ancestor check fails. This argument covers arbitrary topological schedules because the strict predecessors form a down-set. As in ELIDE, simultaneously omit any collection proved true by induction over actual execution.

Scan a route backwards with a live set initially the target job's files. Earlier jobs intersecting that set must precede it. Union their files into the set. Other jobs are irrelevant. For all routes memoize by vertex, live files and ancestor subtree, projecting both sets onto files appearing on some earlier edge. A predecessor alternative either certifies the ancestor immediately or recurses. All alternatives must certify. The search is polynomial in the explicit graph for a fixed file alphabet but may require exponentially many sets. The implementation raises on a predecessor budget.

## coNP-complete with two-file jobs

A bad route and causal check are polynomial evidence. The converse reduction, also constructed independently by Sol causal282, uses a literal file for each signed variable outside a, a source file a/source, a carry file outside a and a target a/b. Begin empty. All branch choices are two jobs, inserting the designated pair and deleting it again. Every join is a genuine empty snapshot.

* In each variable layer choose a truth value and pair the source with that variable's false literal.
* In each clause layer choose one of its three literals and pair it with carry.
* Finally insert carry and then the target in one job.

If some chosen literal is false, its dependence links a source touch through that literal to carry and hence the last job. If all are true, variable and clause jobs use disjoint groups of files, so no source job need run before the target. A failure is possible exactly for satisfiable formulas. This is related to [paths avoiding forbidden pairs](https://www.sciencedirect.com/science/article/pii/S0166218X0900119X). Here inconsistent choices induce a causal connection in exact file diffs. The reduction concerns pointwise redundancy. It does not establish hardness for mere equality of final results.

## Evidence

Run python3.13 -B -m unittest test_causality. On 160 seeded snapshot DAGs checked 2,069 route schedules against 872 ancestor decisions. Across 10,345 host executions before and after elision every outcome agreed. All 400 generated formula instances with up to five variables agreed with exhaustive assignments, including 45 unsatisfiable cases.

On the 575 pinned Git scripts, 5,455 predecessor visits raised total guard capacity from 7,296 to 7,476. ACCELERATION grants on 110 jobs now remove **1,636 index checks per winning history** with the same decrease in modeled weighted span. Across 26 executions of each table, including first and last choices for all 13 triples, each optimized execution removed 838 shape and 798 value tests and produced the exact target. The additional guards save 34 more probes per winner under the full translation requirement. No clock measurements or outside interference are modeled.

Next bind all proved removals, reprice the entire graph and check how the optimal families change when old ranks need not be retained.

Sun Dec 20 04:18:49 UTC 2026 parent 2120f673e738721b8a95828eec5c0711a1cefbf142ced599290ce742a070dbec new 95bb8be0e8fe9c41bb211251749e0b34495fbddfa2a83ad7bb3daf0f0851048a op 3581. Clean CLI MCP 2bb27f6. Verified 769 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 780 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol causal282 gave independent causal and hardness arguments. panel.py reads 264, 277 and pinned 575 Git scripts. Next apply all grants and reoptimize.

Evidence manifest SHA-256 84db5be538a0429191a35bbbdebe6fa24baace44a5450b79300574bc619936bc.
