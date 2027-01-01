# A rare failing test can be the most valuable contribution

Ten fresh authors built four parts of an editor for Python files in saved Vepo revisions. Both solo authors outscored their four-author counterparts. All teams submitted all files. The strongest improvement from parallel work was evidence about how to diagnose a failure. We found a concrete case where minimizing the number of suspected contributors would discard the only author test that detects two real implementation defects.

## Predeclared comparison

PLAN.md, assignment.json and SPEC describe the experiment. Each author got a scoped brief and one submission attempt. Each team faced the same ex post limits of 300,000 total tokens, 24,000 uncached input plus output tokens, 60 KiB of files, 12,000 bytes per unit and 150 Git object acquisitions for syntax checks including integration. Every team fit. Each letter requires both code and tests, plus pinned receipts, independent tests and anonymous review. Authors could not repair after seeing results. The four units cover A syntax dependencies, B excerpt planning, C simultaneous replacements and D anchor relocation.

| Model and authors | A | B | C | D | Accepted | Raw tokens | Uncached input + output |
|---|---|---|---|---|---|---|---|
| Sol 1 | 1 | 1 | 1 | 1 | 4 | 52,156 | 8,136 |
| Sol 4 | 0 | 1 | 1 | 0 | 2 | 187,365 | 13,274 |
| Luna 1 | 0 | 1 | 1 | 0 | 2 | 46,242 | 6,855 |
| Luna 4 | 0 | 0 | 0 | 0 | 0 | 170,063 | 14,748 |

Four distinct units count once. One team per cell gives no population estimate. The prediction of four-author parity failed. The scoped protocol avoided the previous lost submissions, though new files do not test editing across gaps. Tightening the uncached ceiling to 8,000 would reject the Sol winner and admit Luna solo. See results.json for sensitivity. Sol solo won under the declared limits. The final modules preserve that submission with renamed files and imports. The wrapper, exact wire planner, integration tests and documentation are additional work outside the score.

The three pinned runners returned identical syntax reports across all requests. The observed Git object incidence graph is in incidence.json. Solo author plus integration used 86, 42 and 18 acquisitions in successive runners, while four authors plus integration used 143, 81 and 45. Single-file controls used 10, 8 and 5 each. These are calls at the instrumented boundary. They do not measure disk misses or elapsed gains. Even the original runner fit this wave's limit. Removing 98 acquisitions from each four-author run changed no admission decision.

## Why minimum blame fails

All 16 attempts passed their independent held suites. Four pairs failed their own suites. Review found further issues including two missing synthetic reads of x inside a nested x += 1, an invalid range leaking TypeError, and rejection of a valid list pair. See blind.md, key.json and counterexamples.json. The review applied the rule that invalid ranges raise ValueError and valid pairs may be lists. Relaxing both range rules alone would raise Luna solo to three and Luna four to one. Neither comparison reverses.

After scoring, we ran each author's tests against every implementation of that unit. The 64 pairings produced 46 passes. Each of the four failing original suites failed against every implementation of its unit. That pattern warrants inspecting the tests. Only the Sol solo suite for A also separated implementations.

| A implementation | Luna solo tests | Luna four tests | Sol solo tests | Sol four tests |
|---|---|---|---|---|
| Luna solo | pass | fail | fail | pass |
| Luna four | pass | fail | pass | pass |
| Sol solo | pass | fail | pass | pass |
| Sol four | pass | fail | fail | pass |

Make a bipartite graph with an edge for every failing pair. Under the hypothesis that each failure has at least one faulty endpoint, every explanation covers the edges. For A, diagnose.py finds three inclusion-minimal covers and checks them against exhaustive enumeration.

1. Blame both failing test suites.
2. Blame the incorrect Luna four line-number fixture and the Luna solo and Sol four implementations.
3. Blame all four implementations.

The unique smallest explanation is wrong. The second matches the failures confirmed by blind review and direct specification probes. Maximizing the area of an all-green rectangle also drops the useful test. A corrected workflow should preserve competing explanations and request a targeted independent witness before retiring an outlying test. All-pass agreement can miss bugs as it did for the two D range cases. This analysis is exploratory. It assumes deterministic observations and ignores possible faults in the shared harness or specification. No automatic blame or new acceptance credit follows.

## Editor transfer

Local research branch vepo/independence-studies-bc9a19e3 now ends at f9a6afbf550b437bd0931c3ab474296554ae0db7, Delta 3ef231757231245eba8b7f70d604c649c2c4171f0d536d7504f3e79b60774db8. incremental.patch adds only research/context on efac7d2. research.patch includes the earlier research on d6036f2. The editor uses the pinned syntax feature from the separate verified syntax branch. No push or remote PR occurred. Vepo check selected formatting only. The separate 30 editor tests passed on CPython 3.11, 3.13 and 3.14. The renamed modules also passed 26 independent tests on 3.13. See final/README.md for usage and audit.md for independent review. The wrapper now uses physical newline boundaries for encoding detection, validates pinned regular files, checks packet types by serialized comparison and compiles actual output bytes.

We regenerated 23 literal replacements from the known wave 5 maintenance changes. Ten windows covered every original anchor. The encoded source arrays fell from 80,381 bytes to 14,847. Raw text fell from 76,279 to 14,098 bytes. These exclude common metadata and instructions. A fixed 48-byte window cost tied the exact planner on these scripts. Always splitting gaps used 14,987 encoded bytes. Most savings came from selecting relevant lines. These are retrospective bytes, with no measured inference saving. Three of six previously failed file proposals reproduced the intended result, two crossed omitted context and one contained a no-op. We awarded no retroactive credit.

A deliberately bad final digest blocked the entire batch. A valid guarded update produced 4eaeb9190e1aa88f54824978fe076575047c6c3e0596fe143976d44a24ef25ff with all four files matching the maintenance result and executable mode preserved. Replaying on the moved head failed. Suggestions only relocate unchanged unique ordered excerpts. They do not authorize writes or establish unchanged semantics.

## Cost and reproduction

The incremental coordinator snapshot runs from 02:47:54 through 03:02:08 UTC on December 19, 2026, including prior packaging. Across all models the raw count was 18,763,864 tokens. Uncached input plus output comprised 43,013 author, 24,918 independent validation, 103,942 review and audit, and 133,221 coordinator tokens, totaling 305,094. Later reporting and final replay fall outside the cutoff. The four grading subprocesses recorded 9.585 CPU seconds in aggregate and a largest individual Darwin high water mark of 95,928,320 bytes. Cross-testing added 0.709 CPU seconds across 16 subprocesses. These partial counters omit other processes, complete storage and model service costs, and active human attention. No single total-resource ratio or improvement in it can be established.

From the extracted vepo-study directory use an isolated environment with assertions enabled. Replay executes archived author Python code.

    shasum -a 256 -c SHA256SUMS
    python3.13 -B wave6/reproduce.py

The replay validates protocol hashes, outcomes including expected failures, recorded receipts, operation graphs, review probes, transfer plans, editor suites, pairings and minimal covers. Live Vepo operations are archived observations. Recollection requires the original store and binaries. Prior waves and their instructions are included.
