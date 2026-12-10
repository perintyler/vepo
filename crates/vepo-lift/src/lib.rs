pub mod hunk_lift;
pub mod ipynb_lift;
pub mod json_lift;
pub mod toml_lift;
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

            // Try Tier 1: Jupyter Notebook (.ipynb) cell-ID lifter
            if path.ends_with(".ipynb") {
                if let Some(ops) = ipynb_lift::lift_ipynb(path, base_bytes, edit_bytes) {
                    if !ops.is_empty() {
                        return Ok(ops);
                    }
                }
            }

            // Try Tier 1: TOML structured lifter (Cargo.toml, pyproject.toml, etc.)
            if path.ends_with(".toml") {
                if let Some(ops) = toml_lift::lift_toml(path, base_bytes, edit_bytes) {
                    if !ops.is_empty() {
                        return Ok(ops);
                    }
                }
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

            // Try Tier 2: Content-addressed anchored hunks (Markdown, TOML, YAML, SQL, CSS, shell, etc.)
            if LangKind::from_path(path).is_none() {
                if let Some(ops) = hunk_lift::lift_hunks(path, base_bytes, edit_bytes) {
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

/// Project a list of `DeltaOp`s for a single `path` onto `base` bytes (preserving `base_executable` for Tier-1 ops).
/// Returns `Ok(None)` if the file was deleted.
pub fn project_file(
    path: &str,
    base: Option<&[u8]>,
    base_executable: bool,
    ops: &[DeltaOp],
    cas: &CasStore,
) -> Result<Option<(Vec<u8>, bool)>, LiftError> {
    if ops.is_empty() {
        return Ok(base.map(|b| (b.to_vec(), base_executable)));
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

    // Tier-2 Anchored hunk projection (Markdown, TOML, YAML, SQL, CSS, etc.)
    if ops
        .iter()
        .all(|o| matches!(o.op, OpKind::ReplaceAnchor { .. }))
    {
        let out = hunk_lift::project_hunks(base_bytes, ops)
            .ok_or_else(|| LiftError::ProjectionFailed(path.to_string()))?;
        return Ok(Some((out, base_executable)));
    }

    // Tier-1 Tree-sitter CST projection
    if let Some(lang) = LangKind::from_path(path) {
        let out = ts_lift::project_source(lang, base_bytes, ops)
            .ok_or_else(|| LiftError::ProjectionFailed(path.to_string()))?;
        return Ok(Some((out, base_executable)));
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

        let base = br#"{"z_first": 1, "name": "app", "dependencies": {"react": "^19"}, "scripts": {"test": "vitest"}}"#;
        let edit_a = br#"{"z_first": 1, "name": "app", "dependencies": {"react": "^19", "lodash.merge": "^4.6.2"}, "scripts": {"test": "vitest", "lint": "eslint ."}}"#;
        let edit_b = br#"{"z_first": 1, "name": "app", "dependencies": {"react": "^19"}, "scripts": {"test": "vitest", "build": "tsc"}}"#;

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
        let nb_base = br#"{"nbformat":4,"nbformat_minor":5,"metadata":{},"cells":[{"id":"c1","cell_type":"code","source":["x = 1"]},{"id":"c2","cell_type":"code","source":["y = 2"]}]}"#;
        let nb_a = br#"{"nbformat":4,"nbformat_minor":5,"metadata":{},"cells":[{"id":"c1","cell_type":"code","source":["x = 100"]},{"id":"c2","cell_type":"code","source":["y = 2"]}]}"#;
        let nb_b = br#"{"nbformat":4,"nbformat_minor":5,"metadata":{},"cells":[{"id":"c1","cell_type":"code","source":["x = 1"]},{"id":"c2","cell_type":"code","source":["y = 200"]}]}"#;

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
}
