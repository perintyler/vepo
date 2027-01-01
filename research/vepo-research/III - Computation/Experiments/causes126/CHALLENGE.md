2026-12-19T17:03:13Z

# Independent calibration challenge

Assume a fixed fixture and observation epoch. Each active singleton tests the known shared root, then its known Git leaf, then either one member of a known set of selectively removable private payload paths or no private payload. Its complete observable record is a deterministic function of the first missing cause, or of the healthy outcome. A missing payload cannot change another stage's availability. Every trace measures the singleton vector under one chosen absence set. The claims below concern this model conditional on those assumptions.

## When diagnostics identify the missing path

Four absence sets suffice for all active singletons with nonempty candidate sets.

1. Remove nothing to record the healthy vector.
2. Remove only the root to record the root failure for each singleton.
3. Remove all Git leaves with the root and payloads present to record each singleton's leaf failure.
4. Remove all candidate payloads with the root and leaves present. A failure record that reliably names a particular missing candidate gives the private path and its exact failure record. A healthy record gives the no-payload case if every private failure is observably different from healthy.

The four traces fill a table for each singleton. For any subsequent known absence set, look up the record for the first absent path in that singleton's chain, or its healthy record if its chain is present. Four observations are also necessary for a singleton when all four branch records can vary independently and must be learned, since each observation reveals only one branch. A bracketing healthy repeat can detect some epoch changes and is an additional control.

## When failure records omit cause names

Two distinct private paths can yield the same exact failure record. If removing both is the only private trace, models with one dependency on each respective path agree on all four traces and disagree when just one path is removed. Exact output recovery under arbitrary absence sets therefore requires more information in the worst case.

Suppose each private failure record differs from that singleton's healthy record. If all cells share a candidate set of size $m$, assign its candidates distinct nonzero $k$-bit codes with $k = \lceil \log_2(m+1) \rceil$. With arbitrary overlapping candidate sets, this construction works using $m$ equal to the size of their union. The all-zero code represents no dependency. Leave root and leaves present. On private trace $j$, remove exactly the paths with bit $j$ set. For each singleton, its record differs from healthy precisely on the bits of its private path. Every nonzero code also supplies at least one copy of the exact private failure record. The healthy, root-only and leaves-only traces complete the table.

For one cell with $m$ candidates, the lower bound holds even for adaptive private testing. Choose a model family with the same healthy record and the same private failure record for every candidate, and fix its root and leaf records across the family. Every upstream-present trace yields at most one informative bit. There are $m+1$ possible models that disagree on at least one singleton-path removal, so a depth-$k$ decision tree needs $2^k \ge m+1$. Tests masked by an upstream absence add no information in this family. The shared-candidate construction meets the bound across the whole vector. For differing candidate sets, the per-cell bound and the union construction are a lower and upper bound respectively.

If a private failure record equals healthy, no absence trace in this model can distinguish that dependency from no dependency. The exact singleton output is still determined, since those cases agree on every absence set.

## What combined losses test

The calibration traces with one layer absent do not establish the proposed precedence. Root-before-leaf and leaf-before-root agree on every such trace and can disagree on a combined root-and-leaf loss. After identifying the active paths, loss of root and all leaves and loss of all leaves and all candidate payloads exercise the adjacent priorities simultaneously across applicable cells. Even these controls cannot distinguish priorities whose complete records coincide, establish absence of extra dependencies outside the model, or identify how singleton records are assembled into full output. Full-order records and commitments require an independently specified aggregation rule or separate evidence.

Cost record for this challenge. One paper-only assignment, inference cost unknown, zero fixture executions.
