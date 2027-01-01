# Which parts of an independent read can be shared?

2026-12-19T08:00:55Z

Four distinct Vepo revisions requiring the same Git files performed **20 fresh object acquisitions and 5 full integrity computations**. The existing within-input optimization used 20 and 20. Equal inputs still had to be identified. The replacement processed 349 payload bytes through the Git hash, 1,047 bytes on the current side of exact comparisons, and copied 349 bytes into witnesses. Disjoint inputs paid 1,396 bytes of extra copies and saved no hashes. This is an operation-count result with a negative control. There is no established speedup or reduction in total resources.

## Experiment identity

| Role | Immutable revision |
|---|---|
| Git base | d6036f206787580a4b0f6d8548b43e1579589ecf |
| Source control | 576b0422202e751e05e6706fedef85f3e2cd4a0bf59c0fbbbfffbd72b1d4dc4a |
| First candidate | fa78ba3d39aa92cf7e17a24c208586dde6a9760e145040fe153a7ca6fa394b50 |
| Amended candidate | 4817878f8f63032005945591c2b874c0fe9d471fb8821b6ac4e63289b1ec678f |

The evidence.sha manifest of plans, sources, challenger artifacts and run receipts has SHA-256 dbdbc4c39c6f7d352b4e09702d9f76633f97815d8c79bf1337130066cf740c59. The ordered fixtures in crates/vepo-project/src/syntax/tests/object_replay.rs and crates/vepo-direct/src/source/objects.rs use no random seed. Git constructs commits and Vepo generates IDs in a temporary repository. Compare provenance and errors within the same replay. Temporary root names, timestamps and IDs can vary across processes.

## Boundary and proof

Consider a fixed build, one ordered syntax request and a coupled sequence of responses at gix find_object. Bind every target through the same Delta, conflict, guarded draft, repository marker, namespace, projection and document paths. The previous optimization already retained an authenticated root and bounded descendant trees inside one target. The new reader asks gix for exactly the object that control would next acquire. Acquisition errors return directly. On success, probe by complete expected ID. Only an identical actual kind, length and exact decoded payload to a prior verified success can skip verification. The ID includes the hash type. A mismatch takes the original calculation. Return the current object. Never use the retained payload as a projected file. Admit only successful checks into a non-evicting pool up to 256 entries and 4 MiB of copied payload per multi-target request. Failed acquisitions and denials create no witness. No admission crosses a request. Submodule traversal uses the original reader.

Induct on ordered acquisitions. Equal prior observations imply the same next requested ID and traversal state. A coupled error has the same mapping. A hit proves the original deterministic verification accepts the current typed bytes. A miss runs that verifier directly. Subsequent tree traversal, mode extraction and source projection therefore see the same object or error. Input order, whole-target unavailability, metadata, grammar, diagnostic order and parser scheduling rules follow the same code. Assume trustworthy process memory, a fixed verifier, available resources and equal external observations. This proof does not force two wall-clock races to receive the same responses or guarantee atomic filesystem snapshots.

Let A be the number of reads reached by the control. Exact trace preservation requires A acquisitions. Even for outcome-only equivalence on a clean path with independently fallible essential reads, skipping one cannot distinguish success from an otherwise identical history where only that read fails. A batch publication lock alone gives no read-availability guarantee. Stronger snapshots would change this premise.

For an initially unknown deterministic binary verifier over complete expected ID, kind and bytes, each distinct required tuple needs a query if its verdict can independently change the requested observation. Otherwise two oracles differing there yield indistinguishable query transcripts. With unrestricted memoization that many queries suffice. For the implemented positive-only policy the exact count before saturation is P + F + E, with P distinct accepted tuples, F rejected occurrences and E repeated accepted occurrences lacking a retained exact witness. Acquisitions returning no bytes are outside this count. This is an oracle argument, with no hardness claim for a concrete digest algorithm. Absent stronger trusted equality evidence, equality on equal independent buffers also requires inspecting every position in a byte-probe model. Reducing calls can leave linear validation work untouched.

## Controls and results

For each fixture we serialized fresh singleton session outcomes in order and compared the complete report against ordinary batch run, a fresh batch session, instrumented within-input-only binding and the new binding. The within-input arm disables witnesses in the same binary. The separate singleton arm measures parser calls. Git counters below are actual reader operations for the two instrumented batch arms. No column counts disk reads, decompression, CAS or Delta work, compiler checks, or useful edits.

| Case | Targets / path occurrences | Singleton / batch parses | Attempts both | Within / shared hashes | Payload / hashed / equality / copied bytes |
|---|---:|---:|---:|---:|---:|
| Four changed pins and different leaves | 4 / 8 | 8 / 8 | 20 | 20 / 20 | 1396 / 1396 / 0 / 1396 |
| Four overlays on one pin | 4 / 8 | 8 / 2 | 20 | 20 / 5 | 1396 / 349 / 1047 / 349 |
| Duplicate path and missing ID | 5 / 15 | 8 / 4 | 16 | 16 / 4 | 1356 / 339 / 1017 / 339 |
| Same bytes in Python and Rust paths plus overlay | 5 / 15 | 12 / 5 | 20 | 20 / 4 | 1396 / 339 / 1057 / 339 |
| Late missing path | 5 / 15 | 0 / 0 | 16 | 16 / 4 | 1356 / 339 / 1017 / 339 |
| Early missing path | 5 / 10 | 0 / 0 | 8 | 8 / 2 | 924 / 231 / 231 / 231 |

In this table every attempt returned bytes. Shared probes equal acquisitions. The overlap case incurred 15 full equality calls. Equality counts one operand and measures bytes offered, with short-circuiting possible. Map admission also uses a second entry lookup when eligible. Header, allocation and metadata costs are excluded. Parser counts matched between batch arms. No full verification check was avoided. The historical 184 to 84 counted different acquisitions in another workload. Projecting 704 to 22 requests at constant parser calls answered another question.

A warm loose blob was removed, substituted and restored. The observed clean, missing, integrity failure and clean outcomes matched fresh binding, with 16 attempts, 15 returned objects and 5 hashes. Removing and restoring a namespace descendant produced 13 attempts, 12 acquisitions and 12 versus 4 hashes, including the error at the correct directory. Parser failure, changed grammar, order, modes, unavailable targets and earlier commits after target movement are covered by the syntax tests. The study did not run arbitrary compiler tools, change verifier code mid-request, or enumerate packed storage races.

## Challenges, failed attempts and verification

One independent Sol challenger matched 29,880 synthetic comparisons across 5,976 fault schedules and five budgets. Skipping an acquisition hid a missing root. ID-only reuse exchanged an integrity denial for a later directory error. The model uses per-leaf failure handling and FIFO eviction, so it independently challenges the sharing rule while the Rust replay establishes actual whole-target behavior. Two equal corruptions exposed 7 positive-only queries for 6 distinct tuples. A second Sol reviewer found a 32-bit cumulative counter overflow and predicted the namespace count. The amendment saturates cumulative counters at u64::MAX and tests the boundaries.

The initial remote offline build lacked a dependency. A private lock-verified cache fixed that. Both the initial Rust 1.100.1 compatibility run and local Rust 1.93.1 filtered vepo check of the first candidate failed when the fixture attempted to overwrite a copied read-only Git object. The amended fixture writes the substituted bytes into a new writable file. The amended compatibility run verified 110 source and manifest hashes, then passed 14 syntax and 3 object-reader unit tests, 317 filtered out. Rust 1.100.1, Cargo 1.100.1 and Git 2.54.0 on macOS. Remote scratch removal was verified. The initial local configured check passed formatting and Clippy and ran exactly two replay tests with one failure. At seal, the amended local configured gate was pending shared host availability. No full-workspace or CI pass is claimed. This caveat is separate from the successful compatibility tests. Local CLI and MCP were clean 2bb27f6 at launch.

## Replay

In an authorized independent Slot using the amended revision, run the following. The first command targets the exact saved revision. The cargo commands require those same bytes on disk.

    vepo check 4817878f8f63032005945591c2b874c0fe9d471fb8821b6ac4e63289b1ec678f
    cargo test --locked --offline --lib -p vepo-project syntax:: -- --nocapture
    cargo test --locked --offline --lib -p vepo-direct source::objects -- --nocapture

For the model in the experiment directory run python3.13 -B challenge.py. Verify the evidence using shasum -a 256 -c evidence.sha.

## Prior work and next question

[Wong et al., §3.2](https://www.cs.cmu.edu/~chupanw/papers/oopsla18.pdf) discuss the boundary between shared variational execution and external operations. [Riker](https://www.usenix.org/conference/atc22/presentation/curtsinger) models and rechecks dependencies when incrementally replaying builds. This implementation is a narrower synthesis. It preserves repeated fallible observations and reuses a pure calculation only after equality of independently acquired typed inputs. No claim of general originality. The FIFO challenger lost every hit at four entries on a repeated five-object scan. How much reuse can a capacity estimate at revision boundaries actually certify under ordered internal requests?
