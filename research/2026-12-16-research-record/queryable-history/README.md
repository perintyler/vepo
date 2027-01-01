# Which change fixed it?

> **Recovered report.** Historical study through unit 08. [Recovery notes, available records and missing evidence](RECOVERY.md). Commands refer to the original environment.

Independent investigation · 16 December 2026 · Explore the comparisons (archived reference to `compare.html`, unavailable) · [Evidence and attribution](evidence.md) · [Smallest next experiment](design.md) · [Prior work and replication](methods.md)

**Redirect.** Keep a small, opt-in record of experiments and the evidence they used. Defer a general development-history database, graph UI and automated reuse of results. For this case the useful unit was an **attempt at a named question**, including how the directory was prepared and what the child saw. Git already reconstructed the source. The missing information was often a measurement nobody had made.

## The result that changed the answer

Track A stopped a queue write from leaking into the next task. I split the first patch by file, built four clean executables on the existing rental and tested the next task after two different writes. The queue accepted the first task in every row. Both probes checked the next task against the same expected source, `base`.

| Code on main, shared directory pool | Ordinary write | Same length, original mtime restored |
|---|---|---|
| Neither change | **queued!** | **edit** |
| CLI and MCP changes only | base | **edit** |
| Projector changes only | base | base |
| Both | base | base |

Either half prevented the original leak on its own. Only the projector half prevented the harder leak in shared mode. That distinction would have disappeared in a search for "the fixing commit" or in a comparison of the complete patch against each single omission on the ordinary test. CLI-only ordinary evidence (archived reference to `out/C-shared-queue_write.log`, unavailable) · Harder case (archived reference to `next/C-shared-queue_preserve.log`, unavailable) · Projector-only control (archived reference to `next/O-shared-queue_preserve.log`, unavailable)

There was a second separation. With the CLI changes alone, Beta still read Alpha's stale `edit` and returned success, but publication was refused. With the projector changes alone, Beta saw `base` and exited 41, but a separate mutating check could still move fixture HEAD. The two traces (archived reference to `out/C-shared-preserve.log`, unavailable) and mutation control (archived reference to `out/O-shared-land_mutation.log`, unavailable) show why a single green or red label loses the decision.

## Answers for Track A

1. **Attribution.** The first projector changes recovered the observed one-shot edit and ignored deletion and stopped stale verification in the shared-pool experiment. The CLI bundle blocked publication, including clean publication. The private execution increment removed the observed cache shadow and reported net mutation. The typed rebase increment preserved links. The checked writer repaired the warm 64-path transition. The draft also passed 64 but lost late bytes in two of three edit cases. These are conditional findings. [The full register](evidence.md) separates repairs, avoidance, refusals, regressions during development and remaining unknowns.
2. **Coverage.** The archive supports six main comparison states, several interim builds, test overlays and repeats. All four cumulative patches reconstruct from the **same main commit**. Three incremental patches reproduce the cumulative trees exactly. The first experiment here crossed two parts of the first patch with two pool policies, eight cells × 14 probes. The follow-up ran four harder queue cases, then three later strategies × nine probes. One additional case checked retry. In total **144 new correctness cases**, on six source trees. No full release qualification. Matrix (archived reference to `compare.html`, unavailable) · [Tree identities](original-text/trees.txt) · [Archived index, rebuilt](archive-rebuilt.csv) · New index (archived reference to `active.csv`, unavailable)
3. **Next experiment.** Give capture jobs a fresh pool instead of applying the checked writer to the previous stack. For a narrow screen, use a 63-path control, a 64-path transition with directory identity, and a late edit with both byte retention and second-child outcome. One new policy arm, three cases if controls are acceptable. We ran the matched three-arm, nine-case comparison. A fresh pool preserved the late edit and ran the next task immediately. Checked reuse preserved it by refusing, then succeeded on one retry. Old reuse overwrote it. **No missing cells for that panel.** A single late-edit case distinguishes the three observed behaviors retrospectively. It cannot establish transition correctness. [Assumptions, exact search and remaining work](design.md)

## Did the dataset earn its cost?

| Decision | Best conventional answer tried | What changed with structured history |
|---|---|---|
| Explain the changes | The existing plan, READMEs and Git recovered nearly all broad answers. [Manual baseline](baseline.md) | Mostly auditability. No new causal fact from indexing alone. |
| Rebuild the versions | Git plus the retained patches matched 11, 17, 20 and 23 file digests and the simulated merge tree. | No special version store needed. A digest alone could not recover one intermediate source file. |
| Extract a specific answer | A [short transcript reader](original-text/plain.py) agreed on all 20 checked fields, and additionally checked replay. | Little advantage for a single known question. The typed reader is larger, has manual mappings and can be wrong. |
| Ask a new question across attempts | A file search finds both failures and passes with the same names. | Grouping round one by binary and probe gave **13 of 56 groups with contradictory labels**. Splitting by pool explains those conflicts. Each resulting cell has one attempt, so stability is unknown. |
| Decide what to test | The conventional baseline already proposed a fresh pool. | The record exposed a missing stronger queue comparison, a lossy pass label and a precise retry question. The human designed the probes. No demonstrated reduction in labor or compute. |

The best counterexample to building more infrastructure came from the repository itself. Its independent behavior pilot agreed between Git and Vepo on all 16 real views in my reanalysis. The strongest argument for preserving evidence came from its existing research log. Of 70 recorded file-hash mentions, 17 now resolve to different bytes. A path is a poor archive. [Second samples and prior art](methods.md)

## Recommendation and stopping rule

Try one further prospective trial on a real decision with a maintainer, only if an existing workflow can attach the records cheaply. Use the same raw observations on both sides. Compare a good Git/CI report and a searchable table, randomize question order across disjoint cases, and pre-record the maintainer's intended action. Count unsupported claims of coverage, missed blockers, redundant runs actually avoided, decisions changed and annotation effort. Treat a wrong claim that an untested state is safe as a stop condition. Continue only if the table catches a consequential mistake or avoids a real rerun beyond the ordinary report at acceptable recording cost. If a generated Markdown matrix and files suffice, keep them and stop. No human, speed or economic result is claimed here.

Private, Git-ignored research only. The snapshot ends at Track A unit 08. No changes to its plan, patches, production sources, installed Vepo, CI or PRs. The disposable builds and synthetic repository operations were confined to the existing RentAMac. No benchmarks or provisioning. [Cleanup](original-text/cleanup.txt)
