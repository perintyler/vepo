# Planning: ADR 0001, dogfooding and reliability

Planning files only. No code changes. Written to the `ork` protocol (`perintyler/ork-1`: the `spec-adr` skill, `protocol/templates/adr-spec.md` and `protocol/templates/item.md`), run in Mode B because `vepo` has no gate.

| File | What it is |
| --- | --- |
| [MODULE-MAP.md](MODULE-MAP.md) | Where the code is: the four publishers and how they are reached, invariants, test commands, risk paths. Against `main` at `e0d2e0c` |
| [adr-spec.md](adr-spec.md) | The owner's plan as a specification: non-goals, 15 owner decisions, invariants, named flows, contracts, 14 Done-when lines |
| [SLICE-LEDGER.md](SLICE-LEDGER.md) | 62 items in 32 waves, the mapping to the plan's eight pull requests, and the size |
| [items/](items/) | One file per item (`dog-01` to `dog-62`) |
| [REVIEW-1.md](REVIEW-1.md) | The review of revision 1 and how revision 2 answers each finding |

## Status

**Draft, revision 2.**

1. **Twelve of fifteen owner decisions are pending** (1 and 10 are answered; 2 is handled by detection) ([adr-spec.md section 3](adr-spec.md#3-owner-decisions-human-led)). The ledger is built on the assumed answer to each.
2. **Revision 1 was reviewed** at `b3786dabe`: CHANGES NEEDED. That review read the tickets and the code, so it was not the spec-only critic that `spec-adr` stage 3 describes. **Revision 2 has not been reviewed.**
3. **The work is several times larger than the plan estimated.** See the ledger.
4. Item files are not GitHub issues (Mode B does not need them).

## Check the waves

```
node <ork checkout>/scripts/agent/footprint.mjs waves planning/adr-0001-dogfood-reliability/items --strict
```

Last result: `PASS 32 waves, 0 unserialized overlap(s)`.
