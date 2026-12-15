# ADR 0001: Local metrics for vepo

**Status:** Draft, revision 3. Not locked. Revisions 1 and 2 were reviewed (CHANGES NEEDED at `b3786dabe` and at `7d62e6991`); this revision narrows the scope and has not been reviewed.
**Ceremony tier:** Tier C (a privacy boundary and a new on-disk format)
**Module map:** [MODULE-MAP.md](MODULE-MAP.md) · **Slice ledger:** [SLICE-LEDGER.md](SLICE-LEDGER.md) · **Deferred:** [deferred/DEFERRED.md](deferred/DEFERRED.md) · **Review 2 answered:** [REVIEW-2.md](REVIEW-2.md)
**Source:** the owner's "Vepo dogfooding and reliability plan", phases 1 (build identity), 3, 4 and part of 5.

## 1. Problem & outcome

The owner already uses `vepo` for most of his work. Nothing records how it behaves there. When this is done, the tool answers from its own local records: which build ran; how much time vepo adds beyond the user's command; where edits fall back from declaration-level to line-level lifting; what fails and how often; how often a save is unusually large; and whether one build is faster than the one before.

It matters because every other improvement in the plan (a save guard, recovery, automatic cleanup) should be chosen and judged from this evidence, and two rounds of planning them without it produced more open questions each time.

## 2. Non-goals

Each of these was in revision 2 and is deferred, with its tickets and review findings kept in [deferred/DEFERRED.md](deferred/DEFERRED.md):

- A bulk-save guard. Large saves are **counted** here, not blocked or warned about.
- Recovery (`vepo recover`) and any change to how refused work is kept.
- The installer. The docs give a one-line manual install.
- Automatic GC, and "reclaimable space" in the storage report.
- The weekly review script and synthetic workloads.
- Slot rebuild reasons; events for recovery.
- MCP tools that read notes or statistics.

Also not here: cloud telemetry of any kind; a dashboard; new language support; the three defects found on `main` during review (a separate pull request).

## 3. Owner decisions (human-led)

| # | Decision | Options | Cost / Risk | State |
| --- | --- | --- | --- | --- |
| 1 | Scope | metrics only / all five areas | — | **Metrics only. Owner, 2026-12-14** |
| 2 | Where user-level settings live | (a) `~/.config/vepo/config.toml`, with `VEPO_EVENTS` overriding / (b) environment only | (a) one new file. (b) nothing persists | Assumed (a) |
| 3 | Event store design | append-only daily files / SQLite | Decided by dog-05's measurement and stated rule; the owner sees the numbers in that pull request before dog-06 starts | By measurement |
| 4 | Old event files are deleted after 90 days by default | (a) yes / (b) keep until asked | (a) is the only thing here that deletes without a command, and only its own files. (b) grows without bound | Assumed (a). Pending |
| 5 | Where the overhead budget is proven | (a) the owner's Mac and one named Linux machine, output attached to the pull request / (b) a new CI job | (a) not repeatable by CI. (b) changes `.github/`, a trust root | Assumed (a) |
| 6 | What an agent can do through MCP | (a) write a note; read nothing / (b) also read notes and stats | (b) lets any agent session read user-level data | Assumed (a) |
| 7 | Changelog and docs | a fragment per pull request; user docs once, in the closing item | Docs lag the code until the end | **Owner, 2026-12-14** |
| 8 | Large-save flags | 100 changed, 50 deleted; fixed constants, not configurable | They only label events; changing them later relabels nothing already recorded | Assumed |
| 9 | This pull request | never merged, kept as the record / merge `planning/**` | — | Undecided; nothing depends on it |

## 4. Design assumptions & invariants

- **Local only.** No code path here opens a network connection.
- **Events hold numbers, booleans, times and closed enums, and the compiler enforces it.** A payload field's type must implement a sealed trait that strings, paths, byte arrays and vectors do not. Values from an open world map to `other` or `unknown`.
- **Paths are looked at in one place per producer** (a function from lifted operations to counts) and never leave it.
- **A repository is an opaque id** derived, with a per-machine random key, from a random per-store identity. Not from its path, name or any Delta.
- **When in doubt, do not record.** A setting that cannot be read turns recording off. With recording off, no file or directory is created by any instrumentation call.
- **Recording never fails an operation and is bounded:** `record` returns within 5 ms in every failure mode tested, and dropped events are counted.
- **Budget:** under 1 ms median added per command, recording on against off, measured per command with matched daemons.
- **Counting rules are fixed before producers exist** (dog-04): one `command` or `mcp_tool` per top-level invocation; one `run` per run, written by the process that executed the child; one `save` per publish attempt, written by the process that attempted it. Failures are totalled from the top-level events only.
- **Each event carries the build of the process that wrote it.** A leased run therefore can have a client and a daemon on different builds; the `run` says whether its daemon reports events, and stats keeps such runs apart.
- **Saves are recorded at all four publishers** (ordinary run, lease daemon, `vepo open`, live mount). If the last two are cut, the report lists them as not instrumented.
- **The report is one typed model in `vepo-core`**, built by a pure function from events, a clock, the current build and an optional live-size snapshot. Small samples give `null`, never a figure. Same inputs, same bytes.
- **`vepo stats` and `vepo notes` write nothing.**
- **Notes are the user's words:** stored apart from events, never copied into them, unaffected by the recording switch.
- **Older builds are unaffected** by the new files (`.vepo/store-id`, the data directory); proven with a binary built before the change.
- **No new dependency, no `.github/**` change.** An item that needs either stops.

## 5. Named flows

- **`record`:** operation ends → typed payload → `recording()`? → append → (once per process) maybe prune. Any failure: counted, swallowed.
- **`leased-run`:** client `command` → client runs child in the leased Slot → client asks daemon to checkpoint, passing its `op` → daemon writes `save` with `parent_op` → client writes `run`.
- **`autosave`:** daemon timer → something to save → `save` with origin `autosave`, no parent.
- **`stats`:** read window → aggregate → suppress small samples → model → text or JSON. Reads only.
- **`compare`:** pick `current` and `previous` clean builds → like-for-like keys → changes or `insufficient`.
- **`note`:** text → note file, linked to the latest event within 10 minutes.

## 6. Minimal schema & interface contracts

```text
vepo --version [--full]            -> vepo 0.1.0 (0ed7a5e, clean)
vepo stats [--since <dur>|--all] [--performance|--coverage|--safety|--storage]
           [--compare <build> <build>] [--json]
vepo note "<text>" ; vepo notes [--since <dur>] [--resolved] [--all-repos] [--json]
vepo notes resolve <id>
MCP: + vepo_note {text} -> {id}        (22 tools; write-only)

~/.config/vepo/config.toml:  events = "on"   events_retention_days = 90
env: VEPO_EVENTS=on|off   VEPO_DATA_DIR
~/.local/share/vepo/:  events/  notes/  key
<repo>/.vepo/store-id
lease wire: checkpoint request + optional "op"; reply + optional "events": true
changelog.d/<item>.md, changelog.d/MANIFEST

event header: schema, time, build{version, sha, dirty}, repo?, op, parent_op?
kinds:   command   mcp_tool   run   save   gc   storage
run:     backend, slot(cold|warm), leased, capture, phases{projection, execution, capture,
         lifting, publication, teardown}?, residual, total, exit, daemon_events
save:    origin(run|checkpoint|autosave|sync|end|open|mount), outcome(saved|refused_head|failed),
         journal|rescan(+reason), duration, added, modified, deleted, buckets,
         tiers[language][declaration|line|blob], large_changed, large_deleted
model:   schema, window, build, recording, instrumented_origins, data_quality,
         usage, performance[], overhead[], coverage[], reliability, storage, comparison, opportunities
```

## 7. Risk & boundary triggers

`vepo` has no gate. Under ork's `orchestrate` skill, Mode B: a reviewer is never the author; two blind reviews where listed; hosted CI green at the reviewed head; no weakened check; each merge needs the owner's written yes.

- **Two reviews (15 of 28):** the recording switch; every item that defines, builds or stores an event payload; retention; the notes store, its CLI and its MCP tool.
- **Single review:** build identity, the design measurement, run phase timing, leased-run linking, GC and storage sampling, the benchmark, all stats items, docs.
- **Data / migration:** no store schema change. One new file in `.vepo/` (`store-id`), ignored by older builds.
- **Trust root:** none. **System pass:** not applicable.
- **Mac run before merge (5 items):** build identity, directory modes, the design measurement, the overhead measurement, note file modes. The owner runs them.
- **Off by default (R6):** nothing here changes what a stored Delta means or what an older build can read. Recording is on by default as the plan asks. Retention deletes by default: decision 4.
- **Existing assertions that must survive (R8):** the MCP tool test in `e2e.rs` (strengthened from a count to the exact names); the `e2e` no-capture cases; `lifecycle_chaos`; `agent_contract`; `perf_gate.py` thresholds.

## 8. Verification strategy

- **Types first:** `compile_fail` tests show a string, path or byte field cannot be added to a payload.
- **Probes through real writers:** marker strings in names, paths, arguments, patterns, error messages and output, driven through the real CLI, lease daemon, mount and MCP server; events searched raw, as hex and as base64, and decoded against the documented field list.
- **Counting:** a table of expected events per scenario, for same-build and mixed-build client and daemon (dog-04), checked by each producer's tests.
- **Crash and failure:** kill during append and during pruning; read-only and full data directories.
- **Determinism:** golden model JSON and golden text from a checked-in event fixture and clock.
- **Performance:** paired on/off per command with verified arms (dog-18); `perf_gate.py` before and after the daemon item.
- **Compatibility:** a binary built at `e0d2e0c` against a store and a lease from the new code, and the reverse.
- **Audit:** after dog-18, reconcile this spec against the merged pull requests and re-run the waves.

## 9. Done when (ADR-level)

1. `vepo --version --full` names the commit and dirty state of the running build, and every event carries the build of the process that wrote it (dog-01, dog-03).
2. With recording off, by environment, by config, or by a config that cannot be read, no file is created anywhere by vepo's instrumentation (dog-02, dog-06, dog-07).
3. An event payload cannot contain a string, path or byte array (compile-time), and markers driven through the real CLI, daemon, mount and MCP server appear nowhere in the event files (dog-03, dog-09, dog-10, dog-13, dog-15, dog-16).
4. Each scenario in dog-04's table produces exactly the listed events, for same-build and mixed-build pairs; eight concurrent writers lose no acknowledged event (dog-06, dog-11 to dog-16).
5. Median added time per command with recording on is under 1.0 ms for each measured command, on the owner's Mac and one Linux machine, with the output attached (dog-18).
6. `vepo stats` reports run overhead apart from execution time, coverage per language by tier, failures by category, saves by outcome and the count of large saves, and gives `n/a` with the sample count instead of a figure below 20 samples (dog-21, dog-22).
7. `vepo stats --compare` compares two builds on matching keys only, and the same events and clock give byte-identical JSON (dog-23, dog-24).
8. `vepo stats` and `vepo notes` leave every file under the data directory and the repository unchanged (dog-22, dog-26).
9. `vepo note "<text>"` is one command; an agent can write a note through MCP and no MCP tool returns notes or statistics (dog-25 to dog-27).

## 10. Spec drift log

| Date | What changed | Why |
| --- | --- | --- |
| 2026-12-14, rev 1 | Draft from the owner's plan: 32 items across installer, save guard, recovery, events, stats, notes, automatic GC, weekly review | — |
| 2026-12-14, rev 2 | 62 items | Review 1: 15 blocking findings |
| 2026-12-14, rev 3 | 28 items, metrics only. Guard, recovery, installer, automatic GC and weekly script deferred. Large saves counted, not blocked. Storage report shows sizes only. MCP note tool is write-only. Written against `main` at `fac12cc` | Review 2: 16 blocking findings and "too big"; then the owner: the ADR is meant to collect metrics, he already uses vepo daily, do not complicate it |
| 2026-12-14, rev 3 | Three defects on `main` found by the reviews are handled in a separate pull request, not here | Owner |
