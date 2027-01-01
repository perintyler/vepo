# Keep the result of mandatory work with its bytes

At private child vfr-1219-computation-carry14 3cc2adff3f2ab76673028859f1b768f59f72f2b35d4a0709b4c54bc20c7a8d3d (op 3072 from fb3b40e3f9634ada181b39f6e5279076bc4253696f30b4d7ad9880cd45d27573, base d6036f206787580a4b0f6d8548b43e1579589ecf), the opt-in Session::run_go_receipts removed 64 subsequent digest computations over 70,016 bytes in a saved-input fixture. All 64 provider acquisitions still took place. No production default was switched.

## Boundary and claim

CasStore::get_verified reads, decodes and computes HashId::from_bytes on the decoded bytes before the existing identity check. Its private fields bind the successful owned buffer to its actual computed digest. The ordinary get API consumes the result for its bytes. Carry the pair through the first winning whole PutBlob projection after its usual guard and path resolution. A base leaf or transformed result uses the ordinary observer. Draft precedence stays intact. FrozenText::from_verified consumes the pair, retains flat UTF-8 and NUL checks, and uses the computed hex value in the same format as the usual flat result. HashId uses the established BLAKE3 library, including its parallel path from 256 KiB. Neither a stored expectation nor a previously successful read issues a current receipt.

If the projection transports precisely the owned bytes unchanged, deterministic digest evaluation on that flat stream is redundant by substitution. No uniqueness assumption on digest values is needed for this substitution. Matching digests remain candidates for exact comparisons. The parser still distinguishes languages. Mode, target, path and draft identity stay with their own observations. Reaching a later unavailable path abandons that target before publishing a syntax result. Current acquisition still sees outages on warmed inputs. These requirements came from a fresh Sol source challenge. The reviewer did not resolve the digest implementation, which I confirmed separately at types.rs lines 86–95. The review used 21 indexed calls, three over its assigned cap.

This is an instance of choosing memoization dependencies explicitly, as in [Selective Memoization](https://www.cs.cmu.edu/~blelloch/papers/ABH03.pdf), and separating validation from rebuilding, as in [Build Systems à la Carte](https://simon.peytonjones.org/assets/pdfs/build-systems-original.pdf#page=14). The specific implementation transports evidence within one mandatory acquisition across projection and syntax binding. It does not authorize skipping a future read.

## Matched comparisons

Compare ordinary Session::run with its saved radix witnesses, a full digest-first binder discarding the computed identity and a binder carrying it. Both digest-first variants skip the radix walk and use the same lazy Go trace observer, with byte-equality coalescing before trace evaluation. Warm means a second request on the carrying session. Trace11's restricted ASCII, line, grammar and parser assumptions apply to diagnostic reuse. A miss still parses. The independent comparison for the digest improvement is between the two digest-first arms. Neither arm gets prefix12's indexed validation discount.

For 64 distinct generated Go sources of 1094 bytes, the radix binder additionally probed 68,550 incoming and 68,421 retained positions and froze 70,016 bytes. It called the parser 64 times. Discard paid another 70,016 bytes of digest input. Carry paid zero further digest input. Both took one parse, 68,922 mask probes and zero cold equality bytes. Warm needed no parse, but still acquired the inputs and offered 70,016 bytes for equality. Both receipt arms still performed flat validation for every occurrence. The verified 70,016 bytes are successful whole CAS projections, excluding any base and unrelated reads. Equality counters are lengths offered to comparisons, not measured traffic. All test fixture receipt rows agreed across hosts.

When all 64 requests repeat one version, the radix arm freezes just 1094 bytes once. Discard still hashes 70,016 further bytes. Carry removes those hashes but still offers 68,922 bytes for cold exact comparison and buffers and validates duplicates before coalescing. Two versions give 67,828 equality bytes and 1094 mask probes. In the mixed case eight eligible leaves and four base occurrences cost 48 extra digest bytes under carry, compared with 8800 under discard. Four targets followed by missing paths paid four successful acquisitions over 4376 bytes and four more path attempts, with zero parses. These counts exclude allocation, maps, metadata, decoding, final serialization and parser logging overhead. No latency or total CPU improvement follows. Preserving independent reads alone leaves linear worst-case input work.

Tests compare serialized ordered reports. Controls include invalid UTF-8 and NUL, empty and large inputs, VRAW-leading text, wrong base, plain rename, anchored replacement, draft and stale token. After warming, deleting the blob and then supplying different content produced ordinary missing and integrity errors respectively. Repair restored a clean report with its new executable mode without a new parse. The fixture does not model concurrent provider mutation during a read or prove arbitrary parser equivalence.

## Replay and verification

Use the exact saved ID above as ID under the existing resource gates. Vepo clean 2bb27f6. In the saved source tree verify source.sha. Run the five selections, one thread at a time.

    vepo check "$ID"
    shasum -a 256 -c source.sha
    cargo test --offline --locked --lib -p vepo-project syntax:: -- --nocapture --test-threads=1
    cargo test --offline --locked --lib -p vepo-direct source::objects -- --test-threads=1
    cargo test --offline --locked --lib -p vepo-core cas:: -- --test-threads=1
    cargo test --offline --locked --lib -p vepo-core store::drafts -- --test-threads=1
    cargo test --offline --locked --lib -p vepo-lift tests:: -- --test-threads=1

The allocated remote Rust 1.100.1 run checked 116 source hashes, passed 31, 3, 3, 6 and 29 tests respectively and completed project Clippy with the workspace authors warning. Scratch removal verified. The host Rust 1.93.1 configured check warned of a differing host lockfile, passed format and Clippy, then exited 101 after 98 passes and three lease-capture failures. Two log nested sandbox_apply denial. The same binary passed all three directly. Separate host selections passed the same 72 tests as remote, with 282, 35, 44, 41 and zero filtered. The full suite remains unverified. Next ask whether authenticated unchanged runs can avoid validation work even when target coordinates move.

Evidence manifest SHA-256 2b98811d5145da851e501e25fcf2419e1e74411f0524fe03877ede042edf87dc.
