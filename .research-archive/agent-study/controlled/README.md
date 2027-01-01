> This directory archives study methods and normalized observations. Start with the [setup and offline checks](../README.md). Prepare a fresh lab before running any participant or scoring command. Raw sessions and absolute-path manifests belong to the original machine and are excluded. The commands below describe the original workflow.

# Vepo agent study

The primary pilot evaluates the entire workflow under equal resource ceilings. The compact-patch follow-up is exploratory. A final transfer panel uses different issues selected by independent case authors. Keep these cohorts separate.

## Local evidence

* [Protocol](PROTOCOL.md), [paired comparisons](summary.json), [all primary trials](trials.csv), [API and execution breakdown](overhead.json), [historical source audit](audit.json), [Vepo activity](operations.jsonl).
* [Diagnosis review](DIAGNOSIS.md) and locally generated answers. Each case has task.json with a historical Git revision, the target file, prompt and reference, a public/ snapshot without Git history, a separate held.py grader, and gold and pristine controls.
* The first pilot logs are in runs/REPEAT/TASK/ARM. Every completed session has a prompt, JSON event log, result, final file if present, and a grade. B and C also record an engine trace, experiment JSON and memory inputs where available. Telemetry stores operation names and durations per session. Do not publish raw log files without reviewing local paths and private data.
* [Focused study](focused/PROTOCOL.md), [its results](focused/summary.json), [fresh task protocol](transfer/PROTOCOL.md), [fresh results](transfer/summary.json).

## Read or audit

Run from the controlled directory. The environment used Python 3.14 on macOS and Codex CLI 0.177.1. The original local CLI in bin/vepo was copied from the initial saved planner build on d6036f2 corresponding to PR #70 revision 8909bb7d. SHA256 records its exact bytes. The approved PR revision is later. The study uses explicit singleton masks for independent candidate snapshots and does not call the planner's resume or race logic. Earlier observations are hints only. The worker shell remained in Codex workspace-write for the primary runs, where macOS can prevent an additional nested sandbox. Compact proposal generation used read-only mode. The local coordinator then executed candidate checks on copies or in private Vepo checkouts.

```sh
python3 -IB audit.py
python3 -IB analyze.py
python3 -IB overhead.py
python3 -IB focused/score.py
python3 -IB transfer/score.py score
```

These analyze saved episodes. Audit requires this lab's original paths, its bare more-itertools history and the Vepo source repository. For an independent grader replay import grade.py's grade(task, submission) with a stored submission.py. It checks a fresh transplant into the pinned public snapshot. Latency and speed measurements can vary. The six pristine-control.json and six gold-control.json files in each panel preserve grading of negative and positive controls. The Python performance graders use paired medians and require 1.20x geometric mean. A performance failure can mean insufficient speed or incorrect behavior. Inspect detail in grade.json. They do not run the entire upstream test suite.

## Repeat in a clean lab copy

Reuse the same public cases, binary and scripts, retaining raw results separately. No script requires edits in a live repository. Use a machine with an authorized Codex CLI account, Git, Python and the matching Vepo binary. New agent runs consume model usage. Use fresh empty run directories, preserve run order and clear notes between primary repeats.

```sh
python3 -IB run.py 1/m1 1/v1 1/m2 1/v2 1/m3 1/v3
python3 -IB run.py 2/v1 2/m1 2/v2 2/m2 2/v3 2/m3
python3 -IB grade.py --controls
python3 -IB grade.py
python3 -IB focused/panel.py v1 v2 m2 v3 m3
python3 -IB transfer/panel_run.py i1 p1 p2 i2 i3 p3
```

Before scoring a new run, re-create the path-bound hashes for the new lab, run control checks, review new diagnosis explanations independently, and map the new review IDs in diagnosis.json. For the fresh panel use transfer/score.py controls and transfer/score.py to grade, then transfer/score.py score. The provided reviews and result files apply only to the recorded runs. The focused workflow discovery panel deliberately used the five tasks with complete original triplets. A rejected prompt is never auto-retried. Do not silently replace failed sessions.

## Provenance

Task sources were read directly from [Vepo](https://github.com/perintyler/vepo) and [more-itertools](https://github.com/more-itertools/more-itertools) historical revisions. Rates are API equivalents from [OpenAI's Sol release announcement](https://openai.com/index/introducing-gpt-6-2-astra-sol/). Model cost excludes the benchmark authors, held-out grader construction, local computer costs and subscription billing. The study measures the marginal agent task. Aggregate agent time adds individual run durations including preparation. Concurrent blocks overlap. It is not the total elapsed time of the study.

## Final repeat and audit trail

[Replication](replication/PROTOCOL.md) switches to the reviewed CLI build, with empty memories and opposite repository order at each step. The transfer and replication folders contain the same participant scripts, inputs and final graders. The stored verdicts capture both the original and revised p2 test behavior in the transfer study. See [grading notes](transfer/GRADING.md).

```sh
python3 -IB replication/score.py score
python3 -IB combine.py
```

The combined analysis reads saved trials and checks model events, distinct session IDs, submitted bytes, identical task and grader content, the executable path and prior note provenance via the scoring scripts. The comparison resamples whole issues, preserving repetition and cross-arm pairs. Sensitivity analyses omit one issue at a time and use an uncached rate card. A speed metric is meaningful only alongside the verified count.

The reviewed CLI also reruns distinct submitted public checks in [replay.py](replay.py). This post-study replay has no effect on grading, model times or costs. It groups by exact submission hash within each frozen task. It is a check of the engine on recorded outcomes. It does not establish that a system can safely share authoritative evidence across arbitrary machines or environments.

To regenerate the experiment-wide machine-readable ledgers after all scoring scripts, run `python3 -IB replay.py` followed by `python3 -IB ledger.py`. Replays reuse stored reviewed-build receipts for identical task and artifact pairs. The command counters in telemetry.jsonl concern participant sessions only. The [study report](RESULTS.md) gives the overall decision.

The [iterator refactoring follow-up](streams/RESULTS.md) has its own frozen policy, agent ledger, Vepo telemetry and grading audit. The 99-session ledger excludes this additional panel and its targeted retrieval check.
