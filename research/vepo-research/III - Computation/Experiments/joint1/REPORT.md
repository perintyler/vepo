# What a fresh syntax query can reveal

Round 1 was checked by Tools/exchange.py before reading the released reports. The initial Computation observer for the joint replay is 4817878f8f63032005945591c2b874c0fe9d471fb8821b6ac4e63289b1ec678f. The indexed child vfr-joint-r1-observer at bd6fce606184d54b647c661d348e6cdb94c5f310d61c1ff5df9134ada2921e51 adds only research/joint/observer.py and research/joint/observer.expected.json. Git base d6036f206787580a4b0f6d8548b43e1579589ecf. Primary freeze3 remains separately pinned. Manifest evidence.sha has SHA-256 13923fde985a772142fbd4cb6d9bb8a23addf140851f93fee6bd3ab1cf3e6487.

## Availability after composition

A temporary Git fixture has a malformed Rust file and a clean executable Rust file. Make a new commit changing only a marker, independently add two unrelated text files on forks of the second pin, compose the forks, then read and check both additions. For the first and composed pins compare typed bytes and modes before observing. Ask for the first, composed and first pin in order. Within each request ask for the malformed, executable and malformed path. Require each report to match fresh singleton outcomes and a fresh batch, including full IDs, ordered files, diagnostics, exact failure strings and draft guards. The stream request finishes before each storage mutation. On restoration the warm observer returns the original reports with no new parser calls.

| Phase | All three targets | Singletons | Cold batch | Warm batch |
|---|---|---:|---:|---:|
| Before | Parse error at line 1 byte column 1 | 6 | 2 | 2 |
| Remove second loose object | Unavailable, missing Git object | 0 | 0 | 0 |
| Restore | Identical parse errors | 6 | 2 | 0 |
| Request nonexistent middle path | Unavailable, missing file | 0 | 0 | 0 |

These counts measure parser calls. Missing storage hides the earlier diagnostic across the whole target, even though the malformed file still exists and its issue is cached. The genuinely absent path is a distinct diagnostic. Unsupported language is a request refusal. This also limits a transfer of Possibility's gap model to native syntax. A known failure region absorbs a gap in that model. A later binding failure in Vepo can suppress a known parse error. The two observables have different priority rules.

## Applying the Foundations degree test

Foundations restricts its theorem to a fixed complete low-degree scalar. A file-local source footprint does not guarantee that premise for the cost of an all-or-nothing observer. Four independent switches add files, three queried with different bytes and one outside the observer. On each of 16 masks run a cold ordered request. Transfer the Boolean multilinear coefficient test to the measured parser count. The only nonzero coefficient is 3 at mask 7, so f(x)=3 x₀ x₁ x₂. Every observation through radius two is zero. Isolation target 7 gives 3 and the other three weight-three targets give 0. Even a complete radius-two table cannot distinguish this response from the zero polynomial. This is an applicability counterexample to a blanket locality inference, consistent with the stated theorem and with [Sherstov, Lemma 2.10](https://web.cs.ucla.edu/~sherstov/pdf/algopoly-sicomp.pdf).

The same construction extends conditionally to k distinct, successfully parsed files and an inert switch. With a fresh batch, exactly one required file missing suffices to suppress every parser call. If each requested file is independently present only under its switch and has a unique parse input, the scalar equals k times the product of k indicators. Its degree is k. Availability metadata must remain part of an exact observer.

## Replay boundaries

The measured fixture used Python 3.13.12, Git 2.53.0 and installed Vepo 2bb27f6 clean, SHA-256 b617c102c754cc0fbef32deb6acfd5fa5ad96a3eb0ccc7239f01d3f78b4c66a6. The initial process-count guard caught 106 subprocesses after the fact. A revised setup switched to pinned forks and checks the cap before every launch. Each of two corrected replays used 98 observer CLI processes plus one version query, 38 syntax requests and 162 requested path occurrences. Both normalized to SHA-256 d076c3bd982832d6f7487c4bc44538a9dcd4671eff98145b70e8ba2f6d6fcc54. Only fixture paths and fresh Delta IDs are normalized, with equality preserved. A fresh Luna auditor independently recovered the diagnostic sequence and unique nonzero coefficient from raw.json. Inference costs unknown. Dashboard telemetry omitted a syntax category, so process counts come from the harness.

    python3.13 -B observer.py /absolute/path/to/vepo --raw /tmp/new-observer-raw.json > /tmp/new-observer.json
    cmp normalized.json /tmp/new-observer.json
    shasum -a 256 -c evidence.sha

The child was edited with the full parent guard. Both saved files and non-executable modes were verified. CHECK_CHANGED_FILES limited the configured gate to the two newly added research files, which selected formatting only. This is harness validation on a known executable. The Director owns four-build comparison, the ancestry witness integration and claims about joined output. The next discriminating test requires the same scoped input failures and composition order on all four binaries. No performance or cross-build result follows from these two harness runs.
