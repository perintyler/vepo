# Editing without a checkout

Use `vepo splice` for a checked change that should immediately appear on a saved Delta. Use a **draft** when an agent will make several edits before deciding which version to keep. A draft is private to the repository and has a separate name from all Delta refs. Other local clients with access to the repository can list and edit drafts.

## Try a private edit

The following example uses this repository's README and `jq`. It inserts a line without modifying the working tree. Choose unused names.

```sh
vepo new doc-base
vepo draft start idea --from doc-base
vepo draft read idea README.md --start-line 1 --end-line 1
token=$(vepo draft list | jq -r '.heads[] | select(.name=="idea") | .token')
edit='[{"path":"README.md","start_byte":0,"end_byte":0,"content":"Proposed change\n"}]'
result=$(printf '%s' "$edit" | vepo draft edit idea --token "$token")
token=$(printf '%s' "$result" | jq -r '.heads[0].token')
vepo draft read idea README.md --start-line 1 --end-line 1
vepo draft publish idea doc-candidate --token "$token"
vepo diff doc-candidate
```

For a checked edit to a Delta directly, use the returned full Delta ID.

```sh
view=$(vepo read doc-base README.md --json)
id=$(printf '%s' "$view" | jq -r .delta_id)
printf '%s' "$edit" | vepo splice doc-base --expected-delta-id "$id"
```

Both editing commands accept `--edits FILE` in place of stdin. A saved Delta is the starting point. Checkpoint any wanted, unsaved editor changes first. Creating a draft never captures a live directory. Unpublished edits are visible through draft reads. Publish to use existing search, symbol tools, composition, checks and Git export. Recheck the published result before relying on it.

## Coordinates and conflicts

* Supply an array of objects containing `path`, `content` and exactly one pair of coordinates. Every range refers to **the same input revision**. Multiple changes to one file need disjoint ranges with distinct starts. The existing batch replacement API still applies its items in order.
* `start_byte` and `end_byte` are zero-based UTF-8 byte offsets. The end is excluded. Equal offsets insert text. Both must be character boundaries. An empty replacement deletes the range.
* `start_line` and `end_line` are one-based and inclusive. Replacing lines consumes their existing line endings. Include the desired line endings in the replacement, including CRLF when appropriate. Use byte offset zero to insert into an empty file.
* Ranges support existing regular UTF-8 files without NUL bytes in a conflict-free Delta with a Git base. They preserve executability. Use existing Delta commands to create, remove or move files. Content edits refuse symlinks.
* One invalid edit rejects the entire operation. On a stale token or changed ref, read again and recompute coordinates. Never attach a fresh token to edits computed on an old view. After a lost response, inspect the head and contents before deciding whether to retry.

## MCP and CLI lifecycle

`vepo_splice` takes `delta`, `expected_delta_id` from `vepo_read`, and `edits`. It returns `delta_id`. `vepo_draft` takes an `action` and the fields below. CLI commands use the same operation names under `vepo draft`.

| Action | MCP fields | Effect |
|---|---|---|
| `list` | none | Return draft heads and current tokens. |
| `start` | `name, from` | Pin the saved Delta ref or ID. Later changes to that ref stay separate. |
| `read` | `name, path`, optional `start_line, end_line` | Return the file content, mode, byte offsets and total lines with the head used. |
| `edit` | `name, token, edits` | Record one atomic revision. |
| `undo` | `name, token` | Remove the last revision since the most recent checkpoint. |
| `fork` | `name, token, child` | Checkpoint privately and start a child at that exact ancestor. Both drafts get fresh tokens. |
| `publish` | `name, token, target` | Create a **new** Delta ref and continue from the published checkpoint. A name collision leaves the draft unchanged. |
| `drop` | `name, token` | Delete this private draft and its undo history. Published refs and siblings remain. |

Read `heads[0].token` from a response for the next edit to that draft. Fork also returns `heads[1]` for the child. The `base` field identifies the pinned Delta, including the newly published Delta on successful publication. A head's revision count resets after fork or publication. Use only the token as a draft precondition. Undo and recreation issue fresh tokens even if the bytes match. The CLI takes positional names, child and target, and uses `--token` for every mutation of an existing draft.

## Storage and recovery

SQLite stores complete changed files, executable flags and checksums for each edit. A draft edit writes these and advances the head in one transaction. Undo history grows with the sizes of edited files. Fork and publish convert the accumulated changes to ordinary Delta operations and reset the local history. A fork records shared changes in the ancestry of both children, including when one later reverts an inherited edit. A failed conversion leaves the original draft. An interrupted attempt may leave unreferenced immutable objects for normal GC.

After process exit, use `vepo draft list` and `vepo draft read`. Vepo GC retains pinned Delta ancestors. Keep the underlying Git objects available, just as for other Deltas. Avoid pruning Git history required by active drafts. A draft is local storage and travels neither with a Git push nor a new clone. Publish or export work before removing the Vepo database. This implementation uses whole buffers and the existing Delta object store. External object durability through power loss and performance gains have not been established.
