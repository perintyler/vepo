# Reopen the guard lifetime, then inspect the new evidence

For [the private review of draft #50](../../2026-12-16-changing-pr/REVIEW.md#what-to-read-again), start with [the link refusal at patch line 122](../../2026-12-16-split-pr/solution/moved.patch#L122). All 21 workspace hunks retained their literal added and removed lines across the restack. Only this hunk changed its immediate context. The [new parent](../../2026-12-16-split-pr/heldout/parent.patch#L1343) stages regular files through a callback under a publication lock. The adjoining link arm can return early.

| Concern | Reviewer action and evidence |
|---|---|
| Publication during recovery | Reopen the caller at [lines 1367–1407](../../2026-12-16-split-pr/heldout/parent.patch#L1367). Check that a regular file staged before a non-UTF-8 link refusal leaves working bytes recoverable and releases the guard. On retry, check protection through commit while GC runs. This combined case is a proposal. Separate passes leave the interaction open. |
| File and link have identical bytes | Inspect [the type assertions](../../2026-12-16-split-pr/solution/moved.patch#L302) once. The [control](../../2026-12-16-split-pr/evidence/control.log) failed the regular-file assertion. The [original split](../../2026-12-16-split-pr/evidence/first.log) and [restack](../../2026-12-16-split-pr/evidence/moved.log#L42) passed. The test patch stayed identical. This supports a fix for the exercised switch. Editor save remains separate. |
| Pool writer | Keep deferred. [Three conflicts](../../2026-12-16-split-pr/evidence/conflicts.txt) in the remainder need a design choice and separate review. The moved workspace result excludes that remainder. |
| Earlier request to test J | Reopen the evidence entry only. The [previously simulated J](../../2026-12-16-changing-pr/evidence/follow.txt) and the [later tested tree](../../2026-12-16-split-pr/evidence/moved.log#L2) both equal `e83375d0a91beeb7f19e5f3c36d90b9a35ea6217`. All three requested switch and seven publication tests passed there. Retire the request for those historical runs. Keep the code question above. |

**Abstain on mismatched execution.** On a separate earlier main-plus-draft build, two intended trees were identical, yet [Beta's green verification](../../2026-12-16-slot-correctness/pr50.log#L47) saw `edit` in place of `base`. Reject that pass. This counterexample does not implicate J. J's archived check recorded a tree before building. It cannot establish every byte seen by every child.

## Replay offline

Run in this directory with Python 3 and the neighboring archives.

```sh
python3 -B review.py | diff -u evidence.txt -
python3 -B check.py
python3 -B review.py ../../2026-12-16-split-pr/solution/{first,moved}.patch
```

[Recorded output](evidence.txt) combines mechanical patch pairing and checks against archived identities, hashes and named results with hand-authored review guidance. The two-file mode works on plain same-path UTF-8 Git modifications with context. It ignores line offsets, shows changed blob headers, and abstains on ambiguous or missing pairs. Unsupported formats stop the read. No code under review runs.

A changed-file list gives the same three paths for each patch. A direct patch diff also exposes the important lines among offset changes. Neither alone answers whether the missing checks later ran on J. The reader misses dependencies outside displayed context. Even the two paired hunks in `reconcile.rs` have a changed parent blob, including [a module addition](../../2026-12-16-split-pr/heldout/parent.patch#L4206). These are suggestions for a historical private review. No thread resolution, approval, current CI or merge authority follows.
