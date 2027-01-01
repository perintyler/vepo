# Turn behavioral differences into regression tests

Surface an input for which the base, A and B agree but their composition differs. Turn the example into a separate test Delta only after the expected behavior is confirmed.

## What the probe checks

Probe the base, A, B and A+B with a fresh process for every input and repeat each observation. The shared comparator distinguishes JSON types. Separate tests establish the existing suite passes. A known requirement supplies the expected integer value for a missing quantity.

Replay must produce exactly one row per expected implementation from the pinned test Delta. An explicit frozen baseline supplies the old implementation. Vepo also runs an additional synthetic baseline that must agree. Each row must have a distinct log with its own matching ID and complete output. The failing row must contain the exact assertion witness and exit 17. Candidate-only tests, duplicate or missing rows, setup failures, unrelated exits and unstable inputs cannot establish the regression.

Use Python 3.9+, Git and Vepo on PATH. Run from the root of this workspace.

```sh
python3 -B research/experiments/interaction-tests/probe.py
```

## Next implementation step

Add a deterministic input generator and shrink confirmed examples. Keep stateful scenarios separate until the entire input sequence can be reproduced.

Start with [`run_compare`](../../../crates/vepo-cli/src/verify_engine.rs). See the [research notes](../../10-experiments-across-deltas.md) for the other experiments.
