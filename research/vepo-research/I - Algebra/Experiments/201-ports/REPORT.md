# What must survive if the worker can receive more reports?

Fix a job subset S of a finite order. A valid report is any ideal x of the induced order. The observer checks if arbitrary exterior bits complete it to a global ideal. Allow disjoint composition with terminal rejection as in CHUNKS, and now allow union of valid reports on the same domain. Job order, domains and future operation types are known.

## Exact union-stable quotient

Write L for the exterior predecessors of selected jobs. Call a job in S outgoing if it has a cover successor outside S, and incoming if it has a cover predecessor outside S. Compute covers in the full order.

**Theorem.** The coarsest congruence for these operations records L and the selected outgoing jobs.

Necessity of L follows because it is the least accepting exterior. For an outgoing job p covered by an exterior q, union the report with all S jobs strictly below q except p. This is an induced ideal because p is maximal among them before removal. Now an accepting exterior containing q exists exactly when the original report contained p. Indeed if p is present, adjoining q and closing downward adds no other local job. Thus each outgoing bit is forced by future observations.

For sufficiency, a missing local predecessor of an exterior job blocks that job. A saturated chain from the missing predecessor to the exterior job has a first exit. The job immediately before that exit is outgoing and missing too. Hence outgoing bits determine the upper exclusions of CHUNKS. Same-domain union combines L by union and selected outgoing jobs by union.

To combine disjoint domains A and B, reject if L of A requires an omitted outgoing B job or conversely. Any missing required B job leads to just such a witness by the first-exit argument toward a selected A job. This works even across gaps in the combined domain. On success union the requirements and remove the combined domain. Every outgoing job of the result was outgoing in its own domain, so restrict the selected bits to the new boundary. This proves closure under arbitrary well-typed histories, including alternating disjoint composition and union.

## Adding intersection

If same-domain intersection is allowed too, the coarsest congruence is exact selection on the union of incoming and outgoing jobs. For an exterior cover predecessor q of p in S, intersect the report with the local down-set of p. Now q belongs to L exactly if p was present. There is no intermediate job that could also require q in that down-set. Conversely incoming selected jobs reconstruct L by following saturated chains to the last entrance. The boundary only shrinks under disjoint composition, and both same-domain operations are pointwise. The number of possible labels equals the number of ideals of the induced boundary by taking downward closures. These are finite union and lattice congruences in the sense of the projection argument in LANES.

Both increases can be exponential. With k unrelated local jobs required by one exterior job, plain validation has two live states and union forces 2^k. Reverse the prerequisites. Union then has two live states and adding intersection forces 2^k. The examples have no internally invalid assignments. They quantify the price of permitting a new continuation at any future time.

## Evidence

Run python3.13 -B -m unittest test_ports. Enumerated all 75 forward-edge DAGs through four jobs. Tested 36,872 same-domain pairs against exterior completion sets after every single permitted union and, where applicable, intersection. The quotient matched those distinguishability tests exactly. All 63,930 disjoint compositions matched direct projected legality and label construction.

At d6036f206787580a4b0f6d8548b43e1579589ecf enumerate all attainable live labels bottom-up for the two balanced 249-job trees. Count potential disjoint lookup entries as the sum of products of live child counts.

| layer of operations | chronological peak | 199 order peak | chronological entries | 199 order entries |
| --- | ---: | ---: | ---: | ---: |
| validation | 26 | 13 | 4,703 | 3,217 |
| also union | 105 | 148 | 12,617 | 10,597 |
| also intersection | 432 | 216 | 36,107 | 15,629 |

The scan reorder improves five of the six measures compared across rows and can hurt the peak for union. These are state counts and dense pair costs, excluding same-domain operations. Ports uses raw masks, with no claim of minimum running time. Next optimize the tree against the requested operations.

Sat Dec 19 23:33:00 UTC 2026 parent 1432bddbaafa66e931042d9a832980e2aba355d65dcfc58d69a1bb86e8309896 new 930609a60a39c1398caa01ea75fd8dcd4998150c59db1decfe0b15ce9736f494 op 3453. Clean CLI MCP 2bb27f6. Verified 526 retained and 3 additions modes bytes after sync lifted 0. Scoped vepo check passed fmt only host Cargo.lock advisory, 544 direct tests passed. From Slot export PYTHONPATH="/Users/tyler/.vepo/slots.noindex/vepo/slot-19/research/delta-algebra" then run python3.13 -B -P on oracle.py and panel.py here. Both saved replays matched. Cost unknown. Sol ports_review checked first exit and cover witnesses. Next cost-aware tree optimization for guaranteed operation sets.

Evidence manifest SHA-256 9ff0d7e72d4278030ebaa8ff7e9717226c8b1970c99c20ea3c764c25598c669e.
