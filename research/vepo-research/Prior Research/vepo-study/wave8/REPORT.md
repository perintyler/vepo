# Shared failures can be more informative than adding another author

Five independent suites across two blocks repeated the same incorrect assumption about JSON decoding. In a follow-up with four new authors, both suites that received a specific warning passed across three Python versions. Both controls failed. The successful suites detected exactly the same four hidden regressions. The second successful author added no distinct coverage on this measure.

Two authors produced the strongest result within budget in the replication. Four authors beat one in the first block but failed to repeat that advantage. These experiments do not establish sustained improvement in useful progress per total resource consumed.

## What we tested

The predeclared plans are in PLAN.md, replicate/PLAN.md and memory/PLAN.md. Five Sol authors worked on one generalist and four specialist submissions. Seven fresh Sol authors repeated the exercise with an extra two-author arm. Four other Sol agents independently designed six literal changes per topic and supplied a witness for each. All changes were applied individually to disposable copies. The four topics were process tracking (P), queue ledgers (Q), load checking (B) and trace parsing (R). The same 17 hidden cases were used across both blocks. The unit is detection of a distinct seeded regression missed by the existing focused suite, a proxy for useful verification. No artificial fault was included in a product revision.

All 24 witnesses passed on the reference and rejected their corresponding variant. Five regressions were detected by existing tests in the original run. We excluded two more because their witnesses went beyond the strict contract. The survivors were P1, P2, P4, P5, Q2 through Q5, B1, B3, B4 and R0 through R5. We left all verdicts and variants in the record. One replay exposed sensitivity of the original filter to real clock values. See the controlled reproduction below. The numeric labels index each file from zero.

### One, two or four authors

Budgets were 300,000 raw tokens, 24,000 uncached input plus output tokens, 24,000 contributed bytes per team and 3,400 per file. These were admission ceilings assessed after the fact. Failed, oversized or rejected suites contribute zero. The table keeps the actual costs. The pre-budget column still applies file-level checks.

| Block | Authors | Raw tokens | Uncached + output | File bytes | Pre-budget | Admitted |
|---|---|---:|---:|---:|---:|---:|
| First | 1 | 162,521 | 19,555 | 10,239 | 3 | 3 |
| First | 4 | 208,301 | 23,385 | 12,059 | 5 | 5 |
| Repeat | 1 | 156,723 | 22,035 | 10,300 | 5 | 5 |
| Repeat | 2 | 162,232 | 20,442 | 11,459 | 7 | 7 |
| Repeat | 4 | 229,548 | 25,256 | 11,722 | 5 | 0 |

With a 32,000 ceiling the repeat four-author group would tie solo on coverage and consume more tokens. No listed team fit 16,000. At the original limit the two-author arm achieved 40% more coverage and used 7.2% fewer uncached input plus output tokens than the repeat solo arm, while using more raw tokens and file bytes. That partition grouped P with B and Q with R after observing the first block. Only one such pair was tried. It is exploratory. These real authors share tasks and hidden targets. They are not independent samples of projects. The same regression is never counted twice in a portfolio.

The first solo author had to reread truncated excerpts. Replication supplied explicit tool output limit instructions to everyone. Actual tool calls still varied. In the first block the collector observed a 3,438-byte queue file mid-authoring. It rejected the changing receipt, preserved premature.txt and pinned the completed 3,396-byte version after two test names were shortened. This was before any feedback. The specialist's 3,795-byte Q suite was excluded. Removing the file cap would raise first-block specialist coverage from five to eight. The authoring protocol is a material part of the result.

### Where to spend two additional authors

The previous scheduler ranked topics by the incidence of unresolved historical disagreements. It selected queue reporting and load checking. We compared adding those specialists to the generalist against all six possible additions, replaying the same submissions. The workload used the new ledger revision. Historical disagreements were treated as a prioritization hypothesis only.

| Portfolio before team ceilings | First | Repeat |
|---|---:|---:|
| Solo | 3 | 5 |
| Unresolved incident degree, Q+B | 5 | 7 |
| Total failure volume, Q+R | 3 | 6 |
| Opposite, P+R | 5 | 5 |
| Mean across all six pairs | 5 | 6 |

Every three-author portfolio exceeded the original 24,000 token ceiling. The graph rule tied the mean in block one and beat it by one in block two before ceilings. The predicted advantage under the actual budget failed. A better next experiment should allocate a fixed budget before work begins and measure which parts of the backlog remain uncovered as new suites arrive.

### What changed when authors saw earlier failures

Across the first two blocks, all five R suites tried to infer an actual JSON decoder failure from a nesting depth. All five failed the valid reference on Python 3.14. Even the 10,000-level fixture decoded. The existing example already warned that decoder limits vary. That warning inside a test did not prevent this shared mistake.

For the next four Sol authors we randomized one explicit historical observation within each of two pairs. Both treated authors passed blind review and the reference on CPython 3.11, 3.13 and 3.14. Both untreated authors passed on 3.11 but failed on 3.13 and 3.14. All four met their individual budgets. Treated authors used 4,371 and 4,211 uncached input plus output tokens. Controls used 4,854 and 4,822. Treated suites both detected R0 through R3 and missed R4 and R5. The distinction between a useful correction and new independent coverage matters. With two randomized pairs, both assignments favoring the treatment has probability 1/4 under a sharp null with a single winner in each pair. This is preliminary evidence on one selected recurring failure.

## Reusing Vepo

The previous editor produced scoped packets from pinned sources. Each new suite was bound to an independent virtual Delta. File names gained role suffixes for collision-free composition. The integrated test groups were projected to eligible suites, then executed on the reference and 17 variants. All 486 combined executions across 27 portfolios agreed with the individual pass and failure predictions. This is an empirical observation on these groups. Shared mutable test state can invalidate this projection. No production verdict was inferred from it.

The unchanged, first-improvement and combined runners returned equivalent pinned syntax reports. Counting the author checks plus an integration check gives 86, 54 and 28 observed Git object acquisitions for a four-specialist group and 74, 42 and 20 for the two-author group. The solo projection of 68, 36 and 16 counts its same request twice. Only one solo request was actually collected per runner per block. These are operation counts.

A new observations tool records reviewed text with the original Delta, root sets, complete source digests and caller-supplied context label. It revalidates current packets and matching cross-revision origins. The live exercise retrieved the exact intervention on the original pin and an unrelated change, suppressed it on a changed target and a different context, and rejected a substituted origin. Independent review caught mutable target aliasing and redundant differences in root ordering. The final implementation snapshots root sets. This is historical guidance for trusted callers. It cannot establish semantic equivalence or authorize edits. The experiment used manually prepared packets before the tool was built.

## Delivered revisions

- The maintenance branch vepo/maintenance-evidence-017fb0cb ends at dd410d509e397f2b96dbf982fed7428de2df99ba, Delta be6aa8d4fa57f512f1346daf85c582932f7c7e1dd4f5ce40ef239e0202cb5ee6. clockcase-incremental.patch adds 80 lines across four test files on 6a8dcdc. clockcase.patch includes the earlier fixes on d6036f2.
- The research branch vepo/independence-studies-bc9a19e3 ends at 323512489a9c3bd9942bef83a329d7e868cc5ff4, Delta dc44064f08567fc2b9e773b45a885a50e207ef7624e61718c15cf95d2fd2854c. observations-incremental.patch adds the tool, instructions and tests to 808cd07. observations.patch includes the earlier research on d6036f2.

The smallest combination of first-block eligible suites covering all seven detected variants used t1_P, t2_Q and t4_B. We consolidated behaviors into the existing files, adding independent witness cases after scoring. Ten new tests detected all 17 survivors. No additional author credit is awarded for this post-hoc work. Of 28 historical implementation variants, 23 already failed existing checks. Six of those triggered additional failures. The five that passed previously still passed. No previously green historical implementation was newly distinguished.

One archived filter replay disagreed with the initial run. A direct rerun matched but controlled probes identified a real source of variation. The mocked queue verification used real time rounded to five decimals. All-zero durations missed Q0. All-quarter-second durations missed Q1. Mixed durations exposed both. The final clock change uses a deterministic monotone sequence in the test. It never patches the process-global clock. All three clock scenarios then caught both regressions. The offline filter uses the mixed schedule while preserving the original observation. The first mismatch was not captured in sufficient detail to attribute it definitively.

Final maintenance checks passed 135 of 135 on Python 3.11 and 3.13, with 134 passing and one existing decoder skip on 3.14. Configured Vepo checks selected formatting only. Local exports were compared with tested files. No remote PR, paid compute, full CI or performance benchmark was run.

## Accounting and replay

The incremental snapshot covers 03:16:12 to 03:33:36 UTC on December 19, including preceding packaging. Across 16 authors, four fault designers, eight reviewers and the coordinator, raw tokens were 24,904,591. Uncached input plus output totaled 417,610, split into 128,931 author, 29,145 design, 118,985 review and 140,549 coordinator tokens. The 688 recorded subprocesses listed in costs.json used 57.182 aggregate CPU seconds with a 38,273,024-byte maximum individual Darwin high water mark. Later packaging, final replay, full process-tree resources, storage lifetimes, model infrastructure and active human attention are not completely metered. Neither causal positive scaling nor improving useful progress per total resource is established.

Run from the extracted vepo-study directory in a disposable CPython 3.13 environment. This executes archived author code with assertions enabled.

    shasum -a 256 -c SHA256SUMS
    python3.13 -B wave8/reproduce.py

The default replay rechecks both blocks, hidden variants, eligibility, composite predictions, counterexamples and product tests. Add --short to skip the combined and historical matrices. Other interpreter checks and live Vepo operations are archived observations. Source collection requires the original local Vepo store.
