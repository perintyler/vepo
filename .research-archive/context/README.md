# Editing from pinned Python excerpts

This research CLI reads existing Python files from a saved Vepo Delta. It builds a small JSON packet, validates proposed replacements against the complete originals and writes one guarded batch. It never writes source files in the checkout. Use Python 3.11 or later and a Vepo CLI with JSON read, pinned syntax and guarded batch editing. Set VEPO_BIN to choose a binary.

## Try it

Run from the repository where the saved Delta lives. Set PIN to a full immutable Delta ID with a Git commit base. Choose an unused name for the new fork. The example uses a definition in this repository's queue report.

```sh
editor=research/context/context_edit.py
work=$(mktemp -d)
vepo fork "$PIN" context-example
python3 "$editor" show "$PIN" '{"scripts/queue_report.py":["validate"]}' >"$work/review.json"
printf '%s\n' '[["queue_report.py","invalid observation","invalid queue observation"]]' >"$work/change.json"
python3 "$editor" plan "$work/review.json" <"$work/change.json"
python3 "$editor" apply "$work/review.json" context-example <"$work/change.json"
vepo diff context-example
```

Review the complete plan before applying. The plan includes whole file contents. Treat these files as private workspace data. Use a trusted local packet and caller. The packet is checked for consistency and does not authenticate who chose the roots. Only the named target is edited. Run the appropriate verification against the resulting full revision before using it.

A packet contains original paths, roots, per-file digests and arrays of `[start,end,text]`. Offsets count Unicode code points, start inclusive and end exclusive. A replacement is `[path,old,new]`. Use a full packet path or an unambiguous basename. Exact path takes priority. Every old string must occur once in the whole original, even counting overlapping matches, and must be visible inside a single excerpt. Omitted lines cannot be crossed. Gaps included in a window are visible and editable. All edits use original coordinates and adjacent edits are legal. Overlapping edits, no-ops, invalid output syntax or stale guards stop the operation. Digest and Delta guards apply to a single Vepo batch. Following a transport or command error, check the saved head and operation log before retrying.

If the target moves, `python3 "$editor" suggest "$work/review.json" "$CURRENT"` returns candidate ranges for the unchanged excerpts only when their ordered placement is unique. It never writes. A successful match says nothing about changes outside those ranges. Regenerate the packet with the new ID, review the new context and check the proposed change again. Missing and ambiguous anchors fail.

## How it works and where it stops

- A syntax index follows all matching top-level definitions of loaded names, including nested scopes and implicit reads of augmented assignments. The CLI also includes imports and the module docstring. This can include shadowed names or miss runtime dependencies, reflection, side effects and data outside the file. It is a reading aid. It cannot establish verifier independence.
- Required whole lines form runs. For each interior gap, compare the escaped bytes of the gap with the cost of another array boundary and its two interior offsets. Outer offsets and required text cancel. This makes each decision independent. Ties merge. The minimum is over compact UTF-8 JSON arrays of excerpts with fixed required lines, path order and metadata. It does not minimize inference tokens. Pass `--overhead 0` to show only contiguous required runs or a nonnegative integer to model a fixed byte cost per window.
- The planner sorts all edits by original location and emits each file once. For movement, forward and reverse greedy searches give the earliest and latest feasible positions for each anchor. A placement is unique exactly when these vectors agree. Two individually ambiguous anchors may have just one joint placement.
- Use clean Git-backed regular UTF-8 Python files. The CLI requires the pinned syntax report to accept the original paths. The output is compiled as bytes without execution on the current interpreter. Use the project's interpreter. Output inspection and tests remain necessary. No draft edits, file creation, mode changes, automatic rebasing, worker leases or test certification are provided.

Run the offline tests from the repository with `python3 -B -m unittest discover -s research/context`. The editor tests mock the Vepo subprocess. The separate study record includes live guarded writes to disposable Deltas.
