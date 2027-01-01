# Delta sequence on ripgrep

vepo 0.1.0 (da5f17b, clean) (binary sha256 e7ed87d9ba6c), harness ef675e84d589, on Linux-7.0.0-1021-gcp-x86_64-with-glibc2.39, 8 CPUs. 1 measured rounds after 0 discarded, 10 transitions each. Times are ms, medians with (min–max).

## Per transition

| Method | n | Ready | Build | Time to passing output | Files rewritten |
|---|---:|---:|---:|---:|---:|
| worktree | 10 | 4 (3–12) | 849 (535–922) | 861 (546–934) | 2 |
| worktree-reflink | 10 | 4 (3–12) | 856 (525–943) | 867 (536–955) | 2 |
| worktree-sccache | 10 | 4 (3–12) | 855 (538–947) | 866 (550–959) | 2 |
| worktree-sccache-noinc | 10 | 4 (3–12) | 1,667 (1,563–2,564) | 1,678 (1,574–2,575) | 2 |
| worktree-shared | 10 | 4 (3–12) | 854 (529–923) | 865 (540–935) | 2 |
| live | 10 | 9 (8–10) | 860 (531–930) | 877 (548–948) | 2 |
| live-fresh | 10 | 9 (8–10) | 853 (531–938) | 870 (548–956) | 2 |
| live-seeded | 10 | 9 (8–10) | 852 (527–948) | 868 (543–966) | 2 |

## Whole sequence, setup and teardown charged

| Method | Runs | Allocate | First cold build | Transitions | Teardown | Total | Payback vs worktree |
|---|---:|---:|---:|---:|---:|---:|---:|
| worktree | 1 | 24 (24–24) | 7,242 (7,242–7,242) | 7,923 (7,923–7,923) | 89 | 15,278 (15,278–15,278) | — |
| worktree-reflink | 1 | 60 (60–60) | 3,495 (3,495–3,495) | 8,213 (8,213–8,213) | 83 | 11,852 (11,852–11,852) | 0.0 transitions |
| worktree-sccache | 1 | 22 (22–22) | 3,997 (3,997–3,997) | 8,043 (8,043–8,043) | 92 | 12,154 (12,154–12,154) | 0.0 transitions |
| worktree-sccache-noinc | 1 | 22 (22–22) | 3,265 (3,265–3,265) | 17,832 (17,832–17,832) | 44 | 21,163 (21,163–21,163) | 0.0 transitions |
| worktree-shared | 1 | 22 (22–22) | 3,323 (3,323–3,323) | 7,951 (7,951–7,951) | 7 | 11,302 (11,302–11,302) | 0.0 transitions |
| live | 1 | 21 (21–21) | 7,235 (7,235–7,235) | 8,080 (8,080–8,080) | 12 | 15,348 (15,348–15,348) | 0.0 transitions |
| live-fresh | 1 | 23 (23–23) | 7,333 (7,333–7,333) | 8,048 (8,048–8,048) | 12 | 15,416 (15,416–15,416) | never |
| live-seeded | 1 | 53 (53–53) | 3,517 (3,517–3,517) | 8,059 (8,059–8,059) | 12 | 11,642 (11,642–11,642) | 0.0 transitions |

## First build in a newly allocated directory

Allocate includes the seed copy where there is one. Target MB is the apparent size of the directory Cargo will build into, before allocation and when allocation returns.

| Method | Allocate | of which seed copy | First build | Allocate + first build | Crates compiled | Target MB before | Target MB at build start |
|---|---:|---:|---:|---:|---:|---:|---:|
| worktree | 24 (24–24) | — | 7,242 (7,242–7,242) | 7,266 (7,266–7,266) | 33 (33–33) | — | — |
| worktree-reflink | 60 (60–60) | 39 | 3,495 (3,495–3,495) | 3,556 (3,556–3,556) | 9 (9–9) | — | — |
| worktree-sccache | 22 (22–22) | — | 3,997 (3,997–3,997) | 4,019 (4,019–4,019) | 33 (33–33) | — | — |
| worktree-sccache-noinc | 22 (22–22) | — | 3,265 (3,265–3,265) | 3,287 (3,287–3,287) | 33 (33–33) | — | — |
| worktree-shared | 22 (22–22) | — | 3,323 (3,323–3,323) | 3,344 (3,344–3,344) | 9 (9–9) | — | — |
| live | 21 (21–21) | — | 7,235 (7,235–7,235) | 7,256 (7,256–7,256) | 33 (33–33) | 0.0 | 0.0 |
| live-fresh | 23 (23–23) | — | 7,333 (7,333–7,333) | 7,356 (7,356–7,356) | 33 (33–33) | 0.0 | 0.0 |
| live-seeded | 53 (53–53) | — | 3,517 (3,517–3,517) | 3,570 (3,570–3,570) | 9 (9–9) | 0.0 | 343.2 |

## One-time preparation (not included in any row above)

- worktree-reflink: 7,259 ms, 33 crates compiled. cold cargo build in the primary checkout (base commit); its target/ is the reflink source for every new worktree.
- worktree-shared: 7,229 ms, 33 crates compiled. cold cargo build from the primary checkout into the shared CARGO_TARGET_DIR.
- worktree-sccache: 8,277 ms, 33 crates compiled. cold cargo build with the sccache wrapper and an empty cache, in a scratch worktree (base commit) that is then deleted.
- worktree-sccache-noinc: 6,970 ms, 33 crates compiled. cold cargo build with the sccache wrapper and an empty cache, in a scratch worktree (base commit) that is then deleted.
- live-seeded: 7,197 ms, 33 crates compiled. cold cargo build in the vepo host checkout (base commit); its target/ is present only while a live-seeded Slot is allocated.

Slot cargo target: `/work/vhome/.cache/vepo/cargo-target/ce66b589/slot-0` on btrfs; benchmark directories on btrfs. It held 0.0 MB from earlier runs when this run started and was emptied once before round 0.

## Memory and disk

| Method | Lease idle RSS MB | Lease peak RSS MB | target/ MB | Volume growth MB |
|---|---:|---:|---:|---:|
| worktree | — | — | 445.9 | 389.4 |
| worktree-reflink | — | — | 446.0 | 859.4 |
| worktree-sccache | — | — | 446.0 | 0.0 |
| worktree-sccache-noinc | — | — | 261.3 | 127.5 |
| worktree-shared | — | — | 446.0 | -203.9 |
| live | 29.4 | 31.1 | 446.0 | 0.0 |
| live-fresh | 26.3 | 28.2 | 446.0 | 77.4 |
| live-seeded | 27.7 | 29.1 | 446.0 | 241.7 |

## Untracked file written before a transition

| Method | Runs | Visible in next Delta | Recorded in worker Delta | Next build passed | git clean ms |
|---|---:|---:|---:|---:|---:|
| worktree | 1 | 1 | 0 | 1 | 1.8 |
| worktree-reflink | 1 | 1 | 0 | 1 | 1.8 |
| worktree-sccache | 1 | 1 | 0 | 1 | 1.9 |
| worktree-sccache-noinc | 1 | 1 | 0 | 1 | 1.8 |
| worktree-shared | 1 | 1 | 0 | 1 | 1.8 |
| live | 1 | 0 | 0 | 1 | — |
| live-fresh | 1 | 0 | 0 | 1 | — |
| live-seeded | 1 | 0 | 0 | 1 | — |

## Cargo.toml and Cargo.lock change, then back

| Method | Runs | To changed lockfile, passing | Back, passing | Same lease process |
|---|---:|---:|---:|---:|
| worktree | 1 | 1,950 | 471 | — |
| worktree-reflink | 1 | 1,934 | 476 | — |
| worktree-sccache | 1 | 2,033 | 474 | — |
| worktree-sccache-noinc | 1 | 1,573 | 1,576 | — |
| worktree-shared | 1 | 1,947 | 472 | — |
| live | 1 | 1,986 | 491 | 1 |
| live-fresh | 1 | 2,005 | 481 | 1 |
| live-seeded | 1 | 1,977 | 477 | 1 |

Stale-build trap: {"cargo_kept_stale_binary_after_backdated_restore": false, "leftover_v2_binary_fails_v1_check": true}

