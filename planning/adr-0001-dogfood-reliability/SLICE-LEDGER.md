# Slice ledger: ADR 0001 (dogfooding and reliability)

Revision 2. 62 draft items from [adr-spec.md](adr-spec.md), in the format of ork's `protocol/templates/item.md`, against `main` at `e0d2e0c`. Revision 1 had 32; the review estimated 15 of them over the 300-line limit and found missing work ([REVIEW-1.md](REVIEW-1.md)). No item starts before the owner decisions in the spec's section 3 are answered.

## Waves

```
node <ork>/scripts/agent/footprint.mjs waves planning/adr-0001-dogfood-reliability/items --strict
RESULT footprint PASS 32 waves, 0 unserialized overlap(s)
```

| Wave | Items | Milestone |
| --- | --- | --- |
| 1 | dog-01, dog-02, dog-04 | A |
| 2 | dog-03, dog-05, dog-06, dog-16, dog-25 | A |
| 3 | dog-07, dog-15, dog-17, dog-26, dog-29 | A, B |
| 4 | dog-08, dog-30, dog-44 | A, B |
| 5 | dog-09, dog-31 | A, B |
| 6 | dog-10, dog-32 | A, B |
| 7 | dog-11, dog-42 | A, B |
| 8 | dog-12, dog-43 | A, B |
| 9 | dog-13 | A |
| 10 | dog-14, dog-18 | A |
| 11 | dog-19, dog-20 | A |
| 12 | dog-21 | A |
| 13 | dog-22 | A |
| 14 | dog-23 | A |
| 15 | dog-24 | A |
| 16 | dog-27 | A |
| 17 | dog-28, dog-33 | A, B |
| 18 | dog-34, dog-36 | B |
| 19 | dog-35 | B |
| 20 | dog-37, dog-38 | B |
| 21 | dog-39 | B |
| 22 | dog-40 | B |
| 23 | dog-41, dog-45 | B |
| 24 | dog-46, dog-54 | B, C |
| 25 | dog-47, dog-48 | B |
| 26 | dog-49, dog-51 | B, C |
| 27 | dog-50, dog-52, dog-60 | B, C |
| 28 | dog-53, dog-55, dog-59, dog-61 | C |
| 29 | dog-56 | C |
| 30 | dog-57 | C |
| 31 | dog-58 | C |
| 32 | dog-62 | C |

The tool proves only that items in one wave touch disjoint files. What it cannot see, and the orchestrator must hold:

- **`main.rs` serializes 27 items.** That is why there are 32 waves; waves 12 to 16 and 29 to 31 hold one item each.
- **Shared rules across parallel items.** dog-04 (wave 1) and dog-16 (wave 2) share the refusal reasons: dog-16 defines the enum in `vepo-core` and dog-04's signals must map onto it, so whichever merges second adapts. dog-25 uses the build-id rules of dog-01.
- **One owner per event.** dog-34, dog-36 and dog-39 all observe a leased MCP run; the spec says who records what.
- **Report fields are fixed in dog-43** before dog-46, dog-49, dog-53, dog-58, dog-59 and dog-60 fill or read them. A change to the model after dog-43 means re-checking those.
- **dog-54 gates dog-57 and dog-58.** No automatic cleanup is built before the destructive suite is green.
- **The installer is not used on the daily machine before dog-27** and its Mac runs.

Re-run the command above after every split or footprint change and paste the result here.

## Items

Estimates are non-test changed lines, judged from reading the code and from the review's figures. None is measured. Any item whose worker finds it will exceed 300 stops and is split.

| Item | Milestone | Plan phase | Done means | Depends on | Estimate | Two reviews | Mac run |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [dog-01](items/dog-01.md) | A | 1 | Every vepo binary carries a full build identity and prints a short one | — | 150 | yes | no |
| [dog-02](items/dog-02.md) | A | 2 | A shared test harness reproduces the incident and drives every save path | — | 0 | no | no |
| [dog-03](items/dog-03.md) | A | 2 | `vepo open`, `vepo mount` and batch edits publish under the publication lock, and a failed publish is an error | dog-01 | 220 | yes | no |
| [dog-04](items/dog-04.md) | A | 2.1 | One function decides whether a change set is a bulk save, from thresholds that fail closed | — | 200 | yes | no |
| [dog-05](items/dog-05.md) | A | 2.1 | A collector computes the real incremental change set, and a burst window survives polling | dog-04 | 260 | yes | no |
| [dog-06](items/dog-06.md) | A | 2.1 | The lease daemon answers with typed replies and says what it is | dog-01 | 230 | yes | no |
| [dog-07](items/dog-07.md) | A | 2.1 | Clients never retry a refused save, and will not save through a daemon that cannot guard | dog-06, dog-03 | 260 | yes | no |
| [dog-08](items/dog-08.md) | A | 2.1 | The lease daemon guards every checkpoint, including autosave, and holds what it refuses | dog-07, dog-05, dog-02 | 280 | yes | no |
| [dog-09](items/dog-09.md) | A | 2.1 | Lease end, sync, Slot removal and orphan retirement respect a held save; one flag releases it | dog-08 | 260 | yes | no |
| [dog-10](items/dog-10.md) | A | 2.1 | An ordinary `vepo run` refuses or confirms a bulk save | dog-09, dog-05, dog-02 | 240 | yes | no |
| [dog-11](items/dog-11.md) | A | 2.1 | Leased runs from the CLI and from MCP go through the daemon's guard, and `capture: false` publishes nothing | dog-10 | 230 | yes | no |
| [dog-12](items/dog-12.md) | A | 2.1 | `vepo open` holds a bulk save until it is confirmed | dog-11 | 200 | yes | no |
| [dog-13](items/dog-13.md) | A | 2.1 | Live mounts hold a bulk save, release it on request, and drain on stop | dog-12 | 260 | yes | no |
| [dog-14](items/dog-14.md) | A | 2.1 | A matrix test covers every publisher and every trigger | dog-13 | 0 | yes | no |
| [dog-15](items/dog-15.md) | A | 2.2 | The store can create a named Delta only if the name is free | dog-03 | 80 | yes | no |
| [dog-16](items/dog-16.md) | A | 2.2 | Recovery records are durable, private and bound to a repository | dog-01 | 250 | yes | yes |
| [dog-17](items/dog-17.md) | A | 2.2 | Preserving a checkout survives a kill at any point, and old recovery folders are reconciled | dog-16 | 240 | yes | no |
| [dog-18](items/dog-18.md) | A | 2.2 | Every interactive refusal that ends a session registers a recovery | dog-17, dog-13 | 220 | yes | no |
| [dog-19](items/dog-19.md) | A | 2.2 | FSKit mounts and dying lease daemons hand refused work to recovery too | dog-18 | 280 | yes | yes |
| [dog-20](items/dog-20.md) | A | 2.2 | `vepo recover` and `vepo recover show <id>` list what is waiting | dog-18 | 200 | no | no |
| [dog-21](items/dog-21.md) | A | 2.2 | `vepo recover discard <id>` deletes only what the record owns | dog-20 | 180 | yes | no |
| [dog-22](items/dog-22.md) | A | 2.2 | `vepo recover diff <id>` shows exactly what a restore would bring back | dog-21 | 250 | yes | no |
| [dog-23](items/dog-23.md) | A | 2.2 | `vepo recover restore <id> --into <name>` creates a new Delta and never overwrites one | dog-22, dog-15 | 240 | yes | no |
| [dog-24](items/dog-24.md) | A | 2.2 | Recovery data survives Slot reuse, kills at every step, and every GC mode | dog-23, dog-19 | 190 | yes | yes |
| [dog-25](items/dog-25.md) | A | 1 | The installer builds a revision outside the working tree and stages an immutable version | dog-01 | 180 | yes | yes |
| [dog-26](items/dog-26.md) | A | 1 | The installer switches atomically, keeps history, and rolls back without compiling | dog-25 | 170 | yes | yes |
| [dog-27](items/dog-27.md) | A | 1 | After a switch, the installer reports processes and integrations still on another build | dog-26, dog-24 | 190 | yes | no |
| [dog-28](items/dog-28.md) | A | 1-2 | Milestone A is documented and its changelog compiled | dog-14, dog-27 | 0 | no | no |
| [dog-29](items/dog-29.md) | B | 3 | The event schema is typed, closed, and has a checked catalog | dog-16 | 260 | yes | no |
| [dog-30](items/dog-30.md) | B | 3 | Append-only files and SQLite are measured against each other | dog-29 | 0 | no | yes |
| [dog-31](items/dog-31.md) | B | 3 | The event store appends safely from many processes and identifies repositories without naming them | dog-30 | 280 | yes | no |
| [dog-32](items/dog-32.md) | B | 3 | Recording can be turned off for good, and prunes itself after 90 days | dog-31 | 230 | yes | no |
| [dog-33](items/dog-33.md) | B | 3 | Every CLI invocation records one `command` event, however it exits | dog-32, dog-27 | 260 | yes | no |
| [dog-34](items/dog-34.md) | B | 3 | An ordinary run reports six phases, on success and on failure | dog-33 | 230 | no | no |
| [dog-35](items/dog-35.md) | B | 3 | A run reports what changed and how each edit was lifted | dog-34 | 200 | yes | no |
| [dog-36](items/dog-36.md) | B | 3 | The lease daemon records checkpoints, syncs, autosaves, holds, and leased runs | dog-33, dog-24 | 250 | yes | no |
| [dog-37](items/dog-37.md) | B | 3 | `vepo open` and live mounts record their saves and holds | dog-35 | 180 | yes | no |
| [dog-38](items/dog-38.md) | B | 3 | Run and lease events say whether the Slot was cold, warm, reused or rebuilt, and why | dog-36, dog-35 | 240 | no | yes |
| [dog-39](items/dog-39.md) | B | 3 | The MCP server records one event per request, including malformed ones | dog-37, dog-36 | 200 | yes | no |
| [dog-40](items/dog-40.md) | B | 3 | Recovery actions, GC runs and a daily storage sample are recorded | dog-39, dog-38 | 220 | yes | no |
| [dog-41](items/dog-41.md) | B | 3 | Recording overhead is measured per command, on and off, on a named runner | dog-40 | 180 | no | yes |
| [dog-42](items/dog-42.md) | B | 4 | A stats reader computes windows and percentiles correctly | dog-32 | 200 | no | no |
| [dog-43](items/dog-43.md) | B | 4 | The report model is defined once, with every section's fields, in `vepo-core` | dog-42 | 270 | no | no |
| [dog-44](items/dog-44.md) | B | 4 | GC can compute what it would delete without locking writers or deleting | dog-15 | 240 | yes | no |
| [dog-45](items/dog-45.md) | B | 4 | `vepo gc --dry-run` reports real numbers, by category | dog-44, dog-40 | 260 | yes | no |
| [dog-46](items/dog-46.md) | B | 4 | The report's storage section uses GC's own estimate | dog-45, dog-43 | 180 | no | no |
| [dog-47](items/dog-47.md) | B | 4 | `vepo stats` prints the report | dog-46 | 230 | no | no |
| [dog-48](items/dog-48.md) | B | 4 | Two builds are compared like for like | dog-46 | 220 | no | no |
| [dog-49](items/dog-49.md) | B | 4 | `vepo stats --compare` and the Opportunities list | dog-48, dog-47 | 200 | no | no |
| [dog-50](items/dog-50.md) | B | 3-4 | Milestone B is documented and its changelog compiled | dog-28, dog-41, dog-49 | 0 | no | no |
| [dog-51](items/dog-51.md) | C | 5.1 | Notes are stored apart from events, with the context they were written in | dog-48 | 190 | yes | no |
| [dog-52](items/dog-52.md) | C | 5.1 | `vepo note`, `vepo notes` and `vepo notes resolve` | dog-51, dog-49 | 150 | no | no |
| [dog-53](items/dog-53.md) | C | 5.1 | MCP tools `vepo_note`, `vepo_notes` and `vepo_stats`, scoped to the session's repository | dog-52, dog-39 | 240 | yes | no |
| [dog-54](items/dog-54.md) | C | 5.2 | Destructive-operation tests prove what GC must never remove, with a mutation for each | dog-45, dog-24 | 0 | yes | no |
| [dog-55](items/dog-55.md) | C | 5.2 | GC keeps what `undo` needs and deletes only after a complete mark | dog-54, dog-52 | 200 | yes | no |
| [dog-56](items/dog-56.md) | C | 5.2 | The automatic-GC policy decides run or skip, and is off unless turned on | dog-51, dog-55 | 170 | yes | yes |
| [dog-57](items/dog-57.md) | C | 5.2 | A single background cleanup can be reserved, run, and recovered from | dog-56 | 230 | yes | no |
| [dog-58](items/dog-58.md) | C | 5.2 | When enabled, commands and the lease daemon trigger a cleanup, and it is recorded | dog-57, dog-40 | 220 | yes | no |
| [dog-59](items/dog-59.md) | C | 6 | A weekly review script ranks at most three fixes from a week of stats and notes | dog-52 | 240 | no | no |
| [dog-60](items/dog-60.md) | C | 6 | Synthetic workloads are generated from the report's workload section | dog-49 | 220 | no | no |
| [dog-61](items/dog-61.md) | C | 6 | `perf_gate.py` can run a generated workload | dog-60, dog-41 | 150 | no | no |
| [dog-62](items/dog-62.md) | C | 5-6 | Milestone C is documented, and the weekly loop is rehearsed once with the owner | dog-50, dog-53, dog-58, dog-59, dog-61 | 0 | no | owner |

## Against the plan's eight pull requests

| Plan PR | Scope | Items | Plan estimate |
| --- | --- | --- | --- |
| 1 | Stable installer, rollback, build identity | dog-01, dog-25 to dog-27 | 0.5 to 1 day |
| 2 | Bulk-save protection | dog-02 to dog-14 | 1 to 2 days |
| 3 | Recovery registry and CLI | dog-15 to dog-24 | 1 to 2 days |
| 4 | Local event recording | dog-29 to dog-41 | 1 to 2 days |
| 5 | Stats and version comparisons | dog-42 to dog-49 | 1 to 2 days |
| 6 | Notes and MCP integration | dog-51 to dog-53 | 0.5 to 1 day |
| 7 | Automatic GC | dog-54 to dog-58 | 1 to 2 days |
| 8 | Weekly review workflow | dog-59 to dog-61 | 0.5 to 1 day |
| | Docs and changelog per milestone | dog-28, dog-50, dog-62 | (inside each PR) |

**The plan's 6.5 to 13 days no longer describes this work.** The item estimates sum to about 12,000 non-test lines across 62 reviewed pull requests, 43 of them with two reviews and 9 with a Mac run by the owner. Bulk-save protection alone is 13 items because the save paths are four publishers and eleven triggers, not one function. This ledger does not put a new number of days on it; that depends on how many workers run and how fast the owner answers.

## Milestones

| Milestone | Items | Ends with |
| --- | --- | --- |
| A: safe to use | dog-01 to dog-28 | The owner installs `main` with the installer on his Mac, with every lease restarted |
| B: measurable | dog-29 to dog-50 | A week of real events and the first `vepo stats` |
| C: continuous improvement | dog-51 to dog-62 | One weekly loop walked with the owner |

If milestone A must shrink, the order of value is: dog-03 (an existing data-loss race), dog-06 to dog-11 (the lease path, which is where daily clients save), dog-04 and dog-05, then the editors, then recovery, then the installer's inventory.
