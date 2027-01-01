# Cold-open feasibility probes · 15 December 2026

Machine: vepo-bench-2 (8 vCPU, 32 GB, Ubuntu 24.04.5, kernel 7.0.0-1021-gcp, btrfs on local NVMe at /work, git 2.43.0).
Fixture: torvalds/linux at c7e6e95444f8 (depth 1), 97,402 tracked files. All timings warm page cache, one probe at a time.
Raw outputs are under `raw/`; scripts are beside this file. `r.sh` is the local SSH/scp helper.

## Probe 1: seed overlay (p1_driver.sh, p1_inner.sh, p1_plain.sh, p1_outside.sh, p1_outside2.sh)

Setup: `/work/seed` is a `git worktree add --detach` of `/work/linux` (the immutable lower; status run twice after a 3 s settle).
Per sample: empty `upper/` except one `.git` gitfile pointing at a hand-made worktree admin dir
`/work/linux/.git/worktrees/p1-*` (HEAD, commondir, gitdir, locked, and `cp --reflink=always -p` of the seed's index).
Mount: `mount -t overlay overlay -o lowerdir=/work/seed,upperdir=…,workdir=…` (kernel adds `userxattr`).

Median (min–max), n=6, ms:

| Operation | overlay, identity map | overlay, root map (`-Urm`) | plain seed |
|---|---:|---:|---:|
| prep (dirs + admin dir + index reflink) | 4.7 (4.6–4.8) | 3.8 (3.5–3.8) | — |
| unshare + mount, whole process | 4.1 (3.9–5.2) | 3.5 (3.4–5.1) | — |
| mount call alone | 1.33 (1.29–1.35) | 1.29 (1.25–1.36) | — |
| first `git status --porcelain` | 200 (199–203), 80 KB read | 5,327 (5,321–5,351), 543 MB read | 116 (114–124) |
| repeat `git status` | 139 (136–142) | 138 (135–140) | 116 |
| `rg -c EXPORT_SYMBOL lib/` | 8.9 (8.0–9.1) | 8.1 (8.0–10.0) | 8.4 (7.5–8.5) |
| gcc gen_crc64table.c | 44.6 (44.3–45.3) | 44.5 | 44.2 (43.6–44.9) |
| run it | 0.76 | 0.74 | 0.69 |
| write new file + append to tracked file | 1.67 | 1.62 | 1.17 (to scratch dir) |

- Identity map = `unshare -Um --map-user=$(id -u) --map-group=$(id -g) --keep-caps`. With `-r` the files appear owned by
  uid 0, the index says 1001, and Git rehashes everything once (5.3 s).
- Writes land only in upper: `upper/` held `.git`, `gen_crc64table`, `lib/crc/crc32-main.c` (copy-up), `lib/vepo_probe_new.txt`;
  seed unchanged; `git status` inside showed ` M lib/crc/crc32-main.c` and the two untracked files.
- AppArmor: `kernel.apparmor_restrict_unprivileged_userns=1` by default; `unshare -Urm true` fails with
  `write failed /proc/self/uid_map: Operation not permitted`. No userns-profiled binary exists on the image.
  NEEDED SUDO: `sysctl -w kernel.apparmor_restrict_unprivileged_userns=0` (restored to 1 afterwards). Alternative also
  needing sudo once: an AppArmor profile `profile X /path/to/helper flags=(unconfined) { userns, }` loaded with
  `apparmor_parser -r`; verified working with the sysctl back at 1. Entering an EXISTING namespace with `nsenter` works
  with the restriction on.
- Outside the namespace (holder pid alive, n=5 runs, raw/p1/outside.log): via `/proc/<pid>/root/<path>` ls, cat,
  find (97,301 files, 83 ms), rg (7 ms), gcc by path (44 ms), cd + gcc + run, and writes (landed in upper) all work.
  `git -C`, `cd … && git status`, `make -C`: FAIL. getcwd() returns `/work/p1/hold-a/mnt`, which is an empty directory
  outside the namespace. `GIT_DIR=… GIT_WORK_TREE=/proc/…` does not fail: it reports every file as deleted (wrong answer).
  `nsenter -U -m --preserve-credentials -t <pid> git -C <mnt> status` works: 138 ms.

## Probe 2: spare refill and claim (p2_setup.sh, p2_run.sh)

Refill, median (min–max), ms:

| Method | Refill | n |
|---|---:|---:|
| `btrfs subvolume snapshot` (unprivileged) | 5.3 (4.7–6.1) | 6 |
| `cp -a --reflink=always` | 2,406 (2,386–2,417) | 6 |
| parallel copy (`xargs -P8 cp -a --reflink=never --parents`) | 4,403 (4,204–5,218) | 5 |
| `cp -a --reflink=never` single process | 4,496 (4,426–18,519; first sample cold source) | 5 |

Claim = `mv` + admin dir + reflinked index + gitfile: 3.0–4.7 ms. Every tree sat 2.2 s after creation before any
index was copied or read. First `git status --porcelain`, ms (bytes read):

| Tree | default settings | `-c core.checkStat=minimal -c core.trustctime=false` |
|---|---:|---:|
| snapshot (index of the snapshotted subvolume) | 123 (122–129), 60 KB: no rehash | 202 (195–206)*, 60 KB |
| reflink copy (seed's index) | 5,060 (5,058–5,072), 543 MB: full rehash | 126 (124–129), 60 KB: no rehash |
| parallel copy | 5,102 (5,089–5,109), 543 MB | 125 (121–127), 60 KB |
| plain cp | 5,079 (5,073–5,097), 543 MB | 125 (121–127), 60 KB |

\* minimal ran first on each fresh tree, so on the snapshot it paid the cold inode cache of the new subvolume (~80 ms);
that is an ordering effect, not a settings effect.

- The two settings do not fix the index: a default-settings status after a minimal one still rehashes (reflink: 17.7 s,
  because the reflinked data was not in page cache for the new inodes; copies: 5.1 s). They must be persistent config.
- Unprivileged `btrfs subvolume delete` fails with EPERM (mount lacks `user_subvol_rm_allowed`); `rm -rf` of a snapshot
  works unprivileged, 1.57 s (one sample).

## Probe 3: warm lease startup (p3_bench.sh, p3_instrument.py, p3_instrument.diff, p3_summarize.py)

main at da5f17b has no `VEPO_SLOT_TRACE` / `vepo-slot-phase` code (it exists only on the bench branch in /work/vepo), so
the unmodified main binary's lease logs are empty: traced phases explain 0 %. Timing output was added to the box's copy
only (diff saved here), measured, then reverted and main rebuilt.

| | unmodified main | instrumented |
|---|---:|---:|
| cold pool `vepo slot create`, n=5 | 2,201 (2,184–2,508) | 2,214 (2,186–2,506) |
| released warm Slot, n=6 | 313.5 (312.8–314.5) | 315.3 (315.0–317.3) |

Warm breakdown (median, n=6, ms): watcher registration 225.2 · classifier walk 69.1 · mount 14.0 · CLI before spawn 3.2 ·
exec to daemon entry 1.6 · everything else under 2 · unexplained 0.4.
Cold breakdown (n=5): `ensure_slot_warm` 1,919 (1,900–2,205) · watcher 225.3 · classifier 68.1 · unexplained 0.4.
The two bench-branch trace points (projection + watcher) would cover 75.9 % of warm and 96.6 % of cold; the classifier
walk is 22 % of warm and is the whole previously unexplained part on this machine.

State dirs per run: VEPO_SKELETON_DIR/CACHE_DIR/INDEX_DIR/DEP_CACHE_DIR under /work/p3/<tag>/state, VEPO_NO_SHIM=1,
VEPO_LAZY_SLOT=0, VEPO_SLOT_TRACE=1. Cold = state dirs deleted before each create. 20 s idle after each create.
