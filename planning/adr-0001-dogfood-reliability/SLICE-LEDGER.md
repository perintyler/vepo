# Slice ledger: ADR 0001 (local metrics for vepo)

Revision 3. 28 draft items from [adr-spec.md](adr-spec.md), in the format of ork's `protocol/templates/item.md`, written against `main` at `fac12cc` (the branch itself is not rebased; it only adds files under `planning/`).

Revisions 1 and 2 planned five things at once and were each reviewed CHANGES NEEDED. On 2026-12-14 the owner cut the ADR to its purpose, collecting metrics from daily use. What left is in [deferred/DEFERRED.md](deferred/DEFERRED.md).

## Waves

```
node <ork>/scripts/agent/footprint.mjs waves planning/adr-0001-dogfood-reliability/items --strict
RESULT footprint PASS 22 waves, 0 unserialized overlap(s)
```

| Wave | Items |
| --- | --- |
| 1 | dog-01 |
| 2 | dog-02 |
| 3 | dog-03 |
| 4 | dog-04 |
| 5 | dog-05 |
| 6 | dog-06 |
| 7 | dog-07 |
| 8 | dog-08, dog-09, dog-19 |
| 9 | dog-10, dog-20 |
| 10 | dog-11, dog-21 |
| 11 | dog-12, dog-23 |
| 12 | dog-13, dog-25 |
| 13 | dog-14 |
| 14 | dog-15 |
| 15 | dog-16 |
| 16 | dog-17 |
| 17 | dog-18 |
| 18 | dog-22 |
| 19 | dog-24 |
| 20 | dog-26 |
| 21 | dog-27 |
| 22 | dog-28 |

This is close to one queue, by construction: the event contract, the store and each producer build on the one before, and most touch `crates/vepo-core/src/lib.rs` or `crates/vepo-cli/src/main.rs`. A second worker can take the stats items (dog-19 to dog-21, dog-23, dog-25) once dog-07 has merged. Nothing else is worth parallelizing.

What the tool cannot see:

- **dog-04 fixes who writes each event.** dog-11 to dog-16 must match its table; a producer that needs a different rule changes dog-04's document and test first.
- **dog-20 fixes the report's shape.** dog-22 and dog-24 render it; a field added later means regenerating both golden files in the same pull request.
- **Two producer items wait on the bug-fix pull request** that is being prepared separately: dog-14 (capture-off leased runs) and dog-16 (`vepo open` and `vepo mount` publication). They rebase on it.
- **dog-16, dog-25, dog-26 and dog-27 can be cut** without affecting the rest. Cutting one removes it from `changelog.d/MANIFEST` in dog-28.

## Items

Estimates are non-test changed lines, judged from reading the code and from the second review's per-item figures. None is measured. An item whose worker finds it will pass 300 stops and is split.

| Item | Group | Done means | Depends on | Estimate | Two reviews | Mac run |
| --- | --- | --- | --- | --- | --- | --- |
| [dog-01](items/dog-01.md) | Identity | Every vepo binary carries a build identity and prints a short one | — | 245 | no | yes |
| [dog-02](items/dog-02.md) | Identity | A per-user data directory, a user config file, and the recording switch | dog-01 | 200 | yes | yes |
| [dog-03](items/dog-03.md) | Event contract | Event fields can only be numbers, booleans, times and closed enums, enforced by the compiler | dog-02 | 250 | yes | no |
| [dog-04](items/dog-04.md) | Event contract | The event kinds, who writes each, and how many: one catalog, checked | dog-03 | 260 | yes | no |
| [dog-05](items/dog-05.md) | Event store | Append-only files and SQLite are measured against each other | dog-04 | 0 | no | yes |
| [dog-06](items/dog-06.md) | Event store | Events are appended safely from many processes and read back in order | dog-05 | 250 | yes | no |
| [dog-07](items/dog-07.md) | Event store | Repositories and operations are identified without naming them | dog-06 | 190 | yes | no |
| [dog-08](items/dog-08.md) | Event store | Events older than the retention are removed, safely, by one process at a time | dog-07 | 150 | yes | no |
| [dog-09](items/dog-09.md) | Producers | Every CLI invocation that returns normally records one `command` event | dog-07 | 220 | yes | no |
| [dog-10](items/dog-10.md) | Producers | Commands that fail or exit directly still record one event, with a category | dog-09 | 200 | yes | no |
| [dog-11](items/dog-11.md) | Producers | An ordinary run reports its phases, on success and on failure | dog-10 | 250 | no | no |
| [dog-12](items/dog-12.md) | Producers | An ordinary run's save reports what changed and how each edit was lifted | dog-11 | 235 | yes | no |
| [dog-13](items/dog-13.md) | Producers | The lease daemon records every save it attempts: checkpoint, autosave, sync and end | dog-12 | 260 | yes | no |
| [dog-14](items/dog-14.md) | Producers | A leased run is one `run` event from the client, linked to the daemon's save | dog-13 | 220 | no | no |
| [dog-15](items/dog-15.md) | Producers | The MCP server records one event per request and one per run it executes | dog-14 | 280 | yes | no |
| [dog-16](items/dog-16.md) | Producers | `vepo open` and live mounts record their saves | dog-15 | 200 | yes | no |
| [dog-17](items/dog-17.md) | Producers | `vepo gc` and a daily storage sample are recorded | dog-16 | 190 | no | no |
| [dog-18](items/dog-18.md) | Producers | Recording overhead is measured per command, with recording on and off | dog-17 | 255 | no | yes |
| [dog-19](items/dog-19.md) | Stats | Windows and percentiles are computed correctly | dog-07 | 210 | no | no |
| [dog-20](items/dog-20.md) | Stats | The report model is a fixed, versioned type with a golden fixture | dog-19 | 230 | no | no |
| [dog-21](items/dog-21.md) | Stats | The model is built from events, a clock, the current build and an optional storage snapshot | dog-20 | 240 | no | no |
| [dog-22](items/dog-22.md) | Stats | `vepo stats` prints the report | dog-21, dog-18 | 265 | no | no |
| [dog-23](items/dog-23.md) | Stats | Two builds are compared like for like | dog-21 | 250 | no | no |
| [dog-24](items/dog-24.md) | Stats | `vepo stats --compare` and a short Opportunities list | dog-23, dog-22 | 245 | no | no |
| [dog-25](items/dog-25.md) | Notes | Notes are stored apart from events | dog-23 | 220 | yes | yes |
| [dog-26](items/dog-26.md) | Notes | `vepo note`, `vepo notes` and `vepo notes resolve` | dog-25, dog-24 | 165 | yes | no |
| [dog-27](items/dog-27.md) | Notes | An agent can write a note through MCP, and can read nothing | dog-26 | 130 | yes | no |
| [dog-28](items/dog-28.md) | Finish | The work is documented, the changelog compiled, and the ADR's claims tied to tests | dog-27, dog-08 | 0 | no | no |

28 items, about 5,800 estimated lines, 15 with two reviews, 5 with a run on the owner's Mac. I told the owner "roughly 20 tickets and 5,000 lines" before splitting to stay under 300 lines each; this is the result.

## Against the plan

| Plan phase | In this ADR | Items |
| --- | --- | --- |
| 1. Stable installation | Build identity only. The installer is deferred; the docs give a one-line manual install | dog-01, dog-28 |
| 2. Data-loss protection and recovery | Deferred. Large saves are counted, not blocked | dog-04, dog-12, dog-21 |
| 3. Local observability | All of it, except Slot rebuild reasons and recovery events | dog-02 to dog-18 |
| 4. `vepo stats` | All of it, except "reclaimable" storage | dog-19 to dog-24 |
| 5. Friction reporting and automatic GC | Notes and a write-only MCP note tool. Automatic GC deferred | dog-25 to dog-27 |
| 6. Weekly improvement loop | A half-page routine in the docs. The script and synthetic workloads are deferred | dog-28 |
