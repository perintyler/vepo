# Computing the exact incremental verification cost

Keep the ordered binary validation tree from CHUNKS. Store each node's canonical live message for the current valid completion mask. A single bit toggle may be arbitrary. Stage its new message and propagate changes to the parent until a message is unchanged or the new assignment is rejected. Commit staged messages only on acceptance. Unaffected nodes have identical inputs, and a stable message makes every higher context insensitive to the change. Rejection inside a domain precludes every exterior completion. This specializes [incremental change propagation](https://www.cs.cmu.edu/~guyb/papers/ABH06.pdf) to finite precompiled tables.

## Exact cost along a monotone trace

Consider a measured workload inserting each job once in any topological order. The tree's leaf order need not coincide with that trace. For a domain S, form a set of events by considering each exterior job j.

* Mark the first completion among its successors in S, if any. This is when j first becomes required.
* Mark the last completion among its predecessors in S, if any. This is when j stops being blocked.

The size of the union of these events equals the number of times the canonical message changes. Both effects may occur on the same completion. The proof follows directly from the lower and forbidden exterior masks. The earliest and latest completions are computed by bit positions in the trace.

An eager evaluator doing one parent lookup when a child message changes therefore pays the sum of these counts over nonroot vertices. Each event changes at most one child per parent. For fixed domains, no deterministic context-independent message that supports arbitrary proposals can have fewer changes. This is a lower bound on lookups only under the eager evaluation convention. A promised legal trace alone needs no validation.

propagation.optimize minimizes this exact cost over ordered trees under a height cap. The interval recurrence adds the domain event count to the two child costs and removes the root charge at the end. The slack bound of BRACKETS applies. The checker counts actual table consultations after installation. It excludes compilation, initialization, leaf handling and bookkeeping.

## Results

Run python3.13 -B -m unittest test_propagation. On 1,099 forward-edge DAGs through five jobs, compared 33,866 subset predictions to the direct message trace. Checked 6,227 height-feasible tree executions and 57,060 single toggles at all valid masks, including exact restoration of cached labels.

For d6036f206787580a4b0f6d8548b43e1579589ecf the workload inserts all 249 jobs in chronological order. Each ordered optimizer considered 6,604 height-eight splits.

| leaf order | midpoint lookups | minimum-storage tree lookups | minimum lookups | entries at minimum lookups |
| --- | ---: | ---: | ---: | ---: |
| chronological | 902 | 893 | 878 | 4,420 |
| RESIDUALS | 917 | 885 | 871 | 2,962 |

Compared with 61,752 internal evaluations to rescan the same tree at each insertion, 871 removes 60,881. Relative to ordinary early cutoff on the reordered midpoint tree, optimization saves 46. A direct local checker with access to every current bit would need only 302 cover comparisons on this trace. That simpler centralized baseline is a serious alternative. The table count alone does not establish a performance advantage.

After each optimized run, tried the same 2,000 seeded arbitrary toggles starting from the full ideal. Both accepted 56, with 5,584 and 5,377 table consultations respectively. All decisions matched the direct ideal test. Every rejected toggle left the full cached vector and input mask intact. The monotone trace optimum makes no claim of optimality on these adversarial workloads.

Sat Dec 19 23:38:40 UTC 2026 parent 92b91098fb995e656459daa3ecf38f125c5922b1b83e4ca9564f8be4a1f5bc84 new 662a1ad1f70a3310ab8d4be0c97eff3f4b44e00c29b992f7f5e388bcc9d0d4f8 op 3456. Clean CLI MCP 2bb27f6. Verified 532 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 550 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol propagation_review checked the exact cost and baseline restriction. Next quantify the need for distributed changes.

Evidence manifest SHA-256 750d2b7e73c2bd6fca21956a7f7de9371409de89f358e946a7248a90cd05ec41.
