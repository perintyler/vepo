# How much independent work can Vepo absorb?

**A fixed verification budget went further. We could not establish a rise in useful work per total resource consumed.** Four contributors delivered four correct components under the same submission-size ceiling as one contributor. The original runner used 184 authenticated Git object lookups to check the four separate contributions. The final runner used 84. With an allowance of 100 lookups the original could check two contributions and the final could check all four. One contributor also delivered all four and cost just 21 lookups on the final runner.

The strongest practical implication is to change what happens when an author joins a project. In this trial every new author brought one small file and a complete copy of the same verification context. Reusing directory information substantially lowered the cost of that context. It still dominates a small contribution.

## The engineering change

The control is Git `d6036f206787580a4b0f6d8548b43e1579589ecf`. The production branch `vepo/verified-syntax-31c7758f` points to Git `cb38b51767b6cfe0575b46c80c7d46be1766a28d`. Its parent is the control. The patch changes five Rust files. The companion research branch `vepo/independence-studies-bc9a19e3` points to `7456a5f87fce819ddbbef224d60b2858123fbc06`. Neither was pushed.

The syntax binder authenticates each input's commit and root, checks its namespace, and reads files through that same root. A bounded directory map lives for that input only. It holds at most 128 descendant trees and 4 MiB of retained tree buffer capacity, plus map overhead and the root. It never serves submodule traversal. File blobs still undergo acquisition and integrity checks. Draft tokens, source type, mode, rename operations, diagnostics and input order remain independently bound. A large previously used Git object buffer can cause a small tree to miss admission.

The requested repository path is retained even under a Git worktree override. Missing `.git` markers still fail per input. If a marker remains present while being redirected during a request, projection uses the already opened repository. These operations do not guarantee an atomic filesystem snapshot. An unavailable later input cannot borrow a successful earlier input's directory map.

### Competing implementations and interference

| Workload | Control | G1 root | G1 + namespace | G1 + descendants | G2 combined |
|---|---:|---:|---:|---:|---:|
| One historical author | 45 | 33 | 30 | 20 | 17 |
| Two | 91 | 67 | 61 | 41 | 35 |
| Four | 189 | 141 | 129 | 89 | 77 |
| Six | 277 | 205 | 187 | 127 | 109 |
| One path per distinct base | 50 | 44 | 36 | 44 | 36 |
| Five missing files and one present | 79 | 67 | 49 | 67 | 49 |
| Five current revisions | 243 | 173 | 159 | 108 | 94 |
| Three new integrated solutions | 165 | 111 | 102 | 72 | 63 |
| Four implementations withheld for prediction | 168 | 128 | 116 | 88 | 76 |

These are calls through the direct Git object reader reaching object acquisition. Each successful acquisition includes integrity validation. Instrumentation was confined to separate builds. The figures exclude other Git operations, Delta and CAS work, parser execution, agent inference, compilation and tests. The distinct-base case has no cross-input sharing opportunity. It still has redundant root reads within each input.

The five instrumented builds agree on the exact report digests, parser invocations, and distinct sets of object IDs, kinds and sizes for 23 requests. The requests include repeated projections, known grammar diagnostics and unavailable inputs. They are correlated observations. The total 2,186 to 955 lookups over this replay is a workload-specific sum. The aggregate object data fell from 12,796,651 to 11,991,673 bytes. In the six-author row 36 blobs were still acquired, the same 23 distinct objects were required, and bytes fell only from 1,456,423 to 1,362,175. No wall-time or physical I/O gain was measured.

G1 was used to edit, integrate and syntax-check new proposals. Comparing the same exact inputs with G0 avoids attributing easier inputs to better code. G2 used the two complementary changes and was then used for new composition, law and exhaustive-search work. G1 passed review, focused tests and the independent oracle as an intermediate. A later Clippy run found an oversized public error type. G2 boxes it. Only the combined implementation is proposed for release.

The initial leaf-sharing contender reached 124 calls on the six-author request. A blind review found failed inputs could retain large file prefixes and missing objects could go unnoticed between inputs. The first tree contender reached 177 but accepted unchecked trees in public APIs and failed to compile a test. A subsequent attempt used the configured work directory in place of the explicit repository path. All three were rejected. Both second-wave proposals edited the newly added view. Vepo preserved conflict `710ebc68d984` in Delta `4a5ca6fac160`. The repair kept namespace checking against the same tree, added bounded per-view storage and eliminated interior mutation. The original proposals and conflict remain available.

For ordinary complete Git paths, let P be the number of leaf projections, T the number of inputs, E the traversed child-directory edges and U the number of distinct authenticated child directories counted separately for each input. With nonempty written namespaces and sufficient capacity, the reduction from the control is

    2P + 3T + (E − U).

Root projection removes P commit and root pairs. Reusing the root for namespace inspection removes a commit and two tree lookups per input. The last term is the saving from shared directory prefixes. This is a conditional model. Empty namespaces, failures, submodules, draft-owned files and bounded admission can change the terms. The prediction in FORECAST fixed the four-implementation reductions at 40, 12 and 40 before testing the repaired composition. Each matched exactly.

## What the three research programs found

**Interaction graph.** Six historical roles produced 53 lifted operations, all retained in their first composition. None of 15 pairs shared a path or operation key. Three pairs shared selected Rust test work and seven had evidence of contract dependence. The reconstructed graph has 496 edges. Selected tests and inferred contracts are distinct from observed execution. Historical acceptance, time and actor identity are incomplete. The present four-author cohort has six of six pairs sharing every one of 14 Git objects. The topology stayed constant while edge multiplicities fell. Counting conflicts alone would miss this bottleneck.

**Algebra.** Two clean binary parenthesizations produced different source. An independent empty contribution could change a flat merge. An independent reviewer showed that adding an exact duplicate or an ancestor can prevent two-way fallback repair even if the core planner chooses the same maximal revisions. Preserve the original ordered inputs, ancestry and repair context. A restricted disjoint-writer law survived 18 typed-tree comparisons. Source equality, diagnostic equivalence and interchangeability in future merges require different evidence. On real Vepo paths, a forecast matched all 64 combinations, 57 held out. The assumption they would parse cleanly was false. Both plans needed 20 parser calls despite reducing requested file occurrences from 704 to 22. A crossing Python edit supplied a clean composition with a new parse error.

**Search.** An eight-choice fixture had 256 masks, 64 structural conflicts, 90 passes, 76 failures and 26 unknowns. Three declared local checks reduced native checks from 192 to 29, predicate evaluations from 576 to 34 and compositions from 247 to 23. Every verdict matched exhaustive evaluation. Pairwise checks missed a three-way failure and a fourth choice repaired it. The native 37-mask sampler missed all 12 wire failures. A native queue chose 173 even though its strict superset 237 passed. The watcher tracked moved targets. The separate failure-isolation prototype was evaluated by policy replay only. Removing one contributor cannot find an absent additive repair.

A goal-aware selector and simple coverage both classified the 96 distinct conflict-free sources in 24 archived queries. Both reached the specified release goal in two. No claim of superiority over coverage is justified. The separator calculation matched 1,296 explicit scores. Independent validation included 300 random factor models. A changed verifier left all 34 canonical results unchanged while an unsampled candidate went from unknown to fail. The alias control also hid a newly tracked file. Complete scopes and the exact observer identity are prerequisites for certification. Outside those conditions use projections for prioritization and verify the selected revision directly.

## A bounded test with real authors

Seven fresh Sol assignments received identical task specifications, grouped into teams of one, two and four. Each team had one submission per author, four modules, at most 1,800 bytes per module and no repair cycle. A separate agent froze 14,259 deterministic test cases before submissions. Each task only counted once per team. Every submission passed, including syntax and unchanged pre-existing context diagnostics. All integrations were checked for byte preservation. Team size was not a randomized inference-budget treatment. The same four small tasks were repeated and hit a ceiling.

| Authors | Accepted tasks | Submitted bytes | Original lookups | G1 | G2 | G2 after composing first |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 4 | 2,673 | 55 | 37 | 21 | 21 |
| 2 | 4 | 2,278 | 98 | 70 | 42 | 21 |
| 4 | 4 | 2,666 | 184 | 136 | 84 | 21 |

The predeclared budget replay uses observed lookups and consumes one complete author batch at a time. At 50 lookups G2 admits four, four and two tasks in those arms. At 100 it admits four in every arm. The final column checks one composed revision, a different assurance policy from checking each author separately. Composition and execution costs are outside that column. The study provides no reason to assert that more authors always help.

**Recursive transfer.** The final binary placed each of the twelve submitted modules on its own immutable Delta under a new common fixture parent. The observer was deliberately restricted to standalone modules with independent tests. A factored planner chose a 2,260-byte package from 81 possible packages, then rebound and revalidated the exact winner. The audit independently composed all 81 and checked all 324 module occurrences by bytes, mode and syntax. It reused the file-level functional receipts. Only one package passed a global size limit equal to the minimum. Byte count is a reproducible objective, with no implication of greater maintainability. The selected package analyzed its own authors' shared objects and all 720 orders of the six search coordinates. Of those, 432 had maximum frontier three and 288 had four.

## Reproduce and audit

Run `python3 -B offline.py` from the extracted archive with Python 3.11 or later. This verifies the manifest, regenerates both interaction graphs, checks both search archives, replays the selector, re-executes all width submissions against the frozen validator, and runs the selected modules on the evidence. It does not require the original Vepo store. It executes the included Python submissions.

For fresh native tests with an absolute binary path in `$VEPO` and a new scratch location, run the following commands from the extracted directory.

```sh
scratch=$(mktemp -d)
python3 -B algebra/check_laws.py --vepo "$VEPO"
python3 -B audit-laws/crosscheck.py --vepo "$VEPO" --allow-other-binary
python3 -B final-pilot/pilot.py --vepo "$VEPO" --output "$scratch/search"
python3 -B product/run.py "$VEPO"
python3 -B oracle/oracle.py "$CONTROL" "$VEPO"
python3 -B oracle/edges.py "$CONTROL" "$VEPO"
```

The native historical replays additionally require the retained Vepo store and Git objects. The captured receipts suffice for offline analysis. The original audit-space SQLite and native comparator scripts also require disposable fixture stores, which are intentionally excluded.

Production and research patches apply separately to the control Git revision. For counters apply `instrument.py` to a disposable source copy, build the CLI with locked dependencies, and place the binary next to `audit.py` under a fresh basename such as `probe`. Run `python3 /path/to/audit.py dev.json probe` from a Slot with access to the historical Deltas. Replace `dev.json` with `wave1.json`, `width.json` or `future.json` for the other workloads. Diffs, runner hashes, exact IDs, assignment ledger, decisions, graph inputs, gate snapshots and negative results are included.

## Cost and scope of the conclusion

The predeclared score has five distinct units. The graph, algebra and search each earn one for a replayable finding with an independent falsification attempt. The two implementation units are reduced repeated root acquisition and reduced repeated directory acquisition on new development work. Both are delivered together in one production patch. The intermediate revisions have no separate release credit. The 12 width submissions and 81 package choices contribute zero extra units. This is an internal study rubric. It does not equate a task with a shipped feature or imply user acceptance.

The recorded operation history contains 31 research refs and 92 transitions, including 61 updates. Four of the refs were used for the namespace candidate, the nested candidate, the conflicting composition and its separate repair. Three of the original roles had test overlap. Every width pair shared Git verification dependencies despite disjoint module ownership. These are coordination observations. Historical reviews, abandoned reasoning, passive waiting and time spent by humans have no complete ledger.

The failed and abandoned approaches are retained in decisions.tsv, checks.txt, refhistory.json and the individual count traces. The inclusive goal token counter and elapsed seconds are sampled in goalcost.jsonl. Model-specific input, output, hidden and cached token charges, monetary rates and per-arm usage are unknown. The pilots began before the first measurement. Total CPU, peak RAM, peak working storage, exact active human attention and per-author minutes were unavailable. Runner file sizes are recorded separately. There was no paid cloud run and no local timing benchmark. No unknown cost is scored as free.

**The primary total-resource ratio is unidentifiable.** There is no defensible scalar conversion or sensitivity analysis from these observations alone. The single repeated four-function set has no independent replicates and a functionality ceiling. Its 100-lookup comparison is an offline admission calculation using real submissions. It does not establish a causal productivity law. The negative result changes the next experiment. Randomize independent tasks of varying integration difficulty across author counts, hold the total metered inference allowance fixed, and compare independent versus composed verification with identical hidden acceptance tests. An author should increase accepted units under that cap after including failed alternatives and coordination. Measure both object counts and bytes. The observed gap between these quantities is too large to extrapolate from counts to compute savings.

The next technical problem is sharing the cost of an unchanged file without confusing historical byte identity with the present availability of that file. One plausible intervention is a single authenticated composed input plus separately scoped checks for each module. It should identify exactly which assurance properties are lost when individual verification is deferred. The experiment here keeps independent acquisition as the production contract.

## Release checks

On the exact production export, the direct full-workspace gate passed formatting, Clippy with warnings denied, and 955 tests with zero failures and five ignored. Three ignored tests require optional filesystem or Linux support. The others are a helper and an ignored benchmark. All five Rust paths were byte-compared against the exported Git tree. The private `vepo check` on the production Delta passed formatting and Clippy but stopped on three lease-capture tests. Two reported macOS nested sandbox denial explicitly and one could not find the expected file. All three passed in the direct full-workspace gate. The same three failures were observed on the earlier research snapshot. Hosted CI and optional virtual filesystem execution remain unverified.

The independent differential oracle matched 83 outcomes across 35 requests including six malformed ones. A second fixture exceeded the 128-directory cap with 280 occurrences, then exercised identical Git directory IDs across a parent and submodule. Removing either repository's directory object returned unavailable and restoring it recovered cleanly. The original stream trace reproduced byte for byte. The final research Delta passed its configured formatting-only check and the tightened fixture reran with all 256 outcomes unchanged. The two local exports are separate for review.
