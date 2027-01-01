# Reusing work during Vepo development

From the repository root run `python3 research/shared-feedback/audit.py` to recount the recorded session misses. The trace holds file digests and hashes of canonical reports, without source buffers. With the original saved Delta store, pass the absolute path of a Vepo executable as an argument to regenerate all 32 reports independently. The pins identify local objects. A Git checkout alone cannot recover them. For fresh independent fixtures on any checkout run

```sh
cargo test --locked -p vepo-project --lib -- syntax:: compute:: vfs_engine::
cargo test --locked -p vepo-cli --test syntax_stream --test compute_events
```

On a disposable Linux host with unprivileged FUSE, Bubblewrap and the fixture tools described in [the virtual execution guide](../../docs/SHARED_COMPUTATION.md), also run

```sh
cargo build --locked --bin vepo
cargo test --locked -p vepo-project --lib -- compute:: syntax:: vfs_engine:: pnpm::deps:: --include-ignored
python3 -IB examples/integration/motion.py "$PWD/target/debug/vepo" --virtual
VEPO_PNPM_TOOLS="$TOOLS" python3 -IB scripts/virtual-pnpm/check.py "$PWD/target/debug/vepo"
```

## Observations from the live validation queue

A single reader checked each incoming pinned edit and returned a report to the submitting task. Authors overlapped. For example the CLI, observer, pool and integration test authors worked on independent forks of the first candidate. The reader processed their submissions serially. The later Linux replay used two execution lanes. Neither experiment used 32 simultaneous authors.

The control and initial edits used five separate processes. Each subsequent wave used a newly built, privately selected runner in one persistent process, with an empty cache at each switch. We counted one parser call per distinct grammar and source within a request for the fresh baseline, accounting for existing within-request sharing. We compared complete reports, including errors, against fresh processes built from main. The stream counts calls at the parser boundary. Input acquisition, reading and checking actual bytes still happen on every request.

| Reader | Requests | Fresh parses | Served parses | Author tasks retained | Author parses served / fresh |
| --- | ---: | ---: | ---: | ---: | ---: |
| One-shot | 5 | 7 | 7 | 2 | 3 / 3 |
| G1 | 13 | 28 | 20 | 8 | 18 / 26 |
| G2 | 7 | 32 | 14 | 3 | 5 / 12 |
| Third | 7 | 42 | 18 | 4 | 10 / 16 |

The 27 streamed requests avoided 50 of 102 parses and 24 process launches in the serving path. Author work after the first switch accounted for 21 avoided parses across 15 retained tasks. The other 29 came from five compositions, including a final check of 14 files with no new parse. The losing single-target prototype used two parses. All 14 G2 and third-wave requests created zero pools, saving one fresh pool per request compared with G1.

* G1 combined the CLI and exact-byte cache. The raw binding repair returned a new syntax issue in 287 ms and a clean result for a subsequent pin in 189 ms from queue submission. Only the changed file needed another parse. These are individual feedback observations, including polling delay.
* G2 added inline execution and a lazy two-thread pool for parallel misses. It checked removal of per-edge log cloning, the observer failure test and wire format repairs.
* The third runner checked package indexing, first-read deduplication, isolation tests and the pnpm fixture. The first package revision parsed cleanly but failed to compile a test using the old API. The corrected pin needed one parse for five files. Syntax is advisory.
* The exact-byte cache and a separate digest-only prototype both made six calls for 23 fresh inputs in a controlled replay. On 264 variants the 256-entry exact cache reparsed the oldest input once. The larger fingerprint-only cache avoided that miss but discarded the byte equality check. The selected implementation retains up to 16 MiB of source plus metadata. Single-input inline execution alone still allocated a pool on every parallel request.
* A shared tool mount could publish an action before its final worker and retirement checks. Anonymous file bindings failed in the guest or copied the executable at each launch. Private mounts remain. A shared immutable package directory index avoids rebuilding paths per action. Each view still checks collisions and owns its writable state. Eight synchronized readers of a package range caused one verified read in the instrumented test.

The unit of attribution is a retained task, including its repairs. Some authors handled multiple tasks. Streamed author work plus composition used 50 parses for 15 tasks (3.33 per task versus 6.67 fresh). Adding the discarded single-target alternative gives 52. The oracle also spent 102 fresh parses on those same requests. That makes 154 including verification versus 204 with two fresh passes. This excludes additional adversarial probes, builds, model inference and full test suites. The development run built ten candidate combinations including competing designs and a failed combination. Counting validation calls does not establish a net wall-time, CPU or memory improvement. The queue records epoch seconds for validation and feedback and epoch nanoseconds for submission. Polling cadence changed between the initial and persistent readers.

## Linux controls

On an isolated arm64 Debian guest we transferred selected Rust files from 32 saved pins, checked bytes and modes after recreating guest Deltas and kept a host-to-guest map. The sample included controls, intermediate edits, compositions and oracle fixtures. The shipped executor and candidate each performed 64 uncached actions. The first action copied syntax.rs to an executable artifact and the second compared it to the source. All eight distinct artifacts matched the clean input bytes and expected paths and modes across both runs. The first candidate step arrived at 59 ms. The unseen edit 029ede7d arrived at 602 ms and its dependent at 1178 ms. No physical compute job directories or residual mounts were observed. The batch still waits for a level to finish before running dependents. JSONL duplicates output in its final aggregate and slow readers can block workers.

The guest was mutable. No frozen host ID was asserted for the replay. Historical offline audits reproduced the two prior 120-cell matrices, including the corrected second-pass CPU accounting. They showed that first-lane feedback excluded the changed revision in all 20 multi-revision partial-edit cells. The current correctness run cannot be compared to those cloud timings. Equivalent-hardware profiling, native macOS virtual jobs and a production repository trial remain open.

## Provenance

Base cbf4767e8b8402f18a547b2fde29ab2224f0f315, tree 98f151866b767c31555e1badc920777572c2f853. Private macOS executables were built with the locked dependencies. The first four one-shot checks used the installed 6a67586 dirty executable while the main build completed. The fifth and fresh oracle used main. The installed MCP server exposed version 0.1.0 and 33 tools on two pages. It was left unchanged.

| Reader | Saved Delta | Executable SHA-256 |
| --- | --- | --- |
| g0-main | c59064962b93e7c0836087706f1f21f97a6b743bf2550423b8d138c782303c64 | 70cb35c69bfd8b47c9f8cfb884637a9612af3a0adbfe602ec3e3d4bd46b0c9c7 |
| g1 | cbea24cde26a8731b34af176ea2bf2a8e20f947ddad8af0014aec2ca990f259b | 8bbf90e477297bea540080dea7f56c1e58deeb0cd0029ebda4763d4e3067ae2a |
| g2 | 151a513829fa07070da200903bc32f4a90ae28b0cfdae99e1c9a7625f727142a | 67662b04d9cc1fef16e1939eda4c05121f0b19b040e2e29d6faeb17e0ba3613e |
| third | 2a7baf3b73cf72366061b2f9251cf34422b59b6e50b9b08c9f1e56cb2fb550d7 | 28f0c306f72abe5c533a6e20df48a945c6d54f88cc3e72c0f9bcf1a8c65088c0 |
| release | b17f979368c21e96fc67eb9baae5585b93d51072d2ca953253a459bb5ad99d87 | e2736a7bebc61abace72a6a3352ccb4cc484ce36aaafa39c5b42e4dad84e7c26 |
