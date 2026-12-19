# Vepo agent study

**A shorter agent workflow cleared the 2× target in both runs. The experiment does not isolate a 2× benefit from Vepo.** The largest savings came from giving a model relevant code and asking for a patch directly, with the runner applying the edit and executing the tests. Conventional Git supported the same strategy almost as well.

## Three experiments

| Study | Fresh agent sessions | Finding |
|---|---:|---|
| Conventional vs speculative vs speculative with notes | 36 | Vepo returned 0.77× the verified solutions per dollar on metered pairs. Adding prior notes yielded 0.83× conventional. |
| Shorter workflow on five previously seen issues | 15 | Vepo reached 2.96× conventional. Giving a Git controller the same excerpts and patch format reached 2.68×. |
| Six different issues, then an independent repeat | 48 | Compact Vepo reached 2.302× conventional, then 2.295× with the reviewed build. Vepo and conventional agents solved the same five issues both times. |

These are full workflow comparisons on pinned Python source slices from [Vepo](https://github.com/perintyler/vepo) and [more-itertools](https://github.com/more-itertools/more-itertools). No production changes were merged. Every run used a fresh GPT-6.2 Sol instance at low effort. We used equal five-minute agent deadlines, spending and token ceilings, and the same public and hidden checks. The conventional agent used a shell, chose its own investigation and edited files. The compact controller ranked definitions and short callees by task keywords, supplied numbered code and applied model-proposed line edits without another model call. The Vepo path read pinned sources, verified materialized content and tested isolated Deltas. The Git control used Git reads and temporary directories. Compact agents could propose up to two candidates. The Vepo arm without prior notes chose one every time on the fresh issues.

## Independent task panel

Two attempts per issue per workflow. Verified means the exact submitted file passed its public check and an independent clean replay, including task-specific behavior and, for optimizations, at least 1.20× on held-out workloads. Diagnosis also required a correct cause explanation and a reproduction that stopped failing on the historical fix.

| Workflow | Verified | Model USD reported | Verified per dollar | Median seconds to correct file | Checks |
|---|---:|---:|---:|---:|---:|
| Conventional | 10/12 | 0.404 | 24.76 | 21.6 | 20 |
| Compact Git | 10/12 | 0.171 for 11 | unavailable | 18.2 | 12 |
| Compact Vepo | 10/12 | 0.176 | 56.92 | 18.0 | 12 |
| Compact Vepo with earlier notes | 9/12 | 0.177 | 50.72 | 14.3 | 14 |

The time-to-file column includes preparation up to the first passing check of the ultimately verified file, calculated only on successes. Total agent time including unsuccessful attempts was 389 s conventionally and 219 s with compact Vepo, a **1.77× throughput** improvement. Correct-file timings exclude subsequent independent grading. For the two arms grading added 4.9 s and 4.5 s respectively. All times are local observations on a shared Mac. They do not price host compute. API-equivalent spend includes metered unsuccessful attempts at the [published Sol rates](https://openai.com/index/introducing-gpt-6-2-astra-sol/) of $2 per million uncached input tokens, $0.10 cached and $10 output. This does not represent an invoice.

The cost ratio for compact Vepo versus conventional was **2.30×**. Resampling the six distinct tasks together with their repeats gave an exploratory 95% interval of **1.79–3.17×**. Removing the costly unsolved iterator optimization reduced it to **1.98×**. The result is too sensitive to the task mix to guarantee a 2× gain elsewhere.

One compact Git session timed out waiting for model capacity and reported no usage. Counting it as an unsuccessful attempt and withholding an overall dollar estimate avoids crediting it as a free run. Across 11 metered pairs, compact Vepo delivered **1.033×** the verified solutions per dollar and **0.995×** the throughput of compact Git. Repricing all input tokens as uncached gives **1.003×** the Git efficiency. The engine-specific advantage remains unproven.

## What failed

* Both conventional and compact Vepo solved all four diagnosis attempts and all four repair attempts. Both passed two of four optimization attempts. The process-tracker optimizations delivered approximately 37–42× faster processing of synthetic snapshots with matching tracked state and callbacks. This metric excludes process capture.
* The iterator optimization is the key negative result. Several implementations changed how far upstream generators were consumed before yielding. Others preserved behavior but were too slow. The two main workflows had the same accepted results, although one conventional attempt preserved semantics at only 1.14× and both compact Vepo attempts failed the consumption check. Public tests alone would have credited these solutions.
* One note-assisted patch unexpectedly mutated caller-owned data. On the fresh panel, prior public records delivered **0.89×** compact Vepo's verified solutions per dollar. The panel supplied 12 prior records in total. Exposure order is confounded with task type. These data give no evidence that repository knowledge compounded. A short history of earlier public attempts is the only memory intervention tested. It is distinct from authorizing cached passes.
* The compact selector returned no definitions on a procedural script and omitted one relevant function in the two-location JJ repair. Generated patches sometimes wrapped the unseen definition. Behavioral tests do not establish maintainability.
* The first JJ fixtures overconstrained valid command and filename forms. The revised tests were applied to all arms after checking equivalence on real disposable repositories. Early verdicts are retained in the [grading audit](records/transfer/GRADING.md). Using the original transfer verdicts alone would have left compact Vepo with four accepted submissions against five, missing correctness parity. The independent repeat used the corrected command fixture. Accepting a separately verified filename syntax in that repeat affected the Git control only.

## Recommendation

Give agents a small source excerpt and a direct patch interface by default. Keep an independent, fresh acceptance gate. Ask for alternatives when a check can distinguish plausible implementations or when one execution is costly. The next memory experiment should transfer behavioral checks across related tasks, randomize task order, and measure how many plausible but incorrect submissions those checks eliminate. Keep the same compact Git workflow as the control.

## Evidence

The [99-episode ledger](records/episodes.jsonl) contains 95 usage reports, 87 verified attempts and four infrastructure failures. The [telemetry](records/telemetry.jsonl) includes 536 Vepo commands from the participant sessions. Of the 95 public passes, 77 task/content pairs were distinct. The [post-study replay](records/replay/summary.json) repeated all 77 on the reviewed executable, and all passed the same public checks. Eight public passes were rejected by independent grading. A repeat of the same check cannot fill a gap in test coverage.

[Original pilot](PILOT.md) · [Fresh protocol](records/transfer/PROTOCOL.md) · [Repeat protocol](records/replication/PROTOCOL.md) · [Combined metrics and sensitivities](records/comparison.json) · [Fresh trial table](records/transfer/trials.csv) · [Repeat trial table](records/replication/trials.csv) · [Run and audit instructions](README.md)

## Follow-up on behavioral checks

In the [32-session refactoring panel](records/streams/RESULTS.md), compact Vepo achieved 1.74× conventional efficiency at 14/16 verified versus 15/16. Replay with earlier failure history made the same decisions as two randomly chosen checks. All public alternatives for the two missed attempts shared a validation defect. An [eight-session diagnostic](records/streams/helpers/summary.json) on that known issue changed only the included helper definition and raised the strict score from 0/4 to 4/4. This suggests testing whether evidence about helper behavior improves source selection on unseen callers. The original cohorts and scores above are unchanged.
