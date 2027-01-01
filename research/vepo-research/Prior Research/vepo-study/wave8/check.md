# Static review

- `notes/observations.py:24` retains the validated packet’s mutable target mapping by reference. `_snapshot` passes the original mapping through to `fresh["targets"]` at `../wave6/final/context_edit.py:118`. If an in-process caller records a note for `{"a.py": ["f"]}` and later updates that list to `["g"]`, the note’s recorded scope changes too. Recall can then return the note for `g` when the file content is unchanged. The origin recheck compares file digests, so it cannot catch this. Copy the mapping and each root list when recording.
- `notes/observations.py:41` matches root lists by exact equality. Reordering or repeating the same roots suppresses an otherwise matching note even though `focus` resolves them as a set, then returns spans in source order. If scope is defined by target names, compare the set of roots per path.

The clock patch agrees with the verifier’s two monotonic readings per event and six events across the two calls. The supplied differences are exactly zero and one quarter second, both accepted by the report validator. No benchmark issue found by inspection.
