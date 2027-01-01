# Capacity depends on the observations we can verify

Continuation of [the synthesis through F55](SYNTHESIS-55.md). One question connects these experiments. How can a planner tell whether a new probe can discover something different? We can sometimes answer by changing the distribution over histories, sometimes by checking a proposed rule on every possible input, and sometimes only after spending a round of feedback.

## Choosing an input before launching work

For n two-length edits on either side of a marker, condition on n long choices. Histories collapse onto n+1 texts. With an ordered, fixed observer the frontier scheduler probes one input inside each exposed prefix. It spends exactly one call per reachable trace. But independent site probabilities, however tuned before conditioning, can still require linear waves. A mixture of r such conditional product models has optimal worst expectation Θ(log(n+1)+n/r²). Approximately uniform sampling in total variation needs order √n components, a strictly larger scale than logarithmic discovery requires. Exact uniformity with equal odds within each side needs floor(n/2)+1. [F56](Experiments/F56-laws/REPORT.md).

With one length constraint and d markers the penalty is order n/r^(2/d) for fixed d. One-byte observations can detect gaps in the joint distribution. [F57](Experiments/F57-geometry/REPORT.md). With d separately constrained fields, the answer is Θ(d log(n+1)+dn/r^(2/d)) with absolute constants. [F58](Experiments/F58-product/REPORT.md). A product of local mixtures has a short description even when a single list of joint components is exponential. This is a support-size result. It does not measure average bits or execution cost.

## Three private Vepo prototypes

All use the ordered observation model and explicit original occurrence witnesses. They remain research modules under research/foundations. The model assumes stable byte-determined traces, complete ordered replies and independent uniform integer ranks. No native parser contract is inferred.

| Module | Information used before dispatch | Limit |
| --- | --- | --- |
| [segments.py](Experiments/F59-segments/SEGMENTS.md) | Collapse duplicate block texts and count feasible cut sequences. Dynamic programming can choose boundaries. | The product of individual boundary widths can exceed the joint count exponentially. Residual multiplicities can bias draws. |
| [support.py](Experiments/F60-levels/SUPPORT.md) | Verify that only s different positive path counts occur. Interpolate membership from actual representative prefixes. | The lifted dimension can grow as a power of the graph width. |
| [learned.py](Experiments/F62-kernel/LEARNED.md) | Learn a reciprocal path count wherever the text exists, then verify it on every text by linear reachability. | The intermediate rank can exceed the final rank. Exact rational arithmetic can be expensive. |

The identity f²h=f certifies that f h is membership, even with h arbitrary off support. An unknown width-R reciprocal on support gives a width-wR² total reciprocal via f h² when f has width w. This makes learning polynomial in the input and R. Even a two-state support promise alone would make general graph counting hard under randomized isolation. [F61](Experiments/F61-inverse/REPORT.md). [F62](Experiments/F62-kernel/REPORT.md) shares a prefix basis between certification and uniform rank selection. On a separable 12-position graph the compiler corrected 4096 different multiplicities using 13 membership evaluations plus graph verification.

## When a discrepancy is already known

For guaranteed search with b additional calls and r waves, let C be the product of r factors each one plus the number of calls assigned that wave, distributed as evenly as possible.

* Given a discrepancy of a rank-one product prediction on L bits, an independent two-by-two table is always discoverable exactly when C≥L−1, even for evaluators whose true cut ranks never exceed two. [F63](Experiments/F63-queries/REPORT.md).
* For an unknown linear functional with a known nonzero response, C must reach the least number of dictionary vectors spanning any known nonzero measurement. With arbitrary linear probes this suffices. If m edits jointly violate factorization, even freely chosen disjoint teams require C≥m−1 in the worst case. Nested prefixes suffice. [F66](Experiments/F66-span/REPORT.md).
* With private randomness, bounded interaction order and an allowed probability of returning no receipt, free team choice needs only constantly many probes in one wave. Ordered teams need linearly many in one wave but only logarithmically many in three. Every reported interaction has actual observed evidence. [F64](Experiments/F64-witness/REPORT.md), [F65](Experiments/F65-hypergraph/REPORT.md).

These worst-case deterministic results count exact replies with no small-bit restriction. The randomized results assume a fixed evaluator. The unknown interactions can have opposing signs and cancel.

## Can independent tasks share measurements?

Each of d signed vectors sums to one. Return one provably nonzero entry of each. Even if each scalar probe can mix all vectors, one and two waves cost exactly d times the one-vector optimum. [F67](Experiments/F67-direct/REPORT.md). For every fixed r the optimum is Θ_r(d n^(1/r)) at length n≥2. [F68](Experiments/F68-density/REPORT.md) tracks the smallest support explaining the transcript on every coordinate subset and obtains a product lower bound on cumulative ranks. Exact constants beyond two waves and the dependence on growing r remain unresolved.

## Verification

Saved Delta 0237b6694d21a32b1fd5195252ce8ed37a042e402c3f1ef24d8966f6ec0bc3ff. [Verifier](verify-through68.py) with --recent and [receipt](verify-through68.log) confirm all 61 continuation freezes through F68, 157 ledger entries, 17 seals, 16 releases, 68 immutable paths and 15 selected recent byte-identical replays. F57 stopped before the last grid combination under its operation guard. Earlier failed attempts in F61 and F62 are retained. Saved Vepo checks here selected formatting only. All 81 direct Python tests and the latest documentation example passed. No fresh native run, latency or inference-cost claim.

Next build a directly usable witness planner for measured changes, then test how missing or noisy measurements affect what can be inferred.
