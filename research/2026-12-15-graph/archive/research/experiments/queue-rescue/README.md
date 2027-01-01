# Recover complementary changes

A provider rename and the caller update pass together. Adding an unrelated failure makes the current queue reject both. Find that passing pair without changing publication behavior.

## What the probe checks

Run the strict queue on frozen Delta IDs. Its report omits the full batch exit status. Before searching, replay the failed batch with the same check via `vepo verify`. Only a reproduced test failure (exit 17) or structural conflict allows subset trials. An unexpected error or a passing replay stops the experiment. A replay cannot recover an intermittent error masked by a later ordinary failure. The proposal never lands or changes a source ref.

Search larger subsets first. The trial budget counts each attempted subset, including conflicts. Each scenario also runs the original queue twice with two independent batch replays, and confirms the suggestion through the strict queue. These checks are outside the trial budget.

Tests cover a provider rename with an unrelated failure, a conflict on the first omission, an existing PC ref and a six-change batch with two bad changes. The last case cross-checks the suggestion against all 64 subsets in a separate reference sweep that reuses trial results. An additional queue run and replay exercise an exit of 91 specific to PCX while solo checks still exit 17.

Use Python 3.9+ with assertions enabled, Git and Vepo on PATH. Run from the root of this workspace.

```sh
python3 -B research/experiments/queue-rescue/probe.py
```

## Next implementation step

Try ranking omissions by failed assertions and declared dependencies. Keep the existing queue decision whenever the search finds no improvement.

Start with [`Cmd::Queue`](../../../crates/vepo-cli/src/main.rs). See the [research notes](../../10-experiments-across-deltas.md) for the other experiments.
