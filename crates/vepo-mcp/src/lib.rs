use serde::{Deserialize, Serialize};
use serde_json::{json, Value};
use std::collections::BTreeMap;
use std::io::{self, BufRead, Write};
use std::path::Path;
use vepo_core::{BaseRef, Provenance, VepoStore};
use vepo_direct::VirtualView;
use vepo_git::{current_head, export_to_branch, resolve_commit};
use vepo_project::{
    run_in_virtual_checkout, LinuxOverlayProjector, MacWarmSkeletonProjector, MountOpts, Projector,
};

#[derive(Debug, Deserialize)]
struct JsonRpcReq {
    #[allow(dead_code)]
    jsonrpc: Option<String>,
    id: Option<Value>,
    method: String,
    #[serde(default)]
    params: Value,
}

#[derive(Debug, Serialize)]
struct JsonRpcResp {
    jsonrpc: &'static str,
    id: Value,
    #[serde(skip_serializing_if = "Option::is_none")]
    result: Option<Value>,
    #[serde(skip_serializing_if = "Option::is_none")]
    error: Option<Value>,
}

pub fn serve_stdio(repo_root: &Path) -> io::Result<()> {
    let stdin = io::stdin();
    let mut stdout = io::stdout();
    let store = VepoStore::open(repo_root)
        .or_else(|_| VepoStore::init(repo_root))
        .map_err(|e| io::Error::other(e.to_string()))?;
    let mut cached_view: Option<CachedView<'_>> = None;

    for line in stdin.lock().lines() {
        let line = line?;
        if line.trim().is_empty() {
            continue;
        }
        let req: JsonRpcReq = match serde_json::from_str(&line) {
            Ok(r) => r,
            Err(e) => {
                let err = JsonRpcResp {
                    jsonrpc: "2.0",
                    id: Value::Null,
                    result: None,
                    error: Some(json!({ "code": -32700, "message": format!("Parse error: {e}") })),
                };
                writeln!(stdout, "{}", serde_json::to_string(&err).unwrap())?;
                stdout.flush()?;
                continue;
            }
        };

        // Notifications (no id) require no response
        let Some(id) = req.id else {
            continue;
        };

        let resp = match req.method.as_str() {
            "initialize" => JsonRpcResp {
                jsonrpc: "2.0",
                id,
                result: Some(json!({
                    "protocolVersion": "2024-11-05",
                    "capabilities": { "tools": {} },
                    "serverInfo": { "name": "vepo", "version": env!("CARGO_PKG_VERSION") }
                })),
                error: None,
            },
            "tools/list" => JsonRpcResp {
                jsonrpc: "2.0",
                id,
                result: Some(json!({ "tools": tool_definitions() })),
                error: None,
            },
            "tools/call" => {
                let name = req.params["name"].as_str().unwrap_or("");
                let args = &req.params["arguments"];
                match dispatch_tool(repo_root, &store, &mut cached_view, name, args) {
                    Ok(val) => JsonRpcResp {
                        jsonrpc: "2.0",
                        id,
                        result: Some(json!({
                            "content": [{ "type": "text", "text": serde_json::to_string_pretty(&val).unwrap_or_default() }]
                        })),
                        error: None,
                    },
                    Err(msg) => JsonRpcResp {
                        jsonrpc: "2.0",
                        id,
                        result: Some(json!({
                            "isError": true,
                            "content": [{ "type": "text", "text": msg }]
                        })),
                        error: None,
                    },
                }
            }
            other => JsonRpcResp {
                jsonrpc: "2.0",
                id,
                result: None,
                error: Some(
                    json!({ "code": -32601, "message": format!("Unknown method: {other}") }),
                ),
            },
        };

        writeln!(stdout, "{}", serde_json::to_string(&resp).unwrap())?;
        stdout.flush()?;
    }

    Ok(())
}

fn tool_definitions() -> Value {
    json!([
        {
            "name": "vepo_delta_create",
            "description": "Create a new named Delta anchored at HEAD or an explicit Git ref/SHA (or fork an existing Delta).",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "name": { "type": "string" },
                    "from": { "type": "string", "description": "Optional existing delta ref/ID to fork" },
                    "base": { "type": "string", "description": "Optional Git ref/SHA (e.g. origin/master) to anchor the new Delta at" }
                },
                "required": ["name"]
            }
        },
        {
            "name": "vepo_delta_list",
            "description": "List all named Deltas in this repository.",
            "inputSchema": { "type": "object", "properties": {} }
        },
        {
            "name": "vepo_read",
            "description": "Zero-checkout read of a file in Base ⊕ Delta.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "delta": { "type": "string" },
                    "path": { "type": "string" }
                },
                "required": ["delta", "path"]
            }
        },
        {
            "name": "vepo_grep",
            "description": "Zero-checkout parallel regex grep across Base ⊕ Delta.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "delta": { "type": "string" },
                    "pattern": { "type": "string" },
                    "max_matches": { "type": "integer" }
                },
                "required": ["delta", "pattern"]
            }
        },
        {
            "name": "vepo_symbols",
            "description": "Zero-checkout Tree-sitter symbol outline for a file in Base ⊕ Delta.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "delta": { "type": "string" },
                    "path": { "type": "string" }
                },
                "required": ["delta", "path"]
            }
        },
        {
            "name": "vepo_edit",
            "description": "Zero-checkout file edit on a Delta (automatically lifted into commutative Tier-1 semantic ops).",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "delta": { "type": "string" },
                    "path": { "type": "string" },
                    "content": { "type": "string" },
                    "message": { "type": "string" }
                },
                "required": ["delta", "path", "content"]
            }
        },
        {
            "name": "vepo_compose",
            "description": "Algebraically compose multiple Deltas, returning merged ops and first-class Conflicts.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "deltas": { "type": "array", "items": { "type": "string" } },
                    "as_ref": { "type": "string" }
                },
                "required": ["deltas"]
            }
        },
        {
            "name": "vepo_run",
            "description": "Run a command inside an isolated ephemeral Virtual Checkout of a Delta with Split-Plane Write-Back.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "delta": { "type": "string" },
                    "command": { "type": "array", "items": { "type": "string" } },
                    "readonly_paths": { "type": "array", "items": { "type": "string" } },
                    "capture": { "type": "boolean" }
                },
                "required": ["delta", "command"]
            }
        },
        {
            "name": "vepo_export",
            "description": "Export a Delta to a real Git branch without touching the working tree.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "delta": { "type": "string" },
                    "branch": { "type": "string" },
                    "message": { "type": "string" }
                },
                "required": ["delta", "branch"]
            }
        }
    ])
}

fn dispatch_tool<'a>(
    repo_root: &Path,
    store: &'a VepoStore,
    cached_view: &mut Option<CachedView<'a>>,
    name: &str,
    args: &Value,
) -> Result<Value, String> {
    match name {
        "vepo_delta_create" => {
            let dname = args["name"].as_str().ok_or("missing `name`")?;
            let force = args["force"].as_bool().unwrap_or(false);
            if !force
                && store
                    .get_ref_id(dname)
                    .map_err(|e| e.to_string())?
                    .is_some()
            {
                return Err(format!(
                    "delta ref `{dname}` already exists; pass `force: true` to replace it"
                ));
            }
            if let Some(from) = args["from"].as_str() {
                let d = store.fork(from, dname).map_err(|e| e.to_string())?;
                return Ok(json!({ "name": dname, "delta_id": d.id.0 }));
            }
            let base_oid = match args["base"].as_str() {
                Some(rev) => resolve_commit(repo_root, rev).map_err(|e| e.to_string())?,
                None => current_head(repo_root).map_err(|e| e.to_string())?,
            };
            let d = store
                .create_delta(
                    Some(dname),
                    vec![],
                    BaseRef {
                        repo_root: repo_root.display().to_string(),
                        git_oid: base_oid,
                    },
                    vec![],
                    Provenance::new("mcp", format!("create {dname}")),
                )
                .map_err(|e| e.to_string())?;
            Ok(json!({ "name": dname, "delta_id": d.id.0 }))
        }
        "vepo_delta_list" => {
            let refs = store.list_refs().map_err(|e| e.to_string())?;
            let mut summary_cache: std::collections::HashMap<String, (usize, usize)> =
                std::collections::HashMap::new();
            let items: Vec<Value> = refs
                .into_iter()
                .filter_map(|(n, id)| {
                    let (ops, conf) = if let Some(&cached) = summary_cache.get(&id.0) {
                        cached
                    } else {
                        let d = store.get_delta(&id).ok()?;
                        let entry = (d.ops.len(), d.conflicts.len());
                        summary_cache.insert(id.0.clone(), entry);
                        entry
                    };
                    Some(json!({
                        "name": n,
                        "delta_id": id.0,
                        "ops": ops,
                        "conflicts": conf
                    }))
                })
                .collect();
            Ok(json!({ "deltas": items }))
        }
        "vepo_read" => {
            let dref = args["delta"].as_str().ok_or("missing `delta`")?;
            let path = args["path"].as_str().ok_or("missing `path`")?;
            let view = get_or_load_view(repo_root, store, cached_view, dref)?;
            match view.read_file(path).map_err(|e| e.to_string())? {
                Some((bytes, _)) => Ok(json!({
                    "path": path,
                    "exists": true,
                    "content": String::from_utf8_lossy(&bytes)
                })),
                None => Ok(json!({ "path": path, "exists": false })),
            }
        }
        "vepo_grep" => {
            let dref = args["delta"].as_str().ok_or("missing `delta`")?;
            let pat = args["pattern"].as_str().ok_or("missing `pattern`")?;
            let max = args["max_matches"].as_u64().unwrap_or(100) as usize;
            let view = get_or_load_view(repo_root, store, cached_view, dref)?;
            let matches = view.grep(pat, max).map_err(|e| e.to_string())?;
            Ok(json!({ "matches": matches }))
        }
        "vepo_symbols" => {
            let dref = args["delta"].as_str().ok_or("missing `delta`")?;
            let path = args["path"].as_str().ok_or("missing `path`")?;
            let view = get_or_load_view(repo_root, store, cached_view, dref)?;
            let syms = view.symbols(path).map_err(|e| e.to_string())?;
            Ok(json!({ "symbols": syms }))
        }
        "vepo_edit" => {
            let dref = args["delta"].as_str().ok_or("missing `delta`")?;
            let path = args["path"].as_str().ok_or("missing `path`")?;
            let content = args["content"].as_str().ok_or("missing `content`")?;
            let msg = args["message"].as_str().unwrap_or("mcp edit");
            let d = store.resolve(dref).map_err(|e| e.to_string())?;
            let next = VirtualView::edit_file(
                store,
                repo_root,
                &d,
                Some(dref),
                path,
                Some(content.as_bytes()),
                None,
                "mcp",
                msg,
            )
            .map_err(|e| e.to_string())?;
            Ok(json!({
                "delta_id": next.id.0,
                "ops_count": next.ops.len(),
                "ops_for_path": next.ops.iter().filter(|o| o.path == path).collect::<Vec<_>>()
            }))
        }
        "vepo_compose" => {
            let arr = args["deltas"].as_array().ok_or("missing `deltas`")?;
            let refs: Vec<&str> = arr.iter().filter_map(|v| v.as_str()).collect();
            let as_ref = args["as_ref"].as_str();
            let composed = store
                .compose(&refs, as_ref, "mcp")
                .map_err(|e| e.to_string())?;
            Ok(json!({
                "delta_id": composed.id.0,
                "clean": !composed.has_conflicts(),
                "ops_count": composed.ops.len(),
                "conflicts": composed.conflicts
            }))
        }
        "vepo_run" => {
            let dref = args["delta"].as_str().ok_or("missing `delta`")?;
            let cmd_arr = args["command"].as_array().ok_or("missing `command`")?;
            let cmd: Vec<String> = cmd_arr
                .iter()
                .filter_map(|v| v.as_str().map(str::to_string))
                .collect();
            if cmd.is_empty() {
                return Err("`command` cannot be empty".into());
            }
            let capture = args["capture"].as_bool().unwrap_or(true);
            let readonly_paths: Vec<String> = args["readonly_paths"]
                .as_array()
                .map(|a| {
                    a.iter()
                        .filter_map(|v| v.as_str().map(str::to_string))
                        .collect()
                })
                .unwrap_or_default();

            let d = store.resolve(dref).map_err(|e| e.to_string())?;
            let opts = MountOpts {
                readonly_paths,
                ..Default::default()
            };

            let projector: Box<dyn Projector> = if cfg!(target_os = "linux") {
                Box::new(LinuxOverlayProjector::new(repo_root, false, false))
            } else {
                Box::new(MacWarmSkeletonProjector::new(repo_root, &d.base.git_oid))
            };

            let outcome = run_in_virtual_checkout(
                projector.as_ref(),
                store,
                repo_root,
                &d,
                Some(dref),
                &cmd[0],
                &cmd[1..],
                &BTreeMap::new(),
                &opts,
                capture,
            )
            .map_err(|e| e.to_string())?;

            serde_json::to_value(&outcome).map_err(|e| e.to_string())
        }
        "vepo_export" => {
            let dref = args["delta"].as_str().ok_or("missing `delta`")?;
            let branch = args["branch"].as_str().ok_or("missing `branch`")?;
            let msg = args["message"].as_str().unwrap_or("Export from vepo");
            let force = args["force"].as_bool().unwrap_or(false);
            let d = store.resolve(dref).map_err(|e| e.to_string())?;
            if d.has_conflicts() {
                return Err(format!(
                    "cannot export delta `{dref}` with {} unresolved conflict(s)",
                    d.conflicts.len()
                ));
            }
            let view = VirtualView::for_delta(repo_root, &d, store.cas());
            let oid = export_to_branch(repo_root, &view, &d.base.git_oid, branch, msg, force)
                .map_err(|e| e.to_string())?;
            Ok(json!({ "branch": branch, "commit_oid": oid }))
        }
        other => Err(format!("Unknown tool: {other}")),
    }
}

struct CachedView<'a> {
    delta_id: String,
    view: VirtualView<'a>,
}

fn get_or_load_view<'a, 'b>(
    repo_root: &Path,
    store: &'a VepoStore,
    cache: &'b mut Option<CachedView<'a>>,
    dref: &str,
) -> Result<&'b VirtualView<'a>, String> {
    if let Ok(Some(ref_id)) = store.get_ref_id(dref) {
        if cache.as_ref().is_some_and(|c| c.delta_id == ref_id.0) {
            return Ok(&cache.as_ref().unwrap().view);
        }
        let d = store.get_delta(&ref_id).map_err(|e| e.to_string())?;
        let view = VirtualView::for_delta(repo_root, &d, store.cas());
        *cache = Some(CachedView {
            delta_id: d.id.0,
            view,
        });
        return Ok(&cache.as_ref().unwrap().view);
    }
    let d = store.resolve(dref).map_err(|e| e.to_string())?;
    if cache.as_ref().is_some_and(|c| c.delta_id == d.id.0) {
        return Ok(&cache.as_ref().unwrap().view);
    }
    let view = VirtualView::for_delta(repo_root, &d, store.cas());
    *cache = Some(CachedView {
        delta_id: d.id.0,
        view,
    });
    Ok(&cache.as_ref().unwrap().view)
}
