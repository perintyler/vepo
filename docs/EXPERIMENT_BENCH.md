# Replaying the planner race

> **Status.** A record of measurements and observations made on 2026-12-18
> while `vepo experiment` was developed (pull request #57). The numbers
> describe the builds named below, not current `main`. The replay script
> and its fixtures are still in the repository.

Run from the repository root with Python 3.9+, Rust and Git 2.38+. Set
`VEPO` to an absolute binary path because the benchmark runs in a temporary
repository.

```sh
cargo build -p vepo-cli
VEPO="$(cargo metadata --no-deps --format-version 1 | python3 -c 'import json,sys; print(json.load(sys.stdin)["target_directory"])')/debug/vepo" python3 scripts/bench-experiment.py
```

Two authors wrote the same module at the same path in independent virtual
Deltas. The benchmark replays their second revisions. These IDs identify the
original local work. The files added with that pull request allow replay without that store.

| Input | Original Delta | SHA-256 of replay source |
| --- | --- | --- |
| [A](../crates/vepo-cli/src/experiment/plan.rs) | `92ab620fac5d914a90ba2f8854609e0b41b196ccce35b67ab4118ca84b73f3e3` | `14772d41132eadb1976b8cd6fcb161e7d66c3eab1faba01dd26d291436d61ca3` |
| [B](../scripts/fixtures/experiment/planner_b.rs) | `5e5edde04244b2fe456d775b035c401b9bab3c52f4500c412827f71959b5fd65` | `1ee2fcc7dafab4f32d1e0b75980502adc0851577837b68493bf77980116c30fa` |
| [Shared contract](../scripts/bench-experiment.py) | generated on replay | `5332b26af8248c3a97b3ca8b76008861e077ef2405ef9da13dde324dc2fec7de` |

The script creates frozen inputs for both tools, then builds two read-only
Rust test binaries once. Each worker combines one planner with the shared
contract, reads both files, verifies exact byte equality against the build
inputs, then runs the matching binary. Each binary runs two author tests and
one independent test of endpoint and single-change coverage for widths 1–32.
The first pair warms each tool. Six measured pairs alternate tool order.

## Measurements

Apple silicon macOS, Git 2.53.0, rustc 1.93.1. Vepo used a dev build with
main `7478b29` applied over the Slot base `7d1e357`. Shared compilation cost
361 ms wall and 590 ms CPU. Timings in milliseconds follow.

| Workflow | Wall per pair, trials 1–6 | Median wall | Median overlap | Total CPU |
| --- | --- | ---: | ---: | ---: |
| Git merge-tree + show | 79.48, 80.70, 91.52, 100.62, 109.31, 85.64 | 88.58 | 74.37 | 684.87 |
| Vepo compose + read | 126.99, 130.38, 103.76, 117.03, 116.78, 91.47 | 116.91 | 101.91 | 838.97 |

Each arm completed 12 measured checks with zero failures or retries. Two
unique compositions passed per arm. The ten repeat checks per arm measure
noise and add no new coverage. Overlap is the intersection of the two
workers' elapsed intervals, including waits. CPU includes the Python driver
and child processes. Setup, compilation and warmup are excluded from the table.

Git was faster here. A control run using the installed Vepo binary reporting
`7d1e357, dirty` measured 88.17 ms median against Git's 84.94 ms. Neither
comparison establishes a general throughput advantage. Both approaches avoid
checkouts. Vepo persisted named compositions, while Git returned tree IDs.
This small replay measures local composition, reading and cached test
execution. It omits author time, model costs and full private checkout runs.

## What happened during development

32 subagents contributed in overlapping waves in one checkout. Work included
two competing implementations each of planning and evidence reconciliation,
a blind acceptance design, independent fixtures, a brute-force oracle,
integration, stress runs and adversarial review. Only the coordinator edited
the Slot. Authors wrote virtual Deltas, including alternatives at identical
paths. Consumers read frozen revisions and built against shared read-only Rust
libraries outside the source tree. Private diagnostics still get fresh writable
build directories. No benchmark result authorized publication.

The local operation log gives the following UTC times on 2026-12-18.
Windows run from the first saved revision to the last. They measure overlap
in editing windows, not continuous CPU utilization or 32 simultaneous workers.

| Component | First author | Second author | Window overlap |
| --- | --- | --- | ---: |
| Planner | 03:42:26.395–03:42:54.175 | 03:42:42.846–03:43:06.781 | 11.329 s |
| Reconciliation | 03:47:55.405–03:48:18.720 | 03:48:04.502–03:48:35.135 | 14.217 s |

Composition `c529b0411966` froze the first runner 5.193 seconds before its
next revision. Composition `0af2e4f60590` preceded the next integration and
adversarial test revisions by 0.877 and 28.942 seconds. Neither author had
to wait for evaluation. The two reconciliation revisions `1b2651233adb` and
`ad474791bae2` each passed four blind tests plus their own. Compose-through-test
intervals overlapped for 1.314 seconds out of 1.425 and 1.314 seconds.
We chose the first because it withholds all contradictions before discarding
drifted observations. Both losing variants informed the design. Only the
alternative planner is needed to replay the demo.

The first integration used raw operation composition. An independent test
showed it restored a change that a descendant had reverted. The same test
passed after switching to queue's pinned composition. Run
`cargo test -p vepo-cli --test experiment` to exercise that case, conflicting
repairs, literal arguments, unusable observations and replay after ref moves.
The planner and reconciliation tests run with
`cargo test -p vepo-cli --bin vepo experiment`.

Two operational costs stood out. An open Slot could not switch Git bases.
We undid the rebase, applied the upstream diff and checked all 16 paths
byte-for-byte against `7478b29`. Also, edit output abbreviated revision IDs.
Authors needed an extra `vepo op log --ref NAME --json -l 1` lookup to share
full IDs. On macOS, running the existing leased capture tests inside a private
check hit nested Seatbelt failures. Running the same script in the Slot avoids
the nested sandbox.

## End-to-end observations

The [demo](EXPERIMENT.md) on local Delta
`bc973bb4f450cf2f0ee63b5b2a219b73a54905f62fe60764ea2b2e94da09071a`
used Git base `e9adedda33fad09bb458611bbfebd062a1641f07` in its temporary
repository. The two replay sources above became the following inputs.

| Candidate | Demo revision | Probe stdout on 3,4 | Regression |
| --- | --- | --- | --- |
| A | `b1a4bb57dde9246cbf947071189d5c0df4f97d2067c2f3185cc8c1358b809bfc` | `[0, 7, 1, 2]\n` | pass |
| B | `460caa0731e02eebcb196a716ac90b083ee718da00edb0bd4f959deb5c99e47f` | `[0, 7, 1, 6]\n` | fail |

Search and replay ran 16 commands in 10.61 seconds wall, 3.43 seconds user
and 2.75 seconds system (`/usr/bin/time -lp`). Recorded command durations
totaled 14.655 seconds. Both rounds skipped the conflicting pair. Replay
rechecked three masks and two observations by design. Fresh Deltas receive
fresh provenance and IDs. The reports record the actual revisions, input
digests and log IDs for each run.

As a separate stress check on the earlier queue-based build, six Deltas
each added a file. A Python check slept 200 ms and passed only with the
first two files present. With eight workers and budget 64, both the named
run and immutable replay found the same 16 passes, 48 failures, 32 removal
edges and 48 repairs. No retries or inconclusive rows occurred. Monotonic
timestamps inside the checks measured peaks of eight and five concurrent
checks, with at least two active for 2.846 and 3.607 seconds. Wall times
were 7.292 and 12.691 seconds under shared load. These observations show
actual concurrency and substantial variability. They do not measure agent
compute or end-to-end time saved over Git.
