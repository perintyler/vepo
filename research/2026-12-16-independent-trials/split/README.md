# Take the workspace save fix first

Apply [02-W.patch](patches/02-W.patch) alone on `6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b`. A switch can say it saved work while garbage collection has already deleted the bytes. Four controlled failures make this the clearest small fix. Review [01-F.patch](patches/01-F.patch) in parallel. It deliberately breaks verified-publication automation and deserves its own release notice. Keep that automation blocked. Dropping verification flags changes its guarantee.

The larger change separates running a check from proving which Git tree a command exercised. It refuses verified publication, pins ordered inputs, runs diagnostics in fresh directories and changes how mutable workspaces, capture, warm reuse and rebase handle files, modes and links. A private directory still cannot establish what a child actually read.

## What can move

Each standalone result used the original base with only the named patch. Counts refer to focused debug tests on one arm64 macOS machine. The rows overlap.

| Patch | Responsibility and dependencies | Evidence |
|---|---|---|
| [W](patches/02-W.patch) standalone | Hold the publication lock from the first outgoing blob through save, release on refusal, avoid staging during inspection. | [12 passed](evidence/W-race.log), including all seven new workspace cases. |
| [F](patches/01-F.patch) standalone | Refuse queue publication and every verified land selector with exit 6. Keep ordinary and explicit HEAD-guarded land. Mark diagnostic JSON ineligible and update CLI, MCP, docs and tests. | [3 new](evidence/F-boundary.log) and [5 changed](evidence/F-changed.log) passed. F does not fix stale inputs or observe mutations. |
| [P](patches/03-P.patch) standalone | Resolve each distinct spelling once and reuse ordered inputs through composition and repair. | [3 passed](evidence/P-compose.log). The repeated-name test moves the ref and shadows its ID. Atomicity across names is unproven. |
| [R-solo](patches/alt/R-solo.patch) standalone | Move the typed Git leaf reader, rebase transformation, spec, minimal fixture and link tests together. | [7 new](evidence/solo-boundary.log) and [10 existing](evidence/solo-rebase.log) passed. The [same tests on old rebase](evidence/oldRebase-boundary.log) failed 7/7. |
| [V](patches/04-V.patch) dependent | After F and P. Native capture, checked pool transitions, private jobs, diagnostics and callers. W and rebase behavior were absent. | [40 boundary](evidence/V-boundary.log), [5 changed](evidence/V-changed.log), [151 project](evidence/V-project.log) and [19 compatibility](evidence/V-compat.log) passed. |
| [R](patches/05-R.patch) dependent as packaged | Compact rebase patch after F, P and V. Uses the reader and fixture already present. W was absent. | [47 boundary](evidence/R-boundary.log) and [10 rebase](evidence/R-rebase.log) passed. R-solo removes the packaging dependency. |

**Choose one series.** Paths below are relative to [patches](patches/). All three sequences restore the exact original tree.

1. Frozen series uses `01-F.patch 02-W.patch 03-P.patch 04-V.patch 05-R.patch`. W has disjoint files and can go first. To take only W, F or P, apply the corresponding patch directly to the base.
2. Rebase first uses `alt/R-solo.patch alt/F-after-R.patch 03-P.patch 02-W.patch alt/V-after-R.patch`. F after R has the same tested tree as F with just the reader and early rebase ([10 boundary](evidence/early-boundary.log) and [10 existing](evidence/early-rebase.log)). Do not also apply numbered R or V. Alternate intermediate prefixes after adding P and W have tree evidence only.
3. For review only, use P, F, [N](patches/review/N.patch), [D](patches/review/D.patch), R, W. N carries typed reads, snapshots, pool, private projector, capture safeguards, lease reset and capture tests. D routes callers and adds the remaining diagnostic and isolation tests. N removes the projector prewarm method while calls remain until D. Land together as V. Neither slice has independent test evidence.

## Challenges and limits

* The [tests-only workspace control](evidence/T-race.log) merely missed the new pause point. [noLock](patches/alt/noLock.patch) keeps both pause points and removes the lock lifetime. [GC finished before release](evidence/noLock-race.log) during switch, recovery, detached save and merge. Reads failed with missing blobs even after successful writes. W passed all four. This exercises two schedules in debug builds.
* I expected rebase tests invoking verify, queue and export to need the new projector. The early extraction disproved that. R-solo also passed without F or P. The negative control silently accepted a changed rename source and an upstream link parent. Move rebase with its typed reader ahead of the larger execution work if desired.
* Removing P from F+P+V prevents test compilation in MCP with [E0425 and E0599](evidence/noP-boundary.log) for `compose_pinned` and `pin_inputs`. F is a policy prerequisite and supplies the shared fixture and diagnostic changes. I did not establish that every line of F is a compile prerequisite. No replacement APIs or implementation changes were added.
* The full input passed 247 selected tests across [publication](evidence/full-race.log), [verification](evidence/full-boundary.log), [changed CLI](evidence/full-changed.log), [rebase](evidence/full-rebase.log), [project](evidence/full-project.log), [composition](evidence/full-compose.log) and [check and capture-off behavior](evidence/full-compat.log). One benchmark was ignored. The widest unknown is V across Linux backends, late writers, hooks and build caches. Run Linux and macOS workspace CI, formatting and lint before merging. Release builds, cross-platform results, performance and verified publication remain unproven.

## Audit

From any Git repository containing the base, point D at this directory. These commands check the submitted artifacts and logs only.

```sh
python3 "$D/audit.py"
python3 "$D/check_records.py"
```

[PLAN.md](PLAN.md) freezes the criteria. [audit.py](audit.py) checks plan and candidate hashes, tags original lines, regenerates each patch in memory and compares its bytes. It applies patches to temporary copies of the affected files without an index, verifies modes and paths, then independently reconstructs the root Git tree with untouched entries from the base. Direct application and all routes yield `dce29a206d47f56e3334c4afbff06f674be85898`. [trees.json](trees.json) lists source manifests, patch order and tree IDs. [patches.sha256](patches.sha256) pins the files. Use `--write` only to regenerate derived files in a separate copy.

Inspect W without touching a checkout.

```sh
scratch=$(mktemp -d)
python3 "$D/audit.py" --archive "$scratch/base.tgz"
mkdir "$scratch/inspect"
tar -xzf "$scratch/base.tgz" -C "$scratch/inspect"
git -C "$scratch/inspect" apply "$D/patches/02-W.patch"
```

## Replay on a permitted Mac

Use a fresh private directory ending in `.noindex`. Copy the generated base.tgz, patches directory, patches.sha256, trees.json, prepare.py, run.py and env.sh there. Run with Bash from that directory only. Bootstrap fetches locked dependencies. Later runs use Cargo offline.

```sh
source env.sh
shasum -a 256 -c patches.sha256
python3 -B prepare.py B
(cd B && cargo build --locked -p vepo-cli) > bootstrap.log 2>&1
python3 -B run.py F W P noLock early V R noP T full solo oldRebase V:compat full:compat > replay.log 2>&1
grep '^RESULT' replay.log
```

Inspect individual return codes. T, noLock, noP and oldRebase should give 101, all others zero. The runner continues after failures. Match test names and reasons. The historical command traces are [progress](evidence/progress.log), [resumed](evidence/resumed.log) and [extra](evidence/extra.log). The original runner is [first.py](first.py). [JOURNAL.md](JOURNAL.md) records a case-insensitive name collision and a skipped invocation, both recovered before counting results.

Only build inputs, crates, docs, configuration and the embedded launcher were archived. Git identity is unknown in an archive build. Source paths, modes and Git blob IDs were checked before and after test cases in separate directories with isolated HOME, fixture data and a trial-local Cargo cache and target. The shared target was reused serially after touching inputs and disabling incremental builds. [Versions and hashes](evidence/system.log) and redacted logs are recorded. The toolchain warned about an unused manifest field and a missing LLVM library for debug stripping. Cargo still built and ran tests with debug assertions. [Cleanup](CLEANUP.txt) removed the trial directory. No changes were committed or published.
