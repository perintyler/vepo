# Real maintenance issues exposed an authoring bottleneck

The most useful intervention here was changing what authors read and how they submit. All four original teams exceeded both model budgets. All four fresh teams fit both limits with scoped inputs and a short submission protocol. Three individual authors lost their edits through a filename mismatch. The cheaper workflow admitted useful changes while introducing a new failure mode.

We consolidated four real fixes in an independent local branch, **vepo/maintenance-evidence-017fb0cb**, Git 046e82d1a4ebbae565e27c41e70e21c1c41e675d directly on d6036f206787580a4b0f6d8548b43e1579589ecf. Its checked Delta is 017fb0cb23aa9b010bcc37cec3319bca0f92997753674145f25f3af66b7c0ff6. The patch needs no research runtime. The authoring study used the previously improved runner at cb38b51. Baseline script bytes were identical. No push or remote PR was made.

## Engineering result

- The process sampler preserves accumulated detached CPU when a counter drops and excludes root, ancestors and their unrelated branches in a transient process cycle. A PID reused with a higher counter remains indistinguishable from continuous work.
- The queue report rejects nonfinite timings, invalid charges, malformed observation flags and invalid ledger trial numbers while accepting older nonflake rows without a trial in direct validation.
- The trace parser skips negative or overflowing legacy durations and decoder failures, counts malformed lines and preserves later physical line numbers. Existing null and unconvertible timing fallbacks remain.
- The load checker reports unusable observations and invalid thresholds as noisy. It retains valid numeric behavior, including Decimal readings and positive integer subclasses. It computes an end threshold only when requested.

Each new regression class failed against the original module. The consolidated code passed all 118 focused checks on CPython 3.11 and 3.13. Python 3.14 passed 117 with one interpreter-dependent skip because its JSON decoder accepted the deep fixture. A mocked decoder failure tests that path independently. The configured Vepo check covered formatting. Full CI, live process sampling and benchmarks were outside this validation. We checked the eight exported files against the pinned sources and verified that the executable bit on replay_trace.py was preserved. See maintenance.patch, validate.py and final-review.md.

## Matched experiment

We compared a solo author and four authors in each of two model blocks. Each team received the same four requirements and one attempt. All authors worked on isolated script copies and submitted via guarded Vepo edits. The coordinator composed exact saved heads, checked bytes and modes, and ran isolated correctness checks. Separate agents wrote 70 held-out tests before seeing contributions. Blind reviewers received anonymized diffs. In wave 5, packet.py used a manually declared map of relevant Python syntax nodes and supplied exact excerpts. A helper accepted replacement and test operations in one call. Teams had no access to earlier scores. Architecture, context size and call count changed together. The follow-up reused validators and task partitions. There was one team per cell per wave and no randomized ordering of waves.

| Team | Full source raw | Scoped raw | Full uncached + output | Scoped uncached + output | Correct before budgets | Admitted after budgets |
|---|---:|---:|---:|---:|---:|---:|
| Sol solo | 400,742 | 64,434 | 36,643 | 17,236 | 2 → 2 | 0 → 2 |
| Sol four | 673,274 | 215,584 | 54,203 | 20,376 | 2 → 2 | 0 → 2 |
| Luna solo | 330,731 | 52,897 | 29,714 | 10,838 | 2 → 0 | 0 → 0 |
| Luna four | 559,739 | 176,194 | 46,393 | 18,203 | 1 → 1 | 0 → 1 |

All limits were enforced at admission after work stopped. Each team had 300,000 raw tokens, 24,000 uncached input plus output tokens and 60 KiB of changed lines. The results files show sensitivity to alternate thresholds. Total author calls dropped from 78 to 21 and uncached input plus output dropped from 166,953 to 66,653. The earlier 7 correct attempts fell to 5 before budgets. The scoped Luna solo attempt delivered no file. These aggregate savings include missing work. In the complete Sol solo comparison, usage fell by 53% on the uncached measure and accepted requirements stayed the same before applying limits.

Five admitted attempts represent only **two unique fixes**, process accounting and queue validation. The best Sol solutions tied and solo won by raw tokens. Four Luna authors exceeded solo only because the solo submission failed. The experiment gives weak evidence for fault containment and no reliable indication of positive scaling with author count.

The first wave's Luna solo test filenames used lowercase suffixes on a case-insensitive filesystem. The submitter bound them to the requested uppercase Delta paths. The archive stores the bound spelling. For both waves, exclusions.json records additional review disqualifications. We applied the valid Decimal compatibility finding to earlier solutions too. Missing or failing submissions received no credit. Four Sol trace tests assumed the Python recursion limit predicts the JSON decoder limit. They failed on the scoring interpreter. A Luna trace test assumed a fixed integer digit limit. We kept its review exclusion even though default settings passed. The scoring includes the submitted tests, so these defects matter.

Three scoped authors used repository-relative paths and the helper accepted only basenames. Original attempts remain failures. In a separate recovery pass we extracted only literal replacement and test operations from their failed submissions, removed the scripts/ prefix and required unique matches against original source. We did not execute arbitrary author commands. Four issue pairs could be reconstructed. One passed held-out and author checks and detected its old bug. Two other proposed issue pairs could not be applied because blank lines between excerpts were mistaken for source adjacency. Scope boundaries should be explicit and path aliases resolved by the editor before author work starts. See recovery_test.py and recovered.json.

For shipping we used the scoped solo Sol team's four source changes. We fixed the decoder test, numeric compatibility and process-cycle traversal after measurement. We moved regression tests into the existing four test modules for discovery. Repairs received no trial credit. An independent reviewer verified the revised result.

## Composing actual contributions

The earlier rank partitioner divided the sixteen possible assignments of solo or team contributions for each model and wave into four intervals. A local correctness runner executed all 64 mixed source sets, including unchanged inputs for missing changes. These are simulated integrations of real author bytes. They are separate from the eight fully bound team integrations. One cross-check feeds the load judgment into a complete 108-row synthetic ledger and report renderer.

We then replayed only declared dependencies. Process and trace checks each use their own input bit. The load check uses the load bit. The queue module transitively imports the load checker, so its checks use both queue and load bits. The cross-check uses the same two bits. Holding the interpreter, common files and environment fixed, the five groups therefore require at most 2 + 2 + 2 + 4 + 4 = 14 evaluations per block. Exhaustive evaluation uses 16 × 5 = 80. Across four blocks the factored runner executed **56 groups versus 320**. All 576 per-suite summaries agreed on tests run, failures, errors and skips. These are counts, not equality of diagnostics or guarantees about future inputs. The original oracle was also run and charged. Omitting the load bit caused eight wrong cross-check predictions in the second Sol block. The other three blocks would have missed the omission. This is a concrete example of an actual interaction that was invisible in earlier observations.

G0, G1 and G2 returned matching bound syntax reports. For complete wave 4 teams the three acquisition counts were 104, 60 and 34 at width one and 176, 114 and 73 at width four, including integration. G2 brought the complete four-author check under 150. The smaller wave 5 widths include missing files and are recorded separately. All individual requests include shared queue source context. The first collection attempt caught an unfinished solo submission by byte mismatch. Collection was repeated after its final pinned submission.

## Accounting and replay

The combined incremental snapshot spans the previous coordinator cutoff at 02:32:04 UTC through 02:47:54 UTC on December 19, including earlier packaging, preparation and abandoned work. It includes 233,606 author, 54,718 independent validator, 139,945 review and 143,300 coordinator uncached input plus output tokens. The sum is 571,569. Raw tokens including cache hits totaled 21,474,227. The two coordinator windows overlap. costs.py uses only the latest one. Subsequent reporting and final packaging are outside the snapshot. These are token counts, not a bill.

The 82 correctness subprocesses reported 12.14 aggregate CPU seconds. The 56 projected group processes reported another 4.22. The largest individual high water mark among the first 82 was 39,206,912 bytes on Darwin. Neither includes the entire process tree, Vepo, model serving, complete independent review or final packaging. Total human attention and full resource cost remain unknown. We cannot claim improved useful progress per total resource consumed.

Use an isolated environment because the replay executes archived author code. From the extracted vepo-study directory run these commands on standard CPython 3.13 with assertions and default decoder limits.

    python3.13 -B wave4/reproduce.py
    python3.13 -B wave5/reproduce.py

The scripts verify the frozen plans and held tests, exact file receipts, runner comparisons and scores, re-execute the mixed and projected checks and verify the final repairs. Interpreter-dependent failures in original attempts are expected. The scripts compare them to recorded outcomes. For the shipping changes alone use python3 -B wave5/validate.py. Online collection utilities need the original Vepo store. The offline scripts need no store. Prior research remains in the archive.
