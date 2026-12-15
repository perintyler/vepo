# Planning: ADR 0001, dogfooding and reliability

Planning files only. No code changes. Written to the `ork` protocol (`perintyler/ork-1`: the `spec-adr` skill, `protocol/templates/adr-spec.md` and `protocol/templates/item.md`), run in Mode B because `vepo` has no gate.

| File | What it is |
| --- | --- |
| [MODULE-MAP.md](MODULE-MAP.md) | Stage 1. Where the code is, the invariants, the test commands, the risk paths. Paths checked against `main` at `b16bc0c` |
| [adr-spec.md](adr-spec.md) | Stage 2. The owner's plan as a specification: non-goals, 8 owner decisions, invariants, named flows, contracts, 13 Done-when lines |
| [SLICE-LEDGER.md](SLICE-LEDGER.md) | Stage 4. 32 items in 15 waves, the mapping to the plan's eight pull requests |
| [items/](items/) | One file per item (`dog-01` to `dog-32`), each with Done-when lines, May touch and Must not touch, budget, run, risk, dependencies and a stop condition |

## Status

**Draft.** Three things are open before any item starts:

1. **Owner decisions 1, 2, 3, 5, 6 and 8** in [adr-spec.md section 3](adr-spec.md#3-owner-decisions-human-led). The ledger is built on the assumed answer to each; a different answer changes the items named beside it.
2. **Stage 3 has not run.** `spec-adr` asks for an adversarial critic and pre-mortem in a fresh session that reads only the module map, the spec and ork's `RULES.md`. The spec is not locked until that is done and its findings are resolved.
3. **Item files are not issues.** Mode B does not need them. If the board is wanted, each file is already an issue body.

## Check the waves

```
node <ork checkout>/scripts/agent/footprint.mjs waves planning/adr-0001-dogfood-reliability/items --strict
```

Last result: `PASS 15 waves, 0 unserialized overlap(s)`.
