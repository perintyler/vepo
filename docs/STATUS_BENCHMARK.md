# Measuring saved Delta status

Use **full status** to test ancestry, saved changes that already match HEAD, conflict warnings and Slot reporting. Use **summary** to measure the cost of listing saved revisions and counts. Summary skips ancestry, content comparison, pairwise warnings, Slot queries and mounts. Its benchmark reports `pairs: null`. A skipped check provides no evidence that a change is safe to combine.

## Reproduce the fixtures

Run from the repository root on an idle Linux or macOS host with Git, Python 3.9+ and Rust. Keep results outside the checkout. Each [fixture](../scripts/status_bench.py) creates a temporary repository, runs one warmup and times 20 separate CLI invocations including JSON output. Setup and validation are outside the timer.

```sh
set -eu
out=$(mktemp -d)
echo "$out"
cargo build --locked --release -p vepo-cli --bin vepo
v="${CARGO_TARGET_DIR:-target}/release/vepo"
"$v" --version
bench() { python3 scripts/status_bench.py --vepo "$v" --rounds 20 "$@"; }
bench --count 1000 > "$out/current.json"
bench --count 1000 --behind > "$out/behind.json"
bench --count 64 --shared > "$out/shared.json"
bench --count 1000 --summary > "$out/summary.json"
```

For a controlled **full** comparison, set `before` to a second clean release binary's absolute path. The [matrix](../scripts/status_matrix.py) uses one history, checks the expected revisions and conflict keys, requires byte-identical stdout and rotates execution order.

```sh
python3 scripts/status_matrix.py --reference "$before" --candidate "$v" \
  --bases 2 --depth 4 --fanout 32 --edits 6 --aliases 2 --peers 4 \
  --rounds 20 > "$out/matrix.json"
```

Vary one dimension at a time. Use `--fanout` for competing branches per base, `--depth` for shared history and `--edits` for changed declarations. `--aliases` repeats a revision under another name. `--peers` adds branches that change separate files after inheriting a common edit. Repeat `--candidate` for more builds and use a multiple of the binary count for rounds. Keep the raw samples, binary hashes, host load and phase timings where available.

To isolate ancestry cost, spread three competing changes per base over 48 consecutive commits. The fixture has 192 refs including the 48 shared parents, with 144 expected warning pairs. The linear walk in status stops at the first merge, so this case measures recent single-parent history.

```sh
python3 scripts/status_matrix.py --reference "$before" --candidate "$v" \
  --bases 48 --fanout 3 --aliases 0 --peers 0 --edits 1 --depth 1 \
  --rounds 20 > "$out/ancestry.json"
```

## Exploratory full status measurements

The table shows p95 wall time in milliseconds, the 19th smallest of 20 samples. Both platforms used clean builds of [5bcc180](https://github.com/perintyler/vepo/commit/5bcc1807a3caac2a057641094e6c393a242326ff) and [9929591](https://github.com/perintyler/vepo/commit/9929591fd6a458e8c1f38cc30422aeda6a8c8bcb). To reproduce these workloads use the first three cases with the [9929591 harness](https://github.com/perintyler/vepo/blob/9929591fd6a458e8c1f38cc30422aeda6a8c8bcb/scripts/status_bench.py) for both binaries.

| One edit per Delta | macOS 5bcc180 | macOS 9929591 | Linux 5bcc180 | Linux 9929591 |
|---|---:|---:|---:|---:|
| 1,000 distinct paths at HEAD | 33.50 | 35.02 | 77.03 | 74.38 |
| 1,000 distinct paths one empty commit behind | 99.20 | 99.34 | 165.37 | 158.18 |
| 64 edits to one path, 2,016 warnings | 51.65 | 30.92 | 182.95 | 45.89 |

Hosts were RentAMac macOS 27.0 arm64 (12 logical CPUs, Git 2.54.0) and Google Cloud Linux 6.12 x86-64 (4 vCPUs, Git 2.47.3). These independent runs predate summary and the interleaved matrix. The shared-path case improved on both hosts. The other macOS p95 values rose slightly. These short synthetic runs have no live Slots or concurrent writers and cannot establish production latency or agent throughput.
