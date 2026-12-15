# Slice ledger: ADR 0001 (dogfooding and reliability)

32 draft items from [adr-spec.md](adr-spec.md), in the format of ork's `protocol/templates/item.md`. Each is one pull request of at most 300 non-test changed lines. The spec is a draft: no item starts before the owner decisions in its section 3 are answered.

## Waves

Computed by ork, not by hand:

```
node <ork>/scripts/agent/footprint.mjs waves planning/adr-0001-dogfood-reliability/items --strict
RESULT footprint PASS 15 waves, 0 unserialized overlap(s)
```

| Wave | Items | Milestone |
| --- | --- | --- |
| 1 | dog-01, dog-03, dog-07 | A |
| 2 | dog-02, dog-04, dog-12 | A, B |
| 3 | dog-05, dog-13 | A, B |
| 4 | dog-06, dog-20 | A, B |
| 5 | dog-08 | A |
| 6 | dog-09, dog-10 | A |
| 7 | dog-11, dog-14, dog-27 | A, B, C |
| 8 | dog-15, dog-17, dog-18 | B |
| 9 | dog-16, dog-19 | B |
| 10 | dog-21 | B |
| 11 | dog-22 | B |
| 12 | dog-23, dog-25 | B, C |
| 13 | dog-24, dog-26, dog-28, dog-30, dog-31 | B, C |
| 14 | dog-29 | C |
| 15 | dog-32 | C |

Items in one wave have disjoint `May touch` lists and can be built at the same time. The long single-item stretches (waves 5, 10, 11) are `crates/vepo-cli/src/main.rs`: every new subcommand or flag passes through it, so those items queue. The event-store items (dog-12, dog-13, dog-20) touch only `vepo-core` and can run ahead of milestone A if a worker is free; nothing that records or reports starts before dog-10.

## Items

| Item | Milestone | Plan phase | Done means | Depends on | Budget | Two reviews |
| --- | --- | --- | --- | --- | --- | --- |
| [dog-01](items/dog-01.md) | A | 1 | Every vepo binary reports the commit it was built from and whether the tree was dirty | — | 300 | no |
| [dog-02](items/dog-02.md) | A | 1 | scripts/dogfood-install.sh installs a chosen revision side by side and switches to it atomically | dog-01 | 300 | yes |
| [dog-03](items/dog-03.md) | A | 2.1 | One pure function decides whether an incremental save is a bulk save | — | 300 | yes |
| [dog-04](items/dog-04.md) | A | 2.1 | `vepo run` and MCP `vepo_run` refuse or confirm a bulk save | dog-01, dog-03 | 300 | yes |
| [dog-05](items/dog-05.md) | A | 2.1 | Lease checkpoint and lease end refuse a bulk save unless told otherwise | dog-04 | 300 | yes |
| [dog-06](items/dog-06.md) | A | 2.1 | `vepo open` and live mounts hold a bulk save until it is confirmed | dog-05 | 300 | yes |
| [dog-07](items/dog-07.md) | A | 2.2 | A persistent recovery registry records every preserved checkout | — | 300 | no |
| [dog-08](items/dog-08.md) | A | 2.2 | `vepo recover` lists, shows and discards recoveries, and every refusal registers one | dog-06, dog-07 | 300 | yes |
| [dog-09](items/dog-09.md) | A | 2.2 | `vepo recover diff` and `recover restore --into` bring refused work back as a new Delta | dog-08 | 300 | yes |
| [dog-10](items/dog-10.md) | A | 2.2 | Recovery data survives Slot reuse, process restart and GC | dog-08 | 300 | yes |
| [dog-11](items/dog-11.md) | A | 1-2 | Milestone A is documented: installer, bulk-save guard and recovery | dog-02, dog-09, dog-10 | 0 | no |
| [dog-12](items/dog-12.md) | B | 3 | A local event store records structured events safely from concurrent processes | dog-07 | 300 | yes |
| [dog-13](items/dog-13.md) | B | 3 | Event recording can be disabled, prunes itself after 90 days and costs under 1 ms | dog-12 | 300 | yes |
| [dog-14](items/dog-14.md) | B | 3 | Every CLI command records one event with its outcome and duration | dog-13, dog-10 | 300 | no |
| [dog-15](items/dog-15.md) | B | 3 | A run records its phases, its change counts and how each edit was lifted | dog-14 | 300 | no |
| [dog-16](items/dog-16.md) | B | 3 | Slot events say cold or warm, reused or rebuilt, and why | dog-15 | 300 | no |
| [dog-17](items/dog-17.md) | B | 3 | The lease daemon and live mounts record checkpoints, fallbacks and refused saves | dog-14 | 300 | no |
| [dog-18](items/dog-18.md) | B | 3 | The MCP server records one event per tool call | dog-14, dog-05 | 300 | no |
| [dog-19](items/dog-19.md) | B | 3 | Recovery, GC and store size are recorded | dog-15, dog-09 | 300 | no |
| [dog-20](items/dog-20.md) | B | 4 | A stats library turns events into a report model with tested percentiles | dog-13 | 300 | no |
| [dog-21](items/dog-21.md) | B | 4 | `vepo stats` prints the report, with windows, sections and JSON | dog-20, dog-19 | 300 | no |
| [dog-22](items/dog-22.md) | B | 4 | `vepo stats --compare <sha> <sha>` and the Opportunities list | dog-21 | 300 | no |
| [dog-23](items/dog-23.md) | B | 4 | `vepo stats --storage` reports what GC would actually reclaim | dog-22 | 300 | yes |
| [dog-24](items/dog-24.md) | B | 3-4 | Milestone B is documented: what is recorded, privacy, and `vepo stats` | dog-11, dog-16, dog-17, dog-18, dog-23 | 0 | no |
| [dog-25](items/dog-25.md) | C | 5.1 | `vepo note` records friction in one command; `vepo notes` lists and resolves | dog-22 | 300 | no |
| [dog-26](items/dog-26.md) | C | 5.1 | MCP tools `vepo_note`, `vepo_notes` and `vepo_stats` | dog-25, dog-18, dog-23 | 300 | no |
| [dog-27](items/dog-27.md) | C | 5.2 | Destructive-operation regression tests exist before any automatic cleanup | dog-10 | 0 | no |
| [dog-28](items/dog-28.md) | C | 5.2 | An automatic-GC policy decides when and how much to clean, and is off by default | dog-25, dog-27 | 300 | yes |
| [dog-29](items/dog-29.md) | C | 5.2 | Automatic GC runs in the background when the policy says so, and records what it did | dog-28, dog-23, dog-17 | 300 | yes |
| [dog-30](items/dog-30.md) | C | 6 | A weekly review script ranks the top three fixes from stats and notes | dog-25, dog-23 | 300 | no |
| [dog-31](items/dog-31.md) | C | 6 | Synthetic benchmark workloads are generated from recorded characteristics | dog-23 | 300 | no |
| [dog-32](items/dog-32.md) | C | 5-6 | Milestone C is documented: notes, MCP tools, automatic GC and the weekly review | dog-24, dog-26, dog-29, dog-30, dog-31 | 0 | no |

## Against the plan's eight pull requests

| Plan PR | Scope | Items | Plan estimate |
| --- | --- | --- | --- |
| 1 | Stable installer, rollback and build identity | dog-01, dog-02 | 0.5 to 1 day |
| 2 | Bulk-save protection | dog-03 to dog-06 | 1 to 2 days |
| 3 | Recovery registry and CLI | dog-07 to dog-10 | 1 to 2 days |
| 4 | Local event recording | dog-12 to dog-19 | 1 to 2 days |
| 5 | Stats and version comparisons | dog-20 to dog-23 | 1 to 2 days |
| 6 | Notes and MCP integration | dog-25, dog-26 | 0.5 to 1 day |
| 7 | Automatic GC | dog-27 to dog-29 | 1 to 2 days |
| 8 | Weekly review workflow | dog-30, dog-31 | 0.5 to 1 day |
| | Documentation and changelog, per milestone | dog-11, dog-24, dog-32 | (was inside each PR) |

The plan's estimates are kept as written; this ledger does not re-estimate them. Local event recording is the largest group (8 items), because each of the four processes that record is its own item.

## Milestones

| Milestone | Items | Ends with |
| --- | --- | --- |
| A: safe to use | dog-01 to dog-11 | The owner installs `main` with the installer on his Mac |
| B: measurable | dog-12 to dog-24 | A week of real events and the first `vepo stats` |
| C: continuous improvement | dog-25 to dog-32 | The first weekly report |

## Reconciliation

When an item stops or the owner changes a decision, update `adr-spec.md` section 10 and the affected item files in the same change, then re-run the `waves` command above and paste the new result here.
