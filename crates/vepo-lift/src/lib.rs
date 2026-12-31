pub mod cst_merge;
mod erb_lift;
pub mod hunk_lift;
pub mod ipynb_lift;
pub mod json_lift;
pub mod toml_lift;
pub mod ts_lift;
pub mod vue_lift;
pub mod yaml_lift;

use hunk_lift::AnchorPolicy;
use thiserror::Error;
use ts_lift::LangKind;
use vepo_core::{CasError, CasStore, DeltaOp, HashId, OpKind, OpTier};

#[derive(Debug, Error)]
pub enum LiftError {
    #[error("CAS error: {0}")]
    Cas(#[from] CasError),
    #[error("failed to project ops onto base for {0}")]
    ProjectionFailed(String),
}

/// Automatically lift a raw file edit `(base, edited)` into the highest valid tier of `DeltaOp`s:
/// - Tier 1: Tree-sitter declaration ops (TS/JS, Rust, Python, Go, Ruby, Swift; Vue `<script>`; ERB)
///   or structured key ops (JSON, YAML, TOML, Jupyter notebook cells)
/// - Tier 2: line hunks, when no Tier-1 lift round-trips byte-exactly
/// - Tier 3: Content-addressed `PutBlob` / `DeleteFile` fallback (never crashes on broken syntax or binary files)
pub fn lift_file(
    path: &str,
    base: Option<&[u8]>,
    edited: Option<&[u8]>,
    executable: bool,
    cas: &CasStore,
) -> Result<Vec<DeltaOp>, LiftError> {
    lift_file_with_mode(path, base, edited, executable, executable, cas)
}

/// Lift a file change while explicitly comparing `base_executable` vs `executable`
/// so pure `chmod +x` or edit+chmod changes are never lost.
pub fn lift_file_with_mode(
    path: &str,
    base: Option<&[u8]>,
    edited: Option<&[u8]>,
    base_executable: bool,
    executable: bool,
    cas: &CasStore,
) -> Result<Vec<DeltaOp>, LiftError> {
    match (base, edited) {
        (None, None) => Ok(Vec::new()),
        (Some(_), None) => Ok(vec![DeltaOp {
            path: path.to_string(),
            tier: OpTier::Blob,
            key: "file:*".to_string(),
            op: OpKind::DeleteFile,
        }]),
        (None, Some(new_bytes)) => {
            let blob = cas.put(new_bytes)?;
            Ok(vec![DeltaOp {
                path: path.to_string(),
                tier: OpTier::Blob,
                key: "file:*".to_string(),
                op: OpKind::PutBlob {
                    blob,
                    executable,
                    base_hash: None,
                },
            }])
        }
        (Some(base_bytes), Some(edit_bytes)) => {
            if base_bytes == edit_bytes && base_executable == executable {
                return Ok(Vec::new());
            }
            const MAX_DEFAULT_LIFT_BYTES: usize = 1_048_576; // 1 MiB
            const MAX_STRUCTURED_LIFT_BYTES: usize = 32 * 1024 * 1024; // 32 MiB

            let is_large_structured =
                path.ends_with(".yaml") || path.ends_with(".yml") || path.ends_with(".json");
            let max_structured_bytes = if is_large_structured {
                MAX_STRUCTURED_LIFT_BYTES
            } else {
                MAX_DEFAULT_LIFT_BYTES
            };
            let is_binary = edit_bytes[..edit_bytes.len().min(8192)].contains(&0u8);
            let exceeds_default_limit = base_bytes.len() > MAX_DEFAULT_LIFT_BYTES
                || edit_bytes.len() > MAX_DEFAULT_LIFT_BYTES;
            let exceeds_max_limit =
                base_bytes.len() > max_structured_bytes || edit_bytes.len() > max_structured_bytes;
            if base_executable != executable || is_binary || exceeds_max_limit {
                let blob = cas.put(edit_bytes)?;
                let base_hash = Some(HashId::from_bytes(base_bytes).0);
                return Ok(vec![DeltaOp {
                    path: path.to_string(),
                    tier: OpTier::Blob,
                    key: "file:*".to_string(),
                    op: OpKind::PutBlob {
                        blob,
                        executable,
                        base_hash,
                    },
                }]);
            }

            let round_trips_exact = |ops: &[DeltaOp]| -> bool {
                !ops.is_empty()
                    && matches!(
                        project_file(path, Some(base_bytes), executable, ops, cas),
                        Ok(Some((projected, proj_exec)))
                            if projected == edit_bytes && proj_exec == executable
                    )
            };

            if path.ends_with(".erb") {
                if let Some(ops) = erb_lift::lift(path, base_bytes, edit_bytes) {
                    if round_trips_exact(&ops) {
                        return Ok(ops);
                    }
                }
            }

            // Try Tier 1: Vue SFC (.vue) <script> / <script setup> lifter
            if path.ends_with(".vue") {
                if let Some(ops) = vue_lift::lift_vue(path, base_bytes, edit_bytes) {
                    if round_trips_exact(&ops) {
                        return Ok(ops);
                    }
                }
            }

            // Try Tier 1: Jupyter Notebook (.ipynb) cell-ID lifter
            if path.ends_with(".ipynb") {
                if let Some(ops) = ipynb_lift::lift_ipynb(path, base_bytes, edit_bytes) {
                    if round_trips_exact(&ops) {
                        return Ok(ops);
                    }
                }
            }

            // Try Tier 1: YAML structured block lifter (.yml / .yaml)
            if path.ends_with(".yml") || path.ends_with(".yaml") {
                if let Some(ops) = yaml_lift::lift_yaml(path, base_bytes, edit_bytes) {
                    if round_trips_exact(&ops) {
                        return Ok(ops);
                    }
                }
            }

            // Try Tier 1: TOML structured lifter (Cargo.toml, pyproject.toml, etc.)
            if path.ends_with(".toml") {
                if let Some(ops) = toml_lift::lift_toml(path, base_bytes, edit_bytes) {
                    if round_trips_exact(&ops) {
                        return Ok(ops);
                    }
                }
            }

            // Try Tier 1: JSON structured lifter
            if path.ends_with(".json") {
                if let Some(ops) = json_lift::lift_json(path, base_bytes, edit_bytes) {
                    if round_trips_exact(&ops) {
                        return Ok(ops);
                    }
                }
            }

            // Keep the 1 MiB ceiling for tree-sitter CST lifting and Tier-2 line-hunk diffing.
            // If a >1 MiB YAML/JSON file failed structured lifting above, fall straight through
            // to Tier-3 PutBlob rather than running O(N^2) line diffing on a multi-megabyte file.
            if !exceeds_default_limit {
                // Try Tier 1: Tree-sitter CST lifter (single-pass base/edit parse + base-CST reuse)
                let mut allow_tier2 = true;
                if let Some(lang) = LangKind::from_path(path) {
                    let extract_cache = cas.root().parent().map(|d| d.join("extract-cache"));
                    match ts_lift::lift_and_verify_source_cached(
                        lang,
                        path,
                        base_bytes,
                        edit_bytes,
                        extract_cache.as_deref(),
                    ) {
                        ts_lift::SourceLiftOutcome::ExactTier1(ops) => {
                            return Ok(ops);
                        }
                        ts_lift::SourceLiftOutcome::PartialTier1 {
                            ops: t1_ops,
                            mid_bytes,
                        } => {
                            if let Some(t2_ops) =
                                hunk_lift::lift_hunks(path, &mid_bytes, edit_bytes)
                            {
                                if hunk_lift::project_hunks(&mid_bytes, &t2_ops).as_deref()
                                    == Some(edit_bytes)
                                {
                                    let mut combined = t1_ops;
                                    combined.extend(t2_ops);
                                    return Ok(combined);
                                }
                            }
                        }
                        ts_lift::SourceLiftOutcome::ValidSyntaxNoTier1 => {}
                        ts_lift::SourceLiftOutcome::SyntaxError {
                            base_valid,
                            edit_valid,
                        } => {
                            // Only fall back to Tier-3 if the edit introduced a new syntax error.
                            allow_tier2 = edit_valid || !base_valid;
                        }
                    }
                }

                // Try Tier 2: Content-addressed anchored hunks for unsupported languages AND for
                // supported languages with valid syntax (or where `base` already had a tree-sitter
                // parse error such as `typeof import("...")`).
                if allow_tier2 {
                    if let Some(ops) = hunk_lift::lift_hunks(path, base_bytes, edit_bytes) {
                        if round_trips_exact(&ops) {
                            return Ok(ops);
                        }
                    }
                }
            }

            // Graceful Tier-3 fallback (syntax error or binary file) with `base_hash` guard
            let blob = cas.put(edit_bytes)?;
            let base_hash = Some(HashId::from_bytes(base_bytes).0);
            Ok(vec![DeltaOp {
                path: path.to_string(),
                tier: OpTier::Blob,
                key: "file:*".to_string(),
                op: OpKind::PutBlob {
                    blob,
                    executable,
                    base_hash,
                },
            }])
        }
    }
}

/// Reconstruct a file on its recorded base. Retain the original anchor matching
/// semantics so already-published Deltas remain readable. For a changed base
/// use [replay_file] to detect overlapping candidate positions.
/// Returns `Ok(None)` if the file was deleted.
pub fn project_file(
    path: &str,
    base: Option<&[u8]>,
    base_executable: bool,
    ops: &[DeltaOp],
    cas: &CasStore,
) -> Result<Option<(Vec<u8>, bool)>, LiftError> {
    project_with_anchors(
        path,
        base,
        base_executable,
        ops,
        cas,
        AnchorPolicy::Historical,
    )
}

/// Replay edits to an existing regular file during rebase. A change only to
/// the executable bit leaves the recorded text and its anchor positions intact.
pub fn replay_file(
    path: &str,
    original: &[u8],
    upstream: &[u8],
    upstream_executable: bool,
    ops: &[DeltaOp],
    cas: &CasStore,
) -> Result<Option<(Vec<u8>, bool)>, LiftError> {
    let policy = if original == upstream {
        AnchorPolicy::Historical
    } else {
        AnchorPolicy::UniqueStart
    };
    project_with_anchors(path, Some(upstream), upstream_executable, ops, cas, policy)
}

fn project_with_anchors(
    path: &str,
    base: Option<&[u8]>,
    base_executable: bool,
    ops: &[DeltaOp],
    cas: &CasStore,
    policy: AnchorPolicy,
) -> Result<Option<(Vec<u8>, bool)>, LiftError> {
    if ops.is_empty() {
        return Ok(base.map(|b| (b.to_vec(), base_executable)));
    }

    // Check for Tier-3 ops first
    for op in ops {
        match &op.op {
            OpKind::DeleteFile => return Ok(None),
            OpKind::PutSymlink { target } => return Ok(Some((target.as_bytes().to_vec(), false))),
            OpKind::PutBlob {
                blob,
                executable,
                base_hash,
            } => {
                // Guard against silent data loss during `vepo rebase`: if upstream modified
                // the base file since this Tier-3 blob was created, fail closed -> Conflict!
                if let (Some(expected), Some(actual_base)) = (base_hash.as_deref(), base) {
                    if HashId::from_bytes(actual_base).0 != expected {
                        return Err(LiftError::ProjectionFailed(format!(
                            "{path} (base drifted for Tier-3 PutBlob)"
                        )));
                    }
                }
                let bytes = cas.get(blob)?;
                return Ok(Some((bytes, *executable)));
            }
            _ => {}
        }
    }

    let base_bytes = base.ok_or_else(|| LiftError::ProjectionFailed(path.to_string()))?;

    // Tier-1 Jupyter Notebook (.ipynb) cell-ID projection
    if path.ends_with(".ipynb")
        && ops
            .iter()
            .all(|o| matches!(o.op, OpKind::SetKey { .. } | OpKind::DeleteKey { .. }))
    {
        let out = ipynb_lift::project_ipynb(base_bytes, ops)
            .ok_or_else(|| LiftError::ProjectionFailed(path.to_string()))?;
        return Ok(Some((out, base_executable)));
    }

    // Tier-1 YAML projection
    if (path.ends_with(".yml") || path.ends_with(".yaml"))
        && ops
            .iter()
            .all(|o| matches!(o.op, OpKind::SetKey { .. } | OpKind::DeleteKey { .. }))
    {
        let out = yaml_lift::project_yaml(base_bytes, ops)
            .ok_or_else(|| LiftError::ProjectionFailed(path.to_string()))?;
        return Ok(Some((out, base_executable)));
    }

    // Tier-1 TOML projection
    if path.ends_with(".toml")
        && ops
            .iter()
            .all(|o| matches!(o.op, OpKind::SetKey { .. } | OpKind::DeleteKey { .. }))
    {
        let out = toml_lift::project_toml(base_bytes, ops)
            .ok_or_else(|| LiftError::ProjectionFailed(path.to_string()))?;
        return Ok(Some((out, base_executable)));
    }

    // Tier-1 JSON projection
    if path.ends_with(".json")
        && ops
            .iter()
            .all(|o| matches!(o.op, OpKind::SetKey { .. } | OpKind::DeleteKey { .. }))
    {
        let out = json_lift::project_json(base_bytes, ops)
            .ok_or_else(|| LiftError::ProjectionFailed(path.to_string()))?;
        return Ok(Some((out, base_executable)));
    }

    // Support pure Tier-2, pure Tier-1 CST, AND mixed Tier-1 + Tier-2 compositions on the same file
    // (e.g. Agent A edits a Python constant via Tier-2 hunk while Agent B adds a function via Tier-1 CST).
    let tier1_ops: Vec<DeltaOp> = ops
        .iter()
        .filter(|o| o.tier == OpTier::Structural)
        .cloned()
        .collect();
    let tier2_ops: Vec<DeltaOp> = ops
        .iter()
        .filter(|o| matches!(o.op, OpKind::ReplaceAnchor { .. }))
        .cloned()
        .collect();

    if !tier1_ops.is_empty() || !tier2_ops.is_empty() {
        let mut cur = base_bytes.to_vec();
        if !tier1_ops.is_empty() {
            if path.ends_with(".erb") {
                cur = erb_lift::project(&cur, &tier1_ops)
                    .ok_or_else(|| LiftError::ProjectionFailed(path.to_string()))?;
            } else if path.ends_with(".vue") {
                cur = vue_lift::project_vue(&cur, &tier1_ops)
                    .ok_or_else(|| LiftError::ProjectionFailed(path.to_string()))?;
            } else if let Some(lang) = LangKind::from_path(path) {
                // Reuse the cached base extraction (keyed by content) instead of re-parsing.
                let extract_cache = cas.root().parent().map(|d| d.join("extract-cache"));
                cur = ts_lift::project_source_cached(
                    lang,
                    &cur,
                    &tier1_ops,
                    extract_cache.as_deref(),
                )
                .ok_or_else(|| LiftError::ProjectionFailed(path.to_string()))?;
            } else {
                return Err(LiftError::ProjectionFailed(path.to_string()));
            }
        }
        if !tier2_ops.is_empty() {
            cur = hunk_lift::project_with_policy(&cur, &tier2_ops, policy)
                .ok_or_else(|| LiftError::ProjectionFailed(path.to_string()))?;
        }
        return Ok(Some((cur, base_executable)));
    }

    Err(LiftError::ProjectionFailed(path.to_string()))
}

#[cfg(test)]
mod tests {
    use super::*;
    use tempfile::TempDir;
    use vepo_core::{compose_deltas, BaseRef, Delta, Provenance};

    fn make_delta(ops: Vec<DeltaOp>, author: &str) -> Delta {
        Delta::new(
            vec![],
            BaseRef {
                repo_root: "/tmp/r".into(),
                git_oid: "abc".into(),
            },
            ops,
            vec![],
            Provenance::new(author, "test"),
        )
    }

    #[test]
    fn ts_doc_and_body_commute_on_same_symbol() {
        let dir = TempDir::new().unwrap();
        let cas = CasStore::open(dir.path()).unwrap();

        let base = br#"import { foo } from "./foo.js";

export function mergeBounds(a: number, b: number): number {
  return a + b;
}
"#;
        // Agent A adds JSDoc right above mergeBounds + adds import alpha
        let edit_a = br#"import { foo } from "./foo.js";
import { alpha } from "./alpha.js";

/** Merges two bounds cleanly. */
export function mergeBounds(a: number, b: number): number {
  return a + b;
}
"#;
        // Agent B edits mergeBounds body + adds helperB at EOF
        let edit_b = br#"import { foo } from "./foo.js";

export function mergeBounds(a: number, b: number): number {
  return a * b;
}

export function helperB(): number {
  return 42;
}
"#;

        let ops_a = lift_file("src/b.ts", Some(base), Some(edit_a), false, &cas).unwrap();
        let ops_b = lift_file("src/b.ts", Some(base), Some(edit_b), false, &cas).unwrap();

        let da = make_delta(ops_a, "agent-a");
        let db = make_delta(ops_b, "agent-b");

        let composed = compose_deltas(&[&da, &db]);
        assert!(
            composed.is_clean(),
            "expected #doc and #body to commute cleanly, got {:?}",
            composed.conflicts
        );

        let (projected, _) = project_file("src/b.ts", Some(base), false, &composed.ops, &cas)
            .unwrap()
            .unwrap();
        let out = String::from_utf8(projected).unwrap();
        assert!(out.contains("/** Merges two bounds cleanly. */"));
        assert!(out.contains("return a * b;"));
        assert!(out.contains("import { alpha }"));
        assert!(out.contains("export function helperB()"));
    }

    #[test]
    fn json_package_scripts_commute_and_dotted_keys_preserve_order() {
        let dir = TempDir::new().unwrap();
        let cas = CasStore::open(dir.path()).unwrap();

        let base = br#"{
  "z_first": 1,
  "name": "app",
  "dependencies": {
    "react": "^19"
  },
  "scripts": {
    "test": "vitest"
  }
}
"#;
        let edit_a = br#"{
  "z_first": 1,
  "name": "app",
  "dependencies": {
    "react": "^19",
    "lodash.merge": "^4.6.2"
  },
  "scripts": {
    "test": "vitest",
    "lint": "eslint ."
  }
}
"#;
        let edit_b = br#"{
  "z_first": 1,
  "name": "app",
  "dependencies": {
    "react": "^19"
  },
  "scripts": {
    "test": "vitest",
    "build": "tsc"
  }
}
"#;

        let da = make_delta(
            lift_file("package.json", Some(base), Some(edit_a), false, &cas).unwrap(),
            "a",
        );
        let db = make_delta(
            lift_file("package.json", Some(base), Some(edit_b), false, &cas).unwrap(),
            "b",
        );

        let composed = compose_deltas(&[&da, &db]);
        assert!(composed.is_clean());
        let (proj, _) = project_file("package.json", Some(base), false, &composed.ops, &cas)
            .unwrap()
            .unwrap();
        let out_str = String::from_utf8(proj.clone()).unwrap();
        let v: serde_json::Value = serde_json::from_slice(&proj).unwrap();
        assert_eq!(v["scripts"]["lint"], "eslint .");
        assert_eq!(v["scripts"]["build"], "tsc");
        assert_eq!(v["scripts"]["test"], "vitest");
        // Bug #3 regression: dotted key MUST NOT split into {"lodash": {"merge": ...}}!
        assert_eq!(v["dependencies"]["lodash.merge"], "^4.6.2");
        assert!(v["dependencies"].get("lodash").is_none());
        // Bug #3 regression: preserve_order keeps z_first before name!
        assert!(out_str.find("z_first").unwrap() < out_str.find("\"name\"").unwrap());
    }

    #[test]
    fn broken_syntax_falls_back_gracefully_to_tier3() {
        let dir = TempDir::new().unwrap();
        let cas = CasStore::open(dir.path()).unwrap();

        let base = b"export function ok() { return 1; }\n";
        let broken = b"export function ok() { return 1;\n"; // missing brace!

        let ops = lift_file("src/wip.ts", Some(base), Some(broken), false, &cas).unwrap();
        assert_eq!(ops.len(), 1);
        assert_eq!(ops[0].tier, OpTier::Blob);
        let (proj, _) = project_file("src/wip.ts", Some(base), false, &ops, &cas)
            .unwrap()
            .unwrap();
        assert_eq!(proj, broken);
    }

    #[test]
    fn rust_and_python_parallel_decls_commute_and_preserve_executable_bit() {
        let dir = TempDir::new().unwrap();
        let cas = CasStore::open(dir.path()).unwrap();

        let rs_base = b"pub fn one() -> i32 { 1 }\n";
        let rs_a = b"pub fn one() -> i32 { 1 }\npub fn two() -> i32 { 2 }\n";
        let rs_b = b"pub fn one() -> i32 { 1 }\npub fn three() -> i32 { 3 }\n";

        let da = make_delta(
            lift_file("lib.rs", Some(rs_base), Some(rs_a), false, &cas).unwrap(),
            "a",
        );
        let db = make_delta(
            lift_file("lib.rs", Some(rs_base), Some(rs_b), false, &cas).unwrap(),
            "b",
        );
        let comp = compose_deltas(&[&da, &db]);
        assert!(comp.is_clean());
        let (proj, exec) = project_file("lib.rs", Some(rs_base), false, &comp.ops, &cas)
            .unwrap()
            .unwrap();
        assert!(!exec);
        let s = String::from_utf8(proj).unwrap();
        assert!(s.contains("fn two()") && s.contains("fn three()"));

        // Bug #5 regression: executable Python script preserves executable=true after Tier-1 edit!
        let py_base = b"#!/usr/bin/env python3\ndef one():\n    return 1\n";
        let py_a =
            b"#!/usr/bin/env python3\ndef one():\n    return 1\n\ndef two():\n    return 2\n";
        let py_b =
            b"#!/usr/bin/env python3\ndef one():\n    return 1\n\ndef three():\n    return 3\n";
        let pa = make_delta(
            lift_file("app.py", Some(py_base), Some(py_a), true, &cas).unwrap(),
            "a",
        );
        let pb = make_delta(
            lift_file("app.py", Some(py_base), Some(py_b), true, &cas).unwrap(),
            "b",
        );
        let pcomp = compose_deltas(&[&pa, &pb]);
        assert!(pcomp.is_clean());
        let (pproj, py_exec) = project_file("app.py", Some(py_base), true, &pcomp.ops, &cas)
            .unwrap()
            .unwrap();
        assert!(py_exec, "executable bit MUST be preserved on Tier-1 edits!");
        let ps = String::from_utf8(pproj).unwrap();
        assert!(ps.contains("def two()") && ps.contains("def three()"));
    }

    #[test]
    fn go_parallel_decls_drifted_base_and_base_hash_guard() {
        let dir = TempDir::new().unwrap();
        let cas = CasStore::open(dir.path()).unwrap();

        let go_base = b"package main\n\nfunc Alpha() int {\n\treturn 1\n}\n";
        let go_a = b"package main\n\nfunc Alpha() int {\n\treturn 1\n}\n\nfunc Beta() int {\n\treturn 2\n}\n";
        let go_b = b"package main\n\nfunc Alpha() int {\n\treturn 10\n}\n";

        let da = make_delta(
            lift_file("main.go", Some(go_base), Some(go_a), false, &cas).unwrap(),
            "a",
        );
        let db = make_delta(
            lift_file("main.go", Some(go_base), Some(go_b), false, &cas).unwrap(),
            "b",
        );
        let comp = compose_deltas(&[&da, &db]);
        assert!(comp.is_clean());

        // Safe drift: another function Gamma() added above Alpha(), Alpha() itself unchanged -> succeeds!
        let safe_drift = b"package main\n\n// Drifted header\nfunc Gamma() int {\n\treturn 0\n}\n\nfunc Alpha() int {\n\treturn 1\n}\n";
        let (proj, _) = project_file("main.go", Some(safe_drift), false, &comp.ops, &cas)
            .unwrap()
            .unwrap();
        let s = String::from_utf8(proj).unwrap();
        assert!(s.contains("func Gamma()") && s.contains("return 10") && s.contains("func Beta()"));

        // Bug #7 regression: unsafe drift where `main` ALSO modified Alpha() -> MUST FAIL CLOSED!
        let unsafe_drift = b"package main\n\nfunc Alpha() int {\n\treturn 999\n}\n";
        assert!(
            project_file("main.go", Some(unsafe_drift), false, &comp.ops, &cas).is_err(),
            "stale ReplaceDecl MUST NOT silently overwrite newer base changes to Alpha()"
        );
    }

    #[test]
    fn remove_decl_vs_doc_edit_conflicts_instead_of_corrupting() {
        let dir = TempDir::new().unwrap();
        let cas = CasStore::open(dir.path()).unwrap();

        let base = b"/** Old doc */\nexport function foo() { return 1; }\nexport function bar() { return 2; }\n";
        let del_foo = b"export function bar() { return 2; }\n";
        let doc_foo = b"/** Updated doc */\nexport function foo() { return 1; }\nexport function bar() { return 2; }\n";

        let da = make_delta(
            lift_file("f.ts", Some(base), Some(del_foo), false, &cas).unwrap(),
            "a",
        );
        let db = make_delta(
            lift_file("f.ts", Some(base), Some(doc_foo), false, &cas).unwrap(),
            "b",
        );

        // Bug #2 regression: RemoveDecl(foo) + ReplaceDoc(foo) MUST report a Conflict!
        let comp = compose_deltas(&[&da, &db]);
        assert!(!comp.is_clean(), "RemoveDecl vs ReplaceDoc must conflict!");
        assert_eq!(comp.conflicts.len(), 1);
        assert_eq!(comp.conflicts[0].key, "decl:foo");
    }

    #[test]
    fn ipynb_cell_id_and_toml_dependencies_commute() {
        let dir = TempDir::new().unwrap();
        let cas = CasStore::open(dir.path()).unwrap();

        // Jupyter notebook: two ML agents edit different cells by ID -> 0 conflicts!
        let nb_base = br#"{
  "nbformat": 4,
  "nbformat_minor": 5,
  "metadata": {},
  "cells": [
    {
      "id": "c1",
      "cell_type": "code",
      "source": [
        "x = 1"
      ]
    },
    {
      "id": "c2",
      "cell_type": "code",
      "source": [
        "y = 2"
      ]
    }
  ]
}
"#;
        let nb_a = br#"{
  "nbformat": 4,
  "nbformat_minor": 5,
  "metadata": {},
  "cells": [
    {
      "id": "c1",
      "cell_type": "code",
      "source": [
        "x = 100"
      ]
    },
    {
      "id": "c2",
      "cell_type": "code",
      "source": [
        "y = 2"
      ]
    }
  ]
}
"#;
        let nb_b = br#"{
  "nbformat": 4,
  "nbformat_minor": 5,
  "metadata": {},
  "cells": [
    {
      "id": "c1",
      "cell_type": "code",
      "source": [
        "x = 1"
      ]
    },
    {
      "id": "c2",
      "cell_type": "code",
      "source": [
        "y = 200"
      ]
    }
  ]
}
"#;

        let da = make_delta(
            lift_file("exp.ipynb", Some(nb_base), Some(nb_a), false, &cas).unwrap(),
            "a",
        );
        let db = make_delta(
            lift_file("exp.ipynb", Some(nb_base), Some(nb_b), false, &cas).unwrap(),
            "b",
        );
        let comp = compose_deltas(&[&da, &db]);
        assert!(comp.is_clean(), "ipynb different cells should commute!");
        let (proj, _) = project_file("exp.ipynb", Some(nb_base), false, &comp.ops, &cas)
            .unwrap()
            .unwrap();
        let s = String::from_utf8(proj).unwrap();
        assert!(s.contains("x = 100") && s.contains("y = 200"));

        // Cargo.toml: two agents add different dependencies -> 0 conflicts!
        let toml_base = b"[package]\nname = \"demo\"\n\n[dependencies]\nserde = \"1\"\n";
        let toml_a =
            b"[package]\nname = \"demo\"\n\n[dependencies]\nserde = \"1\"\nrayon = \"1\"\n";
        let toml_b =
            b"[package]\nname = \"demo\"\n\n[dependencies]\nserde = \"1\"\nblake3 = \"1\"\n";
        let ta = make_delta(
            lift_file("Cargo.toml", Some(toml_base), Some(toml_a), false, &cas).unwrap(),
            "a",
        );
        let tb = make_delta(
            lift_file("Cargo.toml", Some(toml_base), Some(toml_b), false, &cas).unwrap(),
            "b",
        );
        let tcomp = compose_deltas(&[&ta, &tb]);
        assert!(
            tcomp.is_clean(),
            "Cargo.toml different deps should commute!"
        );
        let (tproj, _) = project_file("Cargo.toml", Some(toml_base), false, &tcomp.ops, &cas)
            .unwrap()
            .unwrap();
        let ts = String::from_utf8(tproj).unwrap();
        assert!(ts.contains("rayon") && ts.contains("blake3"));
    }

    #[test]
    fn p0_1_roundtrip_gate_preserves_python_js_order_toml_comments_and_ipynb_order() {
        let dir = TempDir::new().unwrap();
        let cas = CasStore::open(dir.path()).unwrap();

        // 20-N1a: Python helper placed above main() must stay above main() byte-for-byte
        let py_base =
            b"def main():\n    print(\"hi\")\n\nif __name__ == \"__main__\":\n    main()\n";
        let py_edit = b"def greet():\n    return \"hello\"\n\ndef main():\n    print(greet())\n\nif __name__ == \"__main__\":\n    main()\n";
        let py_ops = lift_file("app.py", Some(py_base), Some(py_edit), false, &cas).unwrap();
        let (py_proj, _) = project_file("app.py", Some(py_base), false, &py_ops, &cas)
            .unwrap()
            .unwrap();
        assert_eq!(py_proj, py_edit, "Python lift must round-trip byte-exact!");

        // 20-N1b: JS const added above its first use must not trigger TDZ reorder
        let js_base = b"export const LIMIT = 10;\n";
        let js_edit = b"export const BASE = 5;\nexport const LIMIT = BASE * 2;\n";
        let js_ops = lift_file("cfg.js", Some(js_base), Some(js_edit), false, &cas).unwrap();
        let (js_proj, _) = project_file("cfg.js", Some(js_base), false, &js_ops, &cas)
            .unwrap()
            .unwrap();
        assert_eq!(js_proj, js_edit, "JS lift must round-trip byte-exact!");

        // 20-N2: TOML comments, key order, and RFC3339 datetimes must survive byte-for-byte
        let toml_base = b"# keep comment\n[package]\nname = \"a\"\nversion = \"0.1.0\"\n\n[metadata]\nreleased = 1979-05-27T07:32:00Z\n";
        let toml_edit = b"# keep comment\n[package]\nname = \"a\"\nversion = \"0.2.0\"\n\n[metadata]\nreleased = 1979-05-27T07:32:00Z\n";
        let toml_ops =
            lift_file("Cargo.toml", Some(toml_base), Some(toml_edit), false, &cas).unwrap();
        let (toml_proj, _) = project_file("Cargo.toml", Some(toml_base), false, &toml_ops, &cas)
            .unwrap()
            .unwrap();
        assert_eq!(
            toml_proj, toml_edit,
            "TOML lift must round-trip byte-exact!"
        );

        // 20-N14: ipynb cell inserted between c1 and c2 must preserve exact order and 1-space indent
        let nb_base = b"{\n \"cells\": [\n  {\"id\": \"c1\", \"cell_type\": \"code\", \"source\": [\"x=1\"]},\n  {\"id\": \"c2\", \"cell_type\": \"code\", \"source\": [\"y=2\"]}\n ]\n}\n";
        let nb_edit = b"{\n \"cells\": [\n  {\"id\": \"c1\", \"cell_type\": \"code\", \"source\": [\"x=1\"]},\n  {\"id\": \"c15\", \"cell_type\": \"code\", \"source\": [\"m=15\"]},\n  {\"id\": \"c2\", \"cell_type\": \"code\", \"source\": [\"y=2\"]}\n ]\n}\n";
        let nb_ops = lift_file("nb.ipynb", Some(nb_base), Some(nb_edit), false, &cas).unwrap();
        let (nb_proj, _) = project_file("nb.ipynb", Some(nb_base), false, &nb_ops, &cas)
            .unwrap()
            .unwrap();
        assert_eq!(nb_proj, nb_edit, "ipynb lift must round-trip byte-exact!");
    }

    #[test]
    fn p1_2_same_function_disjoint_diff3_commutativity_associativity_and_adjacent_conflict() {
        let dir = TempDir::new().unwrap();
        let cas = CasStore::open(dir.path()).unwrap();

        let base = b"export function parseURL(input: string) {\n  const a = 1;\n  const b = 2;\n  const c = 3;\n  const d = 4;\n  const e = 5;\n  return a + b + c + d + e;\n}\n";
        let edit_a = b"export function parseURL(input: string) {\n  const a = 10; // p1\n  const b = 2;\n  const c = 3;\n  const d = 4;\n  const e = 5;\n  return a + b + c + d + e;\n}\n";
        let edit_b = b"export function parseURL(input: string) {\n  const a = 1;\n  const b = 2;\n  const c = 3;\n  const d = 4;\n  const e = 50; // p2\n  return a + b + c + d + e;\n}\n";
        let edit_c = b"export function parseURL(input: string) {\n  const a = 1;\n  const b = 2;\n  const c = 30; // p3\n  const d = 4;\n  const e = 5;\n  return a + b + c + d + e;\n}\n";
        let edit_adj = b"export function parseURL(input: string) {\n  const a = 1;\n  const b = 20; // adjacent to a!\n  const c = 3;\n  const d = 4;\n  const e = 5;\n  return a + b + c + d + e;\n}\n";

        let da = make_delta(
            lift_file("src/parse.ts", Some(base), Some(edit_a), false, &cas).unwrap(),
            "a",
        );
        let db = make_delta(
            lift_file("src/parse.ts", Some(base), Some(edit_b), false, &cas).unwrap(),
            "b",
        );
        let dc = make_delta(
            lift_file("src/parse.ts", Some(base), Some(edit_c), false, &cas).unwrap(),
            "c",
        );
        let dadj = make_delta(
            lift_file("src/parse.ts", Some(base), Some(edit_adj), false, &cas).unwrap(),
            "adj",
        );

        // 1. Disjoint edits inside the SAME function merge cleanly & commutatively with exact byte output!
        let ab = compose_deltas(&[&da, &db]);
        let ba = compose_deltas(&[&db, &da]);
        assert!(
            ab.is_clean(),
            "disjoint lines in same function must merge cleanly: {:?}",
            ab.conflicts
        );
        assert!(ba.is_clean());
        let (p_ab, _) = project_file("src/parse.ts", Some(base), false, &ab.ops, &cas)
            .unwrap()
            .unwrap();
        let (p_ba, _) = project_file("src/parse.ts", Some(base), false, &ba.ops, &cas)
            .unwrap()
            .unwrap();
        let expected_ab = b"export function parseURL(input: string) {\n  const a = 10; // p1\n  const b = 2;\n  const c = 3;\n  const d = 4;\n  const e = 50; // p2\n  return a + b + c + d + e;\n}\n";
        assert_eq!(p_ab, expected_ab);
        assert_eq!(
            p_ba, expected_ab,
            "same-function diff3 must be commutative!"
        );

        // 2. 3-way associativity: `(a ⊕ b) ⊕ c == a ⊕ (b ⊕ c)`
        let ab_d = make_delta(ab.ops, "ab");
        let bc = compose_deltas(&[&db, &dc]);
        let bc_d = make_delta(bc.ops, "bc");
        let left = compose_deltas(&[&ab_d, &dc]);
        let right = compose_deltas(&[&da, &bc_d]);
        assert!(left.is_clean() && right.is_clean());
        let (p_left, _) = project_file("src/parse.ts", Some(base), false, &left.ops, &cas)
            .unwrap()
            .unwrap();
        let (p_right, _) = project_file("src/parse.ts", Some(base), false, &right.ops, &cas)
            .unwrap()
            .unwrap();
        assert_eq!(p_left, p_right, "same-function diff3 must be associative!");

        // 3. Adjacent lines inside the same function (`a` and `b`) MUST conflict (matching git merge-file)!
        let adj_res = compose_deltas(&[&da, &dadj]);
        assert!(
            !adj_res.is_clean(),
            "adjacent-line edits inside one function must conflict!"
        );
    }

    #[test]
    fn surgical_tier1_coverage_fixes_roundtrip_exact() {
        let dir = TempDir::new().unwrap();
        let cas = CasStore::open(dir.path()).unwrap();

        // 1. Anchored import insertion (before first, middle, after last) + multi-line specifier preservation
        let imp_base = b"import {\n  alpha,\n  gamma,\n} from './mod.js';\nimport { z } from './z.js';\n\nexport const X = 1;\n";
        let imp_edit = b"import { a0 } from './a0.js';\nimport {\n  alpha,\n  beta,\n  gamma,\n} from './mod.js';\nimport { mid } from './mid.js';\nimport { z } from './z.js';\n\nexport const X = 1;\n";
        let imp_ops = lift_file("src/imp.ts", Some(imp_base), Some(imp_edit), false, &cas).unwrap();
        assert!(imp_ops.iter().all(|o| o.tier == OpTier::Structural));
        let (imp_proj, _) = project_file("src/imp.ts", Some(imp_base), false, &imp_ops, &cas)
            .unwrap()
            .unwrap();
        assert_eq!(imp_proj, imp_edit);

        // 2. Re-exports + Vitest describe/it blocks + hybrid Tier-1 + Tier-2 with file-header comment
        let re_base = b"// Old header\n\nexport { a } from './a.js';\nexport default 1;\n\ndescribe('suite', () => {\n  it('works', () => {});\n});\n";
        let re_edit = b"// New header\n\nexport { a, b } from './a.js';\nexport default 2;\n\ndescribe('suite', () => {\n  it('works great', () => {});\n});\n";
        let re_ops = lift_file(
            "src/suite.test.ts",
            Some(re_base),
            Some(re_edit),
            false,
            &cas,
        )
        .unwrap();
        assert_eq!(re_ops.first().map(|o| o.tier), Some(OpTier::Structural));
        let (re_proj, _) = project_file("src/suite.test.ts", Some(re_base), false, &re_ops, &cas)
            .unwrap()
            .unwrap();
        assert_eq!(re_proj, re_edit);

        // 3. Rescue pre-existing tree-sitter parse error (e.g. `typeof import("...")`) into Tier-2 instead of Tier-3
        let typeof_base =
            b"const mod: typeof import('./foo') = await import('./foo');\nexport const a = 1;\n";
        let typeof_edit =
            b"const mod: typeof import('./foo') = await import('./foo');\nexport const a = 2;\n";
        let typeof_ops = lift_file(
            "src/v.test.ts",
            Some(typeof_base),
            Some(typeof_edit),
            false,
            &cas,
        )
        .unwrap();
        assert_ne!(typeof_ops[0].tier, OpTier::Blob);
        let (typeof_proj, _) =
            project_file("src/v.test.ts", Some(typeof_base), false, &typeof_ops, &cas)
                .unwrap()
                .unwrap();
        assert_eq!(typeof_proj, typeof_edit);

        // 4. Consecutive AddDecl source-order chaining + RemoveDecl blank-line cleanup
        let decl_base = b"export function a() { return 1; }\n\nexport function dropMe() { return 0; }\n\nexport function z() { return 9; }\n";
        let decl_edit = b"export function a() { return 1; }\n\nexport function firstNew() { return 2; }\n\nexport function secondNew() { return 3; }\n\nexport function z() { return 9; }\n";
        let decl_ops = lift_file(
            "src/order.ts",
            Some(decl_base),
            Some(decl_edit),
            false,
            &cas,
        )
        .unwrap();
        assert!(decl_ops.iter().all(|o| o.tier == OpTier::Structural));
        let (decl_proj, _) = project_file("src/order.ts", Some(decl_base), false, &decl_ops, &cas)
            .unwrap()
            .unwrap();
        assert_eq!(decl_proj, decl_edit);

        // 5. Span-preserving JSON key insertion (4-space indent + compact array + middle insertion)
        let json_base = b"{\n    \"alpha\": [1, 2, 3],\n    \"gamma\": \"ok\"\n}\n";
        let json_edit = b"{\n    \"alpha\": [1, 2, 3],\n    \"beta\": \"mid\",\n    \"gamma\": \"updated\"\n}\n";
        let json_ops =
            lift_file("cfg.json", Some(json_base), Some(json_edit), false, &cas).unwrap();
        assert!(json_ops.iter().all(|o| o.tier == OpTier::Structural));
        let (json_proj, _) = project_file("cfg.json", Some(json_base), false, &json_ops, &cas)
            .unwrap()
            .unwrap();
        assert_eq!(json_proj, json_edit);
    }

    #[test]
    fn lift_size_and_binary_guard_short_circuits_to_tier3() {
        let dir = TempDir::new().unwrap();
        let cas = CasStore::open(dir.path()).unwrap();

        // 1. > 1 MiB TypeScript file short-circuits directly to Tier-3 PutBlob
        let base_big = b"export const x = 1;\n".repeat(60_000); // ~1.2 MB
        let mut edit_big = base_big.clone();
        edit_big.extend_from_slice(b"export const y = 2;\n");
        assert!(base_big.len() > 1_048_576);
        let ops = lift_file("src/huge.ts", Some(&base_big), Some(&edit_big), false, &cas).unwrap();
        assert_eq!(ops.len(), 1);
        assert_eq!(ops[0].tier, OpTier::Blob);
        assert!(matches!(ops[0].op, OpKind::PutBlob { .. }));
        let (proj, _) = project_file("src/huge.ts", Some(&base_big), false, &ops, &cas)
            .unwrap()
            .unwrap();
        assert_eq!(proj, edit_big);

        // 2. Binary file with NUL byte in first 8 KiB short-circuits directly to Tier-3 PutBlob
        let base_bin = b"hello world\n";
        let edit_bin = b"hello\x00world\n";
        let bin_ops = lift_file("data.txt", Some(base_bin), Some(edit_bin), false, &cas).unwrap();
        assert_eq!(bin_ops.len(), 1);
        assert_eq!(bin_ops[0].tier, OpTier::Blob);
        let (bin_proj, _) = project_file("data.txt", Some(base_bin), false, &bin_ops, &cas)
            .unwrap()
            .unwrap();
        assert_eq!(bin_proj, edit_bin);
    }

    #[test]
    fn ruby_constants_and_erb_locals_compose_and_reject_drift() {
        let dir = TempDir::new().unwrap();
        let cas = CasStore::open(dir.path()).unwrap();
        for (path, src) in [
            ("x.rb", "class C\n  A = 1\n  B = 2\nend\n"),
            ("x.rb", "A = 1\nB = 2\n"),
            ("x.html.erb", "π<% a = 1 %><% b = 2 %><%= a + b %>"),
        ] {
            let lift = |text: &str| {
                lift_file(
                    path,
                    Some(src.as_bytes()),
                    Some(text.as_bytes()),
                    false,
                    &cas,
                )
                .unwrap()
            };
            let a = src.replace('1', "100");
            let b = src.replace('2', "20");
            let da = make_delta(lift(&a), "a");
            let db = make_delta(lift(&b), "b");
            let both = compose_deltas(&[&da, &db]);
            assert_eq!(both.ops.len(), 2, "{both:?}");
            assert!(both.ops.iter().all(|o| o.tier == OpTier::Structural));
            let project =
                |base: &str| project_file(path, Some(base.as_bytes()), false, &both.ops, &cas);
            assert_eq!(
                project(src).unwrap().unwrap().0,
                a.replace('2', "20").as_bytes()
            );
            assert!(project(&a).is_err());
        }
    }

    #[test]
    fn ambiguous_or_mixed_erb_edits_fall_back_exactly() {
        let dir = TempDir::new().unwrap();
        let cas = CasStore::open(dir.path()).unwrap();
        for src in [
            "<% a = 1 %><% a = 2 %>",
            "<% a = 1 %><% unclosed",
            "<% a = 1 %>1",
            "<%% a = 1 %>",
            "<% if ok %><% a = 1 %><% end %>",
        ] {
            let edited = src.replace('1', "10");
            let ops = lift_file(
                "x.erb",
                Some(src.as_bytes()),
                Some(edited.as_bytes()),
                false,
                &cas,
            )
            .unwrap();
            assert!(ops.iter().all(|op| op.tier != OpTier::Structural));
            assert_eq!(
                project_file("x.erb", Some(src.as_bytes()), false, &ops, &cas)
                    .unwrap()
                    .unwrap()
                    .0,
                edited.as_bytes()
            );
        }
    }

    #[test]
    fn ruby_swift_and_yaml_tier1_lifters_commute() {
        let dir = TempDir::new().unwrap();
        let cas = CasStore::open(dir.path()).unwrap();

        // 1. Ruby: parallel edits to two methods in the same class commute
        let rb_base =
            b"class Billing\n  def subtotal\n    10\n  end\n\n  def tax\n    2\n  end\nend\n";
        let rb_a =
            b"class Billing\n  def subtotal\n    25\n  end\n\n  def tax\n    2\n  end\nend\n";
        let rb_b =
            b"class Billing\n  def subtotal\n    10\n  end\n\n  def tax\n    5\n  end\nend\n";
        let ops_a = lift_file("app/billing.rb", Some(rb_base), Some(rb_a), false, &cas).unwrap();
        let ops_b = lift_file("app/billing.rb", Some(rb_base), Some(rb_b), false, &cas).unwrap();
        assert_eq!(ops_a[0].tier, OpTier::Structural);
        assert_eq!(ops_b[0].tier, OpTier::Structural);
        let mut combined = ops_a;
        combined.extend(ops_b);
        let (rb_merged, _) = project_file("app/billing.rb", Some(rb_base), false, &combined, &cas)
            .unwrap()
            .unwrap();
        let rb_str = String::from_utf8(rb_merged).unwrap();
        assert!(
            rb_str.contains("25") && rb_str.contains("5"),
            "got:\n{rb_str}"
        );

        // 2. Swift: parallel edits to two functions in the same struct/file commute
        let sw_base = b"import Foundation\n\nfunc alpha() -> Int {\n    return 1\n}\n\nfunc beta() -> Int {\n    return 2\n}\n";
        let sw_a = b"import Foundation\n\nfunc alpha() -> Int {\n    return 10\n}\n\nfunc beta() -> Int {\n    return 2\n}\n";
        let sw_b = b"import Foundation\n\nfunc alpha() -> Int {\n    return 1\n}\n\nfunc beta() -> Int {\n    return 20\n}\n";
        let sw_ops_a =
            lift_file("Sources/App.swift", Some(sw_base), Some(sw_a), false, &cas).unwrap();
        let sw_ops_b =
            lift_file("Sources/App.swift", Some(sw_base), Some(sw_b), false, &cas).unwrap();
        assert_eq!(sw_ops_a[0].tier, OpTier::Structural);
        assert_eq!(sw_ops_b[0].tier, OpTier::Structural);
        let mut sw_comb = sw_ops_a;
        sw_comb.extend(sw_ops_b);
        let (sw_merged, _) =
            project_file("Sources/App.swift", Some(sw_base), false, &sw_comb, &cas)
                .unwrap()
                .unwrap();
        let sw_str = String::from_utf8(sw_merged).unwrap();
        assert!(
            sw_str.contains("return 10") && sw_str.contains("return 20"),
            "got:\n{sw_str}"
        );

        // 3. YAML: parallel edits to disjoint top-level sections commute with comments intact
        let yml_base =
            b"# compose config\nservices:\n  web:\n    image: node:20\nvolumes:\n  data: {}\n";
        let yml_a =
            b"# compose config\nservices:\n  web:\n    image: node:22\nvolumes:\n  data: {}\n";
        let yml_b = b"# compose config\nservices:\n  web:\n    image: node:20\nvolumes:\n  data: {}\n  cache: {}\n";
        let yml_ops_a = lift_file(
            "docker-compose.yml",
            Some(yml_base),
            Some(yml_a),
            false,
            &cas,
        )
        .unwrap();
        let yml_ops_b = lift_file(
            "docker-compose.yml",
            Some(yml_base),
            Some(yml_b),
            false,
            &cas,
        )
        .unwrap();
        assert_eq!(yml_ops_a[0].tier, OpTier::Structural);
        assert_eq!(yml_ops_b[0].tier, OpTier::Structural);
        let mut yml_comb = yml_ops_a;
        yml_comb.extend(yml_ops_b);
        let (yml_merged, _) =
            project_file("docker-compose.yml", Some(yml_base), false, &yml_comb, &cas)
                .unwrap()
                .unwrap();
        let yml_str = String::from_utf8(yml_merged).unwrap();
        assert!(
            yml_str.contains("# compose config")
                && yml_str.contains("node:22")
                && yml_str.contains("cache: {}"),
            "got:\n{yml_str}"
        );
    }

    #[test]
    fn large_pnpm_lock_over_1mb_lifts_tier1_and_commutes() {
        let dir = TempDir::new().unwrap();
        let cas = CasStore::open(dir.path()).unwrap();

        let mut base = String::with_capacity(1_500_000);
        base.push_str(
            "lockfileVersion: '9.0'\n\nimporters:\n  .:\n    dependencies:\n      pkg-0000:\n        specifier: ^1.0.0\n        version: 1.0.0\n\npackages:\n\n",
        );
        for i in 0..10_000 {
            base.push_str(&format!(
                "  'pkg-{i:05}@1.0.0':\n    resolution: {{integrity: sha512-aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa{i:05}==}}\n    engines: {{node: '>=18'}}\n\n"
            ));
        }
        assert!(
            base.len() > 1_258_291,
            "expected >1.2 MiB pnpm-lock.yaml, got {} bytes",
            base.len()
        );

        let pkg_a = "  '@acme/alpha@1.0.0':\n    resolution: {integrity: sha512-alpha111111111111111111111111111111111111==}\n    engines: {node: '>=18'}\n\n";
        let pkg_b = "  '@acme/beta@2.0.0':\n    resolution: {integrity: sha512-beta2222222222222222222222222222222222222==}\n    engines: {node: '>=18'}\n\n";

        let anchor_a = "  'pkg-01000@1.0.0':";
        let anchor_b = "  'pkg-06000@1.0.0':";
        let edit_a = base.replacen(anchor_a, &format!("{pkg_a}{anchor_a}"), 1);
        let edit_b = base.replacen(anchor_b, &format!("{pkg_b}{anchor_b}"), 1);
        let expected = edit_a.replacen(anchor_b, &format!("{pkg_b}{anchor_b}"), 1);

        let ops_a = lift_file(
            "pnpm-lock.yaml",
            Some(base.as_bytes()),
            Some(edit_a.as_bytes()),
            false,
            &cas,
        )
        .unwrap();
        let ops_b = lift_file(
            "pnpm-lock.yaml",
            Some(base.as_bytes()),
            Some(edit_b.as_bytes()),
            false,
            &cas,
        )
        .unwrap();

        assert!(!ops_a.is_empty());
        assert!(!ops_b.is_empty());
        assert!(
            ops_a
                .iter()
                .all(|o| o.tier == OpTier::Structural && matches!(o.op, OpKind::SetKey { .. })),
            "expected Tier-1 SetKey ops for ops_a, got: {ops_a:?}"
        );
        assert!(
            ops_b
                .iter()
                .all(|o| o.tier == OpTier::Structural && matches!(o.op, OpKind::SetKey { .. })),
            "expected Tier-1 SetKey ops for ops_b, got: {ops_b:?}"
        );

        let base_ref = BaseRef {
            repo_root: dir.path().display().to_string(),
            git_oid: "0".repeat(40),
        };
        let da = Delta::new(
            vec![],
            base_ref.clone(),
            ops_a,
            vec![],
            Provenance::new("a", "add alpha"),
        );
        let db = Delta::new(
            vec![],
            base_ref,
            ops_b,
            vec![],
            Provenance::new("b", "add beta"),
        );

        let composed = compose_deltas(&[&da, &db]);
        assert!(
            composed.is_clean(),
            "expected 0 conflicts, got: {:?}",
            composed.conflicts
        );
        let (projected, _) = project_file(
            "pnpm-lock.yaml",
            Some(base.as_bytes()),
            false,
            &composed.ops,
            &cas,
        )
        .unwrap()
        .unwrap();
        assert_eq!(projected, expected.as_bytes());
    }

    #[test]
    fn commonjs_adjacent_exports_commute() {
        let dir = TempDir::new().unwrap();
        let cas = CasStore::open(dir.path()).unwrap();

        let base = b"exports.a = () => 1;\nexports.b = () => 2;\nmodule.exports.c = () => 3;\n";
        let edit_a = b"exports.a = () => 10;\nexports.b = () => 2;\nmodule.exports.c = () => 3;\n";
        let edit_b = b"exports.a = () => 1;\nexports.b = () => 20;\nmodule.exports.c = () => 3;\n";
        let edit_c = b"exports.a = () => 1;\nexports.b = () => 2;\nmodule.exports.c = () => 30;\n";

        let da = make_delta(
            lift_file("lib.js", Some(base), Some(edit_a), false, &cas).unwrap(),
            "a",
        );
        let db = make_delta(
            lift_file("lib.js", Some(base), Some(edit_b), false, &cas).unwrap(),
            "b",
        );
        let dc = make_delta(
            lift_file("lib.js", Some(base), Some(edit_c), false, &cas).unwrap(),
            "c",
        );

        let comp = compose_deltas(&[&da, &db, &dc]);
        assert!(
            comp.is_clean(),
            "adjacent CommonJS exports must commute: {:?}",
            comp.conflicts
        );
        let (proj, _) = project_file("lib.js", Some(base), false, &comp.ops, &cas)
            .unwrap()
            .unwrap();
        assert_eq!(
            proj,
            b"exports.a = () => 10;\nexports.b = () => 20;\nmodule.exports.c = () => 30;\n"
        );
    }

    #[test]
    fn rails_nested_module_class_with_dsl_and_private_lifts_tier1_and_commutes() {
        let dir = TempDir::new().unwrap();
        let cas = CasStore::open(dir.path()).unwrap();

        // 1. Realistic Rails model: nested module -> class < ApplicationRecord with DSL calls,
        //    singleton method, `private`, and instance methods.
        let base = b"# frozen_string_literal: true\n\nmodule Billing\n  class Invoice < ApplicationRecord\n    include Auditable\n    has_many :lines\n    validates :amount, presence: true\n\n    def self.build\n      new\n    end\n\n    def total\n      10\n    end\n\n    def tax\n      2\n    end\n\n    private\n\n    def helper\n      1\n    end\n  end\nend\n";

        // Agent A edits `total`, Agent B edits `helper`, Agent C edits `self.build`
        let edit_a = b"# frozen_string_literal: true\n\nmodule Billing\n  class Invoice < ApplicationRecord\n    include Auditable\n    has_many :lines\n    validates :amount, presence: true\n\n    def self.build\n      new\n    end\n\n    def total\n      25\n    end\n\n    def tax\n      2\n    end\n\n    private\n\n    def helper\n      1\n    end\n  end\nend\n";
        let edit_b = b"# frozen_string_literal: true\n\nmodule Billing\n  class Invoice < ApplicationRecord\n    include Auditable\n    has_many :lines\n    validates :amount, presence: true\n\n    def self.build\n      new\n    end\n\n    def total\n      10\n    end\n\n    def tax\n      2\n    end\n\n    private\n\n    def helper\n      99\n    end\n  end\nend\n";
        let edit_c = b"# frozen_string_literal: true\n\nmodule Billing\n  class Invoice < ApplicationRecord\n    include Auditable\n    has_many :lines\n    validates :amount, presence: true\n\n    def self.build\n      new(status: :draft)\n    end\n\n    def total\n      10\n    end\n\n    def tax\n      2\n    end\n\n    private\n\n    def helper\n      1\n    end\n  end\nend\n";
        let expected_abc = b"# frozen_string_literal: true\n\nmodule Billing\n  class Invoice < ApplicationRecord\n    include Auditable\n    has_many :lines\n    validates :amount, presence: true\n\n    def self.build\n      new(status: :draft)\n    end\n\n    def total\n      25\n    end\n\n    def tax\n      2\n    end\n\n    private\n\n    def helper\n      99\n    end\n  end\nend\n";

        let ops_a = lift_file(
            "app/models/billing/invoice.rb",
            Some(base),
            Some(edit_a),
            false,
            &cas,
        )
        .unwrap();
        let ops_b = lift_file(
            "app/models/billing/invoice.rb",
            Some(base),
            Some(edit_b),
            false,
            &cas,
        )
        .unwrap();
        let ops_c = lift_file(
            "app/models/billing/invoice.rb",
            Some(base),
            Some(edit_c),
            false,
            &cas,
        )
        .unwrap();

        assert_eq!(ops_a.len(), 1);
        assert_eq!(ops_a[0].tier, OpTier::Structural);
        assert_eq!(ops_a[0].key, "decl:Billing::Invoice::total#body");

        assert_eq!(ops_b.len(), 1);
        assert_eq!(ops_b[0].tier, OpTier::Structural);
        assert_eq!(ops_b[0].key, "decl:Billing::Invoice::helper#body");

        assert_eq!(ops_c.len(), 1);
        assert_eq!(ops_c[0].tier, OpTier::Structural);
        assert_eq!(ops_c[0].key, "decl:Billing::Invoice::self.build#body");

        let da = make_delta(ops_a.clone(), "agent-a");
        let db = make_delta(ops_b, "agent-b");
        let dc = make_delta(ops_c, "agent-c");
        let comp = compose_deltas(&[&da, &db, &dc]);
        assert!(
            comp.is_clean(),
            "expected 0 conflicts, got: {:?}",
            comp.conflicts
        );

        let (proj, _) = project_file(
            "app/models/billing/invoice.rb",
            Some(base),
            false,
            &comp.ops,
            &cas,
        )
        .unwrap()
        .unwrap();
        assert_eq!(proj, expected_abc);

        // 2. Agent A edits `total` while Agent D adds a new public method `discount` before `private`
        //    and Agent E adds a new private method `format_cents` after `helper`.
        let edit_d = b"# frozen_string_literal: true\n\nmodule Billing\n  class Invoice < ApplicationRecord\n    include Auditable\n    has_many :lines\n    validates :amount, presence: true\n\n    def self.build\n      new\n    end\n\n    def total\n      10\n    end\n\n    def tax\n      2\n    end\n\n    def discount\n      3\n    end\n\n    private\n\n    def helper\n      1\n    end\n  end\nend\n";
        let edit_e = b"# frozen_string_literal: true\n\nmodule Billing\n  class Invoice < ApplicationRecord\n    include Auditable\n    has_many :lines\n    validates :amount, presence: true\n\n    def self.build\n      new\n    end\n\n    def total\n      10\n    end\n\n    def tax\n      2\n    end\n\n    private\n\n    def helper\n      1\n    end\n\n    def format_cents\n      \"$0\"\n    end\n  end\nend\n";
        let expected_ade = b"# frozen_string_literal: true\n\nmodule Billing\n  class Invoice < ApplicationRecord\n    include Auditable\n    has_many :lines\n    validates :amount, presence: true\n\n    def self.build\n      new\n    end\n\n    def total\n      25\n    end\n\n    def tax\n      2\n    end\n\n    def discount\n      3\n    end\n\n    private\n\n    def helper\n      1\n    end\n\n    def format_cents\n      \"$0\"\n    end\n  end\nend\n";

        let ops_d = lift_file(
            "app/models/billing/invoice.rb",
            Some(base),
            Some(edit_d),
            false,
            &cas,
        )
        .unwrap();
        let ops_e = lift_file(
            "app/models/billing/invoice.rb",
            Some(base),
            Some(edit_e),
            false,
            &cas,
        )
        .unwrap();

        assert_eq!(ops_d.len(), 1);
        assert_eq!(ops_d[0].tier, OpTier::Structural);
        assert_eq!(ops_d[0].key, "decl:Billing::Invoice::discount#body");

        assert_eq!(ops_e.len(), 1);
        assert_eq!(ops_e[0].tier, OpTier::Structural);
        assert_eq!(ops_e[0].key, "decl:Billing::Invoice::format_cents#body");

        let dd = make_delta(ops_d, "agent-d");
        let de = make_delta(ops_e, "agent-e");
        let comp_ade = compose_deltas(&[&da, &dd, &de]);
        assert!(
            comp_ade.is_clean(),
            "expected 0 conflicts, got: {:?}",
            comp_ade.conflicts
        );

        let (proj_ade, _) = project_file(
            "app/models/billing/invoice.rb",
            Some(base),
            false,
            &comp_ade.ops,
            &cas,
        )
        .unwrap()
        .unwrap();
        assert_eq!(proj_ade, expected_ade);

        // 3. Compact Rails namespace syntax (`class Api::V1::InvoicesController < ApplicationController`)
        let compact_base = b"class Api::V1::InvoicesController < ApplicationController\n  before_action :authenticate!\n\n  def index\n    render json: []\n  end\n\n  def show\n    render json: {}\n  end\nend\n";
        let compact_a = b"class Api::V1::InvoicesController < ApplicationController\n  before_action :authenticate!\n\n  def index\n    render json: Invoice.all\n  end\n\n  def show\n    render json: {}\n  end\nend\n";
        let compact_b = b"class Api::V1::InvoicesController < ApplicationController\n  before_action :authenticate!\n\n  def index\n    render json: []\n  end\n\n  def show\n    render json: Invoice.find(params[:id])\n  end\nend\n";
        let compact_expected = b"class Api::V1::InvoicesController < ApplicationController\n  before_action :authenticate!\n\n  def index\n    render json: Invoice.all\n  end\n\n  def show\n    render json: Invoice.find(params[:id])\n  end\nend\n";

        let c_ops_a = lift_file(
            "app/controllers/api/v1/invoices_controller.rb",
            Some(compact_base),
            Some(compact_a),
            false,
            &cas,
        )
        .unwrap();
        let c_ops_b = lift_file(
            "app/controllers/api/v1/invoices_controller.rb",
            Some(compact_base),
            Some(compact_b),
            false,
            &cas,
        )
        .unwrap();
        assert!(c_ops_a.iter().all(|o| o.tier == OpTier::Structural));
        assert!(c_ops_b.iter().all(|o| o.tier == OpTier::Structural));
        assert_eq!(
            c_ops_a[0].key,
            "decl:Api::V1::InvoicesController::index#body"
        );
        assert_eq!(
            c_ops_b[0].key,
            "decl:Api::V1::InvoicesController::show#body"
        );

        let cda = make_delta(c_ops_a, "c-a");
        let cdb = make_delta(c_ops_b, "c-b");
        let c_comp = compose_deltas(&[&cda, &cdb]);
        assert!(
            c_comp.is_clean(),
            "expected 0 conflicts, got: {:?}",
            c_comp.conflicts
        );
        let (c_proj, _) = project_file(
            "app/controllers/api/v1/invoices_controller.rb",
            Some(compact_base),
            false,
            &c_comp.ops,
            &cas,
        )
        .unwrap()
        .unwrap();
        assert_eq!(c_proj, compact_expected);
    }
}
