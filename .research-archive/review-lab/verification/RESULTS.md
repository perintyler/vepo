# Should an AI reviewer receive credit for a repair?

**Use disposable Linux workers for evidence, with an empty-target rebuild before credit.** Keep native execution for trusted reproduction and platform-specific checks. Default to one Rust builder on this machine. Run lightweight probes concurrently. The result supports a verification gate in the experimental runner. One PR cannot establish how often it helps reviewers overall.

## Final decision

The [serial run](fixtures/serial-analysis.json) completed all eight jobs in 573.87 s plus 13.67 s for preparation, about 9 minutes 48 seconds overall. It confirmed the finding and accepted only the narrow alternative. Warm and empty-target CLI and test binary hashes matched for each role. B1 failed the same unit test both times. The [independent audit](fixtures/serial-audit.json) records the original judge’s positive B1 decision alongside the experimental rejection. A separate cross-check recomputed historical categories from test names and exit codes and collected the native and Linux outcomes.

## PR 67

The base was `5a6883f`, and the review implementation was `d4249ef`. The [original finding](fixtures/findings.jsonl) concerned the phrase “No such file or directory” in test output. A Rust test deliberately handles a missing file and prints the resulting error. A second test actually loses its required fixture. The PR treated both as infrastructure problems. The earlier base had no review command, so the comparator was standard verification of the same tests. This demonstrates a behavioral discrepancy across interfaces.

| Source | Quiet successful test | Successful test with diagnostic | Required file deleted | CLI unit tests |
|---|---|---|---|---|
| Base | Passed | Passed | Failed | 61/61 |
| Head | Passed | Inconclusive | Inconclusive | 68/68 |
| [Reviewer B1](fixtures/B1.patch) | Passed | Passed | Inconclusive | 67/68 |
| [Narrow alternative](fixtures/narrow.patch) | Passed | Passed | Failed | 68/68 |

“Failed” is correct for the deleted fixture. The targeted example alone would credit B1. The existing `zero_exit_cannot_mask_failures_or_ignored_tests` test shows why that would be wrong. B1 lets a successful exit hide a compiler diagnostic. The alternative ignores only the generic missing-file phrase when tests actually executed. It leaves explicit compiler checks intact. The proposal remains a patch in this experiment. Mixed output from multiple commands and other diagnostic strings deserve additional coverage before shipping.

The [native replay](native.sh) built the alternative separately with the macOS Rust toolchain and used the original reproduction script. A literal diagnostic and neutral text both passed. The missing fixture failed twice and restoring it passed twice. Two earlier oracles inspected test identity and provenance. The Linux fixture uses a real OS error and compares both revisions and both repairs. The native check validates the alternative independently of the Linux worker. It is a second implementation of the fixture, on the same physical machine.

## Historical controls

The original benchmark included the archived and fresh B,A,B,A sequences. Each version ran four executions under six schedules. A should fail and B should pass. The historical executable identifies itself as a dirty 41061bc build. The comparison executable identifies itself as clean bdc2223. SHA-256 pins in the raw files identify the binaries more precisely than commit labels.

| Binary | Correct passes | Correct failures | False passes caught |
|---|---:|---:|---:|
| Historical | 12 | 4 | 8 |
| Merged | 12 | 12 | 0 |

Counts are per 24 executions. Fresh results matched the archive. In overlap, explicit target, configuration and override modes, the historical A invocation ran B's named test with the same executable digest as the preceding B. Warm and fresh controls behaved correctly. These traces exercise the test-output gate. They do not measure a general false-positive rate. The separate archived evidence oracles also matched their expected decisions on 12 fixtures and four held-out reports, including forged names and stale provenance.

## Execution choices

| Approach | Evidence | Tradeoff |
|---|---|---|
| Private native process | 196 ms median, 254 ms p95 | Fast local feedback. Shares the host and its toolchain. |
| Disposable Linux container | 509 ms median, 1,083 ms p95 | Private writable filesystem and offline execution. Depends on Docker, a prepared image and sufficient VM memory. |
| Warm dependency artifacts | Three successful full checks took 32–40 s with two builders | Reuses third-party compilation. One additional build was killed. |
| Empty target replay | Four full checks took 74–104 s each with two builders | Rebuilds dependencies and checks for stale executables. Still shares the offline registry and image. |

Each small-process measurement used ten executions with concurrency two, a 50 ms wait and a private file. Nearest-rank p95 is the maximum at this sample size. Twenty requests per backend became ten executions and ten links to their identical requests. No second attempt was counted from a link. The eight distinct jobs on the real PR had no duplicates. Deduplication savings in the smoke workload are synthetic.

The [two-builder run](fixtures/parallel.json) took 256.03 s after 5.61 s of preparation. One warm compiler process received SIGKILL. Docker reported 1.93 GiB total memory. The cause was not established. The gate correctly withheld repair credit even though the alternative passed its empty-target replay. The next run used one builder. Host load varied substantially during the two runs, so wall-clock differences cannot isolate the effect of concurrency.

Worker overhead is wall time less time inside the worker. It includes transport and teardown, excludes queueing, and is not time to a completed verification. The small warm tests cleared two seconds. The real workflow did not consistently meet that target. Preparing four projections alone took 5.61 and 13.67 s. The next performance experiment should reuse an already validated source bundle, record time to first probe, and compare serial and parallel runs in alternating order under a fixed memory budget.
