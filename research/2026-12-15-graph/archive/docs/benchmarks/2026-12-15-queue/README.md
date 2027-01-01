# Does queue rescue lower the cost of selecting a passing batch?

15 December 2026 · Dedicated Linux VM · Three rounds per batch

**Keep the current queue as the default. The bounded rescue search is useful as an optional suggestion when a failed solo check might be half of a dependent change.** In this sample, paying for that search on every failed batch recovered two additional changes at the cost of 17 additional suite invocations and about 51 more seconds per round. No production behavior changed.

## Results

The following totals cover the seven deterministic Jinja batches in one round, with 52 input changes across the batches. Each method started with the same ordered changes. Count every verification attempt, including the final audit. Elapsed time is the median of three round totals, so adding per-batch medians can give a slightly different number.

| Strategy | Tests, median (range) | Seconds, median (range) | Verified changes retained |
|---|---:|---:|---:|
| Current queue | 70 (70–70) | 100.58 (100.47–100.76) | 43 |
| Queue + rescue | 87 (87–87) | 151.43 (151.32–151.81) | 45 |
| Git bisect | 52 (52–52) | 145.33 (144.86–145.42) | 43 |
| Git drop | 55 (55–55) | 170.09 (168.62–170.68) | 45 |

- **Same selected sets.** The current queue and Git bisect selected identical changes on all seven batches. The queue finished 30.8% sooner using 34.6% more test executions. Solo checks ran in parallel on eight vCPUs.
- **Same number retained.** Rescue finished 11.0% sooner than Git drop using 58.2% more executions. The methods chose different valid sides of one incompatible pair. Rescue also took 4.2% longer than Git bisect using 67.3% more tests, though it kept the split rename that bisect discarded.
- **Relative to the current queue.** Rescue took 50.6% longer and used 24.3% more tests. The algorithm starts by running the complete queue. It can tie its execution count on a clean batch. A failed batch adds at least the replay. Any reduction in total work would have to come from avoiding later retries or human intervention, outside this measurement.

### Where the answer changes

**The split rename** is the strongest reason to offer rescue. Neither half worked independently. On the four-change batch, the current queue kept only `a` in 6 tests. Rescue kept `PCa` in 10. Git bisect kept `a` in 11. Git drop also found `PCa` in 4. Git drop tried the bad change second. Different ordering can move that cost considerably. The failure demonstrates the risk of filtering by solo success and the limits of bisection across a history with non-monotonic outcomes.

**Two independent failures** produced the biggest rescue loss to the current queue. It already had all six good changes. Rescue spent a further 9 tests replaying the failed batch and testing every one-change omission. The result stayed unchanged. Git drop also exhausted single removals before falling back to bisection. Both the queue and Git bisect used 11 tests, with median times of 14.78 and 35.00 seconds respectively.

**One bad change among 16** favored Git bisect on execution count, 8 versus 19 for the queue and 20 for rescue. The queue still finished fastest at 20.56 seconds. The misleading failure had the same pattern. Git drop took 6 checks to the queue’s 11 but the queue finished in 14.94 seconds to drop’s 19.28. The failed test named the filter suite while the actual edit was in the defaults module.

**Incompatible pair.** All methods kept seven changes, choosing either L or R. Git drop resolved it in 5 checks. Rescue used 15. A failing combination does not establish which side ought to be removed. A choice with the same count may have different value to the author.

**Flaky case.** All strategies retained all four changes across 12 decisions. The 72 executions included 16 injected failures. Each method paid for three runs to decide and three to audit. No decision depended on a single failure.

**Six-change fixture.** The current queue kept AB after 9 executions. Rescue selected PCAB in 27, including 16 subset attempts. Git bisect found PCAB in 10 and Git drop in 16. These are different cost profiles from the Jinja dependency case because a different prefix of the ordered history can pass.

**All 108 independent audits passed.** Across all nine batches and three rounds, the measured decisions used 1,050 executions, including 132 for auditing. The current queue used 255, rescue 360, Git bisect 204 and Git drop 231. The [machine record](load.json) marked the run quiet. Separately, an eight-decision pilot spent 9, 27, 10 and 16 tests on the fixture respectively and two tests per method on a clean batch. The earlier fixture calibration ran five suite invocations while the machine was still busy with compilation and exposed a collection error for the incompatible pair. Calibration and pilot results are excluded from the three measured rounds.

## What would change the decision?

The observed benefit is discovering additional passing combinations. The current bounded search uses input order and cardinality. It never tries to infer a dependency from the graph, so this experiment cannot rule out a cheaper graph-guided algorithm.

The next experiment should rank a small number of groups before running every solo check. Compare the same policy with dependency hints enabled and disabled, plus a Git baseline that can use the same hints. Hold total execution budget fixed. Rotate the location of the culprit, include histories with and without dependencies, and measure real incoming queues in shadow mode. Track additional verified work, incorrect selections, total test attempts, CPU time and tail latency through any subsequent retries. Keep the authoritative queue unchanged until the alternative has no failed audits and repeatedly recovers at least as much good work within a lower execution budget or demonstrates a measured end-to-end saving that warrants the extra cost.

The fixed-order cases here test mechanisms. They cannot establish the prevalence of dependent changes, the success of an automatic flake detector or a universal Git speed advantage. The same suite can fail during collection or run all 909 tests, so invocation count and CPU consumption are separate measures.

## How to read the results

[Per-batch medians, ranges and selected sets](tables.md) · [Raw verifier invocations](runs.jsonl) · [Machine load and lock](load.json) · [Environment](requirements.txt)

The unit is one batch starting from prepared independent changes. No production refs moved. A “selection” is the set the strategy would recommend. The unchanged queue ran with `--json --strict` and never received `--land`. A partial selection still results in a strict refusal. Rescue can propose a different set but cannot change that decision. The harness checked that the underlying queue answers agreed across methods, that the source refs were unchanged, and that the input files matched their original hashes.

The first metric counts **every invocation of the test suite**, including parallel checks, import failures, deliberate flake retries, speculative checks, confirmations and the separate final audit. A failure during import costs one invocation even when it fails much faster than a green test suite. The external command writes one ledger line per suite attempt. The first failure it reports is diagnostic context only. No search sees the expected solution.

The timer starts when the candidate branch or queue is assembled from existing Git commits or Delta IDs. It stops after the independent audit. The tables also show selection time alone. Creating the input commits, Deltas, clean Git clone, downloading dependencies and building Vepo were outside the timer. Each Git strategy used a single ordinary checkout in a fresh temporary clone. Each batch had its own Slot pool. The starting strategy rotated over three rounds, so first-use costs are not perfectly balanced. Solo verifications inside the queue may run concurrently. The Git searches are sequential. There was no concurrency between strategies.

Each verifier fingerprints the source, tests and configuration before and after execution. A selection must have a passing observation. The audit reconstructs the selected files from the pristine base and original patches in a new directory and runs the complete suite independently. A failed audit disqualifies the answer. A lost change in the tables means another method found a verified strict superset in the same trial. Different valid resolutions of an incompatible pair do not count against one another. Only the six-change fixture has a separate exhaustive reference from the research probe. No exhaustive enumeration is charged to or used by a decision strategy.

## Strategies

- **Current queue** uses the unmodified Vepo CLI. The queue tries the batch, checks individual changes on failure and verifies compatible survivors. It can lose changes which require each other.
- **Queue + rescue** runs the same queue first. The failed batch is replayed with `vepo verify` because the queue report omits its exit status. Search omissions in the original input order, one omission at a time, then pairs and so on. Visit only larger sets than the queue selected and stop after 21 alternatives. The first passing proposal gets another production verification before the independent audit. All these calls use frozen IDs. Unlike an adaptive scheduler, this proposal search has no dependency hints.
- **Git bisect** builds a linear branch in the given order, tests it, and verifies the base if the branch fails. Run `git bisect run`, remove the first bad commit found, reassemble the remaining changes and repeat until the result passes. A dependency can make the pass/fail sequence non-monotonic.
- **Git drop** tries deleting each single change from the original failed branch, stopping at the first pass. If no single deletion suffices, it uses the bisect strategy without paying for a second initial test. Both Git approaches use `git merge-tree --write-tree` and `git commit-tree` to assemble the linear history from independent commits. The original branch and refs outside each temporary clone stay untouched.

## Inputs

The workloads use the Jinja 3.1.6 source distribution and its 909 tests, plus a small separate fixture. These are controlled mutations of a real library. They do not estimate how often each kind of batch occurs. Every strategy receives the same files and the same Python verifier. Lowercase letters are independent, behavior-preserving container and local-variable refactors on separate files. [The case definitions](../../../scripts/queue_cases.py) give the exact changes and order.

| Label | Deliberate change |
|---|---|
| X, Y | Regress the uppercase filter or the odd-number predicate |
| L, R | Freeze the default namespace or use a generic shallow copy. Each passes individually. Copying the frozen mapping fails. |
| P, C | Rename the table of built-in tests and update its importer separately. Neither half imports alone. |
| M | Change the default truncation tolerance. The failure appears in the filter tests while the edit is in the defaults module. |
| PCXYAB | Separate six-change Python fixture with a split rename, two independent constant regressions and two unrelated edits |

**Flaky case.** A 910th test fails on a deterministic one-in-five schedule with a different phase each round. Every strategy uses the same two-out-of-three decision rule for this known flaky batch, including the independent audit. The result measures the cost of that policy. It does not measure automatic flake discovery or establish safety against correlated failures.

## Reproduce

The pinned source was Vepo `5510c5ea782a7e50f9a5f5a27a6948520fa50c50`. The VM used Debian 12 on ext4, an eight-vCPU N2 machine with 32 GiB RAM, Python 3.11.2, Git 2.39.5 and Rust 1.100.1. The release build used the locked dependency set from an archive without Git metadata. Only the benchmark scripts and report are needed in addition to the pinned Vepo source. The Python dependency versions are listed in [requirements.txt](requirements.txt).

Run from the repository root on an idle Linux machine. Use a fresh output directory. The benchmark uses `bench_guard` and the renderer refuses noisy or incomplete results. The CLI and all temporary Git commands operate inside disposable repositories.

```sh
cargo build --locked --release --bin vepo
export PATH="$PWD/target/release:$PATH"
work=$(mktemp -d)
python3 -m venv "$work/env"
py="$work/env/bin/python"
"$py" -m pip install -r docs/benchmarks/2026-12-15-queue/requirements.txt
"$py" -m pip download --no-deps --no-binary=:all: --dest "$work" Jinja2==3.1.6
(cd "$work" && echo '0137fb05990d35f1275a587e9aee6d56da821fc83491a0fb838183be43f66d6d  jinja2-3.1.6.tar.gz' | sha256sum --check)
tar xzf "$work/jinja2-3.1.6.tar.gz" -C "$work"
"$py" -B scripts/test_queue_bench.py
"$py" -B scripts/queue_bench.py --source "$work/jinja2-3.1.6" --out "$work/result" \
  --cases dependency4 indirect8 pair8 two8 single4 single16 clean4 flake4 fixture6 --rounds 3
"$py" -B scripts/queue_report.py "$work/result"
```

