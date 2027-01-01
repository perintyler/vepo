# A conditional fast-forward certificate

All 158,720 ordered input sequences over 1,024 five-vertex DAGs matched the exact closure oracle. The eager preflight read 529,312 rows in the model. The certificate path read 449,372, with 34,798 strict improvements and no increase in row fetches. It also performed 240,184 probe visits and 400,520 fallback visits. The reduction in row reads came with more aggregate visits. The nearby head-and-parent chain case read 1 instead of 128 rows. Reversing those inputs kept all 128 reads and incurred 127 probe visits in addition to full traversal.

If the first distinct head reaches every other input, acyclicity makes it the unique maximal input. Every probed row lies in the full reachable closure. Cache each read exactly once. On success the algorithm visits a subset of the full closure and returns the exact head. After a miss, the original planner completes the closure through that same cache and retains the original ordered inputs. These conditions bound the count of row acquisitions under a stable readable graph. They do not bound time or memory by the eager algorithm's values.

A fresh Sol reviewer independently derived the equivalence and fetch bound, then challenged it with an unreadable side branch. The two inputs are H and T. H lists T and U as parents. H and T are readable and U is unavailable. The full path calls H, T, U and returns the injected error. The certificate path reads H and returns H. This variant was independently reproduced in the same model. The result also shows why ensuring the named target T is readable would not restore the omitted failure observation. The registered two-node negative control likewise falsifies equivalence when omitted read errors are visible.

The native test to try next uses a deterministic parent-provider error at U and the actual core-planning entry point. Compare exact head, outcome and row acquisition sequence with readable and unreadable versions. Verify the repair stage separately. The model gives a candidate under an explicit snapshot and readability guarantee. Unguaranteed row errors keep this out of the generic planner. No product fast path was implemented.

There is a corresponding lower bound in the model where any one reachable row may independently fail. On a readable input, suppose a planner skips a row that the eager planner reads. Keep every queried row and prior observation fixed and make just the skipped row fail. The proposed planner has the same transcript and returns the same outcome in both worlds. The eager planner fails in the second. Thus an implementation preserving the eager error outcome on this fault family must read every reachable row that the eager planner reads, or acquire equivalent evidence that covers the omitted reads. This is about information from the row-provider interface and leaves traversal, indexing and snapshot-backed reuse as separate costs. The same distinction motivated the independently fallible acquisition control in the compiled observer fixture.

| Frozen artifact | SHA-256 |
|---|---|
| PLAN.md | `3cf9556d9b555f3a65a661ca599e55d9d8590a8c3236d28308aff9d0b5fa64a0` |
| oracle.py | `b493845776016f91160fb47f26008967d9073c29fceb0d7977d83a342072731b` |
| evidence.json | `c72fb5df38b5ce835e96da430a12e2da0ee1e1f68bfe236577ed0c8450445539` |
