pub mod json_lift;
pub mod ts_lift;

use thiserror::Error;
use ts_lift::LangKind;
use vepo_core::{CasError, CasStore, DeltaOp, OpKind, OpTier};

#[derive(Debug, Error)]
pub enum LiftError {
    #[error("CAS error: {0}")]
    Cas(#[from] CasError),
    #[error("failed to project ops onto base for {0}")]
    ProjectionFailed(String),
}

/// Automatically lift a raw file edit `(base, edited)` into the highest valid tier of `DeltaOp`s:
/// - Tier 1: Tree-sitter CST ops (TS/JS/Rust/Python/Go) or JSON dotted key-path ops
/// - Tier 3: Content-addressed `PutBlob` / `DeleteFile` fallback (never crashes on broken syntax or binary files)
pub fn lift_file(
    path: &str,
    base: Option<&[u8]>,
    edited: Option<&[u8]>,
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
                op: OpKind::PutBlob { blob, executable },
            }])
        }
        (Some(base_bytes), Some(edit_bytes)) => {
            if base_bytes == edit_bytes {
                return Ok(Vec::new());
            }

            // Try Tier 1: JSON structured lifter
            if path.ends_with(".json") {
                if let Some(ops) = json_lift::lift_json(path, base_bytes, edit_bytes) {
                    if !ops.is_empty() {
                        return Ok(ops);
                    }
                }
            }

            // Try Tier 1: Tree-sitter CST lifter
            if let Some(lang) = LangKind::from_path(path) {
                if let Some(ops) = ts_lift::lift_source(lang, path, base_bytes, edit_bytes) {
                    if !ops.is_empty() {
                        return Ok(ops);
                    }
                }
            }

            // Graceful Tier-3 fallback (syntax error, binary, or unclassifiable top-level edit)
            let blob = cas.put(edit_bytes)?;
            Ok(vec![DeltaOp {
                path: path.to_string(),
                tier: OpTier::Blob,
                key: "file:*".to_string(),
                op: OpKind::PutBlob { blob, executable },
            }])
        }
    }
}

/// Project a list of `DeltaOp`s for a single `path` onto `base` bytes.
/// Returns `Ok(None)` if the file was deleted.
pub fn project_file(
    path: &str,
    base: Option<&[u8]>,
    ops: &[DeltaOp],
    cas: &CasStore,
) -> Result<Option<(Vec<u8>, bool)>, LiftError> {
    if ops.is_empty() {
        return Ok(base.map(|b| (b.to_vec(), false)));
    }

    // Check for Tier-3 ops first
    for op in ops {
        match &op.op {
            OpKind::DeleteFile => return Ok(None),
            OpKind::PutBlob { blob, executable } => {
                let bytes = cas.get(blob)?;
                return Ok(Some((bytes, *executable)));
            }
            _ => {}
        }
    }

    let base_bytes = base.ok_or_else(|| LiftError::ProjectionFailed(path.to_string()))?;

    // Tier-1 JSON projection
    if path.ends_with(".json")
        && ops
            .iter()
            .all(|o| matches!(o.op, OpKind::SetKey { .. } | OpKind::DeleteKey { .. }))
    {
        let out = json_lift::project_json(base_bytes, ops)
            .ok_or_else(|| LiftError::ProjectionFailed(path.to_string()))?;
        return Ok(Some((out, false)));
    }

    // Tier-1 Tree-sitter CST projection
    if let Some(lang) = LangKind::from_path(path) {
        let out = ts_lift::project_source(lang, base_bytes, ops)
            .ok_or_else(|| LiftError::ProjectionFailed(path.to_string()))?;
        return Ok(Some((out, false)));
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

        let (projected, _) = project_file("src/b.ts", Some(base), &composed.ops, &cas)
            .unwrap()
            .unwrap();
        let out = String::from_utf8(projected).unwrap();
        assert!(out.contains("/** Merges two bounds cleanly. */"));
        assert!(out.contains("return a * b;"));
        assert!(out.contains("import { alpha }"));
        assert!(out.contains("export function helperB()"));
    }

    #[test]
    fn json_package_scripts_commute() {
        let dir = TempDir::new().unwrap();
        let cas = CasStore::open(dir.path()).unwrap();

        let base = br#"{"name": "app", "scripts": {"test": "vitest"}}"#;
        let edit_a = br#"{"name": "app", "scripts": {"test": "vitest", "lint": "eslint ."}}"#;
        let edit_b = br#"{"name": "app", "scripts": {"test": "vitest", "build": "tsc"}}"#;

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
        let (proj, _) = project_file("package.json", Some(base), &composed.ops, &cas)
            .unwrap()
            .unwrap();
        let v: serde_json::Value = serde_json::from_slice(&proj).unwrap();
        assert_eq!(v["scripts"]["lint"], "eslint .");
        assert_eq!(v["scripts"]["build"], "tsc");
        assert_eq!(v["scripts"]["test"], "vitest");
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
        let (proj, _) = project_file("src/wip.ts", Some(base), &ops, &cas)
            .unwrap()
            .unwrap();
        assert_eq!(proj, broken);
    }

    #[test]
    fn rust_and_python_parallel_decls_commute() {
        let dir = TempDir::new().unwrap();
        let cas = CasStore::open(dir.path()).unwrap();

        let rs_base = b"pub fn one() -> i32 { 1 }\n";
        let rs_a = b"pub fn one() -> i32 { 1 }\npub fn two() -> i32 { 2 }\n";
        let rs_b = b"pub fn one() -> i32 { 1 }\npub fn three() -> i32 { 3 }\n";

        let da = make_delta(lift_file("lib.rs", Some(rs_base), Some(rs_a), false, &cas).unwrap(), "a");
        let db = make_delta(lift_file("lib.rs", Some(rs_base), Some(rs_b), false, &cas).unwrap(), "b");
        let comp = compose_deltas(&[&da, &db]);
        assert!(comp.is_clean());
        let (proj, _) = project_file("lib.rs", Some(rs_base), &comp.ops, &cas).unwrap().unwrap();
        let s = String::from_utf8(proj).unwrap();
        assert!(s.contains("fn two()") && s.contains("fn three()"));

        let py_base = b"def one():\n    return 1\n";
        let py_a = b"def one():\n    return 1\n\ndef two():\n    return 2\n";
        let py_b = b"def one():\n    return 1\n\ndef three():\n    return 3\n";
        let pa = make_delta(lift_file("app.py", Some(py_base), Some(py_a), false, &cas).unwrap(), "a");
        let pb = make_delta(lift_file("app.py", Some(py_base), Some(py_b), false, &cas).unwrap(), "b");
        let pcomp = compose_deltas(&[&pa, &pb]);
        assert!(pcomp.is_clean());
        let (pproj, _) = project_file("app.py", Some(py_base), &pcomp.ops, &cas).unwrap().unwrap();
        let ps = String::from_utf8(pproj).unwrap();
        assert!(ps.contains("def two()") && ps.contains("def three()"));
    }

    #[test]
    fn go_parallel_decls_and_drifted_base_reproject_cleanly() {
        let dir = TempDir::new().unwrap();
        let cas = CasStore::open(dir.path()).unwrap();

        let go_base = b"package main\n\nfunc Alpha() int {\n\treturn 1\n}\n";
        let go_a = b"package main\n\nfunc Alpha() int {\n\treturn 1\n}\n\nfunc Beta() int {\n\treturn 2\n}\n";
        let go_b = b"package main\n\nfunc Alpha() int {\n\treturn 10\n}\n";

        let da = make_delta(lift_file("main.go", Some(go_base), Some(go_a), false, &cas).unwrap(), "a");
        let db = make_delta(lift_file("main.go", Some(go_base), Some(go_b), false, &cas).unwrap(), "b");
        let comp = compose_deltas(&[&da, &db]);
        assert!(comp.is_clean());

        // Now simulate `main` drifting: another commit added a comment + new func Gamma() above Alpha()!
        let drifted_base = b"package main\n\n// Drifted header\nfunc Gamma() int {\n\treturn 0\n}\n\nfunc Alpha() int {\n\treturn 1\n}\n";
        let (proj, _) = project_file("main.go", Some(drifted_base), &comp.ops, &cas)
            .unwrap()
            .unwrap();
        let s = String::from_utf8(proj).unwrap();
        assert!(s.contains("func Gamma()"), "drifted base preserved");
        assert!(s.contains("return 10"), "Agent B edit re-projected onto drifted base");
        assert!(s.contains("func Beta()"), "Agent A decl preserved");
    }
}
