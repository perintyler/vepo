# ADR 0001: Dogfooding and reliability

**Status:** Draft (not locked: owner decisions in section 3 are pending, and the fresh-session critic of ork `spec-adr` stage 3 has not run)
**Ceremony tier:** Tier C (data-loss protection, data-deleting maintenance, an install and rollback path)
**Module map:** [MODULE-MAP.md](MODULE-MAP.md)
**Slice ledger:** [SLICE-LEDGER.md](SLICE-LEDGER.md)
**Source:** the owner's "Vepo dogfooding and reliability plan" (phases 1 to 6), restated here as decisions.

## 1. Problem & outcome

Make `vepo` safe to use as the default development environment across the owner's projects, and make everyday use feed the roadmap. When this is done, six questions have an answer from the tool itself: which build am I running; how much time does vepo add; where does it fall back; is it protecting my work; what should be fixed next; did the last release help.

It matters because one unguarded save already put 3,449 files into a Delta, and a development build can today replace the binary every other project depends on.

## 2. Non-goals

- Cloud telemetry or hosted analytics. Nothing leaves the machine.
- A graphical dashboard.
- New language support. Fallbacks per language are measured here, not fixed.
- Speculative performance rewrites.
- Merging or deploying fixes that the weekly review proposes, without the owner.
- Changing the Delta storage model.
- A gate, labels or issues board for `vepo` (this runs under ork Mode B; see section 7).

## 3. Owner decisions (human-led)

| # | Decision | Options | Cost / Risk | Reversible? | Owner decision |
| --- | --- | --- | --- | --- | --- |
| 1 | Where changelog and docs changes land | (a) one closing item per milestone writes `CHANGELOG.md` and docs from each pull request's `Changelog:` line / (b) every pull request edits `CHANGELOG.md`, as the plan says | (a) the changelog lags a milestone by days. (b) every item overlaps on one file, so nothing can be built in parallel: 32 waves instead of 15 | Yes | Pending. Ledger assumes (a) |
| 2 | Install location | (a) `~/.local/share/vepo/versions/<sha>/` with `~/.local/bin/vepo` as a symlink, as the plan says / (b) another prefix | (a) an existing non-symlink binary there is moved aside once | Yes | Pending. Assumes (a). Needs: where is `vepo` installed today? |
| 3 | Where user-level settings live (events on or off, retention, automatic GC) | (a) `~/.config/vepo/config.toml` plus environment overrides / (b) environment variables only / (c) per-repo `vepo.toml` | (a) a new file format to keep. (b) nothing persists. (c) must be repeated in every project and is committed to them | Yes | Pending. Assumes (a) |
| 4 | Event storage | (a) append-only files / (b) SQLite | Decided by measurement in dog-12 (concurrency, query time, simplicity), as the plan asks. The losing design is not built | Yes, before stats ships | Delegated to dog-12; owner sees the numbers in its pull request |
| 5 | What a refused unattended `vepo run` does with its files | (a) keep discarding them, as today, and say so / (b) preserve them through the recovery registry | (a) a refused formatter run is simply re-run with the flag; cheap. (b) every refused run leaves a full tree until discarded | Yes | Pending. Assumes (a): the plan promises recovery for *interactive* saves only |
| 6 | Automatic GC default | (a) off by default; the owner turns it on in his config / (b) on by default with an off switch, as the plan's "users can disable" implies | (a) nothing is deleted unasked until trusted (ork R6). (b) first surprise deletion is on the daily machine | Yes | Pending. Assumes (a); flipping the default is a later item |
| 7 | Thresholds | 100 changed, 50 deleted, 25% with a floor of 20 | Too low: prompts on ordinary refactors. Too high: misses the next incident | Yes (config) | Proposed in the plan; tuned from events after milestone B |
| 8 | Merging the planning pull request | (a) keep it open as the record and never merge / (b) merge `planning/**` to `main` | (a) spec and ledger live on a branch. (b) planning files ship in the repository | Yes | Pending |

## 4. Design assumptions & invariants

- **One guard, five call sites.** A single pure function decides "bulk save"; `run`, lease checkpoint, lease end, `open` and `mount` call it. A test enumerates the call sites.
- **The guard judges the increment**, not the Delta: files whose content the Delta already holds do not count.
- **Order of refusals:** the HEAD guard is evaluated first and no flag bypasses it. `--allow-bulk-save` affects the bulk guard only, for one save.
- **Interactive asks, unattended refuses.** "Interactive" means stdin and stderr are terminals. MCP and daemons are unattended.
- **Recovery never overwrites.** `restore` creates a new Delta; `--into` an existing name is an error with no force flag. Only `discard` deletes.
- **Recovery data is not garbage.** No sweeper, GC mode or automatic cleanup removes a registered recovery.
- **Events hold no strings from the user's work.** No source, contents, file names, paths, raw arguments or raw error text. Categories are closed enums. Repositories and operations are opaque ids.
- **Recording never fails an operation** and adds under 1 ms at the median.
- **Notes are separate from events.** They hold the user's own text, stay local, and are not affected by the events switch.
- **`vepo stats --storage` and `vepo gc` share code**, so the reclaimable figure is what a cleanup frees.
- **Versions are immutable.** An installed `versions/<sha>/` is never written again; switching is one `rename(2)`.
- **Nothing new is on by default if it deletes.** Automatic GC ships off.
- **No new dependencies, no `.github/**` changes.** An item that needs either stops.

## 5. Named flows

- **`install`:** `dogfood-install.sh <rev>` → export `<rev>` → build → install to `versions/<sha>/` → smoke test → atomic switch → report daemons on older builds. Fails closed: any earlier failure leaves the current link.
- **`rollback`:** `--rollback` → switch link to the previous version; no compile.
- **`bulk-save-refused`:** capture → HEAD guard passes → bulk guard trips, unattended → nothing written to the Delta → message names the signal and the override.
- **`bulk-save-confirmed`:** same, at a terminal → ask once → `y` saves this increment.
- **`bulk-save-held`:** in `mount`, no terminal → edits held → released by `--allow-bulk-save`, or preserved on exit.
- **`preserve`:** an interactive session ends with a refused save → checkout moved aside → record written → message names the recovery id.
- **`restore`:** `recover restore <id> --into <name>` → lift preserved files against the recorded base → new Delta; record kept.
- **`record-event`:** operation ends → build typed event → append; any failure is swallowed.
- **`weekly-review`:** `stats --json` (7 days, current against previous build) + `notes --json` → ranked top three → report for approval. Changes nothing.
- **`auto-gc`:** command or daemon finishes → policy says run → one detached, rate-limited `vepo gc` under the existing locks → `gc` event.

## 6. Minimal schema & interface contracts

```text
vepo --version                  -> vepo 0.1.0 (0ed7a5e, clean)
scripts/dogfood-install.sh <rev> | --rollback | --list
vepo run <delta> --allow-bulk-save -- <cmd>
vepo lease checkpoint <delta> --allow-bulk-save
vepo mount <delta> --allow-bulk-save
vepo recover | show <id> | diff <id> | restore <id> [--into <name>] | discard <id> [--yes]
vepo stats [--since <dur> | --all] [--performance|--coverage|--safety|--storage] [--compare <sha> <sha>] [--json]
vepo note "<text>" ;  vepo notes [--since <dur>] [--all] [--json] ;  vepo notes resolve <id>
MCP tools: vepo_note, vepo_notes, vepo_stats ; vepo_run gains allow_bulk_save (default false)

vepo.toml (per repo)       [safety] bulk_changed_files=100 bulk_deleted_files=50
                                    bulk_changed_percent=25 bulk_percent_min_files=20
~/.config/vepo/config.toml events="on" events_retention_days=90
                           auto_gc="off" auto_gc_max_store_gb=.. auto_gc_min_free_gb=.. auto_gc_min_interval="6h"
env                        VEPO_DATA_DIR  VEPO_EVENTS=off  VEPO_AUTO_GC=off  VEPO_DOGFOOD_PREFIX (tests)

~/.local/share/vepo/
  versions/<full sha>/bin/vepo     immutable
  events/                          structured events (format decided in dog-12)
  recovery/                        one record per preserved checkout
  notes/                           user-authored notes

Event (every kind): schema, time, build{version, sha, dirty}, repo_id, op_id, kind, payload
kinds: command | run | lease_checkpoint | mcp_tool | refused_save | recovery | gc | storage
```

## 7. Risk & boundary triggers

`vepo` has no gate and no protocol labels. Under ork's `orchestrate` skill, Mode B, the quality rules stay in force without them: a reviewer is never the author (R3), two blind reviews for the rows below (R2), hosted CI green at the reviewed head (R4), no weakened checks (R8), and each merge needs the owner's written yes.

- **Two reviews:** the save guard and its callers (dog-03 to dog-06); recovery discard, restore and GC survival (dog-08 to dog-10); the installer (dog-02); the event store's privacy boundary and retention (dog-12, dog-13); storage estimate in the store (dog-23); automatic GC (dog-28, dog-29). 13 of 32 items.
- **Data / migration:** no store schema migration is planned. New data lives in new directories. An item that finds it needs one stops.
- **Trust root:** none (`.github/**` is in every item's Must not touch).
- **System pass:** not applicable (no root-installed service).
- **Mac proof:** hosted `macos-latest` runs the same suites. Only dog-02 needs the owner's Mac, after merge.
- **Off by default (R6):** automatic GC (`auto_gc = "off"`). Event recording is on by default with an off switch, as the plan asks; it deletes only its own files past retention.

## 8. Verification strategy

- **Unit / fast tier:** inline tests per new module (`save_guard`, `recovery`, `events`, `stats`, `notes`, `auto_gc`).
- **Integration:** one new file per item under `crates/vepo-cli/tests/`. Wave 1 to 3 include the 3,449-file reproduction (dog-04), so later items test against the real shape of the incident.
- **Privacy:** marker-string tests in dog-12, dog-14, dog-18 and dog-25: inputs carry a known string in a path, argument and error; the stored bytes must not.
- **Destructive operations:** dog-27 (tests only) must be green before dog-28 and dog-29 start; each of its tests is shown to fail under a named mutation.
- **Performance:** `events_bench` for the 1 ms budget; `scripts/perf_gate.py` before and after dog-15 and dog-17.
- **Mac / owner proof:** `./scripts/dogfood-install.sh main && vepo --version` on the owner's Mac.

## 9. Done when (ADR-level)

1. `vepo --version` names the commit and dirty state of the running build.
2. `cargo build --release` in the checkout leaves `~/.local/bin/vepo` resolving to the same file; a failed install does too; `--rollback` compiles nothing.
3. A reproduction of the 3,449-file save cannot enter a Delta without confirmation or `--allow-bulk-save`, on every write-back path.
4. A refactor over the thresholds still saves with one confirmation or flag.
5. Refused interactive work is listed by `vepo recover` after Slot reuse, a process kill and every GC mode, and restores into a new Delta.
6. Successful and failed operations from the CLI, lease daemon, mounts and MCP produce events; eight concurrent writers lose none.
7. No event contains a path, file name, argument or error text (automated).
8. Median recording overhead is under 1 ms, measured and written down.
9. `vepo stats` separates the user's command time from vepo's overhead, compares two builds reproducibly, and says "insufficient data" instead of guessing.
10. Reclaimable space in `vepo stats --storage` equals what `vepo gc` frees.
11. `vepo note "<text>"` is one command, and an agent can do the same through MCP.
12. Automatic GC, when on, removes no reachable data, active Slot or pending recovery; when off (the default), it starts nothing.
13. The weekly script produces at most three ranked recommendations from a week of stats and notes, and changes nothing.

## 10. Spec drift log

| Date / PR | What changed from the locked spec | Why |
| --- | --- | --- |
| 2026-12-14 | Draft from the owner's plan. The plan's 8 pull requests became 32 items | ork's limit of 300 non-test changed lines per item; one write-back path per guard item; docs moved to closing items (decision 1) |
| 2026-12-14 | Recovery after a refused *unattended* run is not built | The plan promises it for interactive saves; decision 5 asks |
| 2026-12-14 | Automatic GC ships off | ork R6; decision 6 asks |
