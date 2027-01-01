# How small can the next experiment be?

> **Recovered report.** Historical study through unit 08. [Recovery notes, available records and missing evidence](RECOVERY.md). Commands refer to the original environment.

[Overview](README.md) · Show the evidence (archived reference to `compare.html`, unavailable) · [Exact search](original-text/study.py) · [Output](original-text/results.txt)

## The alternative we actually tried

Could we avoid the cross-owner writer and keep the benefits of the later correctness changes? The earlier baseline suggested a cheap intervention. Set a different `VEPO_SKELETON_DIR` for each run, verify and queue command while retaining saved data. No Vepo edits. This deliberately goes further than a fresh directory on reassignment. It can discard same-owner warmth, leave surplus roots, and change seed availability or slot selection. It does not implement live ownership, reclamation or private projection. A diagnostic already private might ignore the setting. We validated directory identity directly for the capture transitions. Elsewhere "new" is the requested environment.

The matched comparison used the frozen MPL (through unit 07) and MPLW (through 08) source trees, the same harness, individually initialized fixtures and one remote environment. R and F used the **same binary**. W used the second tree. Matched here means the same construction and oracle, not identical synthetic Git commit IDs.

| Probe or observed consequence | R · MPL shared | F · MPL new pool | W · MPLW shared |
|---|---|---|---|
| 63 paths, link becomes regular, sibling and mode correct | Same directory | Different directory | Same directory |
| 64 paths, identical requirements | **Wrong link, sibling and mode** | Correct, different directory | Correct, same directory |
| Late edit in previous root | **Overwritten** | Preserved | Preserved |
| First command for next user | Launched with base | Launched with base | Explicit refusal |
| Three reads of a generated file | Preserved | Preserved | Preserved |
| Same path subsequently tracked in Git | Tracked source | Tracked source | Tracked source |
| Preserved-time capture and link rebase (two cases) | Both pass | Both pass | Both pass |
| Net mutation reported, land blocked | Yes | Yes | Yes |
| Clean verified land | Unavailable | Unavailable | Unavailable |

64 R (archived reference to `next/MPL-shared-transition64.log`, unavailable) · 64 F (archived reference to `next/MPL-new-transition64.log`, unavailable) · 64 W (archived reference to `next/MPLW-shared-transition64.log`, unavailable) · Late R (archived reference to `next/MPL-shared-late.log`, unavailable) · Late F (archived reference to `next/MPL-new-late.log`, unavailable) · Late W (archived reference to `next/MPLW-shared-late.log`, unavailable)

**An adaptive next step.** The late-edit test allowed safe refusal or correct launch with retention. W and F both passed. Only W left a question about retry. One extra W fixture repeated the refusal, kept `late` in slot-0 and returned `base` from slot-1 on attempt two. [Trace](original-text/retry.txt). Repeating the prefix was necessary because fixtures are destroyed. This resolves a narrow availability question, not a bound on retries under pressure. The alternative deserves consideration on these correctness observations. There is no evidence here to choose it on resource cost.

## There are several different minima

Count one independent fixture for one policy as one case. Count builds separately. The alternatives and observations must be named before minimizing. The post-hoc searches below do not turn observed separation into predictive coverage.

| Question | Minimum and why |
|---|---|
| With only B and M known, are either of two bundles independently sufficient on shared B? | Two missing source combinations, C and O. Either unobserved singleton could change the answer. To avoid mixing historical tests, documentation and harnesses, we rebuilt both endpoints too. |
| Is a new policy worth investigating for the boundary and late bytes? | Under the fixed screen, 3 cases for the new arm with admissible controls. Require both sides of 64 and one same-base stress fixture. The first two also check directory identity. The third reads old bytes and observes launch. If W is the only comparator and historical controls are inadmissible, 6 cases. Add R as a positive failure control for 9. |
| Does it also preserve the selected compatibility behaviors? | Add the two artifact directions, capture, rebase, mutation and clean policy. That makes 9 cases per arm, 27 with all controls. Each designated fixture witnesses at least one requirement that no other fixture measures here. This is a minimum for the declared witness map only. These were run. |
| Can I distinguish the three already observed strategies? | The nine pass/fail labels cannot distinguish F and W, even together. The two values in the late-edit trace alone give three different outcomes. Zero probes cannot distinguish them, so one is optimal for these rows. |
| Can I identify which of the original eight configurations generated a row of binary labels? | Three probes, meeting the lower bound of three bits. Four subsets tie. One is ignored deletion, clean landing and late edit. It omits the 64-path hazard and the queue. Excellent identification, poor qualification. |
| Can I ship a genuinely new architecture? | Unknown. A new source version, selection, workload, oracle or execution environment needs its own evidence. No extrapolation from a three-case screen. |

[study.py](original-text/study.py) enumerates all subsets in increasing cardinality, with no greedy tie-breaking claim. For identification each probe covers the pairs of arms whose observed values differ. For the screen it covers explicit requirements. Missing cells cannot distinguish anything. A simple set difference is equally good for the fixed panel because each fixture has a unique obligation. The script also removes the late-edit case and verifies that exactly that obligation reopens. An observed failure fills a measurement cell **and** can veto a candidate. The planner answers what is unobserved, never which candidate is acceptable.

The original archive already contained R and W 63/64 traces, and same-base handoffs similar to ours. For archival comparison alone, adding F to these was defensible. We deliberately reran controls with one adapter and launch-aware observations. Different historical harness hashes, policy checks and paths prevent an automatic cache hit. There are zero remaining cells in the matched nine-probe panel. No savings in executed work are claimed.

## Ways minimization goes wrong

* **Pairwise coverage can miss an actual failure.** In round one let the three bits mean C, O and new pool. Both even and odd parity subsets cover every value pair exactly once. The odd subset (B new, O shared, C shared, CO new) passed the ordinary queue test throughout. The even subset includes B shared, the only failure. This is an observed detection miss, not evidence of a new three-change defect. Multiple ways of avoiding an old defect produce the pattern.
* **A last-green rule loses the regression.** W's prior artifact failure vanishes from a final workspace-only report. Keeping every initial failure but merging by case name produces the opposite mistake. MP's base_63 and base_64 failed the reuse assertion in one harness and passed the new-path assertion in another. They are different questions.
* **A weaker probe may bless a partial change.** After ordinary queue results, the economical falsifier was a same-size, restored-time command with acceptance and peer output checked. [Follow-up prediction](followup.md). C failed it. We ran all four shared combinations to check attribution. The new-pool variants of this stronger probe remain unobserved.
* **A matching binary may still tell you little.** In round one 8 of 14 test names and 13 of 56 binary × test groups contain opposing outcomes. Those 13 are four late-edit, four 64-path, two stale verification, two stale landing and one ordinary queue groups. Including pool policy creates 112 singleton groups. This is evidence for capturing context, not evidence for deterministic caching.

## Next unresolved decision

If evaluating a real fresh-on-reassignment implementation, first require a bounded rotation A → B → A with a dirty live peer. Keep a live owner's path stable, change writable identity at reassignment, preserve staged and unstaged bytes, compare generated output and tracked source, inspect the old root after retries, then repeat with the pool at capacity. A one-shot cold directory per command cannot answer that. Include a failed-save recovery case and an interrupted handoff before broadening. Separately establish deletion, long-lived processes, moved refs, immutable or monitored verification inputs and backend-specific behavior. These are proposals only. There is no accepted basis here for eliding CI or enabling publication.
