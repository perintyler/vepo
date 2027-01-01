# Did Rust approve the exact change it later reverted?

**Yes for the second approval.** Preserve the approval comment, its timestamp and the full approved commit ID together. If the ID is missing, report the approval on the PR and leave its revision unconfirmed. [Replay results](evidence.txt) · [Selected public records](record.json)

## At the second approval, 17 July 2022 at 02:28:29 UTC

In Rust's [proposal to stabilize let chains for 1.64](https://github.com/rust-lang/rust/pull/94927), a participant [questioned overlap with another syntax](https://github.com/rust-lang/rust/pull/94927#issuecomment-1180446685). After [resolution of a macro concern](https://github.com/rust-lang/rust/pull/94927#issuecomment-1182764784), [final comments began](https://github.com/rust-lang/rust/pull/94927#issuecomment-1182764818). The reviewer [argued against waiting another ten days](https://github.com/rust-lang/rust/pull/94927#issuecomment-1182765333) and [allowed for a revert](https://github.com/rust-lang/rust/pull/94927#issuecomment-1186299853).

The [first approval](https://github.com/rust-lang/rust/pull/94927#issuecomment-1186299855) names `b46a579`. After a [conflict and rebase](https://github.com/rust-lang/rust/pull/94927#issuecomment-1186325877), the [second](https://github.com/rust-lang/rust/pull/94927#issuecomment-1186378019) names `3266460`. That revision contains a [drop-order test](https://github.com/rust-lang/rust/blob/326646074940222d602f3683d0559088690830f4/src/test/ui/mir/mir_let_chains_drop_order.rs#L42-L92) with four pairs of let conditions. Its presence establishes neither execution nor coverage of every condition sequence.

## Later evidence

The PR merged July 17 at 06:37 UTC. [Issue 100513](https://github.com/rust-lang/rust/issues/100513) opened August 13. Its beta example starts with two boolean checks and ends with a failed let. The first temporary survived into the else branch in the chain and dropped earlier in the nested comparison. The [beta revert](https://github.com/rust-lang/rust/pull/100538) merged August 18. Its description cites that issue and explicitly targets `3266460`. This links the stated reason to the revision. The reported beta build differs from the approved commit. Nothing here proves reviewer awareness, that the approved revision was run, or that more waiting would have caught the issue.

## Remove one link

The constructed replay deletes only the second approval's SHA from the offline input. Both approvals, the rebase, test, merge, exact revert target and cited issue survive. Whether the second approval covers that test revision, merged head or revert target becomes unknown. The first approval is a real counterexample to assigning the final PR head to every approval.

Plain chronological search over these same curated entries recovers the story. Reading the IDs by hand also recovers every supported match. The script makes the missing evidence explicit and repeatable. No extra index was needed. This is one retrospective, with current issue and PR descriptions and selected dated comments. It cannot date every edit or prove when someone first knew of the bug.

Run offline from this directory with Python 3.

```sh
python3 replay.py | diff -u evidence.txt -
```
