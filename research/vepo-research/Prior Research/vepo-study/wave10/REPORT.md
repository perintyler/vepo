# The check that quietly skipped a crate

An untracked source file whose name contains a newline made scripts/check.sh report success with formatting alone. Git had surrounded the whole path with quotes. The selector never saw a leading crates/ component. A separate failure appeared in the same code. A failed git diff followed by a successful git ls-files let the original shell group proceed. A large list could also exceed the process environment limit before selection began.

The isolated change is local branch vepo/exact-check-paths-d8e31c80, Git 2aafa86a2534cdfe910d8c16fec997ef8434c56a directly on d6036f206787580a4b0f6d8548b43e1579589ecf. Delta d8e31c804a3ae7ff6749d6fab02d8435b2b92b2dc8518250111d2c2dd03b3030 and selector.patch contain the same two executable scripts and Rust regression file. No changes to the Rust runtime. The same three file contents and modes were checked on the maintenance stack in Delta f7c66b20a0a06a57ba23204c6d11fee92b7328de6532872b6987b71a9b81f35f. The latter includes earlier work. Review selector.patch independently.

Python now collects both Git outputs with NUL boundaries, preserves bytes through deduplication and uses the filesystem decoder. Each Git command must succeed before invoking Cargo. The paths and Cargo metadata stay out of the environment. The existing explicit newline override, whole-workspace selection, base lookup and reverse dependency closure remain. Selector diagnostics escape nonprintable filenames. Bash renders reasons with a fixed printf format. The base/count line now appears after successful metadata collection. The failure status and summary survive metadata failure. The new Rust test is Unix-only. Its helper imports and definitions could produce unused warnings elsewhere.

## Falsification and repair

Two Sol authors independently implemented the change. One used Python subprocesses. The other used a shell pipeline with separate framing for metadata. Two more wrote independent regression tests. Two blind reviewers, an independent held validator and a final reviewer were separate from all authors. We bound four author revisions and all four cross-pairs in Vepo. They shared one pinned maintenance base with the same three source files as main. We verified every byte and mode. The standalone port was rebound to main and checked again. Both scripts retain executable mode. Anonymous test copies were refreshed after both authors had finished and matched before scoring. Both Rust authors learned that the existing normal tempfile dependency was available after the original dependency excerpt omitted it.

Both implementations passed the runnable held probes and all four combinations passed the Rust dry-run tests. Each new test failed on the original scripts while the six existing tests passed. Neither new test was rustfmt-clean before consolidation. Anonymous review found that both implementations shared a remaining error. Under bash -O xpg_echo, the two renderers interpreted backslash escapes again. echo.json reproduces the split physical line with correct crate selection in both cases. We rejected both candidates under the one-line criterion. Test M left inherited Git storage and configuration settings in place. Test N cleared them and qualified against the repaired version. Test N earned one independent regression unit. A test alone does not constitute a working delivery. Both implementation attempts earned zero.

Outside the original score we repaired the smaller Python option (65 changed lines against 68), adopted N, added the other proposal's Linux byte case and lockfile exclusion, formatted the code and exercised the echo condition in the new Rust test. The independent final review approved. See implementations.md, tests.md and final-review.md.

| Revision | Independent passes | Failures | Skips | Additional echo check |
|---|---:|---:|---:|---|
| Original | 17 | 7 | 1 | Outside comparison |
| Python candidate | 24 | 0 | 1 | Fail |
| Pipe candidate | 24 | 0 | 1 | Fail |
| Repaired | 24 | 0 | 1 | Pass |

The seven recovered cases cover tracked and untracked control characters, simulated raw invalid UTF-8 Git output, unknown-crate and global triggers, a failed diff and 5,501 paths. A real invalid-byte filename is unavailable on this filesystem. The boundary simulation still ran. The initial 24-case validator was expanded independently to 25 cases with a larger path fixture and divergent-main case. All four revisions ran against the final held digest. Only the later run is scored. Earlier attempts and their resource counters remain under earlier/. The standalone Rust tests compiled with warnings denied. The consolidated test failed against baseline and all seven passed against the repair.

## Reuse, redundancy and accounting

The wave 9 planner used the observed accepted roles as two potential benefit rows. It matched enumeration of all 16 subsets. Every subset lacked a first-pass implementation. Test C alone had the same independently accepted unit as all four authors. Author spend was 50,093 uncached input plus output tokens for all four. The pair that supplied most of the shipped lines cost 25,552. The difference of 24,541 is hindsight arithmetic. Dropping the other two in advance could have lost the Linux fixture and its additional coverage. This experiment cannot identify the prospective value of a second approach.

Across nine syntax requests, the original runner acquired 162 objects, the first improvement 126 and the combined runner 99. The response digests, distinct acquired object sets and clean statuses agreed per request. These counts cover Python and Rust. The syntax tool does not parse Bash. Executions independently tested both scripts. The recorded initial and expanded held probes plus Rust comparison and final runs account for 67.950 child CPU seconds and a maximum observed individual Darwin peak RSS of 171,687,936 bytes. They exclude live Vepo operations, full builds and surrounding experiments. No throughput claim follows.

## Reproduction

Run from the extracted vepo-study directory with Python 3.13, Bash, Git and disposable storage. The replay executes archived scripts against isolated local fixtures with fake Cargo metadata. It validates the ledger, comparison counts, assignment scoring, receipts and actual filename behavior. The baseline environment-size failure and filesystem capabilities can vary. Use --records-only for the offline arithmetic. The Rust runs, reviews, historical Vepo store operations and workspace logs remain archived observations.

    shasum -a 256 -c SHA256SUMS
    python3.13 -B wave10/reproduce.py

## Final gates

The direct full-workspace run used a fresh Git archive of 2aafa86, the Slot's warm Cargo target, offline Cargo, CHECK_ALL=1 and scripts/check.sh. Formatting and Clippy passed. Rust tests reported 954 passes, 0 failures and 5 ignored. The standalone Vepo check passed formatting, all selected Clippy targets and the new Rust regression using a test-name filter. See selector.full and selector.check.

The unfiltered private Vepo check on the maintenance combination passed formatting and Clippy but stopped on three lease-capture tests. Two reported sandbox_apply denial and one expected a missing file. The same three failed previously on the independent syntax line. All 23 lease-capture tests passed directly on the standalone export. The nested run remains red. Cargo warned that the host lockfile differs in private checkouts. Hosted CI and native Linux execution remain unverified.

The four disjoint lines composed in 24 orders without conflicts. We read all 78 affected files on each order and compared bytes and modes with the individual local exports. One combination passed 135 Python tests under vepo run --no-capture. These results do not establish behavioral equivalence for arbitrary merge orders. No combined Rust release was created.

## Final usage snapshot

At 2026-12-19T04:35:38.257Z, the last wave alone accounted for 15,698,291 raw and 271,908 uncached input plus output tokens. The study ledger includes 176 child records and one coordinator across successive measurement intervals. It records 194,914,673 raw tokens, including cache hits, and 4,032,211 uncached input plus output tokens, of which 1,262,932 went to the coordinator. The snapshot begins at 01:33:20 UTC on December 19. It includes previous packaging, failed alternatives and retries captured in these intervals. Final packaging and later messages are outside the snapshot.
