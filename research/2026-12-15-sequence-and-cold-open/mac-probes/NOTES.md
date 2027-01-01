# macOS feasibility probes · 15 December 2026

Machine: rented Mac mini M6 (12 cores, 16 GB, internal SSD, APFS case-insensitive, macOS 27.0 build 26A425, Apple Git 2.54.0).
Driven over SSH as an ordinary admin-group user, no sudo used anywhere. Scripts in `scripts/`, raw output in `raw/`.
`scripts/r.sh` is the local SSH/scp helper.

## Answers
1. **Lease startup:** today's fix helps on macOS. A warm `slot create` goes from 173 ms to **77 ms**, and a cold one from 1,238 ms to
   **1,144 ms** (n=7 each). The first `git status` in a cold Slot then takes 12 s on either binary.
2. **Loopback NFS:** an ordinary user **can mount** without sudo, but **cannot read** through the mount until TCC Network
   Volumes access (or Full Disk Access) is approved on screen. Over SSH there is no prompt. With access granted,
   cold `rg` is 2.4× native and cold `git status` is 27× native with this server.
3. **APFS spares:** a whole-directory `clonefile` refills the kernel in **550 ms using 28 MB of disk**, and a claim takes 11 ms. Git
   **does** rehash all 97k files after any clone with default settings (11 s), because inode and ctime change while mtime is kept.
   `core.checkStat=minimal` + `core.trustctime=false` avoids it: first status 237–443 ms.

Binaries: `vepo 0.1.0 (5510c5e, clean)` = new (main, after the lease-startup fix), `vepo 0.1.0 (9d5071b, clean)` = old.
Fixture: torvalds/linux at c7e6e95444f8 (depth 1), `scripts/fixture.sh`. 26 case-colliding paths were dropped in one
fixture commit (the list is in `raw/linux.collisions.txt`: 8 netfilter header pairs under include/uapi, 4 xt_*.c pairs under
net/netfilter, and the Z6.0 litmus test pair). That leaves 97,376 tracked files, HEAD ad4106b, and a clean `git status`.
Timings: Python `time.perf_counter` around `subprocess.run` (macOS bash 3.2 has no `EPOCHREALTIME`). One timed
measurement at a time. The 1-minute load average is logged with every sample; it was 1.5–3.2 during timed runs (DeskIn in background).

### Setup finding: Spotlight
Right after the kernel checkout was written, 9 `mdworker_shared` processes plus `mds_stores` held the load average at 11–16
for several minutes (the smoke run in `raw/m1_smoke_*` ran under that load, and its numbers are not used). Turning
Spotlight off needs sudo (`mdutil`), so all fixtures, state directories and Slots were moved under `~/work/m.noindex/`.
Spotlight skips directories whose names end in `.noindex`. A real user's Slots would be indexed. Inference: every new
kernel Slot on an ordinary Mac costs minutes of background CPU on all cores unless vepo places Slots in a `.noindex`
directory (or the user excludes them in Spotlight privacy settings).

### Setup finding: the vnode cache holds about 2.5 kernel trees
`kern.maxvnodes` = 249,689 on this 16 GB Mac, and `kern.num_vnodes` sat at that limit. `git status` on a kernel tree takes
160–175 ms when one or two trees are in use. When three trees are interleaved (about 292,000 files), every status on every
tree takes 300–410 ms (`scripts/m1c_vnodes.py`, `raw/m1/m1c.log`, n=7 per configuration). This invalidated my first
three-way Slot/Slot/worktree comparison (`raw/m1/m1b.run*.log`, reproduced twice: 400/400/300 ms). The Slot-vs-worktree
numbers below are therefore measured in pairs. Inference: on a 16 GB Mac, more than two live kernel Slots plus the host
checkout will slow every Git command by roughly 2×.

## Measurement 1: lease startup, old vs new (`scripts/m1_lease.py`, `raw/m1/`)

Same method as post-fix-verification `i1_bench.sh`: VEPO_NO_SHIM=1, VEPO_LAZY_SLOT=0, VEPO_SLOT_TRACE=1, state dirs per
binary, old and new interleaved. Cold = state dirs deleted before each `vepo new cN` + `slot create cN`, then 20 s idle.
Warm = `slot remove w`, 2 s, `slot create w`. Every Slot had 97,277 regular files, HEAD ad4106b, and 0 `git status` lines.

| `vepo slot create`, kernel, ms | old 9d5071b | new 5510c5e | n |
|---|---:|---:|---:|
| warm (released Slot reopened) | 173.1 (171.2–213.7) | **76.7 (74.3–82.2)** | 7 each |
| cold (fresh state dirs) | 1,237.8 (1,107.1–1,265.0) | **1,144.2 (1,112.1–1,153.7)** | 7 each |

Phase breakdown, new binary (the old binary has no trace points). The phases are in the lease stderr log
`.vepo/leases/*.stderr.log`; the client printed none. Median (min–max), ms, n=7:

| Phase | warm | cold |
|---|---:|---:|
| `skeleton` (inside projection) | 0.21 (0.19–0.24) | 1,113.8 (1,074.6–1,123.8) |
| `projection` | 53.2 (51.0–56.9) | 1,115.2 (1,084.8–1,125.3) |
| `watcher` | 1.01 (0.96–1.10) | 1.09 (1.03–1.30) |
| `daemon_ready` (daemon start to ready) | 55.9 (53.8–59.5) | 1,122.0 (1,089.4–1,128.0) |
| wall − `daemon_ready` (CLI, spawn, ping) | 20.9 (17.8–22.7) | 22.7 (18.7–31.7) |
| `daemon_ready` as % of wall | 72.5 % | 98.0 % |

- `classifier`, `tree_diff` and `index_wait` lines never appeared, so those code paths did not run on these opens.
- Warm: 53 of the 56 ms in the daemon is `projection` with the skeleton step at 0.2 ms. The remaining ~50 ms is untraced
  work inside projection after the skeleton. On Linux the whole warm open is 22 ms.
- Cold: essentially all of it is the skeleton clone (about 1.1 s for 97k files). That is much faster than the 6.8 s
  cold native Slot recorded on the M4 earlier; this is a different CPU and a different version, so treat it as a
  same-machine number only.
- **Not part of the timed create:** the first `git status` in a freshly created cold Slot took 12.0 s on both binaries
  (`raw/m1/m1b.run*.log`, 4 samples: 11,985 / 12,146 / 12,005 / 12,009 ms), against 1.5–1.9 s for the first status in a
  new `git worktree`. That is a full rehash (see measurement 3). After it, status is normal. A cold Slot is not
  usable for Git in about 1.1 s; it is usable in about 13 s.
- `vepo slot remove` after cold samples 2–7 took 11.7–11.9 s on **both** binaries (the first cold sample took 285–290 ms,
  and warm removes took 288–309 ms). Not investigated; `raw/m1/*/remove.txt`.
- Script bug, recorded: `pgrep -f '-C <repo> lease start …'` was parsed as an option, so `wait_gone` returned immediately
  and `rss.txt` is empty. Creates were preceded by a synchronous `slot remove` plus a 2 s sleep, and each warm create
  reported a clean Slot, so the timings are unaffected.

`git status --porcelain` in a live Slot vs a plain `git worktree add --detach` of the same commit, measured in pairs.
Released Slots were reopened warm, 30 s idle, 2 warm-up rounds, then n=15 interleaved rounds; two passes per binary
(`scripts/m1d_pairs.py`, `raw/m1/m1d.log`). Median (min–max), ms:

| Pair | Slot | worktree |
|---|---:|---:|
| new live Slot, pass 1 / pass 2 | 170.3 (169.0–171.0) / 169.9 (166.9–171.3) | 164.2 / 162.8 |
| old live Slot, pass 1 / pass 2 | 174.1 (172.9–175.6) / 173.3 (172.2–190.7) | 163.7 / 162.6 |
| released Slot (old), m1c | 174.3 (173.5–174.8) | 163.7 |

A live lease adds no measurable cost on macOS: the old binary's Slot is the same live or released. The new Slot is about
4 ms faster than the old one and about 7 ms (4 %) slower than a plain worktree. No Slot or worktree has fsmonitor,
untrackedCache, checkStat or splitIndex configured.

## Measurement 3: spare directories on APFS (`scripts/m3_spare.py`, `scripts/m3_all.sh`, `scripts/m3_summ.py`, `raw/m3/`)

Seed = `git worktree add --detach` of the fixture (97,376 tracked files, 97,271 regular files, index 10.5 MB, status
161 ms). Per sample, as in the Linux probe 2:
1. Refill: clone the seed.
2. Wait 2.2 s.
3. Claim: rename the clone into place, make a worktree admin dir under `.git/worktrees/` (HEAD, commondir, gitdir, locked),
   `cp -c -p` the seed's index into it, and write the `.git` gitfile.
4. Run the first and a repeat `git status --porcelain`.

Kinds and modes were interleaved, one fresh clone per sample. "minimal" = `-c core.checkStat=minimal -c core.trustctime=false`.
Disk growth is the difference in `df` available space after `sync`.

| Refill | ms, median (min–max) | n | disk growth |
|---|---:|---:|---:|
| `clonefile(seed, dst, 0)` on the directory (Python ctypes) | **549.5 (535.8–565.3)** | 14 | 27.7 MB (27.1–29.4) |
| `cp -c -R -p` | 7,016.9 (6,939.8–7,155.9) | 14 | 30.1 MB |
| `cp -c -R` (no `-p`) | 6,882.5 (6,788.2–6,911.4) | 6 | 30.1 MB |

Claim (rename + admin dir + index clone + gitfile): 10.9 ms (7.9–12.6), n=34.

First `git status --porcelain` after the claim, ms; user CPU of the git child in parentheses:

| Tree | default settings, n=7 | minimal, n=7 | repeat (either) |
|---|---:|---:|---:|
| `clonefile` | 11,174 (10,896–11,280), user 2.31 s | **443 (441–447)**, user 0.07 s | 158–171 |
| `cp -c -R -p` | 11,029 (10,940–11,087), user 2.30 s | **237 (233–241)**, user 0.07 s | 158–165 |
| `cp -c -R`, n=3 | 10,966 (10,741–11,006), user 2.30 s | 256 (254–258), user 0.08 s | 160–172 |

- **Yes, with default settings Git re-reads and rehashes every file after an APFS clone**: 11 s, with 2.3 s of user CPU
  for SHA-1 against 0.06 s for a clean status. The clone keeps mtime to the nanosecond (Makefile mtime is identical in all
  34 clones, including `cp -c -R` without `-p`, because `cp -c` uses clonefile). It changes inode and ctime
  (e.g. ino 3874587→3965968, ctime +16 s). Git's default checkStat compares both.
- **`core.checkStat=minimal` + `core.trustctime=false` avoids the rehash**: 237–447 ms, with the same user CPU as a
  clean status.
- As on Linux, the settings do not repair the index. A default-settings status *after* a minimal one still rehashed:
  11,002 ms (10,716–11,031), n=7 on clonefile, and likewise on the copies. They must be persistent per-worktree config,
  or the index must be refreshed once in the background.
- Bytes read: not measurable without sudo. `fs_usage` and dtrace need root, and `ru_inblock` was 0 in every sample,
  including the 11 s rehashes (the cloned blocks were apparently served from cache). User CPU of the git process is the
  proxy above. Inference: a 2.3 s SHA-1 of about 1.3 GB of tracked content matches a full read.
- Whole-directory `clonefile` is 13× faster than `cp -c -R` (which clones file by file), but its first minimal status is
  about 200 ms slower (443 vs 237 ms, with sys CPU 2.9 s vs 0.7 s). Inference: the first stat of each entry in a
  directory clone pays for unsharing the metadata. The total from clonefile to a clean, Git-ready tree is
  about 550 + 11 + 443 ≈ 1.0 s for refill plus claim, of which only claim + first status (≈ 455 ms) is on the critical path
  if refill happens in the background.
- Removing a claimed clone (`shutil.rmtree`): 2,337 ms (2,295–2,394), n=34 (`cleanup_ms` lines in `raw/m3/m3.log`).

## Measurement 2, part 2: after the user granted Full Disk Access on screen

**The permission was granted by the user on screen, through the remote desktop app.** System Settings gave Full Disk
Access to `/usr/libexec/sshd-keygen-wrapper`, the responsible process for every SSH session. I did not change any setting.
That grant covers every program run over SSH, so **this is not representative of an ordinary headless setup**,
and it is broader than a per-app Network Volumes approval.

After the grant, in a new SSH session (`raw/m2_mount_after_fda.log`): mount rc=0; `ls`, `cat` and writing a new file
through the mount all work. tccd now logs `authValue=2` (allowed). Unmount clean.

Timing (`scripts/m2_timing.py`, `raw/m2_timing.jsonl`, summary from `scripts/m2_summ.py`). Server: nfsserve `mirrorfs`
with one change, log level DEBUG→WARN (`scripts/mirrorfs_loglevel.diff`). As shipped, it writes a DEBUG line for every
NFS call to stderr. Mount options `nolocks,vers=3,tcp,rsize=131072,actimeo=120,port=11111,mountport=11111`, against `localhost`.
Each sample uses a fresh `clonefile` of the m3 seed with a claimed worktree admin dir and index:
- **native cold** = the first operation on that fresh clone. The page cache cannot be purged without sudo, so file data
  may be cached; inodes and vnodes are new.
- **NFS cold** = the first operation after a fresh server process and a fresh mount serving the same kind of fresh clone.
- **warm** = 3 repeats right after, on each.

The checkout's own `.git` gitfile was used through the mount.

| Operation, ms | native cold | NFS cold | NFS / native | native warm | NFS warm |
|---|---:|---:|---:|---:|---:|
| `mount_nfs` (fresh server, export = seed), n=7 | — | 40.2 (38.3–40.8) | — | — | — |
| `rg -c EXPORT_SYMBOL lib`, n=7 (warm n=21) | 45.1 (42.6–46.6) | 110.0 (107.2–113.5) | 2.4× | 14.8 (12.8–19.7) | 19.9 (19.0–22.6) |
| `git status --porcelain`, minimal, n=7 (warm n=21) | 426.6 (421.2–436.3) | 11,510 (11,455–11,601) | 27× | 160.7 (157.3–164.5) | 238.3 (233.8–252.6) |
| `git status --porcelain`, default settings, **n=3** | 11,278 (11,273–11,315) | 110,953 (110,228–111,601) | 9.8× | 159.2 (155.5–168.8) | 240.7 (237.2–259.4) |
| `cc -O2 lib/crc/gen_crc64table.c`, n=7 (warm n=21) | 77.3 (76.2–166.4) | 81.8 (77.3–84.1) | 1.06× | 33.0 (31.9–35.9) | 33.1 (32.5–35.9) |

- Kill criterion (cold search more than about 3× native): **not hit**. Cold `rg` is 2.44× native, so the run continued.
  `rg` output matches native exactly: 220 files, 1,484 matches.
- The default-settings status pair was capped at n=3 at the coordinator's request; each NFS sample takes about 110 s.
- Cold minimal status over NFS does **not** rehash. In a separate single sample (`scripts/m2_diag2.py`, `raw/m2_diag2.log`):
  11,419 ms, git user CPU 0.08 s, index not rewritten, and the **mirrorfs server used 12.06 s of CPU** during it.
  The cost is this server's per-call metadata handling (mirrorfs re-lists directories). The client and kernel are not the cost.
  Inference: a pass-through server with a cheap lookup/getattr path could be much faster; nothing here measures that.
- Default-settings status over NFS rehashes everything, as it does natively after a clone, but reading 1.3 GB through
  mirrorfs takes 111 s.
- Warm operations through the mount cost +5 ms (`rg`) and +78 ms (`status`) over native; the compile is unaffected.
  `os.walk` of the whole mounted tree after a status, with attributes cached: 97,365 entries in 122 ms.
- Mount 40 ms in the mount loop, 27.5 ms (25.4–37.9, n=24) when mounted inside the operation loop.
- Every mount was unmounted with plain `umount` (no `-f` needed), the server was stopped every time, and nothing was left
  mounted at the end.

## Measurement 2, part 1: can an ordinary user mount loopback NFS? (answered first, at the user's request)

**Answer: the mount succeeds without sudo, but nothing launched from the SSH session can read through it.**
macOS privacy control (TCC, service `kTCCServiceSystemPolicyNetworkVolumes`) denies every readdir and open with
`Operation not permitted`. Granting it needs approval on screen (System Settings) for the responsible app. Over SSH that
app is `/usr/libexec/sshd-keygen-wrapper`, a platform binary, and TCC does not prompt for it.
Kill criterion hit at this point. The timing part ran later, after the user granted access on screen (part 2 above).

Verified by running (`scripts/m2_mount_try.sh`, `raw/m2_mount_try.log`; `scripts/m2_diag.sh`, `raw/m2_diag.log`):

- Server: `nfsserve` (github.com/xetdata/nfsserve at 327b455), `cargo build --release --examples --features demo`,
  run unmodified as `mirrorfs <dir>`. It listens on 127.0.0.1:11111 and needs no privileges.
- `mount_nfs -o nolocks,vers=3,tcp,rsize=131072,actimeo=120,port=11111,mountport=11111 localhost:/ ~/work/m.noindex/nfs/mnt`
  returns rc=0, with no prompt and no sudo. `mount` shows
  `localhost:/ on …/mnt (nfs, nodev, nosuid, mounted by rentamac)`.
- Through the mount, from processes started over SSH (bash, ls, cat, python3):
  - `stat` of the mount point and of a file: **works** (owner, mode and size are correct).
  - `ls`, `os.listdir`, `cat`, `open()`, `cd mnt && ls .`, writing a new file: **fail**, `Operation not permitted` (EPERM).
  - The server received only mnt, null, fsinfo, fsstat, pathconf, getattr, lookup and access calls, and no readdir,
    read or create. The denial happens in the client kernel before any request is sent.
- The system log (`log show`, readable without sudo) shows the cause for each denied access:
  - sandboxd asks tccd about `kTCCServiceSystemPolicyAllFiles`, then `kTCCServiceSystemPolicyNetworkVolumes`.
  - The responsible process is `com.apple.sshd-keygen-wrapper` (`/usr/libexec/sshd-keygen-wrapper`); the accessing process is `/bin/ls`.
  - tccd logs `Platform binary prompting is 'Deny' because: is Platform Binary`, and the AllFiles check returns `authValue=0`.
- `umount` as the same user: rc=0, and nothing was left mounted. The server was stopped. No hang occurred.

Inference, not verified: in a GUI session, a user running the same commands from Terminal or an editor would get a
one-time "would like to access files on a network volume" prompt for that app. After approval the mount would be usable
from that app. Any vepo design based on loopback NFS therefore needs a one-time, per-app on-screen approval of Network
Volumes, or Full Disk Access. Headless or SSH use, and any responsible process that is a platform binary, cannot be approved
interactively. The approval cannot be granted from this SSH session without changing system privacy settings, which this
probe does not do.
