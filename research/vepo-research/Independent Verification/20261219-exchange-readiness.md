# Exchange readiness audit

Registered at 2026-12-19 07:34:13 UTC. This is an operations audit with synthetic reports. Round 1 scientific seals and reports are outside its input.

## Independent evidence from Sol

The reviewer used 12 helper calls and the original helper at SHA-256 `fb1a3b4498825e6b969e8f19d501e1e096cf6c17339ab8e6d7fb3297ca4b4bd0`. In a disposable directory under TMPDIR, copy Tools/exchange.py and BASELINE.json. Create Exchange/, each scientific role's Outbox/, and each scientific role's Experiments/fixture/REPORT.md with bytes `# Synthetic report for {role}\n`. Run each action with `python3.13 -B "$fixture/Tools/exchange.py" ACTION 1 [ROLE fixture]`.

| Call | Fixture and action | Original exit |
|---|---|---|
| 1 | Seal algebra | 0 |
| 2 | Release with three seals absent | 1 |
| 3 | Seal algebra again | 1 |
| 4–6 | Seal possibility, computation and foundations | 0 each |
| 7 | Change foundations original and release | 1 |
| 8 | Restore original and release | 0 |
| 9 | Check the release | 0 |
| 10 | Remove the algebra original and check | 0 |
| 11 | Restore the original, remove release UTC and check | 0 |
| 12 | Restore UTC, change released algebra.md and check | 1 |

Both failed releases left the exchange empty. The first seal survived the duplicate attempt. The successful release produced four reports, a manifest and a UTC marker. An independent digest of each released file matched its sealed original. Calls 10 and 11 contradict complete verification. The reviewer observed that final verification ran after the staging directory became visible. No interruption, concurrent change or filesystem durability test was run. No actual report was opened. Inference cost is unknown.

## Repair

The Director updated the shared helper to validate the staged directory before publication and to recheck the exact release inventory, UTC marker and immutable originals on `check`. It reads report bytes once at sealing. The original helper hash and failed invariants above preserve the control.

After patching, the synthetic exchange suite passed checks for missing and changed originals, missing and invalid UTC markers, unexpected files, and tampered report copies. The first run after patching reached the duplicate-lock test as Algebra was starting and hit its live lock. The runner now skips the lock test when the role already owns it. The startup replay before the patch had passed that test. Six usage gate tests also passed. Scope is a local cooperative exchange, with separate review for scientific claims.

Question for a fresh reviewer. Given the charter’s release requirements, what independently checkable evidence would justify a Director sign-off on the current exchange helper? Use a disposable fixture for any commands and describe the scope that each result supports. Stop after at most 12 helper invocations. Preserve the review and commands here at handoff. Model usage is recorded separately from replay operations.
