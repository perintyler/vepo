# Delta sequence on ripgrep

vepo 0.1.0 (da5f17b, clean) (binary sha256 e7ed87d9ba6c), harness ef675e84d589, on Linux-7.0.0-1021-gcp-x86_64-with-glibc2.39, 8 CPUs. 5 measured rounds after 1 discarded, 10 transitions each. Times are ms, medians with (min–max).

## Per transition

| Method | n | Ready | Build | Time to passing output | Files rewritten |
|---|---:|---:|---:|---:|---:|
| worktree | 50 | 4 (3–12) | 875 (526–1,031) | 887 (537–1,043) | 2 |
| worktree-shared | 50 | 4 (3–12) | 806 (493–973) | 817 (503–984) | 2 |
| live | 50 | 9 (8–11) | 805 (496–904) | 821 (512–921) | 2 |
| live-fresh | 50 | 9 (8–12) | 841 (493–959) | 858 (509–977) | 2 |
| live-seeded | 50 | 9 (8–11) | 808 (495–892) | 824 (511–910) | 2 |

## Whole sequence, setup and teardown charged

| Method | Runs | Allocate | First cold build | Transitions | Teardown | Total | Payback vs worktree |
|---|---:|---:|---:|---:|---:|---:|---:|
| worktree | 5 | 22 (22–22) | 7,197 (7,115–7,250) | 8,063 (7,949–8,271) | 88 | 15,411 (15,243–15,573) | — |
| worktree-shared | 5 | 22 (22–22) | 3,335 (3,307–3,345) | 7,576 (7,541–7,661) | 6 | 10,914 (10,904–11,029) | 0.0 transitions |
| live | 5 | 22 (21–24) | 3,338 (3,311–3,363) | 7,644 (7,619–7,701) | 12 | 11,041 (10,991–11,066) | 0.0 transitions |
| live-fresh | 5 | 23 (23–25) | 7,177 (7,128–7,251) | 7,652 (7,629–7,886) | 12 | 14,888 (14,830–15,100) | 0.0 transitions |
| live-seeded | 5 | 24 (22–25) | 3,346 (3,326–3,372) | 7,635 (7,618–7,651) | 13 | 11,014 (10,996–11,052) | 0.0 transitions |

## First build in a newly allocated directory

Allocate includes the seed copy where there is one. Target MB is the apparent size of the directory Cargo will build into, before allocation and when allocation returns.

| Method | Allocate | of which seed copy | First build | Allocate + first build | Crates compiled | Target MB before | Target MB at build start |
|---|---:|---:|---:|---:|---:|---:|---:|
| worktree | 22 (22–22) | — | 7,197 (7,115–7,250) | 7,218 (7,137–7,271) | 33 (33–33) | — | — |
| worktree-shared | 22 (22–22) | — | 3,335 (3,307–3,345) | 3,356 (3,329–3,367) | 9 (9–9) | — | — |
| live | 22 (21–24) | — | 3,338 (3,311–3,363) | 3,360 (3,332–3,385) | 9 (9–9) | 446.0 | 446.0 |
| live-fresh | 23 (23–25) | — | 7,177 (7,128–7,251) | 7,202 (7,150–7,275) | 33 (33–33) | 0.0 | 0.0 |
| live-seeded | 24 (22–25) | — | 3,346 (3,326–3,372) | 3,368 (3,350–3,396) | 9 (9–9) | 0.0 | 0.0 |

## One-time preparation (not included in any row above)

- worktree-shared: 7,238 ms, 33 crates compiled. cold cargo build from the primary checkout into the shared CARGO_TARGET_DIR.
- live-seeded: 7,258 ms, 33 crates compiled. cold cargo build in the vepo host checkout (base commit); its target/ is present only while a live-seeded Slot is allocated.

Slot cargo target: `/home/tyler/.cache/vepo/cargo-target/ce66b589/slot-0` on ext2/ext3; benchmark directories on btrfs. It held 446.0 MB from earlier runs when this run started and was emptied once before round 0.

## Memory and disk

| Method | Lease idle RSS MB | Lease peak RSS MB | target/ MB | Volume growth MB |
|---|---:|---:|---:|---:|
| worktree | — | — | 446.0 | 215.9 |
| worktree-shared | — | — | 446.0 | 0.0 |
| live | 29.2 | 30.8 | 446.0 | -215.8 |
| live-fresh | 28.3 | 30.2 | 446.0 | 0.1 |
| live-seeded | 29.0 | 30.7 | 446.0 | -0.1 |

## Untracked file written before a transition

| Method | Runs | Visible in next Delta | Recorded in worker Delta | Next build passed | git clean ms |
|---|---:|---:|---:|---:|---:|
| worktree | 5 | 5 | 0 | 5 | 1.8 |
| worktree-shared | 5 | 5 | 0 | 5 | 1.9 |
| live | 5 | 0 | 0 | 5 | — |
| live-fresh | 5 | 0 | 0 | 5 | — |
| live-seeded | 5 | 0 | 0 | 5 | — |

## Cargo.toml and Cargo.lock change, then back

| Method | Runs | To changed lockfile, passing | Back, passing | Same lease process |
|---|---:|---:|---:|---:|
| worktree | 5 | 1,983 | 472 | — |
| worktree-shared | 5 | 1,969 | 440 | — |
| live | 5 | 1,962 | 449 | 5 |
| live-fresh | 5 | 1,956 | 528 | 5 |
| live-seeded | 5 | 1,914 | 455 | 5 |

Stale-build trap: {"cargo_kept_stale_binary_after_backdated_restore": false, "leftover_v2_binary_fails_v1_check": true}

