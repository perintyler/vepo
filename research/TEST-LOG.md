# Vepo test and research log

16 December 2026 UTC · [Behavior pilot](2026-12-16-behavior-pilot/README.md) · 67 real and 128 synthetic executions on RentAMac. The [audit](2026-12-16-behavior-pilot/audit.py) verified all records. Remote workspace removed at 03:54:11 UTC.

[2026-12-16 UTC checkpoint](RESUME.md) · [Native recovery](2026-12-15-planner/review/README.md) · [Workspace and pool tests](2026-12-15-planner/extension/README.md)

Started 2026-12-15 UTC. [Native Slot release review](2026-12-15-review/README.md) · [Latest findings](2026-12-15-shipping/README.md) · [Recorded commands and observations](events.jsonl) · [Historical evidence index](timeline.jsonl) · [Individual test results](2026-12-15-shipping/test-results.jsonl) · [GitHub jobs and steps](2026-12-15-shipping/ci.json) · [CI test timestamps](2026-12-15-shipping/ci-test-results.jsonl)

## How to read the timestamps

All times below are UTC on 2026-12-15. A range marked **run** comes from the benchmark, CI service or recorded command. **File** is the last write of a saved artifact or copy. **Observed** means the result was known by that time. Multiple test cases may share the timestamp of a suite log. Exact start and finish times are unknown unless independently recorded. Historical copies can be newer than the evidence they contain.

## Slot ownership and workflow checks

| Time UTC | Basis | Environment and revision | Method and outcome |
|---|---|---|---|
| 21:59:32 | File | Mac, #31 at 0ef4ff8 | Six release cases. The unstaged control passed. All five staged variants leaked into the next task. |
| 21:59:33 | File | Mac, #29 at 45d7825 | Six primary-switch scenarios passed including refusal with staging and an add-all metadata check. |
| 21:59:36–21:59:49 | File | Mac, #31 and #29 | The local_file_safety and workspace_switch suites passed 5 and 10 tests respectively. |
| 22:02:10 | File | Mac, 9ce89b2 | All four new index regression tests failed as expected. |
| 22:03:10 | File | Mac, initial index candidate | Same four regression tests passed after the guard and base-index changes. |
| 22:03:25 | File | Mac, initial index candidate | 18 release probes passed. The next proposed tree contained only the new task's file. |
| 22:03:46–22:03:54 | File | Mac, initial index candidate | Project library passed 105 tests. Cache pruning failed once and passed in isolation. |
| 22:04:31 | File | Mac, index candidate | First repository check stopped at stale Rust metadata. Rebuilt workspace artifacts in a disposable target. |
| 22:05:38 | File | Mac, index candidate | Clippy caught err().expect(). Replaced with expect_err(). |
| 22:06:08 | File | Local Linux VM | Build interrupted to move Linux testing to GCloud. No result claimed. |
| 22:07:08 | Observed | Mac, #34 candidate | Formatting and Clippy passed. A nested sandbox denied the capture test. The Linux run covered this case. |
| 22:07:39 | Control plane | GCE, Debian 12 ext4 | Temporary VM created with a 45-minute deletion deadline and a $5 project alert. |
| 22:09:29 | File | GCE, #34 candidate | Writing an existing installed file leaked into the host and next task for both npm and pnpm fixtures. |
| 22:09:58 | File | GCE, #34 candidate | Four index tests, twelve capture tests and eighteen release probes passed. |
| 22:10:42 | Observed | GCE, #34 candidate | First wider run encountered missing Node and a cache-pruning assertion. Node installed, then suite repeated. |
| 22:11:20 | Observed | GCE, #34 candidate | 347 passed, one cache-pruning failure, two ignored. |
| 22:12:05 | Observed | GCE, #34 candidate | Project library passed 117 tests serially, including cache pruning. |
| 22:12:24 | File | GCE, #36 candidate | Workspace regression passed. Both synthetic package probes preserved host and next-task content. |
| 22:13:13 | Observed | GCE, ea42d2d + #34 and #36 | Initial combined check stopped at stale ancestry metadata from an older build. Rebuilt workspace crates. |
| 22:13:19–22:16:59 | Run | #34, 62349bc | GitHub CI passed Ubuntu, macOS and Linux runtime isolation. |
| 22:15:04–22:15:32 | Run | GCE, combined debug binary, Vue c38f697 | Three full Vitest workflow trials passed all 19 checks each. Quiet timing guard. No release-speed comparison. |
| 22:15:07 | Observed | GCE, combined check | MCP fixture inherited the outer Delta and failed to resolve HEAD. Subsequent poisoned-lock failures followed. Cleared VEPO_DELTA and VEPO_TASK in the test runner. |
| 22:16:50 | File | GCE, ea42d2d + #34 and #36 | vepo check passed formatting, Clippy and 356 tests with two ignored. Test threads limited to two. |
| 22:16:51–22:17:04 | Run | GCE, 372 MiB Vue installation | Three paired rounds, quiet. Private copy median 1,944 ms. Checksum repair median 534 ms. Both passed the initial content check. |
| 22:17:34 | File | GCE, ownership probes | In-place repair failed the hard-link and open-descriptor tests. Fresh replacement passed both. Keep repair experimental. |
| 22:19:26 | File | GCE, #34 adapted to #35 d9f9c840 | Four Rust tests and 18 release probes passed. Adaptation saved locally. |
| 22:20:06 | File | GCE, a8c427b + #34 and #36 | Separate scripts/check.sh run passed formatting, Clippy and 359 tests with two ignored. |
| 22:20:56 | Control plane | Vepo project | Deletion confirmed. Zero VMs, disks or reserved addresses. Final charges unknown. |
| 22:16:31–22:22:57 | Run | #36, 4061610 | Linux jobs passed. macOS host-content assertions passed, then a test incorrectly required a particular Slot number. |
| 22:23:56–22:24:01 | Run | #36, 1b2c56b | Test-only follow-up directly exercises same-directory refresh, then checks the next assigned Slot. No production changes. |
| 22:24:09–22:27:43 | Run | #36, 1b2c56b | All three jobs passed. The revised package test passed at 22:26:24 UTC on macOS and 22:26:46 UTC on Ubuntu. |

### Evidence coverage

The CI test file gives the UTC instant each Rust test result was printed by GitHub Actions. Match job_id to the final segment of each job URL in ci.json for the revision, runner and steps. Service checks and Python benchmarks are documented at the step level. The file of 849 saved local and GCE outcomes uses the artifact write time, with source labels for the log used. In test-results.jsonl, check3 means the successful cloud check, latest means the direct repeat on a8c427b, red and green are the initial failing and passing cases. Repeated runs include the same tests. The counts are observations, not unique tests.

The archive includes a failed extraction attempt on 2026-12-15. One copied artifact lived in the evidence directory and one Cargo result was interrupted by Git output. The corrected extraction checked both combined runs against the Cargo totals. See events.jsonl for the exit codes and evidence hashes.

## Recording new work

Use UTC and identify the revision, test environment, question, reproducible method, outcome, limitations and evidence. Log failures, interruptions and retries as separate events. For timed comparisons, include the input revision, build profile, repetitions, guard result and range. For cloud work, record the deadline, budget and cleanup. Keep observations separate from decisions.

Run `record.py` from the working directory that should execute the command. It appends start and finish records to `events.jsonl` with a shared ID, UTC timestamps, elapsed time, exit code and evidence hashes. It passes through command output. It stores the supplied method description, so leave credentials, private identifiers and absolute personal paths out. A start without a finish means completion is unknown.

```sh
python3 -B "$RESEARCH/record.py" --purpose "Check saved isolation evidence" \
  --method "python3 -B 2026-12-15-shipping/verify.py" \
  --revision 62349bc --evidence 2026-12-15-shipping/verify.py \
  -- python3 -B "$RESEARCH/2026-12-15-shipping/verify.py"
```

Set RESEARCH to the ignored research directory. Use --environment for remote or special configurations. Use --note instead of a command to record findings or decisions. A remote launcher measures client elapsed time. Preserve the remote job record for server-side times. This helper covers commands run through it. It installs no Git hooks or background process.

Run `catalog-times.py` through the recorder after adding evidence. It indexes files, hashes and last writes under research/ and extracts recognized timezone-qualified timestamps from structured data. Embedded times may refer to more than one event. A file count is never a test count. The generated index excludes its own files, the mutable event log, these instructions and Python caches.
