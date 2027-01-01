# Shared work is compressible. Future usefulness is harder to predict.

A retrospective optimizer selected three of 16 real author submissions covering 11 distinct seeded regressions at 23,096 uncached input plus output tokens. That is an upper bound under one cost dimension. In a separate transfer test using only the five roles present in both earlier blocks, the first block's best choice at 24,000 covered just two regressions when repeated. Five were achievable. Treat the optimizer as a way to reason about declared alternatives. Historical performance alone is weak evidence for deleting a future assignment.

## New implementation study

PLAN.md, SPEC and HINT specify the design. Ten fresh authors across two model families attempted a graph compiler (A), Pareto solver (B), ordering heuristic (C) and local removal explanation (D). The design compared one author, a pair each choosing two units and a pair assigned AC and BD. Work was independent with no execution feedback. Two independent validators supplied hidden suites. Four other reviewers saw anonymized submissions. Syntax, exact bytes, own tests, hidden checks, static review and per-unit byte ceilings all matter. Units are equally weighted, and duplicates count once.

| Team | Submitted | Accepted | Raw tokens | Uncached + output | Bytes | Object acquisitions before / checked / union |
|---|---|---|---:|---:|---:|---|
| Sol solo | ABCD | ABCD | 56,268 | 12,070 | 13,117 | 72 / 32 / 8 |
| Sol free | ABDD | ABD | 121,669 | 15,196 | 18,640 | 84 / 40 / 12 |
| Sol assigned | ABCD | ABCD | 104,480 | 16,161 | 16,207 | 84 / 40 / 12 |
| Luna solo | ABCD | C | 123,425 | 14,532 | 7,578 | 72 / 32 / 8 |
| Luna free | CCDD | C | 269,804 | 22,683 | 8,852 | 84 / 40 / 12 |
| Luna assigned | ABCD | none | 181,166 | 16,846 | 11,293 | 84 / 40 / 12 |

The joint prediction failed. Assigned coverage beat free coverage in only one block and never beat solo per uncached token. Sol solo achieved 3.31 units per 10,000 uncached input plus output tokens against 2.48 for assigned. Luna's assigned pair had invalid expectations, double-counted shared rule bits, or failed removal semantics. No team fit 12k. At 16k Sol solo and free admitted 4 and 3, Luna solo admitted 1, others zero. At 24k, 32k and without team caps the table holds. A test-only gate retaining syntax would raise Luna solo to BC because B03 used an invalid graph fixture. D17 passed static review but a syntax check caught its malformed test. Only four units survived across the whole study, from 14 accepted pairs out of 24 attempts. These are observations on one problem with one team per cell. No model ranking is implied.

Each submitted tree was pinned in a guarded Delta. Author namespaces allow conflict-free composition even for duplicates. The cleanest possible merge can still leave a unit entirely missing. Two authors initially wrote scratch submissions under the Slot. They were relocated byte for byte and the temporary paths removed. An initial bind overlapped a final test edit by author f. The abandoned D01 text is archived. We rebound every completed submission under fresh refs, without feedback. Both D01 versions have syntax errors. The runner records invalid test syntax explicitly after the initial loader stopped. A08 was stopped before its exponential wide case by a four-bit partition witness. The incidence graph in results.json uses the completed batch with one request per author and per team, including a second request for each solo. Three instrumented runners acquired 480, 224 and 64 objects with equal report digests and identical distinct acquisition sets per row. The batch includes two common base files. This measures object acquisitions inside syntax verification only.

## What is reusable

The smallest accepted pairs A14, B16, C19 and D18 supplied the four primitives. We adapted B with the earlier pinned context editor to break ties in original coordinates during optimization. We also grouped connected components, combined identical signal scopes and compared candidate orders by peak live width. See final/README.md. The independent integration reviewer reported 101,160 comparisons and found one misleading test. The revised fixture actually reverses tied bits. The final suite passes 16 product tests and 17 hidden tests. Local Vepo check selected formatting only. The local commit ea060c4d5c651da2e9d88f3fd1a98aed41d5757d follows 3235124. Exact Delta and file receipts are in product.json. No public push.

For a single shared OR over 12 choices the earlier explicit truth-table graph contains 8,190 edges. The new signal graph has 46. The earlier graph reports pass on any selected bit while the new one awards one point under that same condition. The comparison counts graph construction for that predicate only. Twelve singleton rows yield 24 edges in both. One signal over 2,000 choices has 7,998 edges. For ten disjoint but interleaved pairs, visiting connected components consecutively cuts 6,138 edges to 60 while preserving every output point. Worst-case width and Pareto sets remain exponential.

## Exploration and transfer

replay.py independently enumerates 4,096 and 65,536 masks using the earlier accepted coverage records and realized inference costs. The two compiled graphs have 70 and 80 edges respectively. The first pool of 12 authors reaches eight detections at 20,122 tokens. Adding four earlier memory-study authors to the pool raises the retrospective 24k maximum to 11. The planner counts a regression once even if several authors detect it. One of the two warned authors covers four regressions, the other adds zero to their union. Adding both raises the cost. This is a single-budget coverage exercise across previously executed tests. It neither proves suites compose in arbitrary environments nor saves previously spent inference.

forecast.py is a post-hoc transfer check on the generalist and B, P, Q, R roles. First-block costs and coverage determine the entire choice before scoring its repeat. At 12k, 16k, 24k and 32k the repeat scores are 1, 2, 2 and 2 versus repeat optima 3, 4, 5 and 6. The first block's Q specialist covered nothing and the second covered three. Eliminating a role from a single negative observation would discard that opportunity. A useful experiment should reserve capacity for uncertain roles, and compare it to pure exploitation on unseen work.

## Accounting

The incremental snapshot from 03:33:36 to 04:19:35 UTC on December 19 covers 15,995,415 raw tokens and 307,384 uncached input plus output tokens. Of the latter, 97,488 were authors, 120,240 coordinator and 89,656 independent validation and review. The 24 completed grading subprocesses plus the recorded integration run used 27.470 aggregate CPU seconds and a maximum individual Darwin peak RSS of 28,917,760 bytes. Additional retries, independent checks, packaging, replays, full process-tree resource use, storage lifetimes, model infrastructure costs and active human attention are incompletely measured. There is no credible aggregate conversion to dollars or demonstrated systematic increase in useful progress per total resource.

From the extracted vepo-study directory run the following in a disposable environment with assertions enabled. This executes archived author code. It verifies archived receipts and reruns the scoring and exhaustive comparisons. Live store operations and independent reviewer observations remain historical evidence.

    shasum -a 256 -c SHA256SUMS
    python3.13 -B wave9/reproduce.py
