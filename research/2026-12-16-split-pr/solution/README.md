# Draft #50 review split

Apply `first.patch` to `6b09f9c`. Review `rest.patch` on top of that result. For the changed parent, apply only `moved.patch` after the supplied parent patch. The pool remainder conflicts there.

## What to review

I selected the complete draft versions of `workspace_mgr.rs` and `workspace_switch.rs` on the draft's own parent, `866f930`. This keeps the three Unix regressions for equal file and link bytes, directory-to-link switching, and recovery with a non-UTF-8 link. The new manager needs typed file and link fingerprints and calls `PathState::managed(...).decide()`. I kept the shared decision and its batch planner caller together in `reconcile.rs`, excluding only the two-line Unix pool declaration. Check the differing treatment of `Preserve` carefully. Batch planning retains a local exception, while switching refuses to pass it to another line.

The remainder includes the declaration, new pool module, native write helpers and the Mac skeleton changes with their pool tests. Diffing the first result against a full three-way merge keeps the base's independent Mac skeleton edits. Diffing the newer base directly against the draft would also undo unrelated work.

## Reproduce

Run from the supplied Git repository with Python 3 and Git supporting tree inputs to `merge-tree --write-tree --merge-base` (tested with 2.53.0). Set `solution` to the absolute path of this directory. The script borrows historical objects read-only and uses a temporary bare repository and index for all writes. Each output directory must be new.

```sh
out=$(mktemp -d)
python3 "$solution/split.py" "$out/original"
cmp "$out/original/first.patch" "$solution/first.patch"
cmp "$out/original/rest.patch" "$solution/rest.patch"

python3 "$solution/split.py" "$out/transfer" --parent-patch "$solution/../heldout/parent.patch"
# Expect exit 1 with three content conflicts after moved.patch is written.
cmp "$out/transfer/moved.patch" "$solution/moved.patch"
```

## Replay notes

| Result | Git tree |
| --- | --- |
| First | `caebb38dba21eb87f5a5f56959dc44290c104f15` |
| First plus rest | `2214dc80ca6ee0c7182f06d815829cb2202ba0e1` |
| Changed parent | `dce29a206d47f56e3334c4afbff06f674be85898` |
| Changed parent plus moved | `e83375d0a91beeb7f19e5f3c36d90b9a35ea6217` |

I replayed both original patches with a scratch index. The first changed three paths with modes intact. The final tree matched Git's independent merge of `6b09f9c` and `7f0ad9d` with automatic merge-base selection. All three patches reproduced byte for byte.

On transfer, `git apply --cached --3way` of the frozen first patch produced the same tree as replaying the original selection. Removing the slice via a reverse three-way merge recovered the entire changed parent. The blob callback, publication lock through save, both publication barriers, lock release and `pub mod source` survived.

Both the remainder and the unsplit draft conflict under `crates/vepo-project/src/`. The two implementations disagree over idle Slot reuse and index updates in `mac_skeleton.rs`, insert adjacent module declarations in `reconcile.rs`, and overlap at `replace_idle` versus `replace_pool_leaf` in `reconcile/native.rs`. No resolution was attempted.

The review decision was manual. Git handled selection, merging, replay and tree comparison with Python as the driver. This establishes no Vepo advantage or merge approval. Runtime and formatting checks belong to the separate evaluation. These tree checks cannot establish recovery under concurrent edits, full CI, Linux behavior or safe pool reuse.
