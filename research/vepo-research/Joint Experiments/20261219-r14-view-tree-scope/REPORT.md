# A checked view retains directory walks, while leaf reads continue to acquire objects

Both native tests distinguish the lifetime of namespace validation, directory traversal and individual Git leaves. They use disposable loose-object repositories with no alternates or packs. The observations are Reader-level attempts and successful acquisitions. An acquisition can involve cached internal Git storage, so these counts do not measure filesystem reads.

## No-overlay case

On exact test revision `eaca43a85d1977602353d80ebb1495712434c80a777b07f5c6d28017f02bb2d0`, a checked view opened from the intact commit and root tree. Its first path walk acquired the nested tree and the clean executable Go leaf. The second non-executable leaf had a real Go parse issue.

| Source state and observer | Git attempts / acquisitions | Result |
|---|---:|---|
| First walk with the tree present | 2 / 2 | Clean executable leaf acquired |
| Warmed view, second leaf held | 1 / 0 | Exact missing-leaf error |
| Warmed view, tree held and second leaf restored | 1 / 1 | Second leaf newly acquired |
| Fresh view over the same shared repository, tree held | 1 / 0 after opening root | Exact missing-tree error |
| Warmed view, tree and previously acquired second leaf held | 1 / 0 | Exact missing-leaf error again |

While the tree and second leaf were both held, the two previously acquired inputs still produced the complete native baseline, including file order, modes, digests and the syntax issue. A new ordinary request stopped before parsing. Restoring the exact objects recovered the baseline and both parser calls. Local configured formatting, all-target Clippy and the one selected test passed. A second runner at Rust 1.100.1 passed the exact same test over a verified 278-file archive, and the emitted phase rows agreed. Sol independently checked the saved source and both evidence manifests. The rented job directory was confirmed absent at 11:31:44 UTC. [Local evidence](evidence/CONFIGURED-SHA256) · [Second-runner evidence](evidence/RENTED-SHA256)

## Overlay namespace case

Exact child `36f8d2bf294bd22a05586da1baa8a747571d1685a70839776a6cd812bae88cf8` preserves the first test. Its new case prepares two views of one saved target with a whole-file overlay in the nested directory. Both views successfully validated the same namespace. Only one then traversed the directory to acquire the overlaid path.

| Observer and phase | Git attempts / acquisitions | Result |
|---|---:|---|
| Either initial view during namespace validation | 3 / 3 | Commit, root and nested tree acquired |
| One view walks its overlaid path | 2 / 2 | Walk acquires nested tree again and reads base leaf |
| Namespace-only view, tree held | 1 / 0 | Sibling lookup reports the exact missing tree |
| Walk-warmed view, tree held | 1 / 1 | Sibling returns exact bytes and non-executable mode |
| Fresh view, tree held | 3 / 2 | Namespace validation reports `cannot read Git tree at "nested/"` |
| Previously cold view after restoration | 2 / 2 | Exact sibling returned |
| Same view on its next walk | 1 / 1 | Sibling reacquired with the directory retained |

A fresh ordinary syntax request while the tree was held returned the namespace error with zero parser calls. After restoration it parsed the clean sibling once and preserved the exact digest and mode. The configured gate passed formatting, all-target Clippy and both selected tests with 318 project tests filtered out. Luna independently read the exact saved test source, verified the log hash and checked all phases against the assertions. This overlay case had one machine runner. The configured check reported that its lockfile differed from the host environment and Vepo did not provision the target dependencies. The two tests cover controlled loose-object changes, with no concurrent modification or packed-source claim. [Validation plan](VALIDATION-PLAN.md) · [Validation evidence](evidence/VALIDATION-SHA256)
