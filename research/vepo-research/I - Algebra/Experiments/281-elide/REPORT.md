# Compile away guard lookups while retaining every winning route

Accept a DAG of exact snapshot diffs starting at the empty snapshot. Globally distinct edited file names must be prefix-incomparable. Check every script against the reconstructed parent snapshot and require exact agreement at joins. File leaves record mode and identity. Each job touches any given name at most once.

An execution takes an arbitrary prefix-free host tree and a root-starting route. Jobs are atomic from the scheduler's perspective and may be reordered while retaining order on every common file. Within a job use the supplied edit order. Observe failure or the exact output tree, hence preserve any subsequent tree transaction. There are no outside writes or transient read failures. The contract excludes lookup traces, exposed partial writes and arbitrary starting vertices.

## Available checks

At each vertex store the intersection over incoming edges of the parent set union that edge's touched names. This is the set touched on every reaching path. A touch stays ordered with every subsequent touch of that name. After one successful touch the snapshot value is known, including mode and including absence after deletion. Prefix-freeness while a file exists and the global incomparability assumption rule out intervening ancestor or descendant insertions. Thus for any such name we can remove the existing-leaf check or, for a recreation, the vacancy and all ancestor probes.

For new insertions retain the subtree-vacancy probe and ancestor checks unless certified. An earlier edit in the same atomic job also certifies each proper ancestor of its own target vacant. Cross-job sibling order need not survive scheduling, so the implementation takes no such credit. This is conservative. Sol guard281 supplied the sharper *serial* condition using a witness somewhere below the ancestor on every path. The method specializes [available-expression dataflow analysis](https://archive.computerhistory.org/resources/access/text/2016/12/102762506-05-01-acc.pdf#page=148) to guarded tree paths with a schedule constraint.

Induct over the actual execution. Every omitted predicate is true whenever reached, so the same first rejection or the same final tree results. The compiler freezes the script rows. Program.bind takes any allowed number of omissions per job and creates tuples containing only the retained predicates. Runner.execute verifies the order, initializes a private index from the host and executes those tuples, returning the measured work counters. Use the compiler to construct the table. The runner does not authenticate arbitrary user-supplied tables.

## Evidence

Run python3.13 -B -m unittest test_elide. Across 26 host trees, 64 three-job snapshot histories, permitted schedules and every local grant amount, all 17,810 executions matched the literal guard semantics. There were 3,376 successes. Probes included hostile ancestors and descendants, surviving siblings, symlinks, modes, alternate prefixes with no prior touch and illegal schedules.

On d6036f206787580a4b0f6d8548b43e1579589ecf the 575 scripts offer 7,296 removable guards across the graph. Use these as per-job caps for ACCELERATION on the certified 277 families. The resulting 110 shared jobs admit **1,602 independent reductions per complete winner** in total. Applying the full grants translates work and weighted span down by 1,602 each, retaining all 19,620 winning histories and their third costs. Any subgrant has the same law with its own sum. The maximum is for the stated guard pool and full translation contract.

Executed the first and last choice tuple at all 13 frontier points with both compiled tables. Every final tree matched the Git target, and every replay eliminated 804 shape tests and 798 exact value lookups. Across 26 replays these totals were 20,904 and 20,748. For example the minimum-work point (5758,4792,16532) became (4156,3190,16532). Work counts actual Index operations on successful replays, span uses overlap chains and is modeled. Neither measures wall time. Compilation, validating schedule order and host initialization are excluded. The first pilot skipped checks dynamically. Static specialization reproduced its counters and results byte for byte.

Next remove the uniform translation constraint and optimize the newly priced graph, then ask which additional ancestry facts are safe under every schedule.

Sun Dec 20 04:15:56 UTC 2026 parent 6eb05e80072b95b931c8d955e9e4630a257c4632791a70fc3463cb8ddbaf0f4f new 2120f673e738721b8a95828eec5c0711a1cefbf142ced599290ce742a070dbec op 3579. Clean CLI MCP 2bb27f6. Verified 766 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 778 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol guard281 checked serial witness logic. panel.py reads 264, 277 and pinned 575 Git scripts. Static specialization verified against pilot. Next exact causal guard criteria then reprice.

Evidence manifest SHA-256 efed5dfac87a651370380957c20308b61d15ffa749c8a828a37cff92b79c95e9.
