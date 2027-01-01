# Vepo research · 15 December 2026

**Can we find out which changes work together before anyone merges them?** Vepo separates immutable changes from the directories that run them. The next opportunity is to show a developer a reproducible interaction between concurrent changes while both authors continue working.

**Start with the [production roadmap](ROADMAP.md)** for the proposed releases, feature designs, command examples, validation criteria and parallel work. The first investment is one shared observation model, interaction testing and TypeScript preview. Offer queue rescue by request. Keep check reuse in shadow mode.

## Read by question

| Question | Where to go |
|---|---|
| How would the execution graph and shared Slot planner work? | [Architecture](ARCHITECTURE.md) · [Cost analysis](reviews/blind-round2-20261215.JjLco9/performance.md) |
| Which experiments can I run? | [Experiment guide and shared examples](research/10-experiments-across-deltas.md) · [Smoke script](research/delta_experiments.py) |
| What did the reviewers find? | [First review](reviews/blind-20261215.BZ0AZE/review.md) · [Second review](reviews/blind-round2-20261215.JjLco9/review.md) · [Final readiness and logs](reviews/final-round.1p4TSf/review.md) |
| Does queue rescue save work? | [Study](docs/benchmarks/2026-12-15-queue/README.md) · [Per-batch tables](docs/benchmarks/2026-12-15-queue/tables.md) · [Raw decisions](docs/benchmarks/2026-12-15-queue/runs.jsonl) · [Harness](scripts/queue_bench.py) |
| What does recording history cost? | [Linux event logging measurements](reviews/linux-run.pVAibN/results.md) |
| What else has been investigated? | [Branch and research recap](reviews/vepo-recap-2026-12-15.md) · [New hypotheses](reviews/compatibility.HkCXAs/research.md) · [Earlier benchmarks](docs/BENCHMARKS.md) |

## Seven working fixtures

| Experiment | Instructions | Implementation |
|---|---|---|
| Interaction testing | [README](research/experiments/interaction-tests/README.md) | [Python](research/experiments/interaction-tests/probe.py) |
| Type preview | [README](research/experiments/type-preview/README.md) | [Node](research/experiments/type-preview/probe.cjs) |
| Queue rescue | [README](research/experiments/queue-rescue/README.md) | [Python](research/experiments/queue-rescue/probe.py) |
| Review routing | [README](research/experiments/review-routing/README.md) | [Python](research/experiments/review-routing/probe.py) |
| Live refactoring | [README](research/experiments/live-refactors/README.md) | [Node](research/experiments/live-refactors/probe.cjs) |
| Rollout planning | [README](research/experiments/rollout-paths/README.md) | [Python](research/experiments/rollout-paths/probe.py) |
| Check reuse | [README](research/experiments/check-reuse/README.md) | [Python](research/experiments/check-reuse/probe.py) |

Run commands from this folder with Git, Vepo and Python 3.9+ on PATH. Leave Python assertions enabled. The Node probes share [a fixture](research/experiments/ts-fixture.cjs) and need [TypeScript 5.9.3](research/experiments/type-preview/README.md). The probes create temporary repositories. The commands in the roadmap illustrate possible future interfaces.

```sh
python3 -B research/delta_experiments.py
for probe in queue-rescue interaction-tests review-routing rollout-paths check-reuse
do
    python3 -B "research/experiments/$probe/probe.py" || exit 1
done
node research/experiments/type-preview/probe.cjs
node research/experiments/live-refactors/probe.cjs
```

The shared smoke test and all seven probes ran successfully from this archive on macOS with a local Vepo build from `68aa3e7`, Python 3.14 and TypeScript 5.9.3. The earlier Linux run used older probe revisions. The live refactoring fixture deliberately accepts an inconclusive result for an unreadable empty-module projection.

## Check the queue study locally

These commands run six harness tests and regenerate the results table from the saved ledger. They do not launch a cloud instance or rerun the workload.

```sh
python3 -B scripts/test_queue_bench.py
study=docs/benchmarks/2026-12-15-queue
python3 -B scripts/queue_report.py "$study" | cmp - "$study/tables.md"
```

For a fresh benchmark, use a complete Vepo checkout at `5510c5e`, add the five queue scripts and the queue study directory, then follow the [reproduction instructions](docs/benchmarks/2026-12-15-queue/README.md). This archive contains selected Rust sources for reading. A full Rust workspace, third-party dependencies and compiled tools are excluded.

## Earlier work

[Projection benchmarks](research/01-projection-benchmarks.md) · [Delta and split plane](research/02-delta-and-split-plane.md) · [Tree-sitter lifting](research/03-treesitter-diff-lifter.md) · [Other ecosystems](research/04-non-js-ecosystems.md) · [Linux OverlayFS](research/05-linux-overlayfs-and-synthesis.md) · [Parallel coding review](research/06-parallel-coding-review.md) · [Targets](research/08-best-in-class-targets.md) · [Adoption study](research/09-combining-adoption.md)

## Source and scope

- [Source pins](sources.json) identify the original Deltas and Git bases. The 17 integrated research files come from `preview-seven-iwlxto`. The ten queue files come from `bench-queue-rescue-iwlxto`, also recorded in [PR #25](https://github.com/perintyler/vepo/pull/25). Both use the Git base `5510c5ea782a7e50f9a5f5a27a6948520fa50c50`. Selected code under `crates/`, supporting scripts and the [license](LICENSE) come from that base.
- Historical reviews link to text snapshots of the specific revisions they discuss. The [compatibility hashes](reviews/compatibility.HkCXAs/checked.json) match the probe code. A later wording clarification changed only the live refactoring README. Its [earlier version](reviews/compatibility.HkCXAs/README-live-refactors-at-test.md.txt) is included.
- Older notes and local reports preserve the findings at the time. Some links were localized or pinned to GitHub and local user paths or a test hostname were normalized. Branch and pull request status in those documents is historical. No source refs, queue decisions or production behavior were changed by assembling the archive.
