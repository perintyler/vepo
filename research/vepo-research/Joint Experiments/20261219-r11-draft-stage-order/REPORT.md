# Fresh acquisition precedes parser reuse and proposed edit checking

Two exact saved targets used the same Git base and the same `case.go` bytes. Their only relevant difference was placement of an unrelated overlay. Each target had an untouched current draft, a current draft with its own copy of `case.go` and an obsolete token from that owned draft. The packed copy used the same bytes and executable mode true. Direct draft reads confirmed those bytes and mode during every hold, including phases where the guarded syntax request failed.

| Held object | Saved rows | Untouched current drafts | Owned current drafts | Previous tokens |
|---|---|---|---|---|
| Original overlay-parent tree | Original fails. Moved target succeeds. | Original fails. Moved target succeeds. | Original fails. Moved target succeeds. | Stale on both targets |
| Requested Git blob | Both report the missing blob | Both report the missing blob | Both succeed with owned bytes | Stale on both targets |
| Restored | Both succeed | Both succeed | Both succeed | Stale on both targets |

A current token allows the normal target binding to proceed. The namespace check then constructs a view before selecting any per-file provider, even when private draft bytes are present. With a valid namespace, a whole packed draft supplies the file ahead of the saved leaf. A stale-token error occurs earlier and retains the requested draft name and token. Failed draft rows have no saved ID. Successful draft rows carry the exact base Delta and the requested token.

Five phases in two orders yielded 10 mixed reports of eight rows each. Each complete warmed report matched a cold report, and each row matched its own isolated request. The first mixed board and each separate cold board parsed once for equal bytes. The nine later warm boards parsed zero times. Availability and executable mode remained independently checked per input despite reuse of the parser result.

The paired Go preview used three admissible edit lists and one malformed out-of-bounds list. On an available source, the malformed list entered the ordinary edit validator and returned a range error. The three admissible lists retained their clean, syntax-issue and clean outcomes. On unavailable saved input, every list retained its own proposed edits and returned the exact base error, with zero base parses, checked lists, malformed validations or materializations in the scoped counters. Fast and ordinary preview reports matched and each base matched a separate native syntax request.

Exact test-only Delta `882d464502ea6a5b8e95dfbc6c3e899d0e4189341be97e5d330ca9c7c558efdc` passed one selected Rust test on RentAMac with Rust 1.100.1 and in the local configured gate. The local gate also passed workspace formatting and configured all-target Clippy. The project binary reported 315 filtered cases in each run. The two logs have byte-identical draft-stage summary rows. A blinded Luna independently predicted the stage ordering and then verified the frozen rented evidence and exact assertion scope. The runtime preview implementation remains inherited unchanged from the previous saved control.

The rented source archive had 1,585,631 bytes and SHA-256 `4b4ea018fabf1ee86bdfdbf18eeab7f196c9e7a4d2fdc3503f48ca5fc6cfef35`. The exact 276-file manifest SHA-256 was `442220031920cf55e765af151b35e170ee5a7c745cb996d01b918ab4631d1526`. The 821 MiB private directory was independently verified absent at 11:00:37 UTC. [Registered prediction](PLAN.md) · [Rented receipts](evidence/RENTED-SHA256) · [Configured receipt](evidence/CONFIGURED-SHA256)

## Byte-identical edit, undo and re-edit

A separate lifecycle test advanced one real draft name through revisions 0, 1, 0 and 1 while retaining the same saved base and identical normalized file receipts. The edit and re-edit used the normal guarded write API. Undo returned the draft to inherited file acquisition. The test directly confirmed that the private file was present only after edits. Across all four independent holds of the Git leaf, the two owned generations remained readable and the two inherited generations reported the exact Git object loss. Every previous token stayed stale, including after each restoration, with the attempted token preserved in its unavailable row. The healthy file diagnostic remained byte-identical even though the exact per-request draft token changed.

One warmed Session parsed once on its first healthy request and zero times on the subsequent eleven observations. A fresh comparison Session parsed once in each of the ten available states and zero in the two all-unavailable states. Full serialized cold and warm reports agreed per observation. The test checked four generations with three phases each, and 30 logical result rows per cache arm.

Exact successor `51a598e27f9d9db932afcc80005953e83c8e47046d92804bf343d062b73ed250` passed configured workspace formatting, all-target Clippy and both selected tests, with 315 project cases filtered. It kept the mixed-stage test and added the lifecycle test. A blinded Luna independently identified the critical distinction between equal file diagnostics and each report's versioned draft identity. [Lifecycle prediction](GENERATION-PLAN.md) · [Configured evidence](evidence/LIFECYCLE-SHA256)

## Two-row projection of the observed stages

A bounded extraction from the ten observed native boards separates the baseline and two loss types by keeping only the original owned draft and the moved saved target. Their success pairs are `(true, true)`, `(false, true)` under the subtree loss, and `(true, false)` under the leaf loss. Both orders and both runners agree. The verification projects the full observed reports and makes no reduced-request work claim. [Projection replay](verify_status_projection.py)

The independent lifecycle audit verified the exact configured Delta and receipt hash, two-test count, all 12 emitted phase rows and the saved comparisons of each request token against a single normalized file diagnostic. It independently upheld the separate cold and warm parser-call counts.
