# Shifted survivors in 64 speculative Go diagnostics

One mandatory base parse plus 8059 survivor-mask probes, 64 literal tests and 63 sorting comparisons replaced 64 additional materializations and independent parses on a shared-displacement family. A stronger per-proposal trace checker already avoids parsing these alternatives but uses 513760 survivor probes. With 64 different displacements both shifted strategies spent the same 511744 probes.

## Contract and implementation

Private vfr-1219-computation-run17 8804aaa57d2a8f90b42bba0d238dc15fb220e20626f1e25e8811ce5cb13a0ee5 op 3091 from 3cc2adff3f2ab76673028859f1b768f59f72f2b35d4a0709b4c54bc20c7a8d3d. Private correction vfr-1219-computation-run17fix af842496d6e3f42bd5aec0c8e03f635dc67f167ee1abfcd63d221ae453d3e714 op 3100, same Git d6036f206787580a4b0f6d8548b43e1579589ecf and clean Vepo 2bb27f6. The correction moves only the test helper ahead of a test module. Reversing the move on the saved bytes reproduces the original exactly.

The opt-in vepo_project::syntax::preview_go asks for one freshly acquired saved Go file, its ordinary base report, and first syntax issues for explicit alternatives to that same input. Each result carries the exact edit list in request order. Byte ranges are half-open and in original coordinates. There are no saved IDs, modes or output digests manufactured for unsaved proposals. The original ID, digest, mode and path belong to the base. A missing or damaged base returns unavailable, with dependent errors for all lists. Multiple independent saved-file observations still owe their own reads. This preview performs no publication.

Use the ordinary document edit validator, including ambiguity, order, bounds, UTF-8 and NUL gates. Length bounds are checked before parsing. A successful trace11 anchor admits only the reviewed locked Go grammar and parser, fixed byte length, NUL-free ASCII, identical LF map, complete logger evidence and deterministic parser resources. Unsupported bases, disabled certificates and failed mask checks receive ordinary parsing of their independently applied proposals. A fallback materializes a document and freezes it for the existing observer including its normal digest pass. The preview does not require that digest as an output. The direct mask arm and displaced-only comparison isolate validation work without crediting that extra pass. A parse failure yields no certificate. A successful malformed syntax observation may certify the same ordinary issue. No claims about arbitrary failures outside that trace contract.

## Algorithm and conditional optimality

Advance input and output cursors through every independently validated edit list. Check inserted bytes against the masks at their actual output positions. Retained slices supply intervals [l,r) and their displacement d. Zero displacement is already certified. With equal total length the trailing suffix always has zero displacement. On nonzero displacement test source byte i against mask i+d. This preserves the named occurrence by construction, independent of any other textually identical alignment.

Group by d and sort by l. Maintain a scan frontier and the most recent failed source index for that displacement. If a new interval starts at or before that failure, all its positions preceding the failure are known accepted, since the failing earlier interval began no later. Reject if the new interval contains the failure and accept otherwise. If it starts later, the overlap with the scanned prefix is certified. Skip gaps and examine new positions only until the next failure or the interval end. Sorted starts prevent later queries from needing skipped gaps. Skip remaining runs of an already failed proposal. The frontier never retreats, including across negative results. Each displaced source-target pair is tested at most once. Emit in original order.

For R displaced runs, Q explicit input volume and U distinct covered pairs, cost after the anchor is O(Q+R log(R+1)+U), plus fallbacks. Storage for the sweep is O(Q). In a Boolean oracle with independently variable answers on each pair and all other gates open, U is necessary in the all-true case. Flip any unread pair. An independent Sol review derived a prefix-count alternative and a limit. Moving one source symbol to many positions with the same mask may require only one symbol test. A pair bound does not apply to explicit masks with shared structure. See also [relative compression and substring concatenation](https://arxiv.org/abs/1504.07851) and [wildcard longest common extensions](https://arxiv.org/abs/2408.03610). This observer checks exact prescribed alignments, including failures, under absolute offset masks.

## Checks and costs

The small abstract sweep answered 94,096 interval queries in 23,063 predicate probes, seed 17007. On native fixtures the full-report comparator separately binds and runs the base and uses Document::replace and ordinary syntax_issue on each valid list. Both arms share the ordinary list validator. A test-only arm assembles valid same-length outputs independently by slices and checks every offset until a miss. Every serialized result agreed. The two hosts' preview counters matched exactly.

| Fixture | Full mask probes | Direct shifted probes | Sweep shifted probes | Literal tests | Admitted | Extra parses |
|---|---:|---:|---:|---:|---:|---:|
| One negative shift | 526272 | 513760 | 8059 | 64 | 64 | 0 |
| One positive shift | 526272 | 513824 | 8060 | 64 | 64 | 0 |
| 64 shifts | 526272 | 511744 | 511744 | 2080 | 64 | 0 |
| Fixed offsets | 526272 | 0 | 0 | 64 | 64 | 0 |
| Displaced syntax failure | 32844 | 4 | 1 | 12 | 0 | 4 |

Each 8223-byte base above still pays acquisition, ordinary freeze, a document copy, one logged parse, 8286 messages, 8249 replay steps, 33338 range tests and 131568 retained mask bytes. The favorable rows have 64 already sorted runs or none. No allocation, threading or latency advantage is inferred from these separate counts. On four proposals removing the assignment delimiter, the first bad pair forced all four ordinary fallback parses, with three negative hits. Silencing that pair in a separate interval control changed the answer vector. A broken suffix preserved its ordinary first issue across a shift. Mixed lists gave five invalid edits, two hits and three fallbacks. Unicode, missing, corruption and repair controls retained the expected behavior. These are synthetic workloads.

## Replay

In this evidence folder use Python 3.13.12 with assertions and pipe failure propagation. Under the resource policy use each exact saved ID in the Slot for vepo check. In an exact extracted source tree run the Cargo selections with two jobs. Manifest source.sha is for the original subset, fixture.sha for the corrected local extraction.

    shasum -a 256 -c evidence.sha
    python3.13 -B sweep.py | diff - sweep.txt
    vepo check "$ID"
    cargo test --offline --locked --lib -p vepo-project syntax:: -- --nocapture --test-threads=1
    cargo test --offline --locked --lib -p vepo-direct source::objects -- --test-threads=1
    cargo test --offline --locked --lib -p vepo-core cas:: -- --test-threads=1
    cargo test --offline --locked --lib -p vepo-core store::drafts -- --test-threads=1
    cargo test --offline --locked --lib -p vepo-lift tests:: -- --test-threads=1
    cargo test --offline --locked -p vepo-cli --test capture_off_isolation -- --exact capture_on_leased_runs_still_save lease_capture_preserves_nonzero_exit_and_saves_writes lease_capture_requires_the_same_slot_at_both_boundaries --test-threads=1

Original remote Rust 1.100.1 checked 117 files and passed 33,3,3,6,29 selected tests with 282,35,44,41,0 filtered. Clippy completed with a test-module ordering warning and workspace authors advisory. Verified remote cleanup. Local Rust 1.93.1 configured check treated the ordering warning as an error and stopped before tests. The correction passed format and Clippy then exited 101 after 98 passes and three lease-capture failures. Two failures include nested sandbox_apply denial. Both configured runs warned of host lock drift. Direct library selections passed the same 74 tests on the correction. The initial post-teardown integration replay could no longer spawn its embedded CLI path. A separate offline locked run using 214 verified input files with the CLI still present passed all three integration cases, 20 filtered. It used the Slot's ordinary intermediate Cargo cache and a private target, with no Git metadata in the temporary build. Verified private cleanup. This is a distinct binary. The configured suite remains incomplete.

Next test how far mask containment can remove work even when shifts are distinct, including preparation and low-benefit controls on installed standard-library sources.

Evidence manifest SHA-256 52358041b0cb5ed5fcbfe5ad494b305d7fd2a695748e12a03a946ac38e34d1db.
