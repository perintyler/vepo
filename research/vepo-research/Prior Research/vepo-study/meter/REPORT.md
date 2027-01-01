# What did sharing a graph buy?

The strongest result is a reduction in repeated work at two different levels. All six matched teams used fewer author tokens with a shared graph. A solver using one graph for four questions also avoided 70% of the indexed table reads on the transfer task. We have **no evidence here that simply adding authors increases unique accepted functionality**. Building and auditing the shared infrastructure cost more tokens than the six teams saved.

This update supersedes the earlier report's inference availability and research branch head. The production branch and the earlier observations are unchanged.

## Two rounds of development

We assigned fresh agents to four tasks. Count passing, unknown and failing combinations. Choose the most valuable passing combination. Find the closest passing repair. Count how many passing combinations contain each contribution. Each question earned one point for small cases and a second point for wide cases. There were 1,196 small and 72 wide cases in the frozen validator. Independent blind reviews found the same four failing files in round one and three in round two. Authors contributed Python files imported into guarded virtual Deltas. The coordinator composed and bound them on the improved Vepo runner. The authors did not operate their own live workspaces in this comparison.

The second round exposed one common graph API, using fresh authors with the same model and task partitions. It changed context, code distribution and API together. One realization per cell, fixed round order and a shared validator limit causal interpretation. The graph was designed after seeing round one. Scores are descriptive.

| Team | Original points | Shared points | Original uncached input + output | Shared uncached input + output |
|---|---:|---:|---:|---:|
| Sol 1 | 8 | 8 | 4,209 | 3,032 |
| Sol 2 | 8 | 8 | 6,642 | 4,726 |
| Sol 4 | 8 | 8 | 10,274 | 7,223 |
| Luna 1 | 4 | 6 | 5,619 | 4,721 |
| Luna 2 | 4 | 4 | 8,760 | 6,863 |
| Luna 4 | 4 | 6 | 16,363 | 10,810 |

The 16,000 uncached input plus output limit excluded the original Luna 4 team. We charged the entire overrun. The limit was applied at admission after work ended. Other caps were 250,000 total tokens and 16,000 submitted bytes per team. The 1,894-byte common source was charged separately. Including it in every team's byte budget leaves admissions unchanged. Both plans and the original assignments are included. We recorded zero for missing files m08/B, m11/A and k06/A. The first successful m06/C submission is in scored/. A later overwrite in m06/ was charged and excluded. Some authors retried missing paths. All usage stayed in the accounting.

Unconstrained scores rose from 36 to 40 across six attempts at the same eight points. Budgeted scores rose from 32 to 40. The selected single-author Sol solutions both achieved 8/8 and passed the transfer. **Only eight distinct points were earned across the entire comparison.** The later joint solver receives no additional credit. One author already reached the ceiling in both rounds. Even with the new API, four Sol authors spent 2.38 times as many uncached input plus output tokens as one.

## Accounting

The 28 authors used 715,989 then 671,682 total tokens including cache hits. Uncached input plus output decreased from 51,867 to 37,375. All six within-model comparisons favored the shared API across the nine recorded token weightings. The summed physical counts are descriptive. Different models can have different pricing. Submitted source fell from 39,755 to 20,628 bytes before counting common source. Recorded author tool calls fell from 34 to 32.

The coordinator event that wrote the kernel and plan at 02:15:03.396 UTC used 2,212 uncached input and output tokens. Its independent kernel audit used 13,967. This partial setup charge exceeds the observed 14,492 saving by 1,687, even before integration, additional design, joint implementation or final review. Repeated future use might amortize that expense. No break-even has been observed.

The study snapshot through 2026-12-19 02:23:19 UTC covers 2,999 seconds between parent usage samples, including pilot preparation. The coordinator and 62 child records together show 83,366,892 cached input, 1,433,917 uncached input and 375,421 output tokens. This includes abandoned alternatives, validators and coordination. It excludes subsequent packaging, replay and reporting. Output includes reasoning. The parent windows overlap. Use parent-study once, never add parent-goal or the separate goal meter. accounting.py recomputes these totals from numeric usage snapshots. They are distinct from provider billing. Per-process CPU, peak memory, complete physical storage, prices and active human attention remain unknown. File and object bytes only describe specific operations. No local speed benchmark or paid instance was used. A total-resource efficiency gain remains unestablished.

## How verification changed

Each complete Sol team incurred the following Git object acquisitions across individual submissions **plus one integration** on the unchanged runner, the authenticated root runner and the combined runner.

| Authors | Original G0 / G1 / G2 | Shared G0 / G1 / G2 |
|---|---:|---:|
| 1 | 110 / 74 / 42 | 116 / 76 / 42 |
| 2 | 153 / 107 / 63 | 162 / 110 / 63 |
| 4 | 239 / 173 / 105 | 254 / 178 / 105 |

The fourth author's team fits a budget of 150 on G2 and misses 100. The earlier 84 counted four individual checks only. All three runners returned identical bound reports per request. The fixed Rust context includes a pre-existing tree-sitter diagnostic in vepo-direct/src/lib.rs at line 179. It persisted unchanged. Submitted modules were checked individually. We do not count an entire mixed report as clean. The two summary files include object-to-contribution incidence and all budget thresholds.

## Why the solver works

At a cut between choices, retain only earlier bits that still occur in unfinished factors. Prefixes agreeing on those bits see exactly the same future edge labels. Counts propagate in three severity classes. For passing prefixes, additive utility and distance allow one best representative for each objective per vertex. A reverse pass multiplies passing prefix and suffix counts at every selected edge. Two choices leading to one vertex still contribute two paths. For width w at most 2^w vertices occur per cut and at most 2^(w+1) edges per layer. Ordering matters. Dense interactions can erase the savings.

All 256 source masks matched the original oracle. The 140 infeasible masks include 64 structural conflicts and 76 failures. There were 90 passes and 26 unknowns. The best mask was 197 and nearest repair 54. On sixteen independent copies, 2,336 edges represented 2^128 masks with 90^16 passes. The copies are synthetic. Only the eight-bit case was exhaustively executed against the original fixture.

| Choices | Four standalone implementations | Four graph builds | One joint graph |
|---|---:|---:|---:|
| 8 | 292 | 352 | 88 |
| 128 | 4,672 | 5,632 | 1,408 |

These are indexed factor-table reads. Recompiling for each question regresses. Materialization, graph traversal and large integer arithmetic also cost work. The joint solver passed the frozen cases and 20,078 independent checks, including sustained width five. Complete local predicates are an input assumption. Observed path overlap cannot establish completeness. Revalidate moved inputs and verify actual selected revisions independently before integrating.

## Reproduce and review

Use Python 3.11 or later with assertions and an isolated environment, since the second command executes archived author code. From the extracted vepo-study directory run

    python3 -B offline.py
    python3 -B meter/reproduce.py

The scripts check recorded evidence and execute the Python comparisons. They do not recreate model sessions or a Vepo store. See accounting.json, final-usage.json, both protocol.sha files, batch.json in each arm and joint.json. The first report records the production branch at cb38b51767b6cfe0575b46c80c7d46be1766a28d. The local research branch vepo/independence-studies-bc9a19e3 advanced from 7456a5f87fce819ddbbef224d60b2858123fbc06 to 19461f6a0714c8fbceef969a9b77c38062972ab4. Its Delta is 79d104b615882c529ca8130f618bf920c64a544603b266d82e9501687d9659a9. The configured check covered formatting only for these research files. spacecalc.patch contains the incremental change and combined.patch the whole research branch against d6036f2. Neither branch was pushed.

The next informative test would give teams a backlog too large for one author to finish under the cap. Randomize graph access across fresh tasks, reserve a low-overlap control and measure distinct verified completions. Track coordinator and validator work from the first request, and obtain active attention and resource measurements before drawing a total-cost conclusion.
