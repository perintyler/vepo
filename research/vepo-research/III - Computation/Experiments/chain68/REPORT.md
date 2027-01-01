# Reuse across recovery paths versus edited trees

Vepo reference be889afbeeabbe7af52ea619c7f1351c722716b60640a18ae62c33184662bcbb. Standalone pinned projection from local67. Same bytes, fresh diagnostic oracle, explicit failure on any wrong symbolic answer and unconditional fresh fallback on unproved counts. Compare with the [Tree-sitter incremental API](https://raw.githubusercontent.com/tree-sitter/tree-sitter/v0.25.10/lib/include/tree_sitter/api.h). Each incremental family pays its own first fresh parse. For subsequent requests copy the old tree and apply one range edit from first through last difference, including old and new points. Retain either the initial tree or the most recent result. This is a comparison of generated lexer step counts under these strategies, with no time, whole-tree or general semantic equivalence claim.

| Strategy | 846 requests | 28 extremes |
| --- | ---: | ---: |
| Fresh | 279466 | 8745 |
| Incremental star | 229392 | 7933 |
| Incremental chain | 227646 | 7933 |
| Greedy edit chain | 227649 | 7933 |
| Best incremental per family | 227578 | 7933 |
| Best observed fresh or incremental per request | 227563 | 7933 |
| One cheapest fresh per requested weight | 230994 | 8745 |
| Return summaries including fallback | 56814 | 7894 |

## Controls

Use piece65's sample with Gray ordering for the minimized example. Default chain visits increasing prefix counts then the seeded permutations on the other examples. Sol's additional greedy order starts at the same seed and always chooses the remaining request with shortest changed span, ties by original order. Restore each result by request bytes within its family. This costs 34966 pair inspections over 2856806 variable positions in the full trial, plus list management. Both orders give comparable steps here. All incremental outputs matched serial54. No uncharged correction of mismatches. No conclusion about other schedules or arbitrary old trees. The per-family and per-request minima are retrospective, with the latter possibly inconsistent as a chain. The weight oracle assumes free knowledge of within-weight equivalence and free choice of cheapest representative. It uses 690 distinct family and weight pairs. None of these oracle policies drives the symbolic scheduler.

All fourteen full families won on steps against their best measured incremental arm. The 65 symbolic attempts used 21108 steps including one refusal. Add 35706 measured fresh steps for all 75 uncovered requests including the refusal, giving 140 modeled parser calls. The 771 certified requests agreed with the oracle. No unrequested anchor was needed. Symbolic costs also include 8307 bytes of parser input plus masks, 39584 score operations, 21790 boundary predicate evaluations, 6028 stack checks, 451 local replays, projection and search. Independent admission must still process 118959 source bytes unless already authenticated. The three incremental arms each used 832 tree copy and edit calls besides the seeds, including span discovery and position scans outside lexer counters. The near and default schedules did not use labels to make choices.

With just the two extreme counts per family the symbolic strategy lost on **thirteen of fourteen** families. Only the 800-slot control saved a parse. Aggregate advantage is merely 39 lexer steps with 13433 score operations and 1855 head checks. This is a poor regime even before accounting for implementation constants. The selected malformed corpus deliberately favors distinct recovery behavior and does not estimate ordinary revision frequency.

## Replay

Python 3.13.12. Use D from serial54, P the plain binary from planes59 and S from local67. Run python3.13 -B test.py "$D" "$P" "$S" and compare to first.txt. Each family line gives code and request count then fresh, star, chain and nearest tuples of steps, log messages, reuse events, edited span and discrepancies, then per-request minimum sum, weight oracle, symbolic plus fresh fallback, attempts, fallback count, fallback steps and score operations. Selection lines give separate workload totals. Actual lines include validation, every rival and symbolic attempt, with fallback measurements drawn from the fresh arm. Two identical passes each using 874 direct calls, 3496 plain calls and 92 symbolic calls. No new build. Next test this exact cross-path method against saved-version targets and native warm results.
Evidence manifest SHA-256 5aff704b75237f03e0995e3cf48130d67113f7717895972bbd2055cba7902e14.
