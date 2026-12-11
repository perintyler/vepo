# Code review: the change-representation plane (vepo-core, vepo-lift, vepo-direct, vepo-git)

Reviewed at `8d95158` on 2026-12-10 (macOS 15, Apple Silicon). All repros use `target/release/vepo` built from HEAD in throwaway repos under the session scratch directory (`.../scratchpad/core-review/e1..e12`). Algebra and lift properties were checked with a scratch harness that path-depends on `vepo-core` and `vepo-lift` (`.../scratchpad/core-review/harness/src/main.rs`). No repo source was modified.

Each finding is labelled **CONFIRMED** (reproduced) or **SUSPECTED** (from reading the code only).

## Summary verdict

**Not yet safe as a merge authority.** Several prior-review defects are fixed: ancestor/child compose, preserving conflicts through edits and verify, same-key JSON *modify* rebase, JSON delete-parent vs edit-child, and the dirty-host read on a fresh slot.

The most serious problem is not in merging. **The lifter is not lossless.** `lift_file` accepts a Tier-1 op set without checking that `project(base, lift(base, edited)) == edited`. A *single agent's* edit can therefore come back from `vepo read`, `run` or `export` as different code that no longer works. Examples:
- A Python helper defined above `main()` moves below `if __name__ == "__main__"`, giving a `NameError`.
- A new JS `const` moves after its first use, giving a TDZ `ReferenceError`.
- Every TOML edit drops all comments, re-sorts the tables and corrupts datetimes.

On top of that, there are several **silent wrong merges and silent data-loss paths**:
- `rebase` erases unresolved conflicts, after which the delta exports with neither side's change.
- Add/add on the same JSON key or the same decl during rebase overwrites or duplicates upstream.
- Duplicate Rust `use` lines compose cleanly but do not compile.
- Edits on adjacent lines merge where git conflicts.
- A chained `mv` loses the file.
- Renaming a symlink deletes it.
- `export --append` reverts earlier commits on the branch.
- `split --into` overwrites an existing ref.

The code is tidy at the micro level: clippy is clean, there is no `unsafe`, and there are almost no production `unwrap`s. Structurally, the merge logic is concentrated in one 631-line function with no direct tests.

## Prior-review findings (research/06, written against d1a30c5/dd70b3d)

| Prior finding | Status at HEAD | Evidence |
|---|---|---|
| Conflicts dropped by verify / child ops | **PARTIALLY FIXED** | `compose_deltas_with_lca` now carries input conflicts forward (`algebra.rs:58-65`). Edit, rename, batch edit, split, unrecord, lease, mount and write-back copy `parent.conflicts` (`vepo-direct/src/lib.rs:869,926`, `main.rs:1379,1507`, `store.rs:775`). `verify` refuses a conflicted ref, exiting 2 (e1). An unrelated edit keeps the conflict (e1). **However, `rebase` starts from `let mut conflicts = Vec::new()` (`main.rs:2320`) and never copies `d.conflicts`.** CONFIRMED (e1): `compose a b --as ab` gives 1 conflict; `rebase ab --onto HEAD` gives "1 ops, 0 conflicts"; `export ab` succeeds with `return 0` (neither side). |
| Ancestor/child compose produces false conflict | **FIXED** | Fast-forward subsumption via `is_ancestor` (`store.rs:840-868`), plus LCA-relative 3-way reduction (`algebra.rs:137-323`). CONFIRMED (e2): `compose p c` and `compose c p` both give 0 conflicts. A diamond (c revises f, d edits g) is clean with the correct output. Revert-vs-modify relative to the LCA correctly conflicts. |
| JSON parent delete vs child edit composes silently | **FIXED (delete)**, residual for set-parent | Prefix check `algebra.rs:564-609`. CONFIRMED (e3): delete `/group` vs set `/group/flag` gives 1 conflict. Residual: setting `/group` to a scalar vs editing `/group/flag` composes with **0 conflicts**, and the result cannot be read (`failed to project ops onto base for c.json`). It fails closed, but compose reports it as clean. |
| Same-key rebase overwrite | **FIXED for modify, STILL PRESENT for add/add** | `SetKey.base_value_json` guard `json_lift.rs:124-130`. CONFIRMED (e3c): flag 1→2 vs upstream 1→3 gives a rebase conflict. But if a key is *added* on both sides (`base_value_json: None`, `json_lift.rs:66-76`), rebase reports 0 conflicts and keeps `"lint": "eslint"`, silently discarding upstream's `"biome"`. The same pattern applies to `AddDecl` (see N4), new-file `PutBlob{base_hash: None}` and `DeleteFile`, which has no base guard at all (`types.rs:177`). |
| Ref CAS / exclusive ref creation | **PARTIALLY FIXED** | Edits, rename, split-source and rebase use `cas_ref` (`store.rs:246-292`). `new`/`fork` check existence and then set, which is non-atomic TOCTOU (`main.rs:618-619`, `644-647`). Still unguarded: `split --into` (`main.rs:1496` → `create_delta` → `set_ref`, `store.rs:306`), `compose --as` (`store.rs:888`), `resolve` (`main.rs:1778`), `rewind` (`store.rs:752`). Split's two ref moves are separate transactions. CONFIRMED (e12): `split src --into keep` silently replaced `keep` (its `return 22` edit lost). |
| Dirty-host base mismatch | **FIXED (for git-backed bases)** | `read_base_file` reads from the git object store whenever a base OID exists (`vepo-direct/src/lib.rs:400-415`). CONFIRMED (e11): with tracked `t.txt` dirty on the host, both `vepo read` and a fresh `vepo run --backend mac-skeleton -- cat t.txt` print `committed`. Residual: non-git and `UNBORN` repos still read the host working tree (`lib.rs:409-414`). Slot-reuse paths belong to the other reviewer. |
| Export `--append` removes A's file (06 §"later revision") | **FIXED, but replaced by a worse bug** | The seed tree is now the branch tip (`vepo-git/src/lib.rs:109-114`), so A's *files* survive. But A's *edits* to files B also touches are reverted: see N6. |

## New findings, ranked by severity

### Critical

**N1. The Tier-1 lift is not lossless. Single-agent edits are rewritten into different, broken code.** CONFIRMED.
`lift_file` (`vepo-lift/src/lib.rs:82-89`) returns `lift_source` ops as soon as they are non-empty. Nothing checks that projecting them reproduces the edited bytes. (JSON has such a check at `json_lift.rs:45-53`; TS, Rust, Python, Go, TOML and ipynb do not.) `AddDecl` with `after_symbol: None` (a new decl above every existing one) goes to EOF (`ts_lift.rs:782-791`, `1207-1220`).
- e6 (Python). The agent writes `def greet()` above `def main()`. `vepo read` returns it **after** `if __name__ == "__main__": main()`. Running the projected file raises `NameError: name 'greet' is not defined`. The agent's own file printed `hello from greet`.
- e7 (JS). `export const BASE = 5;` is added above `LIMIT = BASE * 2`. The projected file gives `ReferenceError: Cannot access 'BASE' before initialization`.
- Harness: a decl reorder plus an edit loses the reorder. A single-newline insertion gains a blank line. A new class member is re-indented to 2 spaces inside a 4-space class. Compact JSON is re-pretty-printed. All report `exact=false`.

Fix: after computing Tier-1 ops, run `project_file(base, ops)` and fall back to Tier-2/3 unless the bytes are identical. This is cheap, about 2× parse cost. Add it as a property test over every fixture.

**N2. TOML lifting destroys the file.** CONFIRMED (e4).
`lift_toml` diffs through JSON, and `project_toml` re-emits with `toml::to_string_pretty` (`toml_lift.rs:7-25`). A one-value change to `Cargo.toml`:
- drops every comment;
- re-sorts `[package]`/`[dependencies]` alphabetically (no `preserve_order`);
- turns `released = 1979-05-27T07:32:00Z` into `[metadata.released] "$__toml_private_datetime" = "..."`, which is a semantic change Cargo would reject or misread.

The prior review saw comments preserved on dd70b3d, so this is a regression or a fixture difference. Fix: drop the TOML Tier-1 path (use hunks) or use `toml_edit`, and gate it with N1's round-trip check.

**N3. `rebase` silently erases unresolved conflicts.** CONFIRMED (e1). See the prior-findings table. The lost conflict is precisely the information `export`/`land`/`verify` rely on (`main.rs:2495`, `2523`, `2414`). One line fixes it: seed `conflicts` with `d.conflicts.clone()`, with a test.

### High

**N4. Add/add during rebase overwrites or duplicates upstream.** CONFIRMED (e3c, e10).
`project_source` inserts an `AddDecl` without checking whether the symbol now exists (`ts_lift.rs:1073-1086`, `1193-1221`). After projection, the relift sees duplicate decls, falls back to Tier-2 and reports 0 conflicts.
- e10: the delta adds `def util(): return "mine"`; upstream adds `def util(): return "upstream"`. After rebase both are present, and Python silently binds the delta's version.
- JSON add/add keeps the delta's value (see table).

Fix: an `AddDecl`/`SetKey`/`PutBlob` add should require absence, and `DeleteFile` should carry `base_hash`.

**N5. Clean compose that produces code that won't compile: duplicate imports.** CONFIRMED (e8).
For non-JS languages the import "module" is a hash of the statement text (`ts_lift.rs:249`), so the same-module check (`algebra.rs:412-482`) never groups `use std::collections::HashMap;` with `use std::collections::{HashMap, HashSet};`. `compose ra rb` gives 0 conflicts, and `rustc` on the projection fails with `error[E0252]: the name HashMap is defined multiple times`. Git would have conflicted, because both sides insert at the same spot. Fix: parse Rust/Python/Go imports into (path, name) keys, or conflict when two deltas add imports to the same file region.

**N6. `export --append` silently reverts earlier commits on the branch.** CONFIRMED (e11).
The append path seeds the index from the branch tip but writes each touched path's *full* `Base⊕Δ` content (`vepo-git/src/lib.rs:109-147`).
1. Export A (`one()` returns 100) to `rev`.
2. Append B (`two()` returns 200).
3. Commit B's `lib.ts` has `one()` returning 1 again.

Fix: three-way merge the touched paths against the tip (base = `d.base`, ours = tip, theirs = view), or refuse when the tip changed a touched path.

**N7. Chained rename loses the file, and export deletes it.** CONFIRMED (e9).
`vepo mv m a.txt b.txt; vepo mv m b.txt c.txt`. Then `ls` lists `c.txt`, `read c.txt` gives "file not found", and `export` produces a tree with **neither** `a.txt` nor `c.txt`. Cause: `rename_file` moves the old `RenameFile{from:a}` onto `c` and pushes `RenameFile{from:b}` (`vepo-direct/src/lib.rs:895-920`). `read_file` uses the *last* `from` (`lib.rs:476-481`), and `b` is not in the base. Fix: collapse rename chains (`from` = original source).

**N8. Symlinks are unrepresentable: renaming one deletes it.** CONFIRMED (e9).
`read_file_from_gix_repo` returns `None` for mode 120000 (`vepo-direct/src/lib.rs:61-66`), so `vepo read q link` fails although `ls` lists it. `vepo mv s link link2` followed by export gives a tree with neither `link` nor `link2`. `OpKind` has no symlink or mode variant (`types.rs:107-181`), and export writes only `100644`/`100755` (`vepo-git/src/lib.rs:138`). This contradicts the ARCHITECTURE §2.2 claim that "permission/symlink changes" are handled by Tier 3.

**N9. Mode changes are lost.** CONFIRMED (harness).
A `chmod +x` with identical content lifts to 0 ops (`lift/src/lib.rs:51-53`). A Tier-1/Tier-2 edit plus `chmod +x` projects with the *base* mode (`lib.rs:209-223`, which passes `base_executable`). The harness shows `edit+chmod +x on .py (Tier1) -> projected executable=false`.

**N10. `resolve --side N` keeps one *op*, not one *side*.** CONFIRMED (e12).
In a remove-vs-modify conflict, sides are `[A RemoveDecl, B #doc, B #body]`. `resolve --side 2` applies B's body, silently drops B's doc edit, and reports "0 remaining conflicts" (`algebra.rs:688-714`, `main.rs:1759-1767`). The same applies to rebase's `rebase:*` conflicts, which bundle every op on the path. Fix: resolve by delta (all ops from that side), or require one op per side.

**N11. Adjacent-line Tier-2 edits merge silently where git conflicts.** CONFIRMED (e10).
`hunks_overlap` uses strict `<` (`algebra.rs:24-34`). Agent A edits `if ready:` → `if ready and safe:`, and agent B edits the next line `launch()` → `abort()`. Vepo gives 0 conflicts and produces `if ready and safe:\n    abort()`. `git merge-file` reports 1 conflict on the same inputs. This is a combination neither author wrote.

**N12. Compose reports "clean" for op sets that cannot be projected.** CONFIRMED (e8, e3).
- A class header change (whole-decl `ReplaceDecl C`) vs another agent's new method (`AddDecl C::b`) gives "2 ops, 0 conflicts". Then `read` fails with `failed to project ops onto base`.
- The same happens for `RemoveDecl C` vs any `C::m` op, because `decl_symbol_of` compares `"C"` with `"C::m"` (`algebra.rs:371-410`).

The overlap check in `project_source` fails closed (`ts_lift.rs:1157-1165`), so nothing is corrupted. But `compose`/`queue` report success and the failure surfaces later as an opaque I/O-style error. Fix: treat `X` and `X::*` as overlapping keys in compose.

### Medium

**N13. Compose is not associative, and conflict identity depends on input order.** CONFIRMED (harness, e2).
- `Conflict::new` hashes `sides` in input order (`types.rs:255`). `compose(a,b)` vs `compose(b,a)` produce conflict ids `8e0f…` vs `d0a5…` (e2: `49e5…` vs `1e30…`). Op sets are canonically equal, so commutativity holds for ops.
- `(a⊕b)⊕d`, where a, b and d all edit `f`, yields **d's op applied plus the a/b conflict**. Flat `a⊕b⊕d` yields a 3-sided conflict and no op. Inherited conflicts are not consulted when merging later ops on the same key (`algebra.rs:58-65` vs `649-678`).
- Idempotence holds: `compose(a,a) == a.ops`.

Fix: sort sides canonically before hashing, and treat an inherited conflict on (path, key) as blocking new ops for that key.

**N14. ipynb: inserted cells go to the end, the whole file is re-indented, and the stale-base check is missing.** CONFIRMED (e5).
A cell inserted between c1 and c2 projects as `['c1','c2','c15']` (`ipynb_lift.rs:117-120`). Output uses 2-space `to_string_pretty`, whereas Jupyter writes 1-space, so the one-cell change is a 62-line diff (`:135`). `project_ipynb` ignores `base_value_json` (`:104-108`), so a rebase overwrites upstream cell edits. `DeleteKey` on id-less (`idx_N`) cells is a no-op (`:124-129`).

**N15. CAS writes are not thread-safe within a process and not durable.** CONFIRMED (API level) / SUSPECTED (product impact).
- The temp name is `<hash>.tmp.<pid>` (`cas.rs:48`), so threads in one process writing the same blob share a temp file. In the harness, 8 threads × 200 blobs gave **1234/1600 `put` errors**. Current callers lift sequentially, but `CasStore` is public, `Clone + Send`, and used from the MCP server.
- There is no `fsync` before or after `rename` (`cas.rs:49-50`) while SQLite commits rows that reference the blob (`synchronous=NORMAL`, `store.rs:95`). After power loss, a row can point at an empty or missing blob.
- `get` never re-hashes (`cas.rs:55-62`), so corruption goes undetected.

Fix: use a unique temp name (`tempfile::NamedTempFile::new_in`), `sync_all` the file and directory, and verify the BLAKE3 hash on read (or on a sampled basis).

**N16. Store edge cases.** SUSPECTED.
- `decode_ops_json` rebuilds ops grouped by path (`store.rs:705-714`), so a reloaded delta's `ops` order differs from the order its id was hashed over. Ids can no longer be re-verified from storage.
- `rewind <id-prefix>` creates a ref *named* after the prefix (`store.rs:735-752`).
- `busy_timeout` of 5 s with `BEGIN IMMEDIATE` per write (`store.rs:93`) will surface `SQLITE_BUSY` under the "20+ agents" target.
- `refs … ON DELETE CASCADE` (`store.rs:152`) would silently delete refs if delta GC is ever added.
- A conflict resolved in one sibling but still present in the LCA-inherited other sibling is resurrected by the union at `algebra.rs:58-65`.

**N17. False conflicts in common cases.** CONFIRMED (e8) and LEAD-2.
- Two agents adding different `#[test]` fns to `mod tests` conflict, because `use super::*;` makes `members_complete = false` (`ts_lift.rs:407-411`), which forces a whole-mod `ReplaceDecl`. Python classes with a docstring behave the same way.
- Disjoint-line edits inside one function conflict (LEAD-2, review/30 §2; not re-derived here).

### Low

- A malformed `vepo.toml` is silently ignored (`config.rs:102-110`), which also drops `readonly_paths`, so write-guard settings vanish without warning.
- `expand_template` stops at the first unknown `{{…}}`, leaving later `{{N + slot}}` unexpanded (`config.rs:171-187`).
- `RemoveImport` on a drifted base is a silent no-op (`ts_lift.rs:1051`).
- Tier-2 hunks are projected *after* Tier-1 on the mutated text, while their keys are base line numbers (`lift/src/lib.rs:219-222`). This is consistent today only because anchors are content-based.
- In vepo-git, the temp index file leaks on error paths (`vepo-git/src/lib.rs:203`). An exported touched path inside a submodule gitlink is untested.
- `HashId::short` slices bytes and would panic on a non-ASCII id from a corrupted row (`types.rs:69`).

## Assessment: diff3 fallback for same-key `ReplaceDecl` (re LEAD-2)

The coordinator asked how hard this would be and whether it breaks commutativity. **It is feasible and moderate: about 200–300 LoC plus tests. It keeps commutativity and associativity if it is built as an N-way, base-relative hunk check rather than a pairwise fold.**

- **Missing input.** `ReplaceDecl` stores only a 12-hex `base_hash` (`types.rs:135-139`), and `compose` is pure with no base access. Add `#[serde(default, skip_serializing_if = "Option::is_none")] base_text: Option<String>` to `ReplaceDecl`. Old ops without it keep today's conflict behaviour, and ids only change for newly lifted ops. In LCA mode the merge base must be the LCA op's `text`, not the git base.
- **Algorithm.** In the `by_key` loop (`algebra.rs:649-678`), when every distinct op is a `ReplaceDecl` with the same `base_hash`:
  1. Lift each side's `text` against `base_text` into hunks with the existing `hunk_lift::lift_hunks`.
  2. Run the existing `hunks_overlap` check across all sides at once.
  3. If nothing overlaps, `project_hunks` all hunks onto `base_text` and emit one `ReplaceDecl{base_hash, text: merged}`. Otherwise emit the conflict as today.

  This reuses existing code paths.
- **Algebraic properties.** The decision depends on the *set* of (side, hunk) pairs relative to one base, and projection applies non-overlapping edits by byte offset. The output therefore does not depend on input order (commutative), and nesting gives the same result as flat as long as intermediate results also carry `base_text` (associative). A pairwise `merge3(merge3(a,b),c)` fold would *not* be safe for adjacent hunks. Identical edits from two sides must be deduplicated first; the existing `oa == ob` skip at `algebra.rs:533` covers this.
- **Prerequisites.**
  - Fix N11 first: adjacency must count as overlap, matching git, or the fallback inherits the silent `if`/body mixing.
  - Fix N1 first: otherwise `base_text` may not be what projection actually sees.
  - Treat member keys (`C::m`) the same way.

  Textual merges inside a function can still be semantically wrong, exactly as with git. Gate the fallback behind verify, or label it in conflict and compose output.

## Code-quality metrics (in-scope crates)

| Metric | Value |
|---|---|
| LoC (src, incl. inline tests) | 6,223 total. Largest files: `ts_lift.rs` 1,235, `vepo-direct/lib.rs` 1,051, `store.rs` 963, `algebra.rs` 714 |
| Largest functions | `compose_deltas_with_lca` **631 lines** (`algebra.rs:55-685`). `lift_source` 300 (`ts_lift.rs:647-946`). `project_source` 276 (`:949-1224`). `extract_file` 145. `extract_container_members` 166 |
| Duplication | `VepoStore::init`/`open` are near-identical (`store.rs:69-126`). There are 5 copies of BEGIN/COMMIT/ROLLBACK boilerplate and 3 copies of the `OpLogEntry` row mapper. `read_file` and `read_file_with_repo` duplicate rename handling (`vepo-direct:471-606`). Member vs top-level branches in `lift_source`/`project_source` are copy-pasted |
| `unsafe` | 0 |
| Production `.unwrap()` / `.expect()` | 5 / 2. All are guarded (e.g. `pending_comments.last().unwrap()` after `first()`) or on infallible serde |
| Silent error swallowing | Many `Option`-returning helpers drop the reason (`?` on `.ok()`). Callers see only `ProjectionFailed(path)` with no cause. Examples: `config.rs:105`, `json_lift.rs:73` (`unwrap_or_default()` would turn a serialization error into an empty value) |
| clippy (`--workspace --all-targets`) | **0 warnings** |
| Unit tests in scope | 15 (core 5, lift 7, direct 2, git 1). **Zero** tests live in `algebra.rs`, `store.rs`, `json_lift.rs`, `toml_lift.rs`, `hunk_lift.rs` or `ipynb_lift.rs`. No property, permutation or round-trip tests. The perf "gates" in `vepo-core/src/lib.rs:200-365` print timings and assert only correctness (except a DB-size bound) |
| Test quality | Assertions are mostly `contains()` on projected text. None compare full output bytes, so every N1 failure mode passes. The TOML test only checks `contains("rayon")`, which is how N2 slipped through |
| `cargo test --workspace` | Run 1: **47 passed, 0 failed**, 66.8 s wall (cold debug build incl. compile). Run 2: 12.4 s, **1 failed**. `e2e` `phase3a_streaming_apply_try_and_cross_slot_dep_identity_acceptance` (`crates/vepo-cli/tests/e2e.rs:2857`: "feat in slot-1 failed to load v2 from keyed dep cache", got 1.0.0). Four more e2e reruns: F, P, F, F. **Flaky: 4 of 6 runs failed** (outside this scope's crates, but it blocks CI) |
| Dependencies | Lockfile has 256 packages. Duplicate majors: `hashbrown` ×3, `winnow` ×2, `syn` 2/3, `gix-validate` ×2. `tree-sitter` 0.25 with grammars 0.23 works but sits at the edge of ABI compatibility. `cargo-audit`/`cargo-deny` are not installed, so no advisory scan was done |

## Strengths

- **Fail-closed projection.** `base_hash` checks on `ReplaceDecl`, `RemoveDecl` and `ReplaceDoc`, `base_value_json` on `SetKey`/`DeleteKey`, a Tier-3 `PutBlob` drift guard, and byte-range overlap rejection in both `project_source` and `project_hunks`. Many would-be corruptions surface as errors instead.
- **LCA-aware 3-way compose and ancestry fast-forward** work well: diamonds, nested forks, and revert-vs-modify relative to the ancestor (e2).
- **Clean small-scale hygiene.** Strict path validation (`types.rs:24-57`) is applied on write *and* read. Every store mutation runs in its own transaction with an op-log entry. There is no `unsafe`, no clippy warnings, and good use of `thiserror`.
- **Git export plumbing.** It writes via a temp `GIT_INDEX_FILE` and never touches the user's index or worktree. It does a CAS `update-ref` against the old value, and writes blobs raw (byte-exact; CRLF safe).
- **Incremental checkpointed op storage** (`store.rs:627-715`) is a sensible fix for the O(N²) history growth measured in research/06.
- JS/TS **per-specifier import merging** and **member-level class/impl lifting** are useful ideas. They need the round-trip gate (N1) and container/member overlap keys (N12) to be safe.

## Recommended order

1. Gate every structural lift with `project(base, ops) == edited` (N1, N2, N14 formatting, N9 mode). Add a corpus round-trip property test.
2. Carry conflicts through `rebase` (N3). Make add-ops require absence and give `DeleteFile` a base hash (N4).
3. Fix the remaining data-loss paths: rename chains (N7), symlink/mode ops (N8, N9), append export 3-way (N6), `split --into` exclusivity in one transaction (table).
4. Close the compose blind spots: container/member overlap (N12), import grouping (N5), hunk adjacency (N11), canonical conflict ids and blocking inherited conflicts (N13). Then consider the diff3 fallback above.
5. Harden the CAS: unique temp file, fsync, hash on read (N15). Split `compose_deltas_with_lca` into per-tier passes, each with unit and permutation tests.
