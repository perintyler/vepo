# Concurrent lines of work on ripgrep 14.1.1

vepo 0.1.0 (da5f17b, clean) (binary sha256 e7ed87d9ba6c), harness 6a3c8758f65d, cargo 1.100.1 (3acc79c0c 2026-11-05), git version 2.43.0, Linux-7.0.0-1021-gcp-x86_64-with-glibc2.39, 8 CPUs. 5 measured rounds after 1 discarded per (method, N), method order rotated. 5 steady-state iterations per line. Times are ms, medians with (min–max) over measured rounds (wall, CPU) or over all lines/steps of those rounds (per line, per step). Cargo jobs: default for every method. A run counts only if every line verified.

Filesystems: work btrfs, Slot build output btrfs at `/work/cb/vhome-full1/.cache/vepo/cargo-target/8e044e55`, shared target btrfs, sccache cache btrfs.

## N = 1

### Cold start: allocate and build until verified

| Method | Runs passed | Wall until all N pass | Per line, start to pass | Allocate | First build | Crates compiled per line | CPU s | Builds that waited on a build-directory lock |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| wt-plain | 5/5 | 7,290 (7,188–7,334) | 7,290 (7,188–7,334) | 22 (22–23) | 7,259 (7,158–7,303) | 33 (33–33) | 29.7 (29.6–29.8) | 0 |
| wt-reflink | 5/5 | 3,596 (3,491–3,604) | 3,596 (3,490–3,604) | 62 (61–62) | 3,527 (3,421–3,534) | 9 (9–9) | 10.5 (10.3–10.7) | 0 |
| wt-shared | 5/5 | 3,518 (3,454–3,555) | 3,517 (3,454–3,555) | 22 (22–23) | 3,487 (3,423–3,524) | 9 (9–9) | 10.5 (10.4–10.5) | 0 |
| wt-sccache | 5/5 | 4,053 (3,978–4,114) | 4,053 (3,978–4,114) | 22 (22–23) | 4,022 (3,947–4,083) | 33 (33–33) | 13.7 (13.6–13.8) | 0 |
| slot-fresh | 5/5 | 7,292 (7,283–7,324) | 7,292 (7,283–7,324) | 20 (19–21) | 7,263 (7,255–7,296) | 33 (33–33) | 30.0 (29.8–30.5) | 0 |
| slot-seeded | 5/5 | 3,562 (3,535–3,634) | 3,562 (3,535–3,634) | 51 (50–54) | 3,501 (3,476–3,575) | 9 (9–9) | 10.7 (10.6–10.9) | 0 |
| slot-leftover | 5/5 | 572 (566–578) | 572 (566–578) | 10 (10–10) | 553 (548–560) | 1 (1–1) | 1.1 (1.1–1.1) | 0 |
| wt-retained | 5/5 | 573 (570–575) | 572 (570–575) | 13 (13–13) | 552 (549–554) | 1 (1–1) | 1.1 (1.1–1.1) | 0 |

### Steady state: 5 edit-and-build iterations per line, all lines concurrent

| Method | Runs passed | Wall until all lines finish | Per line, all iterations | Per iteration to pass | of which edit+record | of which build | CPU s | Builds that waited on a build-directory lock |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| wt-plain | 5/5 | 3,634 (3,623–3,641) | 3,634 (3,623–3,641) | 745 (549–842) | 5.0 (4.6–14.7) | 724 (536–829) | 6.7 (6.7–6.8) | 0/25 |
| wt-reflink | 5/5 | 3,635 (3,616–3,668) | 3,635 (3,616–3,668) | 745 (546–847) | 5.0 (4.6–14.8) | 723 (533–834) | 6.7 (6.7–6.7) | 0/25 |
| wt-shared | 5/5 | 3,637 (3,623–3,668) | 3,637 (3,623–3,668) | 746 (548–848) | 5.0 (4.6–15.8) | 728 (535–835) | 6.7 (6.6–6.9) | 0/25 |
| wt-sccache | 5/5 | 3,655 (3,631–3,672) | 3,655 (3,631–3,672) | 750 (542–849) | 4.9 (4.5–14.7) | 727 (529–837) | 6.8 (6.7–6.8) | 0/25 |
| slot-fresh | 5/5 | 3,652 (3,637–3,660) | 3,652 (3,637–3,660) | 745 (546–846) | 5.0 (4.3–12.5) | 726 (533–834) | 6.7 (6.7–6.8) | 0/25 |
| slot-seeded | 5/5 | 3,662 (3,636–3,681) | 3,662 (3,636–3,681) | 749 (544–849) | 4.9 (4.3–13.7) | 732 (531–835) | 6.7 (6.6–6.8) | 0/25 |
| slot-leftover | 5/5 | 3,666 (3,647–3,678) | 3,666 (3,647–3,678) | 750 (550–846) | 5.0 (4.3–9.9) | 733 (537–833) | 6.7 (6.7–6.7) | 0/25 |
| wt-retained | 5/5 | 3,611 (3,605–3,647) | 3,611 (3,604–3,647) | 733 (546–848) | 4.9 (4.7–5.6) | 719 (533–835) | 6.7 (6.6–6.7) | 0/25 |

### Memory and disk

Peak RSS is the largest 0.2 s sample of summed RSS (shared pages counted once per process). Build processes: cargo, rustc, linker, build scripts, sccache, git. vepo processes: leases and CLI calls. Disk is build output after the steady phase: apparent bytes, and bytes not shared with any other file (btrfs exclusive).

| Method | Cold peak build RSS MB | Cold peak vepo RSS MB | Steady peak build RSS MB | Steady peak vepo RSS MB | vepo RSS at end MB | Build output MB | Exclusive MB | Other cache MB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| wt-plain | 1,343 (1,340–1,401) | 0.0 | 466 (390–477) | 0.0 | — | 341 | 343 | — |
| wt-reflink | 896 (864–922) | 0.0 | 466 (420–476) | 0.0 | — | 341 | 206 | — |
| wt-shared | 766 (742–788) | 0.0 | 450 (414–466) | 0.0 | — | 341 | 206 | — |
| wt-sccache | 662 (641–716) | 0.0 | 438 (416–485) | 0.0 | — | 341 | 343 | 28 |
| slot-fresh | 1,329 (1,275–1,369) | 29.7 | 467 (448–483) | 33.8 | 33.8 | 341 | 343 | — |
| slot-seeded | 888 (875–914) | 98.2 | 465 (408–487) | 34.0 | 33.9 | 341 | 206 | — |
| slot-leftover | 398 (225–429) | 16.4 | 454 (432–468) | 20.7 | 20.7 | 341 | 343 | — |
| wt-retained | 377 (222–417) | 0.0 | 456 (428–481) | 0.0 | — | 341 | 343 | — |

## N = 2

### Cold start: allocate and build until verified

| Method | Runs passed | Wall until all N pass | Per line, start to pass | Allocate | First build | Crates compiled per line | CPU s | Builds that waited on a build-directory lock |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| wt-plain | 5/5 | 10,456 (10,424–10,565) | 10,436 (10,182–10,565) | 23 (23–24) | 10,404 (10,150–10,534) | 33 (33–33) | 66.0 (65.9–66.8) | 0 |
| wt-reflink | 5/5 | 4,542 (4,470–4,587) | 4,536 (4,380–4,587) | 77 (76–79) | 4,451 (4,295–4,501) | 9 (9–9) | 23.7 (23.6–24.4) | 0 |
| wt-shared | 0/5 | — | — | — | — | — | — | 0 |
| wt-sccache | 5/5 | 5,361 (5,308–5,392) | 5,331 (5,255–5,392) | 24 (23–24) | 5,299 (5,222–5,360) | 33 (33–33) | 30.5 (30.4–30.6) | 0 |
| slot-fresh | 5/5 | 10,526 (10,409–10,647) | 10,501 (10,120–10,647) | 27 (26–28) | 10,464 (10,084–10,611) | 33 (33–33) | 66.5 (65.9–67.0) | 0 |
| slot-seeded | 5/5 | 4,630 (4,567–4,645) | 4,625 (4,524–4,645) | 106 (101–107) | 4,512 (4,413–4,531) | 9 (9–9) | 24.1 (24.0–24.1) | 0 |
| slot-leftover | 5/5 | 650 (641–662) | 645 (625–662) | 11 (11–12) | 626 (606–643) | 1 (1–1) | 2.1 (2.1–2.2) | 0 |
| wt-retained | 5/5 | 643 (638–657) | 643 (630–657) | 13 (11–13) | 623 (609–636) | 1 (1–1) | 2.1 (2.1–2.2) | 0 |

### Steady state: 5 edit-and-build iterations per line, all lines concurrent

| Method | Runs passed | Wall until all lines finish | Per line, all iterations | Per iteration to pass | of which edit+record | of which build | CPU s | Builds that waited on a build-directory lock |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| wt-plain | 5/5 | 4,004 (3,996–4,102) | 4,000 (3,936–4,102) | 817 (589–951) | 5.0 (4.4–14.8) | 796 (577–939) | 13.3 (13.2–13.5) | 0/50 |
| wt-reflink | 5/5 | 3,988 (3,963–4,052) | 3,985 (3,933–4,052) | 809 (591–936) | 5.0 (4.4–15.7) | 790 (578–924) | 13.3 (13.2–13.4) | 0/50 |
| wt-shared | 0/5 | — | — | — | — | — | — | 0/0 |
| wt-sccache | 5/5 | 4,037 (3,998–4,066) | 4,025 (3,975–4,066) | 822 (588–963) | 5.0 (4.5–17.1) | 799 (576–951) | 13.4 (13.4–13.6) | 0/50 |
| slot-fresh | 5/5 | 4,031 (4,022–4,049) | 4,025 (3,944–4,049) | 820 (583–958) | 5.2 (4.3–14.0) | 802 (566–945) | 13.4 (13.3–13.6) | 0/50 |
| slot-seeded | 5/5 | 4,035 (4,005–4,056) | 4,031 (3,995–4,056) | 820 (602–949) | 5.2 (4.2–14.0) | 802 (589–935) | 13.2 (13.2–13.4) | 0/50 |
| slot-leftover | 5/5 | 4,041 (4,022–4,082) | 4,041 (4,017–4,082) | 816 (592–955) | 5.0 (4.3–12.7) | 798 (579–942) | 13.3 (13.3–13.7) | 0/50 |
| wt-retained | 5/5 | 3,996 (3,972–4,056) | 3,986 (3,968–4,056) | 808 (598–972) | 4.9 (4.4–5.9) | 794 (585–960) | 13.3 (13.1–13.3) | 0/50 |

### Memory and disk

Peak RSS is the largest 0.2 s sample of summed RSS (shared pages counted once per process). Build processes: cargo, rustc, linker, build scripts, sccache, git. vepo processes: leases and CLI calls. Disk is build output after the steady phase: apparent bytes, and bytes not shared with any other file (btrfs exclusive).

| Method | Cold peak build RSS MB | Cold peak vepo RSS MB | Steady peak build RSS MB | Steady peak vepo RSS MB | vepo RSS at end MB | Build output MB | Exclusive MB | Other cache MB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| wt-plain | 2,714 (2,572–2,833) | 0.0 | 855 (727–936) | 0.0 | — | 682 | 686 | — |
| wt-reflink | 1,722 (1,696–1,799) | 0.0 | 895 (866–946) | 0.0 | — | 682 | 413 | — |
| wt-shared | — | — | — | — | — | — | — | — |
| wt-sccache | 1,366 (1,341–1,709) | 0.0 | 829 (823–926) | 0.0 | — | 682 | 686 | 28 |
| slot-fresh | 2,638 (2,607–2,816) | 110.9 | 902 (798–930) | 51.6 | 51.6 | 682 | 686 | — |
| slot-seeded | 1,822 (1,478–1,918) | 47.8 | 892 (765–940) | 53.5 | 53.5 | 682 | 413 | — |
| slot-leftover | 524 (450–916) | 32.9 | 885 (717–925) | 41.5 | 41.5 | 682 | 413 | — |
| wt-retained | 782 (682–911) | 0.0 | 907 (799–931) | 0.0 | — | 682 | 413 | — |

## N = 4

### Cold start: allocate and build until verified

| Method | Runs passed | Wall until all N pass | Per line, start to pass | Allocate | First build | Crates compiled per line | CPU s | Builds that waited on a build-directory lock |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| wt-plain | 5/5 | 18,974 (18,962–19,031) | 18,879 (18,633–19,031) | 26 (25–30) | 18,836 (18,597–18,996) | 33 (33–33) | 143.1 (143.1–143.4) | 0 |
| wt-reflink | 5/5 | 7,616 (7,537–7,680) | 7,546 (7,123–7,680) | 111 (99–117) | 7,423 (6,985–7,560) | 9 (9–9) | 51.1 (51.0–51.3) | 0 |
| wt-shared | 0/5 | — | — | — | — | — | — | 0 |
| wt-sccache | 5/5 | 9,177 (9,091–9,208) | 9,077 (8,901–9,207) | 26 (25–27) | 9,042 (8,865–9,173) | 33 (33–33) | 64.9 (64.6–65.2) | 0 |
| slot-fresh | 5/5 | 19,142 (19,037–19,162) | 18,967 (18,704–19,162) | 43 (39–49) | 18,912 (18,649–19,107) | 33 (33–33) | 143.2 (143.1–143.3) | 0 |
| slot-seeded | 5/5 | 7,779 (7,675–11,722) | 7,669 (7,457–11,722) | 203 (140–503) | 7,444 (7,264–11,205) | 9 (9–33) | 51.7 (51.6–73.8) | 0 |
| slot-leftover | 5/5 | 812 (811–816) | 807 (789–816) | 12 (11–13) | 785 (767–796) | 1 (1–1) | 4.2 (4.2–4.2) | 0 |
| wt-retained | 5/5 | 817 (814–822) | 807 (786–822) | 13 (13–15) | 785 (763–801) | 1 (1–1) | 4.2 (4.2–4.3) | 0 |

### Steady state: 5 edit-and-build iterations per line, all lines concurrent

| Method | Runs passed | Wall until all lines finish | Per line, all iterations | Per iteration to pass | of which edit+record | of which build | CPU s | Builds that waited on a build-directory lock |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| wt-plain | 5/5 | 5,116 (5,047–5,155) | 5,111 (5,009–5,155) | 990 (721–1,259) | 5.3 (4.5–16.4) | 966 (706–1,245) | 27.3 (27.0–27.4) | 0/100 |
| wt-reflink | 5/5 | 5,071 (5,051–5,097) | 5,066 (5,008–5,097) | 985 (722–1,237) | 5.3 (4.4–26.0) | 966 (671–1,224) | 27.2 (27.0–27.4) | 0/100 |
| wt-shared | 0/5 | — | — | — | — | — | — | 0/0 |
| wt-sccache | 5/5 | 5,129 (5,107–5,212) | 5,118 (5,086–5,212) | 1,000 (741–1,287) | 5.3 (4.3–25.4) | 977 (728–1,274) | 27.5 (27.3–27.9) | 0/100 |
| slot-fresh | 5/5 | 5,112 (5,097–5,141) | 5,098 (5,070–5,141) | 992 (726–1,262) | 5.8 (4.5–18.7) | 971 (707–1,248) | 27.5 (27.3–27.5) | 0/100 |
| slot-seeded | 5/5 | 5,113 (5,070–5,121) | 5,091 (4,967–5,121) | 992 (700–1,248) | 5.7 (4.2–24.0) | 972 (681–1,235) | 27.5 (27.1–27.6) | 0/100 |
| slot-leftover | 5/5 | 5,101 (5,062–5,126) | 5,094 (4,990–5,126) | 990 (683–1,267) | 5.8 (4.4–18.9) | 967 (652–1,253) | 27.2 (27.1–27.4) | 0/100 |
| wt-retained | 5/5 | 5,066 (5,023–5,113) | 5,052 (4,998–5,113) | 979 (726–1,265) | 5.2 (4.4–14.7) | 965 (714–1,251) | 27.0 (26.8–27.2) | 0/100 |

### Memory and disk

Peak RSS is the largest 0.2 s sample of summed RSS (shared pages counted once per process). Build processes: cargo, rustc, linker, build scripts, sccache, git. vepo processes: leases and CLI calls. Disk is build output after the steady phase: apparent bytes, and bytes not shared with any other file (btrfs exclusive).

| Method | Cold peak build RSS MB | Cold peak vepo RSS MB | Steady peak build RSS MB | Steady peak vepo RSS MB | vepo RSS at end MB | Build output MB | Exclusive MB | Other cache MB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| wt-plain | 5,197 (5,121–5,288) | 0.0 | 1,838 (1,749–1,859) | 0.0 | — | 1,364 | 1,372 | — |
| wt-reflink | 3,888 (3,628–3,984) | 0.0 | 1,796 (1,723–1,917) | 0.0 | — | 1,364 | 826 | — |
| wt-shared | — | — | — | — | — | — | — | — |
| wt-sccache | 3,649 (2,955–3,766) | 0.0 | 1,774 (1,664–2,004) | 0.0 | — | 1,364 | 1,372 | 28 |
| slot-fresh | 5,216 (5,152–5,362) | 118.2 | 1,708 (1,699–1,791) | 94.0 | 94.0 | 1,364 | 1,372 | — |
| slot-seeded | 3,817 (3,690–4,033) | 95.7 | 1,785 (1,625–1,849) | 95.0 | 94.6 | 1,364 | 826 | — |
| slot-leftover | 1,744 (1,346–1,793) | 65.5 | 1,821 (1,625–1,958) | 82.9 | 82.6 | 1,364 | 826 | — |
| wt-retained | 1,522 (1,333–1,824) | 0.0 | 1,691 (1,633–1,817) | 0.0 | — | 1,364 | 826 | — |

## N = 8

### Cold start: allocate and build until verified

| Method | Runs passed | Wall until all N pass | Per line, start to pass | Allocate | First build | Crates compiled per line | CPU s | Builds that waited on a build-directory lock |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| wt-plain | 5/5 | 38,469 (38,399–38,498) | 38,432 (38,005–38,498) | 52 (43–57) | 38,371 (37,938–38,440) | 33 (33–33) | 300.4 (300.1–301.6) | 0 |
| wt-reflink | 5/5 | 15,174 (15,150–15,266) | 15,145 (14,723–15,265) | 290 (248–306) | 14,841 (14,398–14,992) | 9 (9–9) | 108.7 (108.4–108.8) | 0 |
| wt-shared | 0/5 | — | — | — | — | — | — | 0 |
| wt-sccache | 5/5 | 17,992 (17,940–18,062) | 17,962 (17,516–18,062) | 50 (43–56) | 17,901 (17,450–18,008) | 33 (33–33) | 136.5 (136.3–136.7) | 0 |
| slot-fresh | 5/5 | 38,433 (38,407–38,555) | 38,414 (38,085–38,555) | 83 (68–102) | 38,322 (37,962–38,462) | 33 (33–33) | 301.5 (301.1–302.1) | 0 |
| slot-seeded | 5/5 | 15,178 (15,099–15,289) | 15,077 (14,547–15,289) | 393 (313–426) | 14,651 (14,192–14,950) | 9 (9–9) | 109.8 (109.3–110.1) | 0 |
| slot-leftover | 5/5 | 1,338 (1,329–1,345) | 1,315 (1,214–1,345) | 16 (13–19) | 1,288 (1,159–1,320) | 1 (1–1) | 9.5 (9.5–9.5) | 0 |
| wt-retained | 5/5 | 1,345 (1,337–1,363) | 1,329 (1,191–1,363) | 24 (23–26) | 1,294 (1,150–1,332) | 1 (1–1) | 9.6 (9.6–9.7) | 0 |

### Steady state: 5 edit-and-build iterations per line, all lines concurrent

| Method | Runs passed | Wall until all lines finish | Per line, all iterations | Per iteration to pass | of which edit+record | of which build | CPU s | Builds that waited on a build-directory lock |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| wt-plain | 5/5 | 8,855 (8,839–8,873) | 8,837 (8,365–8,873) | 1,674 (1,070–2,371) | 10.0 (5.2–34.4) | 1,635 (1,032–2,348) | 61.9 (61.8–62.0) | 0/200 |
| wt-reflink | 5/5 | 9,081 (9,051–9,200) | 9,051 (8,456–9,200) | 1,676 (1,070–2,564) | 17.1 (5.2–117.1) | 1,636 (928–2,537) | 62.2 (62.1–62.5) | 0/200 |
| wt-shared | 0/5 | — | — | — | — | — | — | 0/0 |
| wt-sccache | 5/5 | 9,358 (9,117–9,554) | 9,112 (8,221–9,554) | 1,728 (1,036–2,976) | 11.3 (4.9–646.3) | 1,689 (1,001–2,950) | 62.8 (62.4–63.1) | 0/200 |
| slot-fresh | 5/5 | 8,950 (8,846–9,122) | 8,936 (8,316–9,122) | 1,698 (986–2,403) | 11.0 (4.9–346.0) | 1,659 (949–2,365) | 62.2 (62.1–62.3) | 0/200 |
| slot-seeded | 5/5 | 8,816 (8,766–8,830) | 8,777 (8,600–8,830) | 1,658 (1,104–2,351) | 11.9 (5.3–72.0) | 1,629 (1,039–2,332) | 61.9 (61.7–62.1) | 0/200 |
| slot-leftover | 5/5 | 8,849 (8,775–8,900) | 8,808 (8,212–8,900) | 1,659 (963–2,323) | 10.1 (4.5–54.4) | 1,630 (930–2,306) | 61.5 (61.5–61.7) | 0/200 |
| wt-retained | 5/5 | 8,811 (8,787–8,902) | 8,789 (8,351–8,902) | 1,669 (1,042–2,343) | 8.7 (4.8–64.8) | 1,646 (1,013–2,309) | 61.1 (61.1–61.6) | 0/200 |

### Memory and disk

Peak RSS is the largest 0.2 s sample of summed RSS (shared pages counted once per process). Build processes: cargo, rustc, linker, build scripts, sccache, git. vepo processes: leases and CLI calls. Disk is build output after the steady phase: apparent bytes, and bytes not shared with any other file (btrfs exclusive).

| Method | Cold peak build RSS MB | Cold peak vepo RSS MB | Steady peak build RSS MB | Steady peak vepo RSS MB | vepo RSS at end MB | Build output MB | Exclusive MB | Other cache MB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| wt-plain | 10,743 (10,611–10,774) | 0.0 | 3,933 (3,800–3,956) | 0.0 | — | 2,728 | 2,743 | — |
| wt-reflink | 8,244 (7,982–8,264) | 0.0 | 3,800 (3,754–3,928) | 0.0 | — | 2,728 | 1,651 | — |
| wt-shared | — | — | — | — | — | — | — | — |
| wt-sccache | 8,288 (7,890–8,550) | 0.0 | 3,461 (3,225–4,099) | 0.0 | — | 2,728 | 2,743 | 28 |
| slot-fresh | 10,659 (10,557–10,813) | 186.7 | 3,782 (3,541–3,963) | 182.5 | 173.7 | 2,729 | 2,744 | — |
| slot-seeded | 7,888 (7,838–8,007) | 191.5 | 3,856 (3,682–3,939) | 177.9 | 173.6 | 2,729 | 1,652 | — |
| slot-leftover | 3,208 (3,091–3,582) | 131.4 | 3,799 (3,771–3,957) | 165.9 | 165.9 | 2,729 | 1,652 | — |
| wt-retained | 3,143 (2,928–3,576) | 0.0 | 3,828 (3,608–3,972) | 0.0 | — | 2,728 | 1,651 | — |

## One-time preparation (not part of any row)

- wt-reflink: {"what": "cold build in the primary checkout (base commit); its target/ is the copy source", "ms": 7261.875, "crates_compiled": 33, "target_mb": 343.14669}
- wt-shared: {"what": "cold build from the primary checkout into the shared CARGO_TARGET_DIR; a reflink snapshot of that state is restored before every run", "ms": 7181.871, "crates_compiled": 33}
- wt-sccache: {"what": "cold build with the sccache wrapper and an empty cache in a scratch worktree (base commit) that is then deleted", "ms": 7911.419, "crates_compiled": 33, "stats": {"requests": 44, "hits": 0, "misses": 24, "not_cached": {"incremental": 8, "crate-type (bin)": 7, "-": 1, "missing input": 2}}, "cache_mb": 28.160924}
- slot-seeded: {"what": "cold build in the vepo host checkout (base commit); its target/ is present only while a slot-seeded run is prepared and running", "ms": 7238.101, "crates_compiled": 33, "target_mb": 343.156494}

## Failed runs: 18 of 192 (warmups included)

- wt-shared N=2 round 0 (warmup): steady: L1: line 1 v1: output does not match the reference; tags in output ['L0v1', 'L1v0'], expected ['L1v0', 'L1v1']
- wt-shared N=4 round 0 (warmup): steady: L1: line 1 v1: output does not match the reference; tags in output ['L0v1', 'L1v0'], expected ['L1v0', 'L1v1'] | L2: line 2 v1: output does not match the reference; tags in output ['L0v1', 'L2v0'], expected ['L2v0', 'L2v1'] | L3: line 3 v1: output does not match the reference; tags in output ['L0v1', 'L3v0'], expected ['L3v0', 'L3v1']
- wt-shared N=8 round 0 (warmup): steady: L0: line 0 v1: output does not match the reference; tags in output ['L0v0', 'L5v1'], expected ['L0v0', 'L0v1'] | L1: line 1 v1: output does not match the reference; tags in output ['L1v0', 'L5v1'], expected ['L1v0', 'L1v1'] | L2: line 2 v1: output does not match the reference; tags in output ['L2v0', 'L5v1'], expected ['L2v0', 'L2v1'] | L3: line 3 v1: output does not match the reference; tags in output ['L3v0', 'L5v1'], expected ['L3v0', 'L3v1'] | L4: line 4 v1: output does not match the reference; tags in output ['L4v0', 'L5v1'], expected ['L4v0', 'L4v1'] | L6: line 6 v1: output does 
- wt-shared N=2 round 1: steady: L0: line 0 v1: output does not match the reference; tags in output ['L0v0', 'L1v1'], expected ['L0v0', 'L0v1']
- wt-shared N=4 round 1: steady: L0: line 0 v1: output does not match the reference; tags in output ['L0v0', 'L3v1'], expected ['L0v0', 'L0v1'] | L1: line 1 v1: output does not match the reference; tags in output ['L1v0', 'L3v1'], expected ['L1v0', 'L1v1'] | L2: line 2 v1: output does not match the reference; tags in output ['L2v0', 'L3v1'], expected ['L2v0', 'L2v1']
- wt-shared N=8 round 1: steady: L0: line 0 v1: output does not match the reference; tags in output ['L0v0', 'L1v1'], expected ['L0v0', 'L0v1'] | L2: line 2 v1: output does not match the reference; tags in output ['L1v1', 'L2v0'], expected ['L2v0', 'L2v1'] | L3: line 3 v1: output does not match the reference; tags in output ['L1v1', 'L3v0'], expected ['L3v0', 'L3v1'] | L4: line 4 v1: output does not match the reference; tags in output ['L1v1', 'L4v0'], expected ['L4v0', 'L4v1'] | L5: line 5 v1: output does not match the reference; tags in output ['L1v1', 'L5v0'], expected ['L5v0', 'L5v1'] | L6: line 6 v1: output does 
- wt-shared N=2 round 2: steady: L0: line 0 v1: output does not match the reference; tags in output ['L0v0', 'L1v1'], expected ['L0v0', 'L0v1']
- wt-shared N=4 round 2: steady: L0: line 0 v1: output does not match the reference; tags in output ['L0v0', 'L1v1'], expected ['L0v0', 'L0v1'] | L2: line 2 v1: output does not match the reference; tags in output ['L1v1', 'L2v0'], expected ['L2v0', 'L2v1'] | L3: line 3 v1: output does not match the reference; tags in output ['L1v1', 'L3v0'], expected ['L3v0', 'L3v1']
- wt-shared N=8 round 2: steady: L0: line 0 v1: output does not match the reference; tags in output ['L0v0', 'L4v1'], expected ['L0v0', 'L0v1'] | L1: line 1 v1: output does not match the reference; tags in output ['L1v0', 'L4v1'], expected ['L1v0', 'L1v1'] | L2: line 2 v1: output does not match the reference; tags in output ['L2v0', 'L4v1'], expected ['L2v0', 'L2v1'] | L3: line 3 v1: output does not match the reference; tags in output ['L3v0', 'L4v1'], expected ['L3v0', 'L3v1'] | L5: line 5 v1: output does not match the reference; tags in output ['L4v1', 'L5v0'], expected ['L5v0', 'L5v1'] | L6: line 6 v1: output does 
- wt-shared N=2 round 3: steady: L1: line 1 v1: output does not match the reference; tags in output ['L0v1', 'L1v0'], expected ['L1v0', 'L1v1']
- wt-shared N=4 round 3: steady: L0: line 0 v1: output does not match the reference; tags in output ['L0v0', 'L1v1'], expected ['L0v0', 'L0v1'] | L2: line 2 v1: output does not match the reference; tags in output ['L1v1', 'L2v0'], expected ['L2v0', 'L2v1'] | L3: line 3 v1: output does not match the reference; tags in output ['L1v1', 'L2v0'], expected ['L3v0', 'L3v1']
- wt-shared N=8 round 3: steady: L0: line 0 v1: output does not match the reference; tags in output ['L0v0', 'L4v1'], expected ['L0v0', 'L0v1'] | L1: line 1 v1: output does not match the reference; tags in output ['L1v0', 'L4v1'], expected ['L1v0', 'L1v1'] | L2: line 2 v1: output does not match the reference; tags in output ['L2v0', 'L4v1'], expected ['L2v0', 'L2v1'] | L3: line 3 v1: output does not match the reference; tags in output ['L3v0', 'L4v1'], expected ['L3v0', 'L3v1'] | L5: line 5 v1: output does not match the reference; tags in output ['L4v1', 'L5v0'], expected ['L5v0', 'L5v1'] | L6: line 6 v1: output does 
- wt-shared N=2 round 4: steady: L0: line 0 v1: output does not match the reference; tags in output ['L0v0', 'L1v1'], expected ['L0v0', 'L0v1']
- wt-shared N=4 round 4: steady: L0: line 0 v1: output does not match the reference; tags in output ['L0v0', 'L2v1'], expected ['L0v0', 'L0v1'] | L1: line 1 v1: output does not match the reference; tags in output ['L2v0', 'L2v1'], expected ['L1v0', 'L1v1'] | L3: line 3 v1: output does not match the reference; tags in output ['L2v1', 'L3v0'], expected ['L3v0', 'L3v1']
- wt-shared N=8 round 4: steady: L0: line 0 v1: output does not match the reference; tags in output ['L0v0', 'L4v1'], expected ['L0v0', 'L0v1'] | L1: line 1 v1: output does not match the reference; tags in output ['L1v0', 'L4v1'], expected ['L1v0', 'L1v1'] | L2: line 2 v1: output does not match the reference; tags in output ['L2v0', 'L4v1'], expected ['L2v0', 'L2v1'] | L3: line 3 v1: output does not match the reference; tags in output ['L3v0', 'L4v1'], expected ['L3v0', 'L3v1'] | L5: line 5 v1: output does not match the reference; tags in output ['L4v1', 'L5v0'], expected ['L5v0', 'L5v1'] | L6: line 6 v1: output does 
- wt-shared N=2 round 5: steady: L1: line 1 v1: output does not match the reference; tags in output ['L0v1', 'L1v0'], expected ['L1v0', 'L1v1']
- wt-shared N=4 round 5: steady: L0: line 0 v1: output does not match the reference; tags in output ['L0v0', 'L2v1'], expected ['L0v0', 'L0v1'] | L1: line 1 v1: output does not match the reference; tags in output ['L0v0', 'L2v1'], expected ['L1v0', 'L1v1'] | L3: line 3 v1: output does not match the reference; tags in output ['L2v1', 'L3v0'], expected ['L3v0', 'L3v1']
- wt-shared N=8 round 5: steady: L0: line 0 v1: output does not match the reference; tags in output ['L0v0', 'L4v1'], expected ['L0v0', 'L0v1'] | L1: line 1 v1: output does not match the reference; tags in output ['L1v0', 'L4v1'], expected ['L1v0', 'L1v1'] | L2: line 2 v1: output does not match the reference; tags in output ['L2v0', 'L4v1'], expected ['L2v0', 'L2v1'] | L3: line 3 v1: output does not match the reference; tags in output ['L3v0', 'L4v1'], expected ['L3v0', 'L3v1'] | L5: line 5 v1: output does not match the reference; tags in output ['L4v1', 'L5v0'], expected ['L5v0', 'L5v1'] | L6: line 6 v1: output does 
