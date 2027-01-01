# Delta sequence on ripgrep

vepo 0.1.0 (da5f17b, clean) (binary sha256 e7ed87d9ba6c), harness ef675e84d589, on Linux-7.0.0-1021-gcp-x86_64-with-glibc2.39, 8 CPUs. 5 measured rounds after 1 discarded, 10 transitions each. Times are ms, medians with (min–max).

## Per transition

| Method | n | Ready | Build | Time to passing output | Files rewritten |
|---|---:|---:|---:|---:|---:|
| worktree | 50 | 4 (3–12) | 852 (526–946) | 863 (536–957) | 2 |
| worktree-reflink | 50 | 4 (3–12) | 845 (524–951) | 856 (535–963) | 2 |
| worktree-sccache | 50 | 4 (3–12) | 860 (524–948) | 872 (535–959) | 2 |
| worktree-sccache-noinc | 50 | 4 (3–12) | 1,664 (1,536–2,570) | 1,675 (1,547–2,581) | 2 |
| worktree-shared | 50 | 4 (3–12) | 853 (521–948) | 865 (532–960) | 2 |
| live | 50 | 9 (8–12) | 852 (532–943) | 869 (548–962) | 2 |
| live-fresh | 50 | 9 (8–11) | 850 (523–1,115) | 866 (540–1,133) | 2 |
| live-seeded | 50 | 9 (8–10) | 857 (528–942) | 874 (545–960) | 2 |

## Whole sequence, setup and teardown charged

| Method | Runs | Allocate | First cold build | Transitions | Teardown | Total | Payback vs worktree |
|---|---:|---:|---:|---:|---:|---:|---:|
| worktree | 5 | 22 (21–22) | 7,204 (7,170–7,244) | 7,971 (7,958–8,013) | 89 | 15,292 (15,245–15,328) | — |
| worktree-reflink | 5 | 61 (60–62) | 3,481 (3,435–3,532) | 7,956 (7,930–7,968) | 86 | 11,594 (11,526–11,635) | 0.0 transitions |
| worktree-sccache | 5 | 22 (22–22) | 3,990 (3,973–4,045) | 8,031 (7,988–8,057) | 90 | 12,133 (12,078–12,197) | 0.0 transitions |
| worktree-sccache-noinc | 5 | 22 (22–22) | 3,290 (3,246–3,292) | 17,790 (17,757–17,854) | 43 | 21,144 (21,114–21,193) | 0.0 transitions |
| worktree-shared | 5 | 22 (22–22) | 3,321 (3,306–3,374) | 7,971 (7,922–8,020) | 7 | 11,320 (11,256–11,423) | 0.0 transitions |
| live | 5 | 22 (21–23) | 3,333 (3,324–3,456) | 8,058 (8,037–8,132) | 13 | 11,434 (11,404–11,562) | 0.0 transitions |
| live-fresh | 5 | 23 (22–24) | 7,279 (7,241–7,344) | 8,090 (8,033–8,267) | 13 | 15,389 (15,378–15,648) | never |
| live-seeded | 5 | 55 (54–56) | 3,510 (3,446–3,565) | 8,048 (8,005–8,093) | 13 | 11,599 (11,565–11,726) | 0.0 transitions |

## First build in a newly allocated directory

Allocate includes the seed copy where there is one. Target MB is the apparent size of the directory Cargo will build into, before allocation and when allocation returns.

| Method | Allocate | of which seed copy | First build | Allocate + first build | Crates compiled | Target MB before | Target MB at build start |
|---|---:|---:|---:|---:|---:|---:|---:|
| worktree | 22 (21–22) | — | 7,204 (7,170–7,244) | 7,225 (7,192–7,265) | 33 (33–33) | — | — |
| worktree-reflink | 61 (60–62) | 39 | 3,481 (3,435–3,532) | 3,543 (3,496–3,594) | 9 (9–9) | — | — |
| worktree-sccache | 22 (22–22) | — | 3,990 (3,973–4,045) | 4,011 (3,995–4,067) | 33 (33–33) | — | — |
| worktree-sccache-noinc | 22 (22–22) | — | 3,290 (3,246–3,292) | 3,312 (3,268–3,314) | 33 (33–33) | — | — |
| worktree-shared | 22 (22–22) | — | 3,321 (3,306–3,374) | 3,343 (3,327–3,396) | 9 (9–9) | — | — |
| live | 22 (21–23) | — | 3,333 (3,324–3,456) | 3,357 (3,347–3,478) | 9 (9–9) | 446.0 | 446.0 |
| live-fresh | 23 (22–24) | — | 7,279 (7,241–7,344) | 7,302 (7,264–7,368) | 33 (33–33) | 0.0 | 0.0 |
| live-seeded | 55 (54–56) | — | 3,510 (3,446–3,565) | 3,564 (3,501–3,622) | 9 (9–9) | 0.0 | 343.2 |

## One-time preparation (not included in any row above)

- worktree-reflink: 7,226 ms, 33 crates compiled. cold cargo build in the primary checkout (base commit); its target/ is the reflink source for every new worktree.
- worktree-shared: 7,252 ms, 33 crates compiled. cold cargo build from the primary checkout into the shared CARGO_TARGET_DIR.
- worktree-sccache: 7,745 ms, 33 crates compiled. cold cargo build with the sccache wrapper and an empty cache, in a scratch worktree (base commit) that is then deleted.
- worktree-sccache-noinc: 7,032 ms, 33 crates compiled. cold cargo build with the sccache wrapper and an empty cache, in a scratch worktree (base commit) that is then deleted.
- live-seeded: 7,257 ms, 33 crates compiled. cold cargo build in the vepo host checkout (base commit); its target/ is present only while a live-seeded Slot is allocated.

Slot cargo target: `/work/vhome/.cache/vepo/cargo-target/ce66b589/slot-0` on btrfs; benchmark directories on btrfs. It held 446.0 MB from earlier runs when this run started and was emptied once before round 0.

## Memory and disk

| Method | Lease idle RSS MB | Lease peak RSS MB | target/ MB | Volume growth MB |
|---|---:|---:|---:|---:|
| worktree | — | — | 446.0 | 0.0 |
| worktree-reflink | — | — | 446.0 | 0.0 |
| worktree-sccache | — | — | 446.0 | 238.5 |
| worktree-sccache-noinc | — | — | 261.3 | 239.2 |
| worktree-shared | — | — | 446.0 | -304.9 |
| live | 29.3 | 30.9 | 446.0 | -76.0 |
| live-fresh | 28.4 | 30.1 | 446.0 | 75.8 |
| live-seeded | 29.2 | 30.8 | 446.0 | 0.1 |

## Untracked file written before a transition

| Method | Runs | Visible in next Delta | Recorded in worker Delta | Next build passed | git clean ms |
|---|---:|---:|---:|---:|---:|
| worktree | 5 | 5 | 0 | 5 | 1.8 |
| worktree-reflink | 5 | 5 | 0 | 5 | 1.8 |
| worktree-sccache | 5 | 5 | 0 | 5 | 1.8 |
| worktree-sccache-noinc | 5 | 5 | 0 | 5 | 1.9 |
| worktree-shared | 5 | 5 | 0 | 5 | 1.8 |
| live | 5 | 0 | 0 | 5 | — |
| live-fresh | 5 | 0 | 0 | 5 | — |
| live-seeded | 5 | 0 | 0 | 5 | — |

## Cargo.toml and Cargo.lock change, then back

| Method | Runs | To changed lockfile, passing | Back, passing | Same lease process |
|---|---:|---:|---:|---:|
| worktree | 5 | 1,977 | 474 | — |
| worktree-reflink | 5 | 1,947 | 472 | — |
| worktree-sccache | 5 | 1,991 | 476 | — |
| worktree-sccache-noinc | 5 | 1,576 | 1,580 | — |
| worktree-shared | 5 | 2,007 | 473 | — |
| live | 5 | 2,006 | 485 | 5 |
| live-fresh | 5 | 2,011 | 481 | 5 |
| live-seeded | 5 | 2,006 | 481 | 5 |

Stale-build trap: {"cargo_kept_stale_binary_after_backdated_restore": false, "leftover_v2_binary_fails_v1_check": true}

