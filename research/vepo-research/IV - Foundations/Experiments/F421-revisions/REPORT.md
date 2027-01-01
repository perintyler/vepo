# Placement changes the usefulness of a comparison cache

Saved e834a50666ba34435ccfd0cf2e4f54222eb27c30a38e85c01499c6e62a633c46, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence e27f664cbb7388a96738016995a011094d01e66c2ca49127717b02e143a4f437. The immutable Vepo path additions in F361,370,378,391,403,411,420 form a seven-revision trace. input.json lists the full prior and successor IDs and paths. Sixty immutable MCP reads checked each designated path absent before, present with expected bytes after, and still identical at the current head. The final successor is already that head. saved.json contains IDs, presence and Vepo digests. Scope is the named 21 paths, not a reconstruction of full history. This workload consists of our own similar three-file additions. No general workload inference.

## Replay

Place these sites into a width-28 F420 index with 252 available positions. Assume an exclusive-write implementation where distinct updates may share a wave only if both records are disjoint. Each update is then an edge of the group-to-parity bipartite graph. Optimal waves equal maximum degree by [König's edge coloring theorem](https://mathweb.ucsd.edu/~gptesler/154/slides/154_graphcoloring_20-handout.pdf). This is a mathematical cost model. The research adapter itself is serial. No native timing or live reversion.

For every contiguous interval replay additions from its starting snapshot and undo them in reverse chronological order. Verify exact recovery or explicit refusal. Every read costs 28 first records. Among intervals that fit, count the requested second records. Seven revisions are separate transactions for the main write metric. Sol trace421 suggested pooling as a control.

| Placement | Separate write waves | Pooled waves | Second reads across 28 intervals |
| --- | ---: | ---: | --- |
| Chronological packed | 21 | 9 | 13×9, 12×18, 3×27 |
| Lexical within trace | 13 | 9 | 8×18, 20×27 |
| One group per artifact role | 7 | 7 | 28×27 |
| One group per path | 7 | 2 | 1×25, 6×27, 21 refused |

The three role groups preserve both revision-level parallelism and all-window recoverability, but short windows pay three times the second reads of packed order. Spreading farther adds no separate-transaction concurrency and exceeds quota on every multi-revision interval. The pooled result reverses the preference for locality when read requirements are ignored. The hypothesis that unrestricted scattering dominates fails. Baseline status transitions, fixed placement, stable snapshots and complete observations are assumed.

Replay offline.py with Python3.13.12 -B -P using saved research/foundations on PYTHONPATH. It validates retained presence and digest records then executes the adapter without additional native data acquisition. 48328 units including replay. Inference unknown. Next optimize the three groups geometrically, then ask how much foreknowledge of future changes is needed.
