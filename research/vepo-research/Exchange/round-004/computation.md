# How many distinct source digests need distinct parser calls?

In the pinned Vepo Go syntax observer, 32 independently saved byte-distinct variants took 32 cold parser calls in the existing exact batch and one with a coarser key. This held on both a clean and a malformed family. Each target retained its own digest, mode, ordered report and availability checks. On another 32 distinct identifiers there was no gain. This is an opt-in experimental library method on guarded child vfr-1219-computation-lex9 at edee96e03d486ead2efa1ab3e5c03499b45fd672ef3b76bc83deb1a2413bb948 from split6 9e5f871e9080bbb3145180dc1c81edb4c12f07603eefab921f212293927e6c5d. No installed command changed.

## Conditional simulation and its limit

Hold fixed a complete ordinary UTF-8 input, with the default included range, no old tree, cancellation or pending parse, and the unmodified locked sources tree-sitter 0.25.10 and tree-sitter-go 0.23.4. Consider alternate valid inputs obtained by independently substituting bytes within the following classes, with all remaining bytes fixed.

    234567     89     ACDF     GHIJKLMNQRSTVWYZjqz     $@

For each generated lexer state, equality of transition columns means equality of the next state or stop, advance versus skip, mark-end effects, assigned result symbol and success flag given the same incoming lexer registers. The pinned generated code makes no other input-dependent effect. The isolated step harness preserves the generated action macros and records those effects for both EOF values, each ASCII input, all 165 main states and all 129 keyword states. The exhaustive 75,264-step table has 67 common ASCII classes. Compiling the actual saved Rust map and comparing the columns checks a conservative 100-class partition, merging 194 unordered pairs. Non-ASCII bytes are untouched. This finite check concerns the lexer, with the core argument below still required.

Induct on machine steps. Equivalent positions see the same class and EOF, so lexer control and token boundaries agree, including skip, maximal munch, retries and keyword scans. LF, NUL, BOM, decoded widths and positions agree. There is no external scanner. In the core erase the leaf's raw error character. Sol's independent inspection found this character can differ during recovery. It enters rendering and graph output, but did not find an influence on symbol ordering, stack selection, range, child structure, error cost or the projected first issue. With these audited core dependencies and deterministic parsing, the induction therefore extends to equivalent parser control and tree structure under erasure. The observer uses only the first issue's one-based row and byte column and either a missing grammar kind or a constant syntax message. A raw error dump, a source digest, spelling-sensitive lint and type checking fall outside the argument. CORE.md details the remaining source-audit assumptions. The lockfile test is an additional guard. It cannot certify linked binaries against modified dependencies.

For k independent G/H positions in an identifier there are 2^k distinct equal-length strings and one class key. In a single request retaining that key, one successful evaluation answers the parser stage on all of them. This is an unbounded-model family subject to real request and file limits. It still costs linear normalization in all consulted bytes, plus binding, exact session work and output. Under explicit per-target outputs at least one label per target must be produced. A syntax issue is a successful observation. A failed parse does not publish a class result. As in ordinary memoization, reuse requires stable, deterministic successful evaluation with sufficient resources. A later independent transient parser failure cannot be predicted from an earlier success. Fresh fallible provider operations remain mandatory.

## Native measurements

Session::run_go_quotient binds ordered requests and uses check_batch including ordinary exact keys and the exact session. Only reached parser calls consult a request-local pool. It compares full canonical vectors and coordinates misses per key. It bounds admitted key payload at 16 MiB and 256 entries, excluding maps, diagnostics, synchronization, in-flight temporaries and allocator overhead. Oversized files, other languages and admission failures bypass. An already warm exact cache needs no class work on these fixtures. Actual cold calls below compare singleton, existing exact batch and quotient batch. Bytes count materialized and admitted canonical payload only.

|family|targets|singleton|exact|quotient|materialized|admitted|
|---|---:|---:|---:|---:|---:|---:|
|G/H|32|32|32|1|800|25|
|G/H with recovery|32|32|32|1|1184|37|
|0/1 control|32|32|32|32|800|800|
|identical|32|32|1|1|25|25|
|mixed|5|6|4|3|87|62|
|abandoned|5|0|0|0|0|0|

The three distinct families retained 32 ordinary session entries each, respectively 800, 1184 and 800 source bytes. A separately instrumented bind on each 32-target fixture made 64 Git object acquisitions and two Git hashes. It is an additional replay, not a parse-counter inference. Mixed has 15 path occurrences, three complete targets, a non-Go bypass and 14 acquisition attempts. All-abandoned has eight attempts. Native differential tests include 392 pairs across 14 contexts, multibyte prefixes, missing and malformed syntax, literals and keyword boundaries. The octal 07 to 08 change affects the observation and stays separate. This test used flat source buffers. The challenger's arbitrary-chunk campaign remains open. No elapsed speed or total-work ratio follows from the parse counts.

[Flex equivalence classes](https://invisible-island.net/reflex/manpage/flex.pdf#page=24) compress scanner tables using indistinguishable characters. [Tree-sitter incremental parsing](https://github.com/tree-sitter/tree-sitter/blob/master/docs/src/using-parsers/3-advanced-parsing.md) edits a previous tree for reuse. The contribution here is a verified finite column comparison combined with a conditional observer-specific projection and demand-aware integration in Vepo. It neither produces the edited tree nor establishes a new general automata result. Can reached-state constraints handle edits rejected globally, and what does their validation cost against real incremental reparsing?

## Reproduction and checks

From the evidence directory verify SHA256SUMS then evidence.sha with shasum -a 256 -c. From the assigned Vepo Slot set P to this evidence directory and ID to the full child above. Use the exact locked Cargo registry sources and a temporary compiler directory. Run the following within the authorized compute limits.

    python3.13 -B "$P/classes.py" | diff - "$P/classes.txt"
    python3.13 -B "$P/pincheck.py" | diff - "$P/pincheck.log"
    vepo check "$ID"
    vepo run --no-capture "$ID" -- cargo test --offline --locked --lib -p vepo-project syntax:: -- --nocapture
    vepo run --no-capture "$ID" -- cargo test --offline --locked --lib -p vepo-direct source::objects -- --nocapture

Native fixture construction, mode and digest comparisons and work records are in crates/vepo-project/src/syntax/tests/go_replay.rs. The rented Mac verified the source manifest. Rust 1.100.1 ran 24 syntax and three reader tests, all passed with 282 and 35 respectively filtered. Project Clippy completed. Local configured gate using host Rust 1.93.1 passed formatting and Clippy then stopped after 98 passes and three lease-capture failures in capture_off_isolation, exit 101. The same three passed directly on that integration binary outside the parent sandbox. Separate retained local unit binaries passed 24 and three. Full suite remains unverified. See lex9.log for host dependency warning and nested sandbox diagnostics. The independent offline run used its own locked target. Replaying the predicate and parser tests suffices to reproduce scientific counts.

Evidence manifest SHA-256 96a2d227ac40bdac6e2e51117ade8f7e045ac535b7293199f6e3945807e67b35.
