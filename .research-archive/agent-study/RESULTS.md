> Historical experiment record. The local IDs and output paths below describe the original workspace. See [the study index](README.md) for included data and setup.

# Vepo Search Lab · sl-4d503a38

**Build a resumable subset planner first.** Give `experiment` an explicit list of masks and a way to reuse previous evidence keyed by pinned inputs, command, toolchain, oracle and environment. Keep clean replays independent. Use two repair workers when several candidates are plausible. Run a strong first candidate alone on cheap tasks.

This is a local experiment on macOS with Vepo d6036f2, two lightweight workers and one concurrent Cargo build. All times below are arithmetic means of two runs per strategy unless marked single. These are small paired trials with uncontrolled OS caches and variable background load.

## Isolation

The original capacity control fails only at {a,b}. Vepo's `experiment/edges.rs` looks for a passing superset of a failing set. Empty dependency and repair lists are expected. The reducer instead requires a failing nonempty mask and a passing witness for **every** strict subset. A failing base is reported separately. A missing, contradictory, inconclusive or conflicted row cannot prove a pass. Supersets of a known failure cannot be minimal even if they pass. This allows pruning for minimality only, with no prediction of other outcomes. Tables are limited to 16 inputs. The independent reference and search agreed on 1,010 small tables, including generated inputs. This checks logic, not stability of single observations.

The five-change fixture combines a capacity pair, two independent faults and a change masking the pair. Bits 1, 2, 4, 8 and 16 identify a through e. The exhaustive answer is 3, 4 and 8. Live linear deletion certified only 8 after seven checks (0.686 s). Increasing subset size certified 4 and 8 at the same budget, reached its first proof at 0.431 s and all three in ten checks (0.932 s). Per-mask compose/read/run overhead is substantial.

| Two-worker native plan | Checks | Seconds | Unresolved possible minimal masks |
|---|---:|---:|---|
| Exhaustive | 32 | 1.172 | None |
| Single batch | 15 | 0.699 | 17 and 18 |
| Singletons then residual batch | 15 | 0.615 | None |

The staged run used the base, full set and five singletons, then all subsets of the three remaining changes. Four rows repeated, so it used 11 unique masks and saved 17 executions. The flat plan found the same three faults but lacked a completeness proof. A separate sweep reversed bit order and execution order. All eight staged results matched exhaustive enumeration.

| Independent failing singletons plus the pair | Staged checks | Staged seconds | Exhaustive seconds |
|---|---:|---:|---:|
| 0 | 39 | 1.445 | 1.242 |
| 1 | 23 | 0.954 | 1.331 |
| 2 | 15 | 0.799 | 1.399 |
| 3 | 11 | 0.470 | 1.583 |

The interaction-only loss comes from restarting the native plan. Reuse would remove seven duplicates in that case. Do not interpret pruned masks as passes. See `staged.json` and `live.json` for exact masks.

## Repairs

Same four candidates, order, and screening rules in each arm, with job counts 1, 2, 2, 1. First verified means screen, broader behavior and a fresh process and build on the immutable ID. Timings exclude proposal preparation, the separate review and repository gate. Worker seconds sum time spent in candidate workers, including waits inside Vepo, and are not CPU seconds.

| Task | First verified, 1 → 2 jobs | Whole batch, 1 → 2 jobs | Worker seconds, 1 → 2 jobs |
|---|---:|---:|---:|
| Historical Rust | 5.560 → 4.810 | 7.865 → 5.282 | 7.86 → 10.09 |
| Capacity | 0.306 → 0.344 | 0.658 → 0.459 | 0.66 → 0.81 |

All eight races found a survivor. Ordering matters. The capacity winner ran first, and two workers delayed it by 13%. The two partial fixes independently failed. Their Vepo composition (3,3) met capacity and a lab-defined minimum of three for each service. Rolling back one change passed capacity and violated that minimum. A competing revert and modification generated one explicit conflict and an inconclusive experiment row.

The real task uses the classifier from d4249ef, before 9db85e1, where a missing-file diagnostic made executed tests inconclusive. The probe failed directly at that historical pin and on the same code restored into d6036f2 alongside a harmless distractor. All four subsets ran in 2.205 s (single trial). Linear deletion needed three observations to isolate the same singleton. This is a reconstruction of a known fix. Candidate templates were prepared in advance, and search and verification were automated.

The Rust probe compiles the actual classification functions and ActualTests with a plain-text substitute for ANSI stripping. It supplies parsed test evidence directly. The blind agent wrote eight held-out assertions from the API slice. An additional assertion checks nonzero exit with a diagnostic. Dropping the missing-file check and using exit status both passed screening and failed broader checks. The guarded alternative and restoring merged main passed. Across both tasks three of six distinct screen survivors were invalid. None of those three survived replay selection. This is measured discrimination on these cases only.

Vepo compare separated deletion from the guard. Both verify calls passed. Review reproduced the failure and confirmed the guard on clean replay while rejecting deletion (9.978 s for the review, single run). The current main already fixes the issue. Keep the alternative as a benchmark.

A separate two-worker cold/warm/warm/cold trial reused private compiled probes by generated source with binary digest checks, within one run and compiler environment. Fresh replay remained mandatory. Warm first verification averaged 3.938 s versus 5.964 s cold. Priming took 3.250 s. The two warm runs saved 16 compilations. This does not justify priming for a single run.

## Reproduction

Run from the supplied Vepo repository context with the original lab environment available.

```sh
bash run-lab
bash run-lab --replay sl-4d503a38
```

The first command creates unique local Deltas and a private fixture repository. It returns nonzero if the repository gate fails, even if the separate suite passes. The second rechecks certificates and 11 pinned outcomes without repeating Cargo. All 11 matched on replay. The recorded run was executed in stages while developing the launcher. The launcher uses the same stages with different overlap against the heavy build.

See `runs/sl-4d503a38/summary.json` for aggregates, `ids.json` and `fixture.json` for pins, `attempts.jsonl` for timings and operation IDs, `observations.jsonl` for normalized outcomes and test identities, and each ID and its .err file for local outputs. Join historical operations to history.json for the old base. Durations include overlapping activity. RSS is the running maximum child value per Python process. Native traces include nested CLI tests and are private. Python handles reduction, scheduling and accounting. Git reads pinned history and creates fixture objects. No MCP, publishing or persistent lease was needed. Two low-effort gpt-6-luna validators supplied the reference and held-out cases. Token and monetary costs were unavailable.

## Repository verification

The explicit `vepo check sl-4d503a38-guard` took 267 s. Formatting, Clippy and all eight contract tests passed. Three lease tests failed, two reporting macOS nested sandbox errors. A separate locked, offline Cargo run on the immutable guard ID with Vepo's outer sandbox disabled passed all 23 isolation tests. That run had 493 passes, 4 ignored and 3 different failures in e2e, metrics and qa_pipelines. Removing inherited Slot and lease variables inside the runner cleared all three on a targeted rerun (83 passed). All initially failing tests passed on reruns. The configured check remains red, and there was no single green full-suite run. Keep the failed rows. Do not treat this experiment as landing approval.
