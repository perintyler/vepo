# Planning: ADR 0001, local metrics for vepo

Planning files only. No code changes. Written to the `ork` protocol (`perintyler/ork-1`: the `spec-adr` skill, `protocol/templates/adr-spec.md` and `protocol/templates/item.md`), run in Mode B because `vepo` has no gate.

| File | What it is |
| --- | --- |
| [adr-spec.md](adr-spec.md) | What is being built and why: record how vepo behaves in daily use, locally, and report it with `vepo stats` |
| [MODULE-MAP.md](MODULE-MAP.md) | Where the code is, against `main` at `fac12cc` |
| [SLICE-LEDGER.md](SLICE-LEDGER.md) | 28 items in 22 waves |
| [items/](items/) | One file per item (`dog-01` to `dog-28`) |
| [REVIEW-2.md](REVIEW-2.md) | The second review and where each finding went |
| [deferred/](deferred/) | Everything cut from this ADR: the 62 tickets of revision 2, the answer to the first review, and what was learned |

## Status

**Draft, revision 3. Not reviewed.**

1. Revisions 1 and 2 were each reviewed CHANGES NEEDED. On 2026-12-14 the owner cut the ADR to metrics only.
2. Owner decisions 2, 4, 5, 6 and 8 in [adr-spec.md section 3](adr-spec.md#3-owner-decisions-human-led) are assumed, not answered. Decision 3 is settled by a measurement inside the work.
3. Item files are not GitHub issues (Mode B does not need them).

## Check the waves

```
node <ork checkout>/scripts/agent/footprint.mjs waves planning/adr-0001-dogfood-reliability/items --strict
```

Last result: `PASS 22 waves, 0 unserialized overlap(s)`.
