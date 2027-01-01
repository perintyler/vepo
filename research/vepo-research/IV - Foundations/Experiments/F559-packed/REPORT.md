# Release changes encoded as compact review pages

Saved eff130ce739e5ab8aa765a6e160efd1e3fa92c1197a02b1d3e234288846fc7d9, base d6036f206787580a4b0f6d8548b43e1579589ecf. Evidence 6e8503e3d894af1208acd5dcf8229b6d585137c59f298d17b317090a2e43ad85.

Use the four own historical revisions in offline.py, selected at F498, F521, F537 and F558. Issue vepo_find_files for research/foundations/ at each exact ID with max_results 500. The 248,257,266,275 listed paths gave the same 64 presence predicates as individual vepo_read calls on eight ordered module and test pairs. Reuse only explicit existence and full version binding. Presence comparisons leave file contents and imports unchecked. The declared rule is an ordered review predicate, a batched variant of [node queries](https://arxiv.org/pdf/1510.08267).

For each of three chains independently choose any of the three consecutive windows for A tests and any window for B implementations. Flag A changes at or after B changes on the same chain. Encode each resulting 48-bit tape with page_chains.pack as 16 pages of three bits, one byte per page with unused high bits. Use page_deadline.inspect and trace batch requests, checking against the independent point labels. The 729 ordered cross products are constructed from shared observations, without an independence or representativeness claim about actual changes.

| Waves | Mean pages on uniform cross product | Maximum | Quoted limit |
|---|---:|---:|---:|
| 1 | 16 | 16 | 16 |
| 2 | 310/27 | 14 | 14 |
| 3 | 6098/729 | 11 | 11 |

All decisions agreed. Sol predicted 702 flagged and 27 safe reports. All 729 labeled encodings were distinct. Dropping the A/B distinction left only 216 unions. The two-wave ceiling was reached on every safe report, contrary to a possible support benefit. With three waves eight safe and ten flagged reports attained eleven. A synthetic high-middle A control also attained all three quoted limits. Two waves on this layout cost more in the worst case than the best compact map of F555, which attains twelve on arbitrary tapes.

Counts concern the serialized derived index alone. Four listing calls and 64 point controls preceded construction. This is an offline replay on native data. There was no throughput or disk I/O experiment. Python3.13.12 -B -P offline.py with PYTHONPATH pointing at the saved research/foundations directory reproduces first.txt. Presummed 1362000 units inclusive. Inference unknown. Next ask whether one immutable layout can give both the optimal two-wave cost and the optimal three-wave cost.
