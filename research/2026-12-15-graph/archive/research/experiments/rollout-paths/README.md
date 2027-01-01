# Find compatible rollout paths

All four versions pass their own round trip. Some mixed pairs silently convert 125 cents to zero. Find a route with two-way compatibility at every transition.

## What the probe checks

Record directed reader results for four versions and retain a concrete payload on each failed edge. Run each serialization and each reader delivery in a fresh process, isolating each writer, reader and sample. Reader exceptions retain the offending payload. Missing execution results remain unknown. Search for the shortest route using measured self-checks, two-way coexistence and a configurable number of previous release stages whose messages may still arrive.

Tests exercise a stateful reader, a strict reader that throws on the new format, a skipped stage, missing self-check evidence, a failure only at 126 cents, and old records arriving two releases late during upgrade and rollback. No missing observation can create an edge. This is an offline model, with no inference of real retention periods or deployment safety.

Use Python 3.9+, Git and Vepo on PATH. Run from the root of this workspace.

```sh
python3 -B research/experiments/rollout-paths/probe.py
```

## Next implementation step

Test a real service's wire samples with a repository-supplied retention bound and record actual drain evidence.

Start with [`run_compare`](../../../crates/vepo-cli/src/verify_engine.rs). See the [research notes](../../10-experiments-across-deltas.md) for the other experiments.
