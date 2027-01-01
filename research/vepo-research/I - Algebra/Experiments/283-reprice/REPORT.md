# Reoptimize the compiled changes

Call GuardPlan(scripts,support) with ELIDE's exact scripts keyed by increasing vertex pairs starting at −1, and the required set of touched byte paths. The sink is the largest endpoint. Empty scripts for a job are allowed. The empty graph has the empty route. GuardPlan.rows lists certified ATLAS options. Execute with a prefix-free host, row number and one rank per variable interval. The result gives the selected route including −1, the resulting tree or failure, and measured index operation counts. The optional schedule must preserve order per file. The optional report supplied to the constructor is checked before use.

## Contract

Each path accepted for a given target support has the same input condition and effect by ANCESTRAL. All edited names are globally prefix-incomparable and the source snapshot is empty. The arbitrary host still requires first-touch validation. Use CAUSALITY to omit pointwise redundant probes and retain the original job boundaries. Reprice each surviving job as one unit per retained predicate, one per leaf write, and one count update per path component on insertion or deletion. This matches the serial index on success. Schedule validation, preparation, reporting and optimization itself are separate costs. The weighted span is modeled. The implementation is a research tool for immutable snapshots, with no implicit generalization to faulting reads, interleaved outside changes or commit-level observations.

Recompute the full frontier. The optimizer uses only lifted paths with the exact target union. For comparison the intersection routine traverses pairs of reversed accepted graphs matching equal original edges. Each original path has exactly one accepting lift in a given point, and different frontier points are disjoint. Thus the count is by path identity. Compare only graphs sharing original vertex identities. This connects [global elimination of redundant work](https://archive.computerhistory.org/resources/access/text/2016/12/102762506-05-01-acc.pdf#page=148) with [multicriteria shortest paths](https://www.sciencedirect.com/science/article/pii/0377221784900778).

## Why membership can change

Sol reprice283 suggested a delete and recreation competing with updates. The common prefix inserts a/b/x and y. The first branch deletes the deeper leaf and then reinserts a changed value. The second updates both once, then updates y five more times, restoring its initial value. Each branch is serial by file overlap. The first branch adds 5+7=12 work before and 8 after. The second adds 14 before and 7 after. This corrects the proposed depth accounting. All edits after the common prefix have a same-name predecessor. Repeated pairs are 3 and 22 respectively. The first branch used to dominate the second. Both now win. Assuming the host empty would wrongly remove the first probes, as demonstrated by a host file at a.

## Evidence

Run python3.13 -B -m unittest test_guardplan. On 160 small snapshot DAGs with alternate parents and modes, both plans agreed with direct enumeration on 2,654 feasible path evaluations. There were 419 winner occurrences, with membership changes on 14 instances. The optimized executions preserved the sink snapshot.

On the pinned 469-commit Git DAG, the 13 original families contain 19,620 winners. Full guard removal where proved safe yields 15 frontier points containing 24,684 routes, of which 19,476 were already winners. Thus 5,208 enter and 144 leave. All 30 sampled endpoints agreed with serial index execution and the exact Git tree. Their work savings equaled the number of removed predicates on the chosen paths.

| Objective | Original minimum | Retained families with uniform shift | Reoptimized minimum |
| --- | ---: | ---: | ---: |
| Index work | 5758 | 4122 | 3623 |
| Weighted span | 4741 | 3105 | 2958 |
| Repeated pairs | 16296 | 16296 | 16296 |

Column minima can come from different histories. For example (3623,2993,16532) has 72 realizations and (3639,2983,16296) has 24. No claim that the cheaper table is faster end to end. Both methods retain all selected jobs. Next change the permitted implementation itself, taking advantage of a final-tree observer, to establish tighter limits on probes and writes.

Sun Dec 20 04:22:27 UTC 2026 parent 95bb8be0e8fe9c41bb211251749e0b34495fbddfa2a83ad7bb3daf0f0851048a new 46f0c4cd99cb5494c28eca3191b7e3c988b46d8bbcdcf67fa35c60d0ad20b6e2 op 3582. Clean CLI MCP 2bb27f6. Verified 772 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 782 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol reprice283 proposed branch attack. Corrected depth arithmetic and arbitrary host assumptions. panel.py reads 277 report and pinned 575 Git scripts. Next count probes on fused transformations.

Evidence manifest SHA-256 f2f4fc183c0806f819c27bae7ef33f651de540449be21d128b1854f76b897a25.
