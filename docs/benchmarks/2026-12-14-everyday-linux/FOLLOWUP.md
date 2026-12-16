# Follow-up investigation, 2026-12-15

Four questions left open by the [first run](README.md), on the same machine after a reboot. vepo's code was not changed. Except where a JSON file is named, these are direct measurements (medians of 5–15 runs), not harness runs, so treat them as explanations of the benchmark rather than new benchmark rows.

## One result in the first run was wrong

**`vepo land` on Chromium does not take 3 s.** The published 3.02 s for recording 10 files was inflated by where vepo ran in the rotation: directly after jj's 6.9 s commit, on a machine with 8 GB of memory and four 7.5 GB working copies.

| Chromium, record 10 files | plain Git | tuned Git | vepo |
|---|---:|---:|---:|
| First run, jj in the rotation | 1.42 s | 572 ms | 3.02 s |
| Harness re-run without jj ([raw](chromium-record-without-jj.json)) | 1.39 s | 615 ms | 1.14 s |
| One working copy, commands alternated, default Git config | 1.25 s | | 0.95 s |
| One working copy, commands alternated, tuned Git config | | 623 ms | 410 ms |

- **Without jj in the rotation, vepo beats plain Git and is 1.9× slower than tuned Git**, not 5.3× slower. The likely mechanism is that jj's commit pushed vepo's working copy out of the file cache; that was not measured directly.
- **The remaining gap is not like-for-like.** `vepo land` builds the commit in-process and then runs one `git merge --ff-only`. Of about 1.0 s, Git's trace shows 453 ms stat-ing all 525K files, 201 ms writing the index, 194 ms in `unpack_trees` and 60 ms reading the index. The benchmark ran vepo in a repository with default Git settings and compared it with Git in a tuned one.
- **In the same tuned repository, vepo is faster:** 410 ms against 623 ms for `git add` + `git commit`.
- The kernel's 1.07× loss (152.9 against 142.6 ms) was probably measured under the same two conditions. It was not retested.

**What this means for the harness** (not changed yet):
- Rotate the order of tools between iterations, so no tool always follows the heaviest one. Every large-fixture row from this machine deserves that caution.
- Add a "vepo in a tuned repository" row wherever vepo shells out to Git.

## Why a Slot makes `git status` slower

**The lease daemon subscribes to "file opened" events on every directory, and `git status` opens every directory.**

- The daemon watches the Slot with the `notify` crate. `notify` 8.2.2 hard-codes `IN_OPEN` in its inotify mask (`src/inotify.rs`), and has no option to remove it.
- On the kernel (6,338 directories), one `git status` in the Slot delivered about 310 KB of events to the daemon and cost it 30 ms of CPU. `git diff`, which opens no directories, delivered none.
- The daemon discards these events: its callback only acts on create, modify and remove.

Control without vepo, on a plain kernel worktree:

| `git status`, kernel | Median |
|---|---:|
| No watcher | 168 ms |
| `inotifywait -r` with `notify`'s mask (includes `open`) | 226 ms |
| `inotifywait -r` with the same mask minus `open` | 160 ms |
| vepo Slot, daemon running | 221 ms |

Dropping `open` from the mask removes the whole cost. That needs a different `notify` version, a patch, or using inotify directly.

## Why `vepo slot create` fails on Chromium

- **The Slot is a full copy on a filesystem without reflinks, and the copy takes longer than the client waits.** Run in the foreground (`vepo lease start <name> --foreground`), the daemon had the Slot ready after about 51 s. `vepo slot create` gives up after a fixed 30 s (`lease.rs`) and kills the daemon, so each retry starts again from nothing.
- **Workaround used to get measurements:** start the lease in the foreground first; `vepo slot create` then returns in 0.03 s.

**A second problem, found in that Slot: tracked files under `node_modules/` are missing.** Chromium commits 869 files inside directories named `node_modules`. In a fresh Slot, 868 of them are absent and 45 symlinks into the main checkout stand in their place, so `git status` in an untouched Slot reports 868 deleted and 45 untracked paths. The Slot code treats `node_modules` as installed dependencies.

Git in the Chromium Slot against a plain worktree (5 runs each, with those 869 paths set aside in the path check):

| Chromium | `git worktree` | vepo Slot | |
|---|---:|---:|---|
| `git status`, clean | 1.41 s | 2.28 s | 1.6× slower |
| `git status`, 100 edited | 1.45 s | 2.38 s | 1.6× slower |
| `git diff`, clean | 464 ms | 802 ms | 1.7× slower |
| `git diff`, 100 edited | 483 ms | 826 ms | 1.7× slower |

On the kernel `git diff` in a Slot was not slower. Here it is, probably because it has 868 deletions to report; that was not verified.

## Stronger baselines

### A native fsmonitor hook

About 20 ms of every tuned Git command in the first run was Perl plus the `watchman` CLI. [`fsmonitor-hook-prototype.c`](fsmonitor-hook-prototype.c) is a 100-line hook that talks to Watchman's socket directly. It returned the same changed paths as the Perl hook in every run. It is a prototype, not hardened.

| Tuned Git, warm | Perl hook | Native hook | For reference |
|---|---:|---:|---|
| vue: status, clean | 21.7 ms | 4.1 ms | plain Git 3.0 ms, vepo 4.4 ms |
| vue: diff, 100 edited | 33.2 ms | 15.4 ms | plain Git 14.5 ms, vepo 25.3 ms |
| kernel: status, clean | 45.6 ms | 27.3 ms | vepo 4.5 ms |
| kernel: status, 100 edited | 45.3 ms | 23.7 ms | vepo 4.8 ms |
| kernel: diff, clean | 33.1 ms | 14.5 ms | vepo 2.9 ms |
| kernel: diff, 100 edited | 48.4 ms | 30.0 ms | vepo 37.4 ms |

- **With a native hook, tuned Git's `diff` of 100 edits on the full kernel tree (30.0 ms) beats `vepo diff` (37.4 ms).** In the first run vepo won that row (37.4 against 49.8 ms). The reference columns are from the first run, so this comparison is across runs.
- On vue, a native hook brings tuned Git level with plain Git, so the "tuned Git is slower on small repositories" observation is about the Perl hook, not about fsmonitor.
- This is closer to what macOS's builtin daemon should cost, which is another reason to run the scenario there.

### Cold page cache

`echo 3 > /proc/sys/vm/drop_caches` before each command, three runs each. The Watchman daemon stays up. This is cold inside the VM only; the host's cache is out of reach.

| Cold page cache | vue | kernel | kernel, warm |
|---|---:|---:|---:|
| plain `git status` | 19 ms | 424 ms | 157 ms |
| tuned `git status` | 48 ms | 93 ms | 46 ms |
| `vepo status` | 20 ms | 19 ms | 4.5 ms |
| `vepo diff` (empty Delta) | 13 ms | 12 ms | 2.9 ms |

vepo's cold cost does not grow with the repository. Adding this state to the harness needs root on Linux and `sudo purge` on macOS.

### Full history

The first run's histories were shallow (1,000–12,105 commits), so changed-path filters had little to do. On [git/git](https://github.com/git/git) at `2b8f67c`, a full clone with 83,281 commits:

| git/git, 83,281 commits | plain Git | commit-graph with changed-path filters | jj |
|---|---:|---:|---:|
| `log -- refs` | 723 ms | 178 ms | 15.5 s |
| `log -1 -- diff.c` (changed often) | 4.3 ms | 2.7 ms | 17.3 s |
| `log -1 -- COPYING` (changed rarely) | 291 ms | 43 ms | 24.8 s |
| `log -- COPYING` | 424 ms | 60 ms | 24.6 s |
| `blame diff.c` | 1.20 s | 815 ms | 21.9 s |

- At depth the filters are worth 4–7× on path history, against under 2× on the kernel's shallow fixture.
- `blame` is faster with the commit-graph here. In the first run tuned `blame` was slower than plain on all three fixtures; the difference is that this test had no fsmonitor hook, which supports the hook as the cause there.
- git/git is a good fourth fixture for the history scenario: a 28 s clone, 328 MB, no rewrite needed because it is not shallow.

## What changes in the first run's conclusions

| First run said | Now |
|---|---|
| vepo is 5.3× slower than tuned Git recording work on Chromium | 1.9× slower without the ordering effect; faster (410 against 623 ms) in an equally tuned repository |
| `vepo diff` of 100 edits beats tuned Git on the full kernel tree | True against the Perl hook; with a native hook tuned Git wins, 30.0 against 37.4 ms |
| A Slot slows `git status` 1.2–1.3×, cause unknown | Cause is `IN_OPEN` in the daemon's inotify mask; on Chromium the slowdown is 1.6× |
| `vepo slot create` fails on Chromium | Needs about 51 s; the client waits 30 s. The Slot is also missing 868 tracked files |
| The inotify limit had to be raised | The Chromium record scenario re-ran at the default 63,943 |

## Not done

- No change to vepo, and no change to the harness: tool rotation, a tuned-repository row for vepo, a native-hook row, the git/git fixture and a cold-cache state are proposals.
- macOS has still not been run.
- The kernel record row and the lease daemon's effect on vue were not retested.
