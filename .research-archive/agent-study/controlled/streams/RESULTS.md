# Can earlier failures teach an agent which checks to run?

**We saw one useful change of candidate and no benefit from history.** The selector caught a missing return statement, then picked a replacement with a subtler validation error. Both available replacements for that task missed the same boundary condition. Even perfect selection among public passes could solve only 14 of the 16 attempts under the full grading rule.

[Protocol](PROTOCOL.md) · [Outcomes](summary.json) · [Per-attempt data](episodes.jsonl) · [Simulated policies](policy.csv) · [Telemetry](telemetry.jsonl)

The [candidate matrix](matrix.jsonl) contains proposal hashes, probe results and independent grades. Run `python3 -IB recount.py` from the [study directory](../../README.md) to reconstruct the selection decisions from these records. The selector reads probe outcomes before the audit consults the grades.

## What ran

We asked agents to remove dependencies from eight iterator functions without changing their behavior. These are authored maintenance requests on [more-itertools at 4aeb433](https://github.com/more-itertools/more-itertools/tree/4aeb4338ae1407d8da9723e86da99efeb446f719). Each function ran twice per workflow, with fresh agent contexts and reversed task order. All 32 low-effort Sol sessions returned usage and stayed within the same caps. A conventional agent edited and tested through the shell. A compact Vepo agent received source excerpts and proposed a pair of edits. The runner tested those edits on separate Deltas and chose the first public pass.

| Observed workflow | Public passes | Independently verified | Model cost equivalent | Summed session seconds | Median seconds to a verified artifact |
|---|---:|---:|---:|---:|---:|
| Conventional | 16 | 15 | $0.4750 | 519.7 | 25.2 |
| Compact Vepo | 16 | 14 | $0.2552 | 358.8 | 20.4 |

That gives Vepo **1.74×** the verified solutions per model dollar and **1.35×** per session second, with one fewer correct result. The 2× and parity target failed here. Medians use successful runs only. Throughput and pricing include all attempts. These are modeled token costs using the [prior study rates](../RESULTS.md), excluding local compute and grading. The agent interfaces differed, so this comparison combines retrieval, generation and execution.

An independent reviewer wrote 127 differential scenarios and checked eight unmodified sources and 12 negative controls. The reviewer initially included a preflight function. We replaced it with the actual eighth task, strip, and verified the control set before grading any submissions. All final controls behaved as expected. The original code passes the semantic tests and fails the portability requirement. The final selection file was hashed before private grading. The hidden grader examines results, input consumption, exception timing and callback traces. It cannot establish equivalence on every input.

## Could memory have helped?

We evaluated all eight behavioral profiles on every public pass, using pristine and proposed implementations in the same Vepo experiment. A separate policy then selected two profiles using past discrepancies. This offline replay gives all policies the same 32 proposed files and charges the same agent cost. It excludes each current issue from its own history. The 40,320 orders per repeat are exact simulations over eight functions. No additional independent agent sessions or measured policy latencies come from replay.

| Selection policy | Candidate profiles evaluated | Changes of choice | Correct | Incorrect | Withheld |
|---|---:|---:|---:|---:|---:|
| First public pass | 0 | 0 | 14 | 2 | 0 |
| Two random profiles | 62 | 1 | 14 | 2 | 0 |
| Two chosen from 1–7 preceding tasks | 62 | 1 | 14 | 2 | 0 |
| All eight profiles | 248 | 1 | 14 | 2 | 0 |

At maximum prior exposure, 14 of 32 selected profile slots reused a previously successful kind of check. The selection distribution changed, but only one issue in one repeat generated a signal. That issue could teach other tasks only after it occurred. Seven profiles detected the same bad patch, so every two-profile policy found it immediately. No task supplied transferable evidence for a later defect. This design also assumes past full-profile results are available for free. We measured the matrix separately at 12.75 seconds including setup. A deployed two-check policy would observe less history.

* Across 32 proposals, 31 passed the smoke check, 28 passed independent grading, one was flagged by the probe bank, and zero profiles were inconclusive.
* The first intersperse proposal in repeat two defined a generator for groups larger than one, then forgot to return it. The public example used the default group size. The alternative handled groups, but deferred a negative-size error that the original raises immediately through chunked. The remaining public pass on that task in repeat one had the same timing error.
* The conventional miss on adjacent changed callback behavior for predicates returning objects with observable truth conversion.
* The prompt requested validation on documented inputs. A negative group size is an arguable boundary. The [sensitivity audit](sensitivity.json) compares every case and omits only this negative-size check in a secondary calculation. This yields 15/16 for each original workflow and 16/16 with either two-profile selector. History adds no advantage under either interpretation.
* There were 19 conventional public executions and 32 Vepo executions. Within-session repeat digests were zero in both arms. Checks of files other than the selected file consumed 0.291 and 1.906 summed worker seconds respectively. Some of this work exposed useful alternatives. All 32 Git-copy replays agreed with the Vepo verdicts. Timed inside the test runner, sequential copies took 4.03 seconds versus 8.78 for Vepo batches, excluding setup and model work. The checks were too short to offset orchestration on this workload. Participant sessions logged 192 Vepo commands and the separate probe phase logged 125.

## Why the candidates shared a mistake

The compact controller added called functions only when they fit a short length limit. It showed intersperse, interleave and flatten. It omitted chunked, whose first guard raises immediately on negative sizes. Both first-choice candidates missed that guard.

After seeing this failure, we ran [four fresh pairs](helpers/PROTOCOL.md) on the same issue. Raising the direct helper cutoff from 16 to 64 lines added exactly the 36 lines defining chunked. We checked that removing these lines and their source heading reproduced the original prompt byte for byte. The same model, selection rule, Vepo execution and private tests applied to both sides.

| Source supplied | Public passes | Verified | Model cost equivalent | Summed session seconds |
|---|---:|---:|---:|---:|
| Original excerpt | 4/4 | 0/4 | $0.0837 | 128.1 |
| With chunked | 4/4 | 4/4 | $0.0818 | 123.6 |

Every short-context choice failed the same negative-size timing check. These [eight fresh sessions](helpers/summary.json) isolate a plausible explanation for this particular miss. They concern one known failure under the strict grader. They provide no estimate of general improvement or memory effects and leave all original scores unchanged.

The next experiment should test whether previously observed helper behavior can tell Vepo which dependencies to include before generating patches. Compare a fixed compact excerpt, an expanded static excerpt and an excerpt chosen from earlier evidence under equal token budgets on unseen callers. Check for improvements over the static control before investing in repository-wide memory.

## Reproduce locally

These commands require completed local sessions. See [setup](../../README.md) for a fresh run. Measurement retains completed receipts. Regrading compares artifact and oracle hashes and requires the same decisions. The local fixtures contain the exact sources, candidate files, agent events and reviewed Vepo binary. The portable data archive omits those executables, private fixtures and raw sessions.

```sh
python3 -IB measure.py
python3 -IB policy.py
python3 -IB grade.py
python3 -IB analyze.py
python3 -IB sensitivity.py
python3 -IB helpers/score.py
```
