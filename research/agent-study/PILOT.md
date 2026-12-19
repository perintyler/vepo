# When does speculation pay?

The six-task pilot missed its 2× goal. Vepo with earlier trial notes delivered **0.83× the conventional number of verified solutions per API-equivalent dollar** on the 11 pairs with usage. Generating alternatives consumed extra model calls. The ordinary approach solved every task, so extra candidates had no opportunity to improve the completion rate.

## Primary study

Two repeats of six tasks across Vepo and more-itertools produced 36 fresh Sol sessions. The historical source slices covered an iterator and renderer diagnosis, two repairs and two performance improvements. The grading ladder required an exact public-pass artifact and a held-out check on a clean transplant. Diagnoses also needed a correct written explanation. Every submitted solution passed, although an automated content filter stopped three iterator diagnosis sessions before submission. These remain failures in the completion counts. No costs were imputed for missing usage.

| Workflow | Verified per attempt | Reported model cost | Median seconds to accepted file | Public checks | Repeated by content |
|---|---:|---:|---:|---:|---:|
| A conventional | 12/12 | $0.341 | 17.8 | 12 | 0 |
| B speculative Vepo | 10/12 | $0.392 across 10 | 28.2 | 31 | 7 |
| C Vepo and prior notes | 11/12 | $0.386 across 11 | 25.6 | 32 | 9 |

The file time measures the first public confirmation of the exact artifact that subsequently passed independent checks. It excludes the rest of the agent response and independent grading. All failures with known usage count toward cost. Ratios compare the same task and repeat, with a different matched denominator when usage is missing.

| Comparison | Metered pairs | Verified per dollar, relative | Relative throughput per agent hour | Relative per dollar with all input uncached |
|---|---:|---:|---:|---:|
| C / A | 11 | 0.828 | 0.766 | 0.823 |
| B / A | 10 | 0.772 | 0.674 | 0.726 |
| C / B | 10 | 1.082 | 1.143 | 1.145 |

With six task clusters the exploratory C/A task-bootstrap interval was 0.79–0.86. Repetition does not create new independent tasks. The two repositories and ordered task categories restrict inference. Even pricing all unmetered failures at zero would put C at only 28.46 solutions per dollar against A at 35.22.

## What the telemetry tells us

* Across ten complete triplets the helper consumed 0.7%, 2.9% and 3.7% of elapsed time in A, B and C respectively. Making the C helper instant while keeping agent behavior fixed leaves 323 seconds against 258 for A. Waiting for the test process was a small part of this workload.
* Both candidates passed in all 21 two-candidate batches on those ten triplets. A passing trial seldom distinguished the alternatives. In the full pilot, Vepo agents repeated 16 checks on identical content within the same task and session. Confirmation can be deliberate. This is an upper bound on avoidable checks.
* C got 10 previous trial records across seven sessions. None explicitly cited a record as changing the approach. The apparent C/B advantage is too fragile to establish compounding. Memory here is a small external log of prior public observations and notes. No automatic cross-revision reuse of correctness evidence was attempted.
* All twelve attempted optimizations passed the independent threshold. The two timing repetitions changed the ordering. In repeated trials, conventional locate speedups were 6.59× and 5.75×, speculative 3.88× and 6.52×, and memory-assisted 5.79× and 5.21×. Pivot speedups varied from 34.42× to 73.70×. Timings compare each patch to its original on a shared Mac. No winner was consistently fastest.

## Exploratory redesign

For the five issues where all primary triplets completed, another 15 fresh agents received ranked Python source excerpts and returned short edits. The controller applied and tested them automatically. The solver could supply a rival only when useful. Every one proposed a single candidate, so the follow-up did not exercise execution parallelism. All 15 passed independent grading.

| Workflow | Attempts | Verified per dollar | Relative to original A on these tasks | Median elapsed seconds |
|---|---:|---:|---:|---:|
| Original conventional A | 10 | 33.09 | 1.00× | 26.45 |
| Compact with Git | 5 | 88.67 | 2.68× | 9.83 |
| Compact with Vepo | 5 | 97.77 | 2.96× | 10.41 |
| Compact with Vepo and prior notes | 5 | 86.71 | 2.62× | 10.35 |

Most of the improvement was shared with Git. Vepo's measured edge over the compact Git control was 1.10× at reported cache prices and 1.005× with uncached pricing. We chose the new workflow after seeing primary results. Reusing the same five tasks makes this a development result. See the separately frozen [transfer study](records/transfer/PROTOCOL.md) for the fresh comparison.

The [protocol](PROTOCOL.md) defines eligibility and costs. See [trial records](records/trials.csv), [per-arm aggregates](records/summary.json), [operation ledger](records/telemetry.jsonl) and [follow-up metrics](records/focused/summary.json). Model equivalents use [OpenAI's GPT-6.2 Sol API rates](https://openai.com/index/introducing-gpt-6-2-astra-sol/). They exclude local computing and the cost of designing and grading the experiment.
