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

Both editing commands accept `--edits FILE` in place of stdin. A saved Delta is the starting point. Checkpoint any wanted, unsaved editor changes first. Creating a draft never captures a live directory. Unpublished edits are visible through draft reads and explicit syntax diagnostics. Publish to use existing search, symbol tools, composition, checks and Git export. Recheck the published result before relying on it.

## Compare syntax before publishing

Use `vepo syntax` to check a short list of files across several alternatives. For example, after editing the draft `idea`, compare it with the saved ref `doc-base` from the example above.

```sh
file=crates/vepo-core/src/lib.rs
id=$(vepo read doc-base "$file" --json | jq -r .delta_id)
token=$(vepo draft list | jq -r '.heads[] | select(.name=="idea") | .token')
vepo syntax --delta "$id" --draft "idea=$token" "$file" --json
```

Repeat either flag for more inputs. Use the token returned by the edit itself to check that exact edit. Listing the drafts deliberately selects the current version. MCP tool `vepo_syntax` takes `paths`, optional `deltas` (full lowercase 64-hex IDs) and optional `drafts` (objects with `name` and `token`). Supply at least one input. A ref, abbreviated ID, unrecognized option or unsupported extension makes the request invalid.

Results list saved IDs in order, then drafts in order. For a draft, `delta_id` identifies its saved base and `draft.token` identifies the private version. Each checked file includes its path, language, executable bit, BLAKE3 digest of the exact bytes and first issue, if any. Line numbers and byte columns start at one. For a completed report the CLI exits with the highest applicable code.

| Status | Code | Meaning |
|---|---|---|
| `clean` | 0 | Tree-sitter parsed all requested files without syntax errors. |
| `parse_error` | 1 | At least one file needed error recovery. |
| `unavailable` | 2 | Vepo could not check this input, or at least one of its files. Inspect its error. A stale token requires a new observation. |

An `unavailable` result without `files` concerns the entire input: an unknown Delta, a stale or missing draft, unresolved conflicts or a base that cannot be opened. When only some paths could not be read or parsed, the result is still `unavailable` and exits 2, but it also carries `files` with one entry per requested path in request order. A readable path has its ordinary entry, including any issue. A failed path has only `path` and `error`. The result's `error` names every failed path.

The path-conflict check is one of the whole-input cases, by design. Before reading any file, Vepo walks the Git tree of every directory the Delta writes into, to confirm no file and directory overlap. If one of those tree objects cannot be read, the check cannot finish and every path in that Delta is `unavailable` without `files`, including paths in other directories. The error names the directory, as in `cannot read Git tree at "src/gen/"`. This only arises when the Git object store is damaged; repair it (`git fsck`, refetch) and repeat the request. A Delta with no writes under the damaged directory loses only the paths that pass through it.

```json
{"status": "unavailable", "delta_id": "<id>", "draft": null,
 "error": "src/gone.rs: direct view error: I/O error: missing file src/gone.rs",
 "files": [
  {"path": "src/lib.rs", "language": "Rust", "digest": "<blake3>", "executable": false,
   "issue": {"line": 3, "byte_column": 1, "message": "unexpected syntax"}},
  {"path": "src/gone.rs", "error": "direct view error: I/O error: missing file src/gone.rs"}]}
```

Without `--json` each failed path prints as `<input> <path>: unavailable: <error>` beside the other files' lines.

A parse error reflects the bundled grammar. For example, the current Rust grammar can report an error for the valid expression `&raw` when `raw` is a variable name. Confirm unexpected findings with the project compiler. A rejected request or setup failure exits 2 with an error instead of a report.

Only canonical repository-relative paths to UTF-8 regular files without NUL are supported. The bundled grammars cover Rust, Python, Go, Ruby, Swift, JavaScript (including JSX), TypeScript and TSX. Vepo reads the logical Git and Delta bytes plus any requested draft edits. It does not apply checkout filters, follow symlinks, read live files, load project configuration or discover dependencies. Missing inputs and conflicts produce `unavailable`. Each input is acquired independently, and so is each path within it. A missing file, symlink or lost object never hides the diagnostics of its siblings. A later change or deletion cannot change bytes already acquired.

No Slot opens and no draft is published. The batch holds the selected files in memory and checks up to two alternatives concurrently. Within one request, files with identical bytes and the same grammar share a parse. Each result keeps its own path, executable bit, Delta ID and draft identity. To benefit from reuse, pass related alternatives together. Separate requests do their own work.

A clean parse can still fail compilation or tests. Publish the chosen draft and use the usual `vepo check` or `vepo verify` workflow for project evidence.

## Guarding literal edits

For a single literal edit, pass the full ID from `vepo read --json` as `--expected-delta-id` and the file's digest as `--expected-digest`. The digest is the BLAKE3 hash of the file's bytes. MCP `vepo_read` returns it as `digest` and `vepo syntax --json` lists it per file. `vepo read --json` does not include it. A mismatch fails with `STALE_READ`. Use `<missing>` as the digest to require a new path. CLI `vepo edit --batch` and MCP `vepo_batch_edit` apply items in order. Put `expected_digest` on the individual item. Later edits of the same path see the preceding result. Use either `content` or a `replace` and `with` pair. A malformed guard or stale input stops the entire batch.

A new edit or composition cannot keep a file or link and a child of that path at the same time. Remove the displaced entries explicitly before replacing a file with a directory or a directory with a file. Older invalid revisions remain available for inspection and repair.

## Check successive edits in one process

Start `vepo syntax --stream` in the repository and write one JSON object per line to stdin. Flush each line. Read its response before sending the next request. The example checks the same saved revision twice. Substitute a full lowercase Delta ID.

```sh
id=$(vepo read doc-base README.md --json | jq -r .delta_id)
request=$(jq -cn --arg id "$id" '{deltas:[$id],paths:["crates/vepo-core/src/lib.rs"]}')
printf '%s\n' "$request" "$request" | vepo syntax --stream
```

Use the same fields as `vepo_syntax`. Supply `paths` and at least one target in `deltas` or `drafts`. Each draft is an object with `name` and `token`. The response contains the ordinary syntax JSON in `report`, the actual number of parser calls in `parses` and the number of new worker pools in `pools_created`. For a single small valid file the counts should be 1 and 0 on the first request, then 0 and 0. Inspect each result's ID, draft token if present, and status. An `unavailable` result may still list `files`, as described above. Invalid requests return an object containing `error` and leave the session usable. EOF ends the process successfully even if earlier lines had errors. A missing response means the request is unresolved.

Every request reads and validates the selected inputs again. Reuse requires matching language, digest and exact bytes. Paths, mode bits, tokens and IDs come from the current request. A syntax issue is reusable. Acquisition and parser failures are retried, per file. The session keeps up to 256 diagnostics and 16 MiB of source copies in insertion order, in memory until eviction or exit. These limits exclude current request memory. Single-target requests and fully cached batches run inline. Other batches share a private pool of two workers. Use a separate session for each trust boundary.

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

A draft edit atomically advances the head and records changed files, executable flags and checksums in SQLite. Files up to 64 KiB use a whole buffer. The first edit producing a larger file reads the pinned source and stores the result in immutable UTF-8 blocks of up to 32 KiB. Later edits normally write only new blocks and a list of slices for the new revision. Each slice identifies a block, byte range and line information. The list refers directly to blocks, so reads do not replay the edit history. Fragmented files are periodically repacked. Full replacements and initial edits can still cost a full file read or write.

A range read checks the file descriptor and the blocks it uses in one database snapshot. It cannot diagnose damage in skipped blocks. A read, fork or publish that needs a block the database no longer holds fails with `missing draft block <hash> at <path> in draft <name>`. Fork and publish reconstruct and verify every changed file before creating ordinary Delta operations. A failed conversion leaves the draft in place. An interrupted attempt may leave unreferenced immutable objects for normal GC. A fork records shared changes in the ancestry of both drafts, including when one later reverts an inherited edit.

Blocks are shared only within a draft and path. Undo removes the newest revision and any blocks it introduced. Fork, publish and drop clear that draft’s undo history and blocks. SQLite can reuse freed pages without immediately shrinking the database file. Existing whole-buffer drafts remain readable. Before downgrading to a version without slice support, publish any work you want to keep. Older readers reject sliced files on a checksum mismatch.

After process exit, use `vepo draft list` and `vepo draft read`. Vepo GC retains pinned Delta ancestors. Keep the underlying Git objects available, just as for other Deltas. Avoid pruning Git history required by active drafts. A draft is local storage and travels neither with a Git push nor a new clone. Publish or export work before removing the Vepo database. External object durability through power loss has not been established.
