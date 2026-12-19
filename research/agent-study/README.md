# Vepo agent experiments

**Can an agent solve more verified tasks for the same budget?** On six historical issues repeated twice, compact Vepo and conventional shell agents each solved 10/12. The compact workflow yielded 2.30× as many verified solutions per model dollar. Compact Git nearly tied compact Vepo on matched runs. A follow-up on iterator refactoring missed the target. Neither memory intervention demonstrated a gain.

[Study results](RESULTS.md) · [Iterator follow-up](records/streams/RESULTS.md) · [Next experiment](NEXT.md) · [Earlier search experiments](search/RESULTS.md) · [Native planner](search/native/RESULTS.md)

## Audit the evidence offline

Run these from the repository root with Python 3.14. Both use the standard library and make no model calls.

```sh
python3 -IB research/agent-study/audit.py
python3 -IB research/agent-study/search/independent.py
```

The audit checks the [99-session ledger](records/episodes.jsonl), [command telemetry](records/telemetry.jsonl) and public replay hashes. It recalculates paired estimates from both six-issue panels, checks 32 new agent attempts against the [candidate matrix](records/streams/matrix.jsonl), recomputes the policy choices and checks four additional paired comparisons. Those eight attempts concern a known failure. We keep them separate. An offline recount cannot re-execute a hidden test or verify a model invoice.

The [pilot](PILOT.md), [compact pilot](records/focused/PROTOCOL.md), [transfer](records/transfer/PROTOCOL.md) and [replication](records/replication/PROTOCOL.md) are separate cohorts. The [grading notes](records/transfer/GRADING.md) explain the corrected JJ fixture. We omit raw transcripts, machine-local paths, private working directories, binaries and generated source snapshots. Historical filenames in the reports refer to the original lab. The published harness shares code across panels and regenerates paths and hashes for each new run.

## Prepare a fresh study

Use a disposable machine without unrelated credentials. The live harness runs generated code, and private working copies alone do not isolate arbitrary code. Restrict network access for test workers. The original environment used Python 3.14, macOS, Git, Codex CLI 0.177.1 and GPT-6.2 Sol at low effort. Agent launches below use a configured Codex account and can incur charges. The preparation step and controls make no model calls.

Use a Vepo history containing the historical revisions and a full local more-itertools Git history. The CLI needs the singleton mask support in [PR #70](https://github.com/perintyler/vepo/pull/70). The reviewed revision was `cca7fe615fab7f9c11ec4763bc9f1f249f3620cf`. Build or supply that executable separately. Set `VEPO_BIN` and `MORE_GIT` to absolute paths. Prepare a new private study directory outside the checkout.

```sh
study="$(mktemp -d)/study"
python3 -IB research/agent-study/prepare.py "$study" "$PWD" "$MORE_GIT" "$VEPO_BIN"
python3 -IB "$study/grade.py" --controls
python3 -IB "$study/transfer/score.py" controls
python3 -IB "$study/replication/score.py" controls
```

The [manifest](harness/sources.json) pins each task's public inputs. The builder reads Git objects, checks SHA-256, applies the small reference patches on temporary copies and prepares the blinded task directories. The more-itertools license accompanies the [fixtures](harness/LICENSE). Controls must reject the untouched source and accept the reference. Performance grades depend on the machine.

## Run the main comparison

Each panel launches four fresh sessions per issue. The compact arms receive the same source selection and patch interface. Only M sees earlier public notes. A uses a shell, G uses Git and V uses Vepo. Keep the two panel orders to preserve the history available to M.

```sh
python3 -IB "$study/transfer/panel_run.py" i1 p1 p2 i2 i3 p3
python3 -IB "$study/replication/panel_run.py" p1 i1 i2 p2 p3 i3
for panel in transfer replication
do
  python3 -IB "$study/$panel/score.py"
done
```

Diagnosis requires an independent review of the explanation in addition to the executable witness. Give a reviewer each panel's anonymized `answers.json` and the task rubrics. Record a JSON object in each corresponding `diagnosis.json` mapping each answer ID to true or false. Keep the reviewer blind to treatment. Then score and combine.

```sh
python3 -IB "$study/transfer/score.py" score
python3 -IB "$study/replication/score.py" score
python3 -IB "$study/combine.py"
```

For the earlier [pilot protocol](PROTOCOL.md), use `run.py` with arguments like `1/v1` for each repeat and task in dependency order, followed by `grade.py`, independent diagnosis review and `analyze.py`. The compact pilot uses `focused/panel.py v1 v2 m2 v3 m3` and `focused/score.py` with v1 review decisions by arm in `focused/review.json`. The replay and ledger scripts expect all four original cohorts.

## Run the iterator follow-up

The first command launches 32 agents. Measurement runs plain checks and Vepo experiments. Policy selection uses only the probe results. The grader seals the proposals and choices before applying the independent oracle. The final pair of commands launches and scores eight further calls for the exploratory helper comparison.

```sh
python3 -IB "$study/streams/launch.py" 1 2
for phase in measure policy grade analyze sensitivity
do
  python3 -IB "$study/streams/$phase.py"
done
python3 -IB "$study/streams/helpers/run_pairs.py"
python3 -IB "$study/streams/helpers/score.py"
```

The sensitivity script and helper comparison describe the recorded failure. Check their assumptions before applying them to new outcomes. Publicly released private checks are suitable for replay. Use fresh independent tasks and hidden tests for any prospective study.

## Earlier search experiments

Run the [native planner demo](https://github.com/perintyler/vepo/pull/70) from its branch or use `python3 -IB research/agent-study/search/native/control.py --vepo "$VEPO_BIN"` for the context-cost control. The historical search lab also needs Rust, rustfmt, cached Cargo dependencies, the original Git objects, and a Vepo repository. It creates named Deltas, performs builds and retains local logs. From the repository root, copy the lab outside the checkout before running it.

```sh
export LAB="$(mktemp -d)/search"
cp -R research/agent-study/search "$LAB"
export PATH="$(dirname "$VEPO_BIN"):$PATH"
bash "$LAB/run-lab"
```

Use the printed run directory name as `RUN_ID` for `bash "$LAB/run-lab" --replay "$RUN_ID"`. Retain the same local Delta store. For the native history experiment, export `RUN_ID` and a fresh temporary directory as `W`, copy the selected binary to `$W/vepo`, then run `python3 -IB "$LAB/native/history.py"`. Historical verification failures remain in the [search report](search/RESULTS.md).
