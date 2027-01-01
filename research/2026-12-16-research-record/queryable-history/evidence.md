# Evidence register

> **Recovered report.** Historical study through unit 08. [Recovery notes, available records and missing evidence](RECOVERY.md). Commands refer to the original environment.

[Overview](README.md) · [Experiment design](design.md) · [Reproduce](methods.md)

## What was actually tested

These letters are local shorthand for **ordered selections**. A state describes production inputs. Rust before-tests sometimes added later test files. A stage label alone does not identify the entire test tree or executable. Paths below without a link are members of archive.zip (archived reference to `archive.zip`, unavailable), relative to the Track A investigation. [trees.txt](original-text/trees.txt) has full reconstructed tree and patch identities.

| State | Meaning | Independent Python logs | Selected Rust evidence on the rental |
|---|---|---|---|
| B | Main 6b09f9c | evidence/original, debug, extra, repo-chain, repeats | With M tests, 0/9 in milestone-1/control-final |
| D | Simulated merge of B and draft #50 at 7f0ad9d, tree 2214dc8 | evidence/combined-original, combined-extra, merged-chain and repeats. Later warm and handoff probes | With later tests, 8/15 warm cases in warm-pool/compare |
| M | 01–02 containment, plus parts of 05 and 06 | milestone-1/*-patched, 13/13 original, 2/3 chain, 5/9 extra | 9/9 patched-final. Workspace 547 passed, 3 ignored |
| MP | M + 03–05 private execution | private-execution/original 13/13, chain 2/3, extra 6/9, fresh 3/3 | Three private cases failed on M. 15 boundary and 2 interface passes after. Workspace 554 passed, 3 ignored |
| MPL | MP + 07 typed link rebase | link-rebase/original 13/13, chain 3/3. warm-pool/baseline 1/2 and handoff-before 0/4 | Seven cases failed on MP and passed on MPL. Workspace 561 passed, 3 ignored. 0/15 later warm cases |
| MPLW | MPL + 08 checked writer | warm-pool/original 13/13, chain 3/3, after 2/2, handoff-repo 4/4 | 15/15 warm cases. Workspace 575 passed, 3 ignored |

Log suffixes are `.log`. B and D's first independent runs used release builds, with one debug-only case skipped in each original suite. B also has a debug run with the same three failures and the hook enabled. Later warm comparisons used debug builds. Directory `evidence` includes two runs of the extra and chain probes per B and D. They agreed on failing case names. A skipped hook, a refused launch and a wrong tree are different observations. The warm Rust counts include deliberately new policy and a missing debug hook. They are not counts of defects.

The archive also contains development runs. `W-draft` in the CSV means the intermediate unit 08 workspace in `warm-pool/workspace-artifact-regression.log`, **unrelated to PR #50**. Compared with final, the sole changed input among the 23 recorded paths is `mac_skeleton/pool.rs`. Among the 578 named tests only `review_2007_all_seven_correctness_regressions` changed status. The transcript reports missing `dist/out.js` on read in run 3. The final rule permits an untracked artifact to return after retirement while continuing to guard genuine Git deletions. The two cases in `artifact.log` and the final workspace support this account. A content hash and a narrative survive for the broken file. Its exact earlier bytes are not in the selected patch archive, so this is a strong localization, not an independently replayed diff.

The final workspace totals hide turnover. From M to MP and MP to MPL there were seven added test names each. MPL to MPLW added 15 and dropped a Git blob SHA-1 helper. No common name changed status across those final workspaces. Even a stable name does not guarantee the same assertion. The red controls are much more informative. See [results.txt](original-text/results.txt).

## Attribution by observed regression

| Failure or control | Evidence and supported interpretation |
|---|---|
| Same-size restored-time edit disappears on one-shot capture | B and D failed, M passed. In round one O alone and CO saved the edit under either pool policy. B and C failed under both. Changed-time controls passed. The live Slot sync case already passed on B. Scope is the observed one-shot path. |
| Deletion of an ignored tracked file disappears | Same split as capture. Plain deletion and chmod passed on the original extra probes. O includes tracked priority and typed comparisons. The experiment does not split these functions. |
| Disposable writes visible across checks, including distinct Deltas | B and D failed both isolation cases. Changed-time controls passed. M passed. Shared-pool distinct isolation required O among the four builds. Fresh pools avoided contamination even on B. A new root cannot save an edit missed by capture. |
| False successful verification authorizes wrong-tree landing | B and D landed the stale case in the archived chain, replay 41. In the new shared run B verified 0 and moved HEAD. C verified 0 but blocked. O verified 41, and the failed verdict could not land. CO verified 41 and blocked. The changed-time control replayed 41 throughout. Replay after a refusal sees the original host, not a newly landed candidate. |
| Queue contaminates a peer | B and D failed the ordinary probe. C removes the CLI request for a read-only shortcut. O independently stops honoring it on native directories. Either cleared the ordinary write. Only O or CO cleared the restored-time write in round two. The peer check itself exited 0 even while printing wrong bytes. |
| Publishing mutating checks or passing queues, deletion on land | C or CO blocked explicit mutation landing. B or O still moved HEAD in every tested pool. M Rust tests cover automatic queue landing and deletion refusal. The two-file C experiment did not separately exercise MCP or every selector. Clean land intentionally fails starting at containment. It is a compatibility cost, not a new proof of safe landing. |
| False mutation reporting | All eight early cells still said false after a net rewrite, even when refused. MP first passed the archived mutation check. Later R, F and W reported true and blocked. End-state comparison cannot detect edit-and-restore. |
| Generated bytes outrank tracked source | B, D and M failed. All eight early cells read `cache` when saved content was `tracked`. A different pool alone leaves artifact import available. MP first passed and also refused post-setup drift. Both artifact directions passed in all three later strategies. No isolation of the individual changes within P. |
| Link becomes regular file with identical bytes after rebase | B, D, M and MP failed the chain. Seven matched cases plus independent before/after link observation localize the change to L on MP. Later three arms passed. This does not recover already malformed saved operations. |
| 64 changed paths corrupt link, sibling and mode | Early shared capture runs failed 64, passed 63. In MP the original verification probe fails the reuse assertion before checking contents. A changed assertion in fresh.diff passes on new paths. MPL still fails with actual capture and identical directory ID. W repairs reuse on MPL. D passes this boundary on its own base. Fresh runs avoid the writer. |
| Other warm hazards | In warm-pool/red-final, compare and focused-final, compare 32/33/63 old descriptors, 64/250 links, 251 root replacement, blocked parents, directory extras, raw targets, deletion reintroduced during setup and interruption. D handles several replacements, yet still allows setup resurrection, can rebuild at 251 and refuses the raw target. W passes the declared 15. Case-fold refusal, unsupported hook and a cold rebuild need separate interpretation. |
| Post-release edits and recreated roots | handoff-before loses late bytes for 0, 1 and 251 changed paths. handoff-compare preserves the one-path case only. handoff-repo preserves all three by refusing. Recreated-root bytes were equal to saved content, testing authority, not loss of unique content. This is deliberate interference after release, outside ordinary ownership. |
| Apparent local failures | Track A records nested Seatbelt denial (71) and an early missing Node (127). The corresponding remote workspace passed with its setup. Do not assign either to a fix from these records. |

## Implementation cross-check

At the frozen main revision, Git blame locates the 64 split and write-through attempt at `crates/vepo-project/src/mac_skeleton.rs:1555–1579` in `e83cd81`. The small path at 1615–1624 has older lineage. This locates code, not a bisected first-bad revision. Other useful anchors are the metadata snapshot at 2499, artifact overlay at 2783, read-only shortcut at 3027 and cleanup near 3467. See `crates/vepo-cli/src/main.rs:6139,7913` for the queue request and rebase. The M patch changes the request and the projector independently. L shares a typed source reader. W replaces both writer paths. `7f0ad9d` changes workspace switching as well as pool reconciliation. D is a competing implementation, not an isolated one-line writer toggle.

I found no evidence here for P, L or W alone on main, for arbitrary permutations, for D stacked with M or W, or for applying these results to Linux. Absence from this corpus is unknown. There is no valid denominator of 32 interchangeable selections. W uses the shared typed reader introduced with L. Competing writers would need an explicit resolution. Do not infer trusted publication, safe concurrency, durable rescue, steady-state resource use or cross-platform behavior from this register.
