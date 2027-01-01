# Measure when checks can be shared

Explore eight variants with two pricing choices and four shipping choices. Predict duplicate checks by their observable inputs and measure every outcome.

## What the probe checks

Execute every price and shipping check against eight Vepo versions. The instrumented runner records the inputs of this bounded fixture, including absent files, directory entries, runtime, environment, configuration and dependencies. It preserves test identities, skips and actual exit status. Every disagreement retains both candidate IDs and outcomes.

The probe requires eight distinct candidate IDs. For each candidate it checks both suite input hashes, numeric results, test statuses and exits against the fixture. Grouping requires correctly typed fields, SHA-256 digests and an outcome for exactly each discovered test. Controls reject a duplicate pin, absent or mistyped results, bad digests, unknown statuses and missing test outcomes.

Six predicted groups cover 16 executions. Deliberately omitting the price input yields exactly four disagreements. Additional controls change test discovery, tool version, configuration and the presence of an override file. This fixture trusts the instrumented runner to report its reads. It does not discover arbitrary shell dependencies or skip any execution.

Use Python 3.9+ with assertions enabled, Git and Vepo on PATH. Run from the root of this workspace.

```sh
python3 -B research/experiments/check-reuse/probe.py
```

## Next implementation step

Collect the same evidence inside compare before it reduces test outcomes to matrix cells. Continue full execution and measure real workloads.

Start with [`run_single_check`](../../../crates/vepo-cli/src/verify_engine.rs). See the [research notes](../../10-experiments-across-deltas.md) for the other experiments.
