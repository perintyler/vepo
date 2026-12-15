# Where the second review's findings went

Review: [comment on pull request #2](https://github.com/perintyler/vepo/pull/2#issuecomment-7721166853), `CHANGES NEEDED at 7d62e6991`: of review 1's 15 findings, 4 fixed and 11 partly; 16 new blocking findings; 24 of 62 items still estimated over 300 lines; and "too big for a first daily installation".

The owner's response was to cut the ADR to its purpose, collecting metrics. Eleven of the sixteen findings are about work that is no longer here. They are not answered; they travel with that work in [deferred/DEFERRED.md](deferred/DEFERRED.md). Revision 3 has not been reviewed.

| # | Finding | In revision 3 |
| --- | --- | --- |
| 1 | Old leases need a safe exit before a switch | Deferred with the guard and installer. Nothing here refuses or retires a lease |
| 2 | Separate `unsupported` from other failures; stage the capability | Deferred. This ADR adds only optional fields to the lease wire (dog-14) and proves old and new binaries ignore them |
| 3 | Capture-off runs leave bytes for a later save; approval protocol | The defect is in the separate bug-fix pull request. The approval protocol is deferred |
| 4 | A slow writer beats the 60-second window | Deferred. The owner chose counting per session for when the guard returns. Here large saves are only counted, per save |
| 5 | Disposition table not true at activation | Deferred |
| 6 | Never cancel the last evidence of a dirty Slot; store identity | Recovery deferred. The per-store identity it asked for exists here for another reason (dog-07) |
| 7 | Held records need an owner and durable bytes | Deferred |
| 8 | Bind restore approval to content | Deferred |
| 9 | Green order for the incident proof and GC tests | Deferred |
| 10 | Decide what undo guarantees | Deferred with automatic GC |
| 11 | Reserve and recheck cleanup in the worker | Deferred |
| 12 | Specify event cardinality before recording | **Answered.** dog-04 fixes who writes each kind and the expected events per scenario, for same-build and mixed-build pairs. The client writes `run` because it executes the child; the daemon writes `save`. Failures are totalled from top-level events only. A daemon without event support is marked on the run. `run_in_virtual_checkout` returns phases on the error path (dog-11) |
| 13 | Test privacy at the real writers; retention on the chosen engine; path reuse | **Answered.** Field types are restricted at compile time (dog-03), not by inspecting a serialized description. Marker probes run through the real CLI, daemon, mount and MCP server, on raw, hex and base64 bytes and on decoded fields. The CLI probe is scoped to the events directory because notes store text on purpose. Retention is defined per engine (dog-08). `RepoId` derives from a random per-store identity, so a re-created repository at the same path is a different one (dog-07). No MCP tool reads anything (dog-27) |
| 14 | Freeze a usable model and inputs | **Answered.** dog-20 fixes types, units, nullability and ordering, with a golden fixture. Small samples and blob-only coverage give `null`. The model builder is a pure function of events, clock, current build and a live-size snapshot (dog-21). `previous` is the last other clean build seen. Selectors for dirty and unknown builds are defined (dog-23). The weekly script and workload generator that needed more fields are deferred |
| 15 | Prove the performance claim with the intended process settings | **Answered.** Matched daemons per arm, verified by event presence and absence, ABBA order, median of paired differences, exactly 1.0 ms fails (dog-18). Where it runs is owner decision 5: his Mac and one named Linux machine, output attached; CI is not changed |
| 16 | Installer state across interruptions | Deferred |

Also taken from the review:

- "Written against", not "rebased": the branch only adds files under `planning/`.
- Every item except the closing one ships a changelog fragment, and a manifest makes "every fragment" checkable (dog-28).
- The three module-map corrections (`slot remove`; the wire `sync` is inbound only; the MCP tool test checks a count, not names).
- Two reviews for the items that take free text or build payloads (dog-09 to dog-16, dog-25 to dog-27), and for the recording switch.
- dog-27 asserts the tool names and the new tool's input schema, not only the count.

Not taken: the review's suggested order for the guard and recovery work (it is recorded in the deferred notes, not acted on).
