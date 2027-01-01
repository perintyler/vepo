# Vepo research handoff · 18 December 2026, New York

**[PR #73](https://github.com/perintyler/vepo/pull/73) is open for review against main. Research is paused.** The PR contains the completed work through wave 10. Wave 11 has a frozen plan and unexecuted candidate fixtures. Keep them hidden from future authors.

## Starting a new session

1. Paste [FRESH SESSION.md](FRESH%20SESSION.md) into the new session to continue the goal.
2. The coordinator should read [RESUME.md](RESUME.md) and [VEPO PLAYBOOK.md](VEPO%20PLAYBOOK.md). The first deliverable is a timestamped work allocation, made blind.
3. Run [preflight.py](preflight.py) from the repository. Keep the wave 11 held fixtures out of the new session’s search context. No broad search across this folder.
4. Historical reports describe work before PR publication. This page supersedes their branch and publication status as of handoff.

## The mission

Discover whether Vepo can increase the amount of useful work independent agents can do together. Measure distinct, independently verified engineering progress against all resources consumed, including unsuccessful attempts, verification, coordination and human attention. Ask whether one improvement to Vepo makes subsequent improvements measurably cheaper.

Read [the original mission](MISSION.md), [the research synthesis](RESEARCH.md) and [the resumption guide](RESUME.md). The original mission describes an autonomous run. It remains paused until the owner resumes it.

## Current state

The main result is a reduction in repeated computation. For a fixed four-author verification workload, authenticated object acquisitions fell from 184 to 84. Sharing an immutable decision graph also reduced author inference on matched tasks. Across 23 comparisons of wider teams with a matched solo, three produced more accepted work, 13 tied and seven produced less. Several groups shared a solo or a fixture. No general productivity multiplier has been established.

The strongest next question is whether we can identify useful assignments **before** spending the inference. Choosing the best historical portfolios retrospectively worked. Applying a first-block choice to a repeat found only two of five available detections at the same budget. The paused study replaces this historical ranking with measurements of what current tests miss.

## What shipped for review

The [published branch](https://github.com/perintyler/vepo/tree/vepo/verified-contributions-576b0422) has four commits. The earlier reports describe the separate local exports that preceded publication. The table maps them to their cumulative PR commits.

| Change | Local study head | PR commit |
|---|---|---|
| Reuse authenticated trees within each syntax input | cb38b51 | [a5961ce](https://github.com/perintyler/vepo/commit/a5961cea3dcea87893e28bb04d84e7cb3193447c) |
| Validate process, queue, load and trace evidence | dd410d5 | [8c08df3](https://github.com/perintyler/vepo/commit/8c08df35ea4873a7fc28f74b401d20d9a4544f45) |
| Fix silently skipped crate checks for unusual filenames and Git errors | 2aafa86 | [897e961](https://github.com/perintyler/vepo/commit/897e96171f89d4717e285dad9c3a6ab54a59d185) |
| Add composition, diagnosis, editing and portfolio research | ea060c4 | [525bb7d](https://github.com/perintyler/vepo/commit/525bb7d41dd6ce97710304d7ec1aea943620d320) |

All 78 changed paths were checked against the original exports for content and executable mode. The PR was built from guarded Vepo revisions. The working Slot had 56 unrelated status entries that were excluded. The PR directory includes the [body](PR%2073/body.md), [GitHub snapshot](PR%2073/github.json), combined patch, ordered mailbox and exact commit IDs. The patch and mailbox are alternative ways of recovering the same code.

## Verification and remaining work

- All 24 flat composition orders agreed on these files. Do not extrapolate to overlapping edits. The [composition experiments](vepo-study/REPORT.md) found explicit counterexamples.
- The combined revision passed 75 research and 60 maintenance Python tests. The standalone syntax and selector exports passed separate direct workspace runs with 955 and 954 tests respectively, each with five ignored.
- The maintenance-plus-selector private Vepo run failed three lease-capture tests. Two reported nested macOS sandbox denial. All 23 lease-capture tests passed directly on the standalone selector. See [the final gate report](vepo-study/wave10/REPORT.md).
- **Before merging**, check GitHub for new reviews and checks, and run the full Rust gate on the exact combined head. No hosted checks were listed when the snapshot was taken. Linux and optional virtual filesystem execution remain unverified. The PR has not been merged.
- The [usage ledger](vepo-study/wave10/ledger.json) covers the completed study through its recorded cutoff. It omits subsequent handoff and wave 11 work. It cannot reconstruct a dollar bill, active human minutes or total machine use.

## Where to look

- [Research archive guide](vepo-study/START-HERE.md) gives replay commands. The extracted directory and research-v10.zip contain the same completed record. All 1,340 archived checksums passed. Some exercises run submitted Python code, so use a disposable environment.
- [Wave 9](vepo-study/wave9/REPORT.md) covers portfolio search and forecast failure. [Wave 10](vepo-study/wave10/REPORT.md) covers the real check-selection bug, independent review and repair.
- [Wave 11 plan](Paused%20wave%2011/PLAN.md) defines the next prospective study. Keep the held directory sealed through both allocation decisions.
