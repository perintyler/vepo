# Native Git and CAS outages have crossed path footprints

At one saved overlay target, withholding the shared Git base object removed both `a.go` and `b.go`. The whole-file CAS overlay for `b.go` still depended on its Git base. Separately withholding the shared CAS object removed `b.go` and `c.go`. The affected singleton outcomes identified their exact provider object.

| Intervention | Overlay target unavailable | No-overlay control unavailable |
|---|---|---|
| Shared Git base object | a.go, b.go | a.go, b.go |
| Shared overlay CAS object | b.go, c.go | None |
| Equal-byte Git object | equal.go | equal.go |
| After restoring each object | None | None |

Both syntax observer modes produced byte-identical serialized singleton reports. Successful outcomes assert the requested named path, saved target, exact source digest and executable flag. Git-backed `equal.go` has the same bytes and mode as CAS-backed `b.go`. CAS-backed `c.go` uses the same bytes with the executable flag set. Removing either equal-byte provider in its own phase only broke paths requiring that provider. Unavailable carried rows neither parsed nor carried verification evidence. Baseline and post-restoration reads confirmed every path. These phases establish the effects of three specific object holds in a private repository.

The first fixture revision `5cb159bfc296881f62c829e62aed5339ff44294cbb7ede3dd4666bb0009ec24f` stopped in Clippy before tests because it indexed the newtype CAS ID. The guarded successor `86d9ce83a506d954f4ad068394598e0228fb66c106bcaaba9e535932b0aa016c` fixed the type error and passed exact configured formatting, all-target Clippy across the configured crates and the single selected Rust test, with 313 project tests filtered out. The Sol review independently checked the outage and recovery logs, the no-overlay control and the resulting two-footprint premise. [Preregistration](PLAN.md) · [Exact receipts](evidence/SINGLETONS-SHA256)

## Native request schedule

At exact successor `12b14a3ee11136ba7fff7afe8d32c5e3b58862409299e6c24510e55f2d207884`, the ordinary observer reproduced the Round 8 prediction in the no-loss world and both stable crossing-loss worlds. The adaptive plan used two requests totaling four requested path occurrences in each world. The fixed comparison used three requests totaling five occurrences. Both returned the same complete readable label coverage as the independently acquired singleton references. The fixed no-loss replay emitted `equal.go` twice, and the test checked each ordered receipt before comparing coverage. Failed bundles contributed their requested paths and returned no named labels.

| Stable world | Adaptive statuses | Fixed statuses | Readable labels |
|---|---|---|---|
| No loss | success, success | success, success, success | a.go, b.go, c.go, equal.go |
| Shared Git | unavailable, success | unavailable, success, unavailable | c.go, equal.go |
| Owned CAS | success, unavailable | success, unavailable, unavailable | a.go, equal.go |

The selection consumes only ordinary success or unavailable status and uses neither object diagnostics nor parser/cache counters. An independent Sol reviewed that boundary, the per-bundle ordered receipts and the counted failures. It also confirmed that the third equal-byte Git loss is outside the schedule universe. The configured successor passed workspace formatting, configured all-target Clippy and one named Rust test. The bundle replay establishes counts and coverage for this exact fixture, with ordinary/carried equality separately checked for singleton acquisitions. [Schedule preregistration](SCHEDULE.md) · [Exact configured receipt](evidence/SCHEDULE-SHA256)

## Two worlds outside the schedule's fault model

Two ordinary requests both returned unavailable in each of two added worlds. The equal-byte Git-only loss left `a.go`, `b.go` and `c.go` readable. The simultaneous shared Git and owned CAS loss left only `equal.go` readable. Thus this binary two-request transcript cannot identify the readable set across those added worlds. A separate `equal.go` singleton returned unavailable in the first world and clean in the second. It distinguished these two worlds. Full singleton probes established coverage, and restoration recovered all four original named receipts.

Exact successor `e3bb1b984d366de0eeb4a907536902179d2b263eaa852bdfa51897b8e7266ca8` passed configured formatting, configured all-target Clippy and one named project test, with 313 project tests filtered. The exact blocker assertions verified shared Git is consulted before the owned overlay for `b.go` in the joint loss. An independent Sol verified the expected transcripts before the run and matched the archived native output and checksum afterward. [Expansion preregistration](EXPANSION.md) · [Exact configured evidence](evidence/SCOPE-SHA256)
