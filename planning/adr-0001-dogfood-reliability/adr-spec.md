# ADR 0001: Dogfooding and reliability

**Status:** Draft, revision 2. Not locked: owner decisions in section 3 are pending. Revision 1 was reviewed at `b3786dabe` (CHANGES NEEDED, 15 blocking findings); this revision answers them and has not itself been reviewed.
**Ceremony tier:** Tier C (data-loss protection, data-deleting maintenance, an install and rollback path)
**Module map:** [MODULE-MAP.md](MODULE-MAP.md) · **Slice ledger:** [SLICE-LEDGER.md](SLICE-LEDGER.md) · **Review answered:** [REVIEW-1.md](REVIEW-1.md)
**Source:** the owner's "Vepo dogfooding and reliability plan" (phases 1 to 6).

## 1. Problem & outcome

Make `vepo` safe to use as the default development environment across the owner's projects, and make everyday use feed the roadmap. When done, the tool itself answers: which build am I running; how much time does vepo add; where does it fall back; is it protecting my work; what should be fixed next; did the last release help.

It matters because one unguarded save already put 3,449 files into a Delta, and a development build can today replace the binary every other project depends on.

## 2. Non-goals

- Cloud telemetry or hosted analytics. Nothing leaves the machine.
- A graphical dashboard. New language support (fallbacks are measured, not fixed).
- Speculative performance rewrites.
- Merging or deploying what the weekly review proposes, without the owner.
- Changing the Delta storage model, unless an item demonstrates the need and stops for a decision.
- Fixing the VM and remote backends' HEAD check (it sees local staging only). The limit is tested and documented (decision 15).
- Making `vepo read` checkpoint a lease. It stays read-only (decision 12).
- A gate, labels or an issues board for `vepo` (ork Mode B).

## 3. Owner decisions (human-led)

"Assumed" is what the ledger is built on. Decisions 1 and 10 were answered by the owner on 2026-12-14; decision 2 was answered "not known". The rest are pending.

| # | Decision | Options | Cost / Risk | Assumed |
| --- | --- | --- | --- | --- |
| 1 | Changelog and docs per pull request | (a) every PR edits `CHANGELOG.md` and docs, as the plan says / (b) all at milestone close / (c) every PR adds a fragment `changelog.d/<item>.md`; the closing item compiles them and writes the user docs | (a) every item collides on one file: no parallel work. (b) nothing per PR. (c) changelog text ships with each PR; user docs still lag to milestone close, which departs from the plan | **(c), owner, 2026-12-14** |
| 2 | Install location | (a) `~/.local/share/vepo/versions/<sha>/`, `~/.local/bin/vepo` symlink / (b) elsewhere | (a) an existing binary there becomes version `pre-dogfood` | (a). The owner does not know where his current `vepo` is, so the installer finds it with `command -v vepo` and reports a `PATH` conflict instead of assuming (dog-26) |
| 3 | User-level settings | (a) `~/.config/vepo/config.toml`, environment overrides it / (b) environment only / (c) per-repo `vepo.toml` | (a) a new file; settings and data live under different roots (`~/.config`, `~/.local/share`). (b) nothing persists. (c) repeated per project and committed | (a) |
| 4 | Event storage design | append-only files or SQLite | Measured by dog-30 with a stated rule; the owner sees the numbers before dog-31 starts | by measurement |
| 5 | What happens to refused work | The disposition table in section 4 | Preserving more costs disk until discarded; preserving less loses work | the table |
| 6 | Automatic GC default | (a) off / (b) on with an off switch | (b) first unasked deletion happens on the daily machine | (a) |
| 7 | Thresholds and window | 100 changed, 50 deleted, 25% with a floor of 20, over a 60-second window per Delta | Too tight: prompts on refactors. Too loose: misses the next incident | as listed |
| 8 | This pull request | (a) never merged, kept as the record / (b) merge `planning/**` | — | undecided; nothing depends on it |
| 9 | Event retention deletes old event files by default | (a) yes, 90 days, own files only / (b) keep forever unless asked | (a) is the one thing that deletes by default; an exception to "nothing new deletes unasked". (b) grows without bound | (a) |
| 10 | Leases started by an older build | (a) a new client refuses to save through a daemon without the guard and says to restart the lease / (b) warn and save anyway | (a) after each upgrade, open leases must be restarted once. (b) the guard is silently absent exactly when it is assumed | **(a), owner, 2026-12-14** |
| 11 | FSKit mounts that stop with unsaved work | (a) copy changed files to recovery before teardown / (b) refuse interactive FSKit mounts while the guard is on | (a) needs a Mac proof with the extension. (b) removes a backend | (a) |
| 12 | `vepo read` | stays read-only / checkpoints a live lease first | The second makes a read able to trip a refusal | read-only |
| 13 | What MCP notes and stats can see | (a) the session's repository only / (b) all repositories | (b) lets any agent session read notes and aggregates from other projects | (a) |
| 14 | GC and `vepo undo` | Deltas named by op-log entries younger than N days are GC roots; N = 14 | Larger N keeps more; without it, automatic GC can shorten undo | 14 days |
| 15 | VM and remote backends | bulk guard applies; HEAD-guard limit documented and tested, not fixed here | A HEAD move inside a guest is not seen | as stated |

## 4. Design assumptions & invariants

- **Four publishers, one guard.** `run_in_virtual_checkout`, the daemon's `do_checkpoint`, the `vepo open` loop and the mount loop each feed one collector and one decision function before lifting. Coverage is proven by a publisher × trigger matrix (dog-14).
- **The guard judges distinct changes to one Delta within a window** (decision 7), not a single save: saves happen every poll, every watcher batch and every 15 seconds.
- **Thresholds fail closed.** An unreadable or invalid `[safety]` refuses saves; it never falls back to defaults or to off.
- **Order:** HEAD guard first; no flag bypasses it. An override approves one held set, identified by version; if the set changed, the override is refused.
- **Interactive asks, unattended refuses or holds.** Interactive means stdin and stderr are terminals. Prompts never happen under the publication lock.
- **A refusal is typed** on the lease wire: refused, unsupported and transport failure are different answers, and a refusal is never retried or followed by a discard.
- **Disposition of refused work (decision 5):**

  | Where | Refused work | Recovery record |
  | --- | --- | --- |
  | Ordinary `vepo run`, unattended | discarded with the Slot; the message says so and does not call a re-run equivalent | none |
  | Ordinary `vepo run`, declined at a terminal | checkout preserved | `preserved` |
  | Anything in a leased Slot (run, checkpoint, autosave, sync, end) | stays in the Slot, held | `held`, from the first refusal; becomes `preserved` if the daemon dies |
  | `vepo open`, `vepo mount` at exit | checkout preserved by rename | `preserved` |
  | FSKit mount at exit | changed files copied before teardown | `preserved` |

- **Publication is atomic with respect to GC:** the lock is held from the first blob written to the ref moved, on every publisher (dog-03).
- **Recovery is durable and create-only.** Intent is recorded before the rename. A record is bound to its repository and base. `restore` uses an atomic create-if-absent, never overwrites, and requires an explicit flag to import a tree that sits on another commit. Only `discard` deletes, after checking what it is about to delete.
- **No sweeper, GC mode or automatic cleanup removes a registered recovery**, and the proof is a restore afterwards.
- **Events hold numbers, booleans, times and closed enums.** No type in the schema can hold a string. Payloads are built by functions that take the rich value and return counts. Unknown values map to `other`.
- **Recording never fails or noticeably slows an operation:** under 1 ms median added per command, measured per command with recording on and off.
- **When a setting is unreadable, the cautious reading wins:** recording off; automatic GC off; saves refused.
- **One owner per event.** A leased run is one `run` event from the daemon, linked to the client's event by `parent_op`.
- **The report model lives in `vepo-core`** and is the only source for the CLI, MCP, the weekly script and the workload generator. `stats` and `notes` never write.
- **`vepo stats --storage` and `vepo gc` share one candidate computation.**
- **Versions are immutable; a switch is one `rename(2)`; there is never a moment without a `vepo`.**
- **Nothing deletes without a command unless turned on**, except event retention (decision 9).
- **New files are ignored by older builds.** Rolling back never loses access to preserved work: it is a plain directory at the printed path.
- **No new dependency, no `.github/**` change.** An item that needs either stops.

## 5. Named flows

- **`install`:** archive `<rev>` → build → smoke test in a scratch home → stage `versions/<sha>/` → lock → switch → list stale daemons and pinned integrations.
- **`rollback`:** switch to `previous`; no compiler runs.
- **`bulk-refused`** (unattended run), **`bulk-confirmed`** (terminal), **`bulk-held`** (lease, open, mount) → **`release`** by `--allow-bulk-save` for the held version.
- **`old-daemon`:** client asks `hello` → `unsupported` → client declines to save through it and says how to restart the lease.
- **`preserve`:** intent record → rename or copy → `preserved` → message with path and id. **`reconcile`** completes or cancels a half-done preserve.
- **`restore`:** diff shown → (foreign HEAD: explicit flag) → lift against recorded base → create-if-absent → record `restored`.
- **`record-event`:** typed payload → append; failure swallowed, bounded.
- **`auto-gc`:** policy says run → reservation → one detached ordinary `gc` → `gc` event. Never recursive.
- **`weekly-review`:** stats JSON + notes JSON for 7 days → at most three ranked recommendations → the owner decides.

## 6. Minimal schema & interface contracts

```text
vepo --version [--full]           -> vepo 0.1.0 (0ed7a5e, clean)
scripts/dogfood-install.sh <rev> | --rollback | --list [--strict]
vepo run <delta> --allow-bulk-save -- <cmd>      MCP vepo_run {allow_bulk_save}
vepo lease checkpoint <delta> --allow-bulk-save  vepo mount <delta> --allow-bulk-save
vepo recover [--all] | show <id> | diff <id> [--base <c>]
           | restore <id> [--into <name>] [--accept-foreign-head] | discard <id> [--yes] [--legacy]
vepo stats [--since <dur>|--all] [--performance|--coverage|--safety|--storage] [--compare <sha> <sha>] [--json]
vepo note "<text>" ; vepo notes [--since <dur>] [--resolved] [--all-repos] [--json] ; vepo notes resolve <id>
vepo setup --check-paths
MCP: vepo_note, vepo_notes, vepo_stats (session repository only) -> 24 tools

lease wire: + hello -> {protocol, capabilities[], build}; replies: ok | refused{reason, signal, counts, version} | unsupported
vepo.toml [safety]: bulk_changed_files=100 bulk_deleted_files=50 bulk_changed_percent=25
                    bulk_percent_min_files=20 bulk_window_secs=60
~/.config/vepo/config.toml: events="on" events_retention_days=90 undo_retention_days=14
                    auto_gc="off" auto_gc_max_store_gb=20 auto_gc_min_free_gb=10 auto_gc_min_interval="6h"
env: VEPO_DATA_DIR  VEPO_EVENTS  VEPO_AUTO_GC  VEPO_DOGFOOD_PREFIX
~/.local/share/vepo/: versions/<full sha>/  events/  recovery/  notes/
changelog.d/<item>.md: one fragment per pull request

event (all kinds): schema, time, build, repo_id, op_id, [parent_op], [peer_build], kind, payload
kinds: command run lease_checkpoint sync mount_save mcp_tool refused_save recovery gc storage
recovery record: schema, id, state(intent|preserved|held|restored|discarding|discarded|legacy),
                 repo, base?, delta?, reason, time, location
```

## 7. Risk & boundary triggers

`vepo` has no gate. Under ork's `orchestrate` skill, Mode B: a reviewer is never the author; two blind reviews where listed; hosted CI green at the reviewed head; no weakened check; each merge needs the owner's written yes.

- **Two reviews:** 43 of 62 items: everything on a save, recovery, GC, install or privacy path. The list errs wide on purpose. Single review: test harness, read-only reporting, arithmetic, scripts, docs.
- **Data / migration:** no store schema change is planned; `create_ref_if_absent` adds a function, not a table. New data lives in new directories.
- **Trust root:** none. **System pass:** not applicable.
- **Mac proof before merge (R5):** 9 items (installer, directory modes, FSKit, the macOS projector and sweeper, free-space, the storage-design measurement, overhead). The owner runs them; hosted macOS covers the rest.
- **Off by default (R6):** automatic GC. Exception by decision: event retention.
- **Existing tests that must keep their assertions (R8):** the MCP tool-set test; the `e2e` path-line checks for preserved worktrees; the no-capture semantics; `lifecycle_chaos` overlap guarantees; the store's dry-run-frees-nothing assertion; `perf_gate.py` thresholds.

## 8. Verification strategy

- **Harness first (wave 1):** dog-02 builds the 3,449-file incident, staggered writes and a store fixture from `e0d2e0c`.
- **Coverage:** the matrix test (dog-14) and a source check that fails on a new unreviewed `put_delta*` call site.
- **Races:** deterministic barriers between lift and publish (dog-03), reused by the destructive suite (dog-54).
- **Crash points:** kill at each step of preserve, handoff, discard and append.
- **Privacy:** schema types that cannot hold strings; marker tests against decoded events and raw files, through the real CLI, daemon and MCP writers.
- **Mutation:** dog-54 lists one mutation per protection, tried in a throwaway worktree.
- **Performance:** paired on/off per command (dog-41); `perf_gate.py` before and after instrumented items.
- **Mid-plan audit:** after milestone A and after dog-41, reconcile this spec against merged pull requests (drift log) and re-run the waves.

## 9. Done when (ADR-level)

1. `vepo --version --full` names the commit of the running build; the lease daemon and MCP server report theirs.
2. After `cargo build --release` in the checkout, and after a failed install, the installed link and binary hash are unchanged; `--rollback` runs no compiler (dog-26).
3. The harness's 3,449-file rewrite, at once or staggered, cannot enter a Delta through any row of the publisher × trigger matrix without a confirmation or `--allow-bulk-save` for that held set. `recover restore` is the one named exemption (dog-14).
4. A refactor over the thresholds saves with one confirmation or flag, and the next small save needs none.
5. Work refused in an interactive session or a lease is listed by `vepo recover` after Slot reuse, a kill at any step and every GC mode, and restores into a new Delta (dog-24).
6. A publish from any publisher concurrent with `vepo gc` leaves a readable Delta (dog-03, dog-54).
7. Each producer (CLI, daemon, open, mount, MCP) has a test with a successful and a failed operation that yields the expected events, counted once; eight concurrent writers lose none.
8. No event can contain a path, name, argument or error text: by type, and by marker tests through each real writer.
9. Median added time per command with recording on is under 1 ms on the hosted Linux runner and the owner's Mac (dog-41).
10. `vepo stats` reports overhead apart from execution, compares two builds like for like with byte-identical output for the same events, and marks small samples instead of giving a figure.
11. Reclaimable bytes in `vepo stats --storage` equal `vepo gc --dry-run`, and on a quiescent store equal what `vepo gc` frees, per category (dog-45, dog-46).
12. `vepo note "<text>"` is one command; an agent can do the same through MCP and cannot read another repository's notes.
13. Automatic GC, off, starts no process; on, removes known garbage and nothing the destructive suite protects, including what `undo` needs.
14. The weekly script reads a week of stats and notes, writes at most three ranked recommendations and nothing else, and the loop has been walked once with the owner (dog-62).

## 10. Spec drift log

| Date / PR | What changed | Why |
| --- | --- | --- |
| 2026-12-14, rev 1 | Draft from the owner's plan; 8 pull requests became 32 items | ork's 300-line limit |
| 2026-12-14, rev 2 | 32 items became 62. Guard moved from "five call sites" to four publishers with a window and a typed lease protocol. New items for three existing defects. Recovery made crash-safe, repo-bound and create-only. Event schema and report model defined before producers. GC estimate rebuilt. Automatic GC lost its byte budget and gained undo roots and a reservation. Changelog by fragments. Rebased onto `main` at `e0d2e0c` | Review of `b3786dabe`: 15 blocking findings, 15 of 32 items estimated over 300 lines. See [REVIEW-1.md](REVIEW-1.md) |
| 2026-12-14, rev 2 | Owner answered decisions 1 (c) and 10 (a). Decision 2: current install location unknown, so dog-26 detects it | Asked in chat |
| 2026-12-14, rev 2 | Deviations from the plan that remain: user docs at milestone close (decision 1); unattended refused runs discard (decision 5); automatic GC off (decision 6); first install must contain `0ed7a5e`, later ones are not checked | Stated so the owner can overrule each |
