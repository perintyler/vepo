# Compiling a history to one guarded transaction

Use Bulk.compile(scripts) on ELIDE snapshot scripts from empty, or Bulk(support, outputs) directly. Call execute on a well-formed exclusive git_replay.Index. Failure leaves the host tree and all counts unchanged. The only observation is rejection or the exact successful tree, including unrelated host entries. This suffices by substitution for any future transaction on that tree. Partial writes, interleaving, faults, costs, intermediate revisions, provenance and history-dependent repair are excluded. A continuation asking whether an erased file ever existed can distinguish the implementations.

## Why fusion is legal

Require exact edits with globally prefix-incomparable names and identical join snapshots, checked by Program. Along any path, first touch of p inserts into an empty region of the source snapshot. An arbitrary host must supply no path equal to, above or below p. Edits to other names cannot change that condition. Thereafter exact old values and deletions at p follow the source snapshots. Thus test vacancy on the union T of touched names, then install the final leaves F, a subset of T. Erased names still guard. Distinct unions are distinguishable by a host with one leaf on a name in their symmetric difference. Propagate intersection and union of possible supports at each join, adjoining edge names before the join. Equality at the sink is necessary and sufficient for a single transaction across all paths. Compilation rejects a mismatch.

## Exact probe and write bounds

Assume arbitrary finite prefix-free hosts over unbounded component labels. One probe reads either an exact leaf cell or a nonempty prefix's subtree leaf count including itself. No root count, scans, size, side channels, or test through mutation. Validation precedes writes. See [Buhrman and de Wolf on certificates](https://homepages.cwi.nl/~rdewolf/publ/other/tcs.pdf) for the decision-tree perspective. Here counts may be arbitrary integers on the promised domain of valid indexes.

* Fixed successful probe list. Each strict nonempty ancestor a of T needs a leaf probe. Compare a leaf at a with one at a fresh child of a outside the trie. Counts at a and higher agree, and any finite probes off the trie can be avoided. For each t in T, compare a fresh descendant of t with a fresh sibling of t (or the empty host for a top-level t). Only count(t) can separate them on a fixed finite list avoiding fresh branches. These distinct mandatory probes suffice by direct testing. Fixed mode uses them with early exit on rejection.
* Adaptive empty case. Each distinct top-level component requires one probe somewhere inside it on the empty host. Otherwise adding a conflicting file there goes undetected. Query its count and skip all descendants if zero. Positive counts at internal nodes trigger fixed testing within that group. This attains the empty-case bound. Dense successes can cost one extra probe per internal top-level node.
* Eager cell model. Count one write per file and one increment per affected nonempty prefix, with arithmetic inside the increment included. Every output cell and every prefix of F including F itself must change on success. Accumulate multiplicities at compile time and change each exactly once, attaining this lower bound. Wholesale pointer replacement, lazy views, parallel latency and the cost of building the index or plan are outside it.

## Evidence

Run python3.13 -B -m unittest test_bulk. Independent pairwise comparability and index reconstruction agree in 43,860 executions including 3,724 successes over 21 supports, their output subsets and 258 hosts in both modes. The pinned Git tip d6036f206787580a4b0f6d8548b43e1579589ecf has 575 scripts, 182110318508714400 routes, 432 touched names, 82 strict ancestors, 18 top-level groups and 425 surviving files. Eight host scenarios including an erased path agree with GUARDS composition of first-parent edits and the exact target tree or rejection.

| Successful replay on empty | Probes | File writes | Count updates | Total |
|---|---:|---:|---:|---:|
| First parent | 2936 | 1756 | 1626 | 6318 |
| GUARDS composition | 1612 | 425 | 1598 | 3635 |
| Fixed bulk | 514 | 425 | 506 | 1445 |
| Adaptive bulk | 18 | 425 | 506 | 949 |

GUARDPLAN's best retained-job replay costs 3623, leaving 2674 more operations than adaptive fusion. A sibling host under every internal top-level component raises adaptive work to 1454, exceeding fixed by nine. Costs are counted operations on a prebuilt index, with no timing or production speed claim. Next seek minimax adaptive plans.

Sun Dec 20 04:28:11 UTC 2026 parent 46f0c4cd99cb5494c28eca3191b7e3c988b46d8bbcdcf67fa35c60d0ad20b6e2 new c208180b8ac6ce846b251d5bd1b809499304c677a7650fec5900b87a1a4478e2 op 3585. Clean CLI MCP 2bb27f6. Verified 775 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 785 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Include this experiment directory last on PYTHONPATH for panel.py. See recovery.md for the first saved panel import collision. Sol frontprobe284 proposed a count abstraction and an incorrect singleton bound. Next characterize adaptive probes.

Evidence manifest SHA-256 fc3f4e0d1c82b85ab6ccb87991b66e47d87f62e4a97236fb88b596dace9333f4.
