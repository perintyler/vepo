# Can prior evidence reduce how many tests we run?

15 December 2026 · First investigation · [Guide](README.md) · [Earlier queue cost study](archive/docs/benchmarks/2026-12-15-queue/README.md)

**An encouraging result worth trying on independent histories.** In a seven-batch Jinja replay, a matching rename kept two dependent edits together. A prior failure helped rank an exact recurring patch. The two signals together cut verifier calls from 51 to 42 and retained 45 changes of 52, compared with 43 for linear bisection. This is a small, deliberately constructed sample. The rename accounts for all of the improvement in changes retained. One repeated edit accounts for all of the savings attributed to history.

## 1. Graph-guided selection

The [source mutations](archive/scripts/queue_cases.py) exercise the real Jinja 3.1.6 test suite. We selected the seven deterministic cases from the earlier queue study, excluding the flake and the toy fixture. In each case we tried the whole batch. On failure we checked the base, bisected prefixes and removed the suspected change before repeating. For the graph version, two patches that remove a common identifier and add a common identifier become one search unit. Each executed tree preserves the original order. After selection we restored the fixture, reconstructed the chosen subset, checked its file manifest and ran the full suite again in a fresh process. There is no landing.

| Batch | Plain | Grouped | Grouped with earlier evidence | First-group control | Verified set with earlier evidence |
|---|---:|---:|---:|---:|---|
| All pass, 4 | 2 | 2 | 2 | 2 | abcd |
| One failure, 4 | 6 | 6 | 6 | 7 | abc |
| One failure, 16 | 8 | 8 | 4 | 9 | abcdefghijklmno |
| Two failures, 8 | 11 | 11 | 12 | 12 | abcdef |
| Incompatible pair, 8 | 7 | 7 | 7 | 8 | abLcdef |
| Split rename, 4 | 10 | 6 | 4 | 6 | PCa |
| Misleading test, 8 | 7 | 7 | 7 | 8 | abcdefg |
| **Verifier calls** | **51** | **47** | **42** | **52** | |
| **Changes retained** | **43** | **45** | **45** | **45** | |

Linux results in execution order. Raw ledgers cover [plain](linux/plain.jsonl), [grouped](linux/graph.jsonl), [earlier evidence](linux/online.jsonl) and [control](linux/control.jsonl). The plain strategy kept only `a` in the split rename. Every other selected set agrees across these methods. The two independent faults show how a plausible lead can waste work. Omitting the familiar patch leaves an additional failure, so we pay for a fruitless check.

These are verifier calls including audits, with some failing early in collection. The harness builds subsets directly from independent patches. It does not run Git, the production queue or rescue. The [previous Git and Vepo benchmark](archive/docs/benchmarks/2026-12-15-queue/tables.md) used different selection machinery. Compare the methods within each study. We have no new head-to-head speed result against Git.

## 2. Predicting interactions before execution

On macOS we examined [222 within-batch pairs](screen.jsonl) including repeated patches across batches. A shared changed identifier flagged 111 pairs, many due to common names like `list`. Requiring both a shared removed name and a shared introduced name flagged just the split rename. Both rules missed the incompatible pair. The two halves of that pair can compile yet disagree about whether a mapping can be copied.

Seven repeated scans per batch took about 42–114 ms at the median per batch, including parsing the original and edited Python sources. These exploratory measurements ran on a busy machine alongside other work. Most pairs were never individually tested, so these are counts of signals rather than precision estimates. Do not treat an absent signal as evidence of compatibility. Next test a producer–consumer relationship using imported names and changes to the values they bind.

## 3. Can earlier failures guide the next decision?

First, [a macOS retrospective](history.jsonl) used failures on individual patches in the original benchmark's other batches. This yielded 40 calls. The same data contains evidence from later batches, so this is an optimistic retrospective. The macOS [plain](plain.jsonl) and [grouped](graph.jsonl) counts and sets match Linux.

For a stricter test the Linux strategy starts with no history. After each batch, it learns a ranking hint where a failed set became passing after one omission. The key hashes the path, original file and replacement. Only earlier batches in that same run supply hints. A recognized singleton gets a fresh omission test before bisection. If it fails, search resumes. The control tries the first group when it is a singleton, regardless of history. All costs are charged. The prior does not permit skipping verification.

This saved 5 of 47 calls with grouping, or 10.6%. The only reused signal was the exact same `X` edit. The test command, suite and project were fixed. A failing combination can implicate an innocent patch, as the incompatible-pair case illustrates. Measure how often such edits really recur and the cost of bad hints across multiple projects and orders. Compare against a simple text-based matcher and actual Git and queue runs before considering any default.

The [offline audit](audit.py) independently checks each recorded subset against the fixture rules and verifies final audit results.

## Reproduce

Run from a copy of this directory, since each script rewrites its own ledgers. Use Python 3.11 or 3.13, install the [pinned requirements](archive/docs/benchmarks/2026-12-15-queue/requirements.txt) in a disposable environment and extract the Jinja 3.1.6 source distribution using the earlier study's SHA-256 instructions. Use normal Python mode with assertions enabled.

```sh
python -B study.py /path/to/jinja2-3.1.6
python -B linux/online.py /path/to/jinja2-3.1.6
```

The [macOS script](study.py) uses Python 3.13.12 for this run. The [Linux script](linux/online.py) ran with Python 3.11.2 on Debian 12. Each strategy ran once. The two rounds across platforms cover 49 selections and 330 verifier invocations. Strategies ran concurrently, so draw no wall-time inference. These results provide a first test of the ideas. They do not measure the cost of the production observation store.

