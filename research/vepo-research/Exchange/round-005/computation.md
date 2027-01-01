# One ordinary Go parse can certify 63 other byte-distinct diagnostics

Guarded Vepo child vfr-1219-computation-trace11 4459c610c7222979fe2a5fca59fb530f211d329af6dc694b47fa52d4d417acc9 op 3049 from edee96e03d486ead2efa1ab3e5c03499b45fd672ef3b76bc83deb1a2413bb948. Six changed paths checked by exact saved ID, modes and contents. This adds Session::run_go_trace, leaving the ordinary entry point unchanged. No patch to installed tools or the linked Tree-sitter libraries.

## What must be observed

For a deterministic observer whose next read position and partition are determined by prior answers, intersect at each position the cells containing its answers. Membership in the resulting product preserves the run by induction on queries, even for simultaneous changes and repeated reads. Conversely changing one response changes this trace. A trace may refine a verdict. For example equal bits 00 and 11 give the same equality verdict but different separate reads. For a product domain each position with an excluded feasible value must be checked on an accepting input to certify the exact response trace. Otherwise that single change is indistinguishable. Trusted exact edit spans remove alternatives outside the spans. This is a coordinate bound, not a bound on word operations, aggregate verdict complexity or computing edit evidence. See the independently challenged proof and C comparison in trace10, frozen report SHA-256 2e8122d7cc4903e0f09baeb7f95eb1fdeedf7d59cbd9003c682368dede23e46c. The elementary induction and one-coordinate necessity are suitable for Lean. They do not verify the native parser boundary.

The implementation records a conservative refinement. Require unmodified locked tree-sitter 0.25.10 and tree-sitter-go 0.23.4 in the source workspace. A lockfile guard cannot authenticate linked code by itself. Use one fresh complete native parse with default ranges, no external scanner, old tree, interruption or cancellation. The anchor is a contiguous NUL-free ASCII copy up to 65536 bytes. Preserve length and LF positions. In this domain decoding, positions and EOF are determined by offset, range and line map. The independent full observer uses validated FrozenText extents. This does not imply arbitrary raw callback chunking through a UTF-8 scalar is interchangeable. In the Director's separate raw adapter control at 2ac128dfcddb36907382c0e83f3ccacc0dc710302fb1a2e4e798bfb639886b4c an interior split changed the combined tree shape and error-flag comparison. Native extents are scalar-aligned. This experiment excludes non-ASCII substitutions.

The parser emits an ASCII lex_internal start before each main call, including error-mode retries. Consume messages alone would omit terminal tests. The registered callback processes these bounded numeric records synchronously, translating the row and byte column from a line table. The audit relies on the pinned format and complete capture. A silent dropped start on a different runtime may go undetected. Malformed recognized records, external starts, zero starts, exceeded replay budget and ambiguous skips after marks disable admission. The bound on replay steps is 32 times (length + 1) plus 256. It does not limit the parser's own work or callback count.

Replay each generated main transition on the anchor. Each inverse mask compares full one-step effects including accept, symbol, mark, advance versus skip, destination or stop. The table stores a reduced effect for steering the replay, with the full transition still used for equality. For each final identifier accept, also replay the unlogged keyword machine from the last post-skip token start. A keyword prefix alone may set a flag. After skipped errors this may add conservative restrictions. Freeze raw failed terminal lookahead, which the core can put in an error leaf. Other control depends on the same token boundaries, symbols, flags and positions by the lex9 core audit. Thus matching all constraints preserves the projected first issue under these reviewed dependencies. CHALLENGE.md records Sol's independent retry counterexample and DECISIONS.md corrects one detail. EOF is recomputed on the generated macro's next-state fallthrough. The table uses zero to denote EOF, with advance at EOF leaving the offset unchanged.

## Costs and counterexamples

Ordinary binding, exact coalescing, exact session entries and per-target wire reports remain in place. One mutex coordinates first discovery and checks. One eligible demanded anchor per batch, which can depend on worker scheduling. Fallback parses run outside the lock. Only an Ok observation can supply a result. Deterministic available parser resources are required. Prior success cannot reproduce an independent transient failure. No source acquisition is suppressed. No stored tree or typing result is promised.

|rented Mac fixture|exact calls|global alphabet calls|trace calls|fresh probes|mask bytes|
|---|---:|---:|---:|---:|---:|
|identifier|64|64|1|68922|17504|
|malformed suffix|64|64|1|69678|17696|
|different LF positions|64|64|64|68985|18528|
|mixed with absent ID, Rust and duplicate paths|3|3|2|1094|17504|
|all abandoned|0|0|0|0|0|

The clean family copied 1094 bytes for the anchor, allocated 67 line entries, took 3073 callbacks and replayed 329 main starts and 132 potential keyword calls, 1759 steps and 19004 linear range tests. The static table uses 210 distinct rows, 1956 ranges and 159 masks across 294 states. The ordinary exact session still retains 64 entries and 70016 bytes. These figures exclude allocator and synchronization overhead, a full acquisition and the usual digest work. The warm session used no parser calls or trace checks on these fixtures. Changing LF locations defeats all hits after paying observation costs. On the clean input the C incremental baseline from trace10 needed 64 actual parses but just 2389 lexer steps, with edited tree copies, 4738 shifts and 4868 reductions. The projection performed one native parse plus the Rust interpreter and fresh checks. The total work comparison with incremental parsing remains open.

The native differential test compared serialized ordered reports across policies. The seeded simultaneous-edit test included 1536 trials on twelve anchors, 1530 changed inputs and 12387 substitutions with no first-issue differences. The C stress suite in trace10 used slightly larger classes because it erased raw error characters. Separate controls reject unsafe keyword, octal, LF, length and Unicode edits. No timing claim.

[Selective Memoization](https://www.cs.cmu.edu/~blelloch/papers/ABH03.pdf) records partial dependencies in branches. [Tree-sitter's Parser API](https://docs.rs/tree-sitter/0.25.10/tree_sitter/struct.Parser.html#method.set_logger) provides a callback and [the pinned parser core](https://github.com/tree-sitter/tree-sitter/blob/v0.25.10/lib/src/parser.c#L590-L690) supplies the particular call sites. Here replay recovers omitted dependency information from one public log stream and the pinned grammar. No stable log schema or general novelty claim.

## Reproduction

Verify SHA256SUMS then evidence.sha with shasum -a 256 -c from this directory. From Slot 26 with the same locked registry set P to this evidence path, ID to the full child, and use fresh temporary output outside the Slot pool. Keep the adjacent frozen lex9 generator. Use allocated compute for heavy phases.

    python3.13 -B "$P/observations.py" "$TMPDIR/steps-replay.rs" | diff - "$P/generator.log"
    shasum -a 256 "$TMPDIR/steps-replay.rs"
    grep 'go_trace/steps.rs' "$P/source.sha"
    vepo check "$ID"
    vepo run --no-capture "$ID" -- cargo test --offline --locked --lib -p vepo-project syntax:: -- --nocapture
    vepo run --no-capture "$ID" -- cargo test --offline --locked --lib -p vepo-direct source::objects -- --nocapture

The rented Mac supervisor verified 115 input hashes. Rust 1.100.1 passed all 27 selected syntax tests and three reader tests, with 282 and 35 filtered. Project Clippy finished with an existing workspace authors manifest advisory. Remote job 52295 exited zero and scratch absence was verified.

Host Rust 1.93.1 configured formatting and all-target Clippy passed. The full test phase stopped after 98 passes and three lease-capture failures, exit 101. The nested sandbox returned operation not permitted and a marker was absent. The same three tests passed directly on the same integration binary outside the parent check. Retained local unit binaries separately passed 27 syntax and three reader tests with the same trace counters. The rest of the workspace suite remains unverified. The host check also warned about its different lockfile. Keep the rented offline run and the local receipt separate.

The next question is how much validation is redundant given an existing index built while acquiring these same immutable inputs.

Evidence manifest SHA-256 b0eeade04c30ddae39be277301dab2fc942e20a1443833df539a9efce2f19ea6.
