# Vepo agent study

Can a coding agent solve more real tasks per dollar by testing isolated alternatives? Does evidence from earlier tasks improve its choices?

The [benchmark](controlled/RESULTS.md) reached 2.30 times the independently verified solutions per model dollar of a conventional shell agent across two runs of six issues. Both workflows solved the same ten of twelve attempts. The advantage over an equally compact Git controller on metered pairs was just 1.03 times. The [iterator follow-up](controlled/streams/RESULTS.md) reached 1.74 times conventional efficiency with one fewer correct result. Neither experiment establishes a general twofold gain or a benefit from accumulated history.

## Next goal

[Can earlier evidence improve a new patch?](NEXT.md) Test dependency selection on unseen callers under equal budgets. Keep a durable record of each attempted revision even when live feedback skips intermediate saves.

## Where to start

* [Subset search and repair trials](RESULTS.md) and [native planner measurements](native-planner/RESULTS.md) document the early prototypes. The top-level scripts preserve their original algorithms and local workflow. The native implementation is tracked in [#70](https://github.com/perintyler/vepo/pull/70).
* [Pilot](controlled/PILOT.md), [transfer protocol](controlled/transfer/PROTOCOL.md), [replication protocol](controlled/replication/PROTOCOL.md) and [grading changes](controlled/transfer/GRADING.md) explain the controlled comparisons.
* [Iterator selection protocol](controlled/streams/PROTOCOL.md) and [dependency experiment](controlled/streams/helpers/PROTOCOL.md) separate off-line choice simulations from fresh model calls.
* [Main ledger](controlled/episodes.jsonl), [iterator ledger](controlled/streams/episodes.jsonl) and [targeted diagnostic](controlled/streams/helpers/summary.json) cover 99, 32 and 8 agent sessions respectively. The last eight revisit a single known failure. Keep the cohorts separate.

## Audit the published data

From this directory, run the following with Python 3.11 or later. No model, network, Vepo binary or source checkouts are needed. The audit checks table consistency, costs, success counts, source syntax and local links. It cannot replay unpublished conversations or authenticate the historical agent runs.

```sh
python3 -IB verify.py
python3 -IB recount.py
python3 -IB independent.py
```

## Prepare a fresh controlled experiment

Use local Git repositories containing the referenced history of Vepo and [more-itertools](https://github.com/more-itertools/more-itertools), plus a Vepo executable supporting the experiment masks from #70. The recorded runs used Python 3.14 on macOS. The script copies the shared runner into each cohort, reads pinned source blobs without changing Git state, verifies their hashes, applies the control edits and makes new local manifests. The destination must be new. This stage makes no model calls.

```sh
python3 -IB prepare.py "$LAB" --vepo-repo "$VEPO_REPO" --more-repo "$MORE_REPO" --binary "$VEPO_BIN"
python3 -IB "$LAB/controlled/grade.py" --controls
python3 -IB "$LAB/controlled/transfer/score.py" controls
```

Set the four shell variables above to absolute paths first. A bare Git repository works for the source histories. For the optional provenance audit set STUDY_VEPO_REPO to the Vepo checkout and STUDY_MORE_GIT to the more-itertools Git directory.

See [the run notes](controlled/README.md) for the recorded order, scoring and independent diagnosis review. Use the fresh copy, never the published data directory. Running the agent workflows requires an authorized Codex CLI and incurs model usage. Run them on an isolated worker suitable for untrusted generated code. The scripts execute proposed code in temporary checkouts and do not provide a security boundary. Keep transcripts, machine paths, session identifiers and executable artifacts local.

For the iterator study run streams/launch.py with arguments 1 and 2 in the prepared controlled directory, then follow the [measurement and analysis order](controlled/streams/RESULTS.md). Run streams/helpers/run_pairs.py before scoring its separate targeted comparison. The scripts at the top level outside controlled predate this study and rely on historical local Deltas. Their saved IDs, binaries and private log directories are unavailable in the public archive.
