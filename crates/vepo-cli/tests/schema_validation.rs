//! Validates live CLI `--json` and MCP structured JSON outputs directly against
//! `schemas/v1/interface.schema.json`.

use serde_json::{json, Value};
use std::fs;
use std::io::Write;
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};
use tempfile::TempDir;

mod common;

fn schema_root() -> Value {
    let path = Path::new(env!("CARGO_MANIFEST_DIR")).join("../../schemas/v1/interface.schema.json");
    let raw = fs::read_to_string(&path).unwrap_or_else(|e| panic!("read {}: {e}", path.display()));
    serde_json::from_str(&raw).expect("parse interface.schema.json")
}

/// Recursive JSON Schema 2020-12 validator covering the constructs used by
/// `schemas/v1/interface.schema.json` (`type`, `const`, `enum`, `required`, `properties`, `items`, `$ref`).
fn validate_against(
    root: &Value,
    schema: &Value,
    instance: &Value,
    path: &str,
) -> Result<(), String> {
    if let Some(ref_str) = schema.get("$ref").and_then(Value::as_str) {
        let def_name = ref_str
            .strip_prefix("#/$defs/")
            .ok_or_else(|| format!("{path}: unsupported $ref {ref_str}"))?;
        let target = root["$defs"]
            .get(def_name)
            .ok_or_else(|| format!("{path}: missing $def {def_name}"))?;
        return validate_against(root, target, instance, path);
    }

    if let Some(expected) = schema.get("const") {
        if instance != expected {
            return Err(format!("{path}: expected const {expected}, got {instance}"));
        }
    }

    if let Some(allowed) = schema.get("enum").and_then(Value::as_array) {
        if !allowed.iter().any(|v| v == instance) {
            return Err(format!("{path}: value {instance} not in enum {allowed:?}"));
        }
    }

    if let Some(ty) = schema.get("type") {
        let types: Vec<&str> = match ty {
            Value::String(s) => vec![s.as_str()],
            Value::Array(arr) => arr.iter().filter_map(Value::as_str).collect(),
            _ => vec![],
        };
        if !types.is_empty() && !types.iter().any(|t| matches_type(t, instance)) {
            return Err(format!("{path}: expected type {types:?}, got {instance}"));
        }
    }

    if let Value::Object(map) = instance {
        if let Some(req) = schema.get("required").and_then(Value::as_array) {
            for k in req.iter().filter_map(Value::as_str) {
                if !map.contains_key(k) {
                    return Err(format!(
                        "{path}: missing required property `{k}` in {instance}"
                    ));
                }
            }
        }
        if let Some(props) = schema.get("properties").and_then(Value::as_object) {
            for (k, prop_schema) in props {
                if let Some(v) = map.get(k) {
                    validate_against(root, prop_schema, v, &format!("{path}.{k}"))?;
                }
            }
        }
    }

    if let Value::Array(items_val) = instance {
        if let Some(item_schema) = schema.get("items") {
            for (idx, item) in items_val.iter().enumerate() {
                validate_against(root, item_schema, item, &format!("{path}[{idx}]"))?;
            }
        }
    }

    Ok(())
}

fn matches_type(ty: &str, v: &Value) -> bool {
    match ty {
        "object" => v.is_object(),
        "array" => v.is_array(),
        "string" => v.is_string(),
        "boolean" => v.is_boolean(),
        "null" => v.is_null(),
        "integer" => v.as_i64().is_some() || v.as_u64().is_some(),
        "number" => v.is_number(),
        _ => true,
    }
}

fn git(dir: &Path, args: &[&str]) {
    let out = Command::new("git")
        .current_dir(dir)
        .args(args)
        .output()
        .expect("git");
    assert!(
        out.status.success(),
        "git {:?} failed: {}",
        args,
        String::from_utf8_lossy(&out.stderr)
    );
}

fn setup_repo() -> (TempDir, TempDir) {
    let _ = common::ensure_isolated_data_dir();
    let repo = TempDir::new().unwrap();
    let pool = TempDir::new().unwrap();
    git(repo.path(), &["init", "-q", "-b", "main"]);
    git(repo.path(), &["config", "user.email", "test@vepo.local"]);
    git(repo.path(), &["config", "user.name", "Test"]);
    fs::create_dir_all(repo.path().join("src")).unwrap();
    fs::write(
        repo.path().join("src/lib.rs"),
        "pub fn alpha() -> i32 { 42 }\npub fn beta() -> i32 { 7 }\n",
    )
    .unwrap();
    git(repo.path(), &["add", "."]);
    git(repo.path(), &["commit", "-qm", "init"]);
    (repo, pool)
}

fn vepo(repo: &Path, pool: &Path, args: &[&str], stdin: Option<&str>) -> (i32, String, String) {
    let mut cmd = Command::new(env!("CARGO_BIN_EXE_vepo"));
    cmd.current_dir(repo)
        .args(args)
        .env("VEPO_SKELETON_DIR", pool)
        .env("VEPO_EVENTS", "off")
        .stdout(Stdio::piped())
        .stderr(Stdio::piped());
    if stdin.is_some() {
        cmd.stdin(Stdio::piped());
    }
    let mut child = cmd.spawn().expect("spawn vepo");
    if let Some(input) = stdin {
        child
            .stdin
            .take()
            .unwrap()
            .write_all(input.as_bytes())
            .unwrap();
    }
    let out = child.wait_with_output().unwrap();
    (
        out.status.code().unwrap_or(-1),
        String::from_utf8_lossy(&out.stdout).into_owned(),
        String::from_utf8_lossy(&out.stderr).into_owned(),
    )
}

#[test]
fn cli_and_mcp_json_outputs_conform_to_v1_interface_schema() {
    let schema = schema_root();
    let (repo, pool) = setup_repo();
    let p = repo.path();
    let pool_p: PathBuf = pool.path().to_path_buf();

    assert_eq!(vepo(p, &pool_p, &["init"], None).0, 0);
    assert_eq!(vepo(p, &pool_p, &["new", "feat"], None).0, 0);

    // 1. GrepResult: CLI `vepo grep --json` (both regular and `--def`)
    for args in [
        &["grep", "feat", "alpha", "--json"][..],
        &["grep", "feat", "alpha", "--def", "--json"][..],
    ] {
        let (rc, out, err) = vepo(p, &pool_p, args, None);
        assert_eq!(rc, 0, "stderr: {err}");
        let val: Value = serde_json::from_str(&out).unwrap_or_else(|e| panic!("{e}: {out}"));
        validate_against(&schema, &schema["$defs"]["GrepResult"], &val, "cli.grep")
            .expect("CLI grep --json must match GrepResult schema");
        assert_eq!(val["complete"], true);
        assert!(!val["matches"].as_array().unwrap().is_empty());
    }

    // 2. GrepResult + consolidated <=20-tool catalog via MCP
    let mcp_in = format!(
        "{}\n{}\n{}\n{}\n",
        json!({"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}),
        json!({"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"vepo_grep","arguments":{"delta":"feat","pattern":"alpha"}}}),
        json!({"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"vepo_grep","arguments":{"delta":"feat","pattern":"alpha","ignore_case":true}}}),
        json!({"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"vepo_delta","arguments":{"action":"list"}}}),
    );
    let (rc, out, err) = vepo(p, &pool_p, &["mcp"], Some(&mcp_in));
    assert_eq!(rc, 0, "stderr: {err}");
    let replies: Vec<Value> = out
        .lines()
        .map(|l| serde_json::from_str(l).unwrap())
        .collect();
    assert_eq!(replies.len(), 4);
    let tools = replies[0]["result"]["tools"].as_array().unwrap();
    assert!(
        tools.len() < 20,
        "expected <20 MCP tools, got {}",
        tools.len()
    );
    assert!(replies[0]["result"].get("nextCursor").is_none());
    for idx in [1usize, 2usize] {
        let sc = &replies[idx]["result"]["structuredContent"];
        validate_against(&schema, &schema["$defs"]["GrepResult"], sc, "mcp.vepo_grep")
            .expect("MCP vepo_grep must match GrepResult schema");
    }
    assert!(replies[3]["result"]["structuredContent"]["deltas"]
        .as_array()
        .unwrap()
        .iter()
        .any(|d| d["name"] == "feat"));

    // 3. VerdictRecord: CLI `vepo verify --json`
    let (rc, out, err) = vepo(
        p,
        &pool_p,
        &["verify", "feat", "--json", "--", "true"],
        None,
    );
    assert_eq!(rc, 0, "stderr: {err}");
    let verdict: Value = serde_json::from_str(&out).unwrap_or_else(|e| panic!("{e}: {out}"));
    validate_against(
        &schema,
        &schema["$defs"]["VerdictRecord"],
        &verdict,
        "cli.verify",
    )
    .expect("CLI verify --json must match VerdictRecord schema");

    // 4. WorkspaceInfo: CLI `vepo workspace list --json` after `vepo switch`
    let (rc, _, err) = vepo(p, &pool_p, &["switch", "feat"], None);
    assert_eq!(rc, 0, "stderr: {err}");
    let (rc, out, err) = vepo(p, &pool_p, &["workspace", "list", "--json"], None);
    assert_eq!(rc, 0, "stderr: {err}");
    let list: Value = serde_json::from_str(&out).unwrap_or_else(|e| panic!("{e}: {out}"));
    let arr = list.as_array().expect("workspace list JSON array");
    assert!(!arr.is_empty());
    for (i, item) in arr.iter().enumerate() {
        validate_against(
            &schema,
            &schema["$defs"]["WorkspaceInfo"],
            item,
            &format!("cli.workspace_list[{i}]"),
        )
        .expect("CLI workspace list --json must match WorkspaceInfo schema");
    }

    // 5. ErrorEnvelope: vepo_core::ErrorEnvelope conforms to schema across codes
    let env =
        vepo_core::ErrorEnvelope::new(vepo_core::ErrorCode::StaleRead, "stale expected_delta_id");
    let env_val = serde_json::to_value(&env).unwrap();
    validate_against(
        &schema,
        &schema["$defs"]["ErrorEnvelope"],
        &env_val,
        "core.ErrorEnvelope",
    )
    .expect("ErrorEnvelope must match ErrorEnvelope schema");
}
