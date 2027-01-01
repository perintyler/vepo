# Route review edits to their source changes

A reviewer edits functions from two different agents in a combined preview. Propose amended copies and leave joint corrections on the combined version.

## What the probe checks

Use the parent reports from the pinned original composition to identify declaration owners. The independent review supplies a complete target file. Fork copies by ID, keep unmodified parents, hold joint edits on the combination, and require a matching full Git tree. Local exports stay in the temporary fixture.

The adapter accepts unique, undecorated, one-line Python functions with LF or CRLF line endings. It uses Python AST byte offsets from the first statement through the end of the body. The full signature, comments and trailing whitespace must stay intact. Missing or ambiguous ownership leaves the correction on the combination.

Tests check the bytes of each parent copy independently of the combined tree. A form feed precedes three functions so a tax correction requested under the price key must be refused. Other cases cover single, split and joint edits, annotation changes, inline and final whitespace, a deleted file, missing parent reports and stale source refs.

Use Python 3.9+ with assertions enabled, Git and Vepo on PATH. Run from the root of this workspace.

```sh
python3 -B research/experiments/review-routing/probe.py
```

## Next implementation step

Extend body matching to multiline declarations and add atomic publication guards before moving any live ref.

Start with [`compute_integration_review`](../../../crates/vepo-cli/src/assumptions.rs). See the [research notes](../../10-experiments-across-deltas.md) for the other experiments.
