mod flow;
mod live;
#[cfg(unix)]
mod shared;
#[cfg(unix)]
pub use shared::serve_shared;
mod team;
mod variant_group;
mod verify;

use serde::{Deserialize, Serialize};
use serde_json::{json, Value};
use std::collections::BTreeMap;
use std::io::{self, BufRead, Write};
use std::path::Path;
use std::sync::{
    atomic::{AtomicBool, Ordering},
    Arc,
};
use vepo_core::{BaseRef, CasStore, Provenance, VepoStore};
use vepo_direct::VirtualView;
use vepo_git::{current_head, resolve_commit};
use vepo_project::execution::{self, Route};
use vepo_project::{
    require_private_backend, run_in_virtual_checkout, run_private_checkout, MountOpts, PrivateUse,
    RunIntent,
};

#[derive(Debug, Deserialize)]
struct JsonRpcReq {
    #[allow(dead_code)]
    jsonrpc: Option<String>,
    id: Option<Value>,
    method: String,
    #[serde(default, deserialize_with = "live::unique_params")]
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

// A response can fail on any worker while the reader is accepting requests
// or draining on EOF. Invalidate the connection and signal all active calls.
#[derive(Default)]
struct Connection {
    closed: bool,
    calls: Vec<(Value, Arc<AtomicBool>)>,
}

impl Connection {
    fn register(&mut self, id: Value) -> Option<Arc<AtomicBool>> {
        if self.closed {
            return None;
        }
        self.calls.retain(|(_, flag)| Arc::strong_count(flag) > 1);
        let flag = Arc::new(AtomicBool::new(false));
        self.calls.push((id, flag.clone()));
        Some(flag)
    }

    fn close(&mut self) {
        self.closed = true;
        for (_, flag) in self.calls.drain(..) {
            flag.store(true, Ordering::Release);
        }
    }
}

// Keep frame writes atomic without holding the request registry lock during I/O.
#[derive(Default)]
struct Client {
    connection: std::sync::Mutex<Connection>,
    #[cfg(unix)]
    peer: Option<std::os::unix::net::UnixStream>,
    #[cfg(unix)]
    writer: std::sync::Mutex<()>,
}

impl Client {
    fn close(&self) {
        self.connection.lock().unwrap().close();
        #[cfg(unix)]
        if let Some(peer) = &self.peer {
            // Wake blocked reads and writes even while the listener retains
            // a control descriptor for owner shutdown.
            let _ = peer.shutdown(std::net::Shutdown::Both);
        }
    }

    fn busy(&self, id: Value) -> io::Result<()> {
        self.respond(&JsonRpcResp {
            jsonrpc: "2.0",
            id,
            result: None,
            error: Some(
                json!({"code": -32000, "message": "MCP worker capacity reached, retry later"}),
            ),
        })
    }

    fn respond(&self, response: &JsonRpcResp) -> io::Result<()> {
        let frame = serde_json::to_string(response)?;
        let result = self.write_frame(&frame);
        if result.is_err() {
            self.close();
        }
        result
    }

    fn write_frame(&self, frame: &str) -> io::Result<()> {
        #[cfg(unix)]
        if let Some(mut out) = self.peer.as_ref() {
            let _guard = self.writer.lock().unwrap();
            return writeln!(out, "{frame}").and_then(|()| out.flush());
        }
        let mut out = io::stdout().lock();
        writeln!(out, "{frame}").and_then(|()| out.flush())
    }
}

// Poll before each raw read, below the buffering layer. A partial frame
// must not hide a disconnected output pipe from an active session.
#[cfg(unix)]
struct PolledInput<'a> {
    file: std::fs::File,
    connection: &'a std::sync::Mutex<Connection>,
}

#[cfg(unix)]
impl io::Read for PolledInput<'_> {
    fn read(&mut self, buf: &mut [u8]) -> io::Result<usize> {
        loop {
            if self.connection.lock().unwrap().closed {
                return Err(io::ErrorKind::BrokenPipe.into());
            }
            if vepo_project::live::poll_stdio(100)? {
                return io::Read::read(&mut self.file, buf);
            }
        }
    }
}

const MAX_FRAME: u64 = 16 * 1024 * 1024;
const MAX_IN_FLIGHT: usize = 16;

fn read_frame(input: &mut impl BufRead) -> io::Result<Option<String>> {
    let mut line = String::new();
    let length = io::Read::take(input, MAX_FRAME + 1).read_line(&mut line)?;
    if length as u64 > MAX_FRAME {
        return Err(io::Error::new(
            io::ErrorKind::InvalidData,
            "MCP frame exceeds 16 MiB",
        ));
    }
    Ok((length > 0).then_some(line))
}

pub fn serve_stdio(repo_root: &Path) -> io::Result<()> {
    serve(repo_root, None)
}

pub fn serve_integrating(repo_root: &Path, path: &Path) -> io::Result<()> {
    serve(repo_root, Some(flow::Flow::start(repo_root, path)?))
}

fn serve(repo_root: &Path, integration: Option<flow::Flow>) -> io::Result<()> {
    let integration = integration.map(Arc::new);
    vepo_project::slot_guidance::observe_process(
        vepo_project::slot_guidance::BypassSurface::Mcp,
        Some(repo_root),
        None,
    );
    let client = Arc::new(Client::default());
    #[cfg(unix)]
    let input = {
        use std::os::fd::AsFd;
        let file = io::stdin().as_fd().try_clone_to_owned()?.into();
        io::BufReader::new(PolledInput {
            file,
            connection: &client.connection,
        })
    };
    #[cfg(not(unix))]
    let input = io::stdin().lock();
    serve_connection(repo_root, integration, input, &client)
}

#[cfg(unix)]
fn serve_peer(
    repo_root: &Path,
    integration: Arc<flow::Flow>,
    stream: std::os::unix::net::UnixStream,
) -> io::Result<()> {
    let client = Arc::new(Client {
        peer: Some(stream),
        ..Client::default()
    });
    let input = io::BufReader::new(client.peer.as_ref().unwrap());
    serve_connection(repo_root, Some(integration), input, &client)
}

fn serve_connection(
    repo_root: &Path,
    integration: Option<Arc<flow::Flow>>,
    mut input: impl BufRead,
    client: &Arc<Client>,
) -> io::Result<()> {
    let connection = &client.connection;
    // The synchronous request loop owns this cache. Independent workers
    // never borrow it and disconnect drops all retained path counts.
    let mut inventory = vepo_core::store::InventoryCache::default();
    let mut store = VepoStore::open(repo_root).ok();
    let cas = CasStore::open_readonly(repo_root.join(".vepo").join("objects"));
    let mut cached_view: Option<CachedView<'_>> = None;
    let mut in_flight: Vec<std::thread::JoinHandle<()>> = Vec::new();
    let mut error = None;
    loop {
        let line = match read_frame(&mut input) {
            Ok(Some(line)) => line,
            Ok(None) => break,
            Err(e) => {
                error = Some(e);
                break;
            }
        };
        if connection.lock().unwrap().closed {
            break;
        }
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
                if let Err(e) = client.respond(&err) {
                    error = Some(e);
                    break;
                }
                continue;
            }
        };

        // Notifications (no id) require no response
        let Some(id) = req.id else {
            if req.method == "notifications/cancelled" {
                for (request_id, flag) in &connection.lock().unwrap().calls {
                    if req.params.get("requestId") == Some(request_id) {
                        flag.store(true, Ordering::Release);
                    }
                }
                if let Some(flow) = &integration {
                    flow.wake_waiters();
                }
            }
            continue;
        };

        // Spec §5.1 #1: long-running execution tools MUST NOT block read/status/log tools
        // on the same MCP connection. Dispatch them on a worker thread.
        let wait = integration.is_some()
            && req.params["name"] == "vepo_status"
            && req.params["arguments"]["wait_for_integration"] == true
            && integration_only(&req.params["arguments"]).is_ok();
        let is_long_running = req.method == "tools/call"
            && match req.params["name"].as_str() {
                Some(
                    "vepo_run" | "vepo_verify" | "vepo_check" | "vepo_live" | "vepo_team"
                    | "vepo_team_submit" | "vepo_team_status",
                ) => true,
                Some("vepo_status") => wait,
                Some("vepo_edit" | "vepo_batch_edit") => req.params["arguments"]["submit"] == true,
                _ => false,
            };
        if is_long_running {
            in_flight.retain(|h| !h.is_finished());
            // Never queue behind an integration wait. Ordinary calls and
            // cancellation notifications must still make progress.
            if in_flight.len() >= MAX_IN_FLIGHT {
                if let Err(e) = client.busy(id) {
                    error = Some(e);
                    break;
                }
                continue;
            }
            let Some(flag) = connection.lock().unwrap().register(id.clone()) else {
                break;
            };
            let flow = integration.clone();
            let barrier = flow
                .as_ref()
                .filter(|_| wait)
                .map(|f| f.barrier(flag.clone()));
            let repo_bg = repo_root.to_path_buf();
            let out_bg = client.clone();
            let method = req.method;
            let params = req.params;
            let request_id = id.clone();
            let handle = std::thread::Builder::new().spawn(move || {
                if let Some(ready) = barrier {
                    ready();
                    // A disconnected waiter has no recipient for the status
                    // snapshot. Avoid reopening the store and walking every ref.
                    if out_bg.connection.lock().unwrap().closed {
                        return;
                    }
                }
                let mut bg_store = if wait && params["arguments"]["integration_only"] == true {
                    VepoStore::open_repo_readonly(&repo_bg).ok()
                } else {
                    VepoStore::open(&repo_bg).ok()
                };
                let bg_cas = CasStore::open_readonly(repo_bg.join(".vepo").join("objects"));
                let mut bg_view: Option<CachedView<'_>> = None;
                let resp = handle_rpc_request(
                    &repo_bg,
                    &mut bg_store,
                    &bg_cas,
                    &mut bg_view,
                    RpcCall {
                        id: request_id,
                        method: &method,
                        params: &params,
                        cancellation: Some(&flag),
                        integration: flow.as_deref(),
                        inventory: None,
                    },
                );
                let _ = out_bg.respond(&resp);
            });
            match handle {
                Ok(h) => in_flight.push(h),
                Err(_) => {
                    if let Err(e) = client.busy(id) {
                        error = Some(e);
                        break;
                    }
                }
            }
            continue;
        }

        let resp = handle_rpc_request(
            repo_root,
            &mut store,
            &cas,
            &mut cached_view,
            RpcCall {
                id,
                method: &req.method,
                params: &req.params,
                cancellation: None,
                integration: integration.as_deref(),
                inventory: Some(&mut inventory),
            },
        );
        if let Err(e) = client.respond(&resp) {
            error = Some(e);
            break;
        }
    }

    // Stdio drains on stdin EOF. Peer EOF abandons this client's waits
    // while the shared integration worker continues for other consumers.
    #[cfg(unix)]
    let peer = client.peer.is_some();
    #[cfg(not(unix))]
    let peer = false;
    #[cfg(unix)]
    while !peer && error.is_none() && in_flight.iter().any(|h| !h.is_finished()) {
        if let Err(e) = vepo_project::live::poll_stdio(0) {
            error = Some(e);
            break;
        }
        std::thread::sleep(std::time::Duration::from_millis(25));
    }
    if peer || error.is_some() {
        client.close();
    }
    if let Some(flow) = &integration {
        flow.wake_waiters();
    }
    // Drain on stdin EOF. On I/O failure workers first observe cancellation.
    for pending in in_flight {
        let _ = pending.join();
    }
    if let Some(e) = error {
        return Err(e);
    }
    if !peer && connection.lock().unwrap().closed {
        return Err(io::ErrorKind::BrokenPipe.into());
    }
    Ok(())
}

#[cfg(target_os = "macos")]
use vepo_project::{
    macos_nested_seatbelt_blocked, macos_seatbelt_profile_blocked, seatbelt_apply_refused,
    NESTED_SEATBELT_WARNING,
};

/// Run `cmd` inside the active leased Slot for `target` and checkpoint its writes into the Delta.
/// Only for runs with capture on: whatever a command writes in the leased Slot gets saved.
/// `vepo_project::execution::admit` places the others.
#[cfg(unix)]
fn try_mcp_run_in_lease(
    repo_root: &Path,
    target: &str,
    cmd: &[String],
    readonly_paths: &[String],
    parent_op_id: Option<&str>,
) -> Result<Option<Value>, String> {
    let t_total = std::time::Instant::now();
    let run_op_id = vepo_core::events::new_op_id();
    let t_sync = std::time::Instant::now();
    let Some(capture) = vepo_project::lease_client::begin_capture(repo_root, target, &run_op_id)
        .map_err(|e| e.to_string())?
    else {
        return Ok(None);
    };
    let mount_us = t_sync.elapsed().as_micros() as u64;
    let mount_ms = (mount_us / 1000) as u128;
    let sync = capture.slot();
    let slot_dir = &sync.slot_dir;
    let slot_index = sync.slot_index;

    // Set when the command ran without the inner Seatbelt profile; shown to the MCP client.
    #[cfg_attr(not(target_os = "macos"), allow(unused_mut))]
    let mut sandbox_warning: Option<&'static str> = None;
    // The profile the command was started under, when one was applied.
    #[cfg(target_os = "macos")]
    let mut applied_profile: Option<String> = None;
    #[cfg(not(target_os = "linux"))]
    let plain_command = || {
        let mut sc = std::process::Command::new(&cmd[0]);
        sc.args(&cmd[1..]);
        sc
    };
    let mut c = {
        #[cfg(target_os = "macos")]
        {
            let profile = vepo_project::build_macos_seatbelt_profile(
                repo_root,
                slot_dir,
                readonly_paths,
                false,
            )
            .map_err(|e| e.to_string())?;
            if macos_nested_seatbelt_blocked() {
                if !readonly_paths.is_empty() {
                    return Err(
                        "cannot enforce readonly_paths: outer kernel sandbox blocked nested Seatbelt"
                            .to_string(),
                    );
                }
                // Same degradation as CLI `vepo run` and `vepo serve` when no explicit
                // restrictions were requested: run in the leased Slot and warn.
                eprintln!("{NESTED_SEATBELT_WARNING}");
                sandbox_warning = Some(NESTED_SEATBELT_WARNING);
                plain_command()
            } else {
                let mut sc = std::process::Command::new("sandbox-exec");
                sc.arg("-p").arg(&profile).arg(&cmd[0]).args(&cmd[1..]);
                applied_profile = Some(profile);
                sc
            }
        }
        #[cfg(target_os = "linux")]
        {
            vepo_project::linux_overlay::directory_command(&cmd[0], &cmd[1..], readonly_paths)
                .map_err(|e| e.to_string())?
        }
        #[cfg(not(any(target_os = "macos", target_os = "linux")))]
        {
            let _ = readonly_paths;
            plain_command()
        }
    };
    let configure = |c: &mut std::process::Command| {
        c.current_dir(slot_dir)
            .env("VEPO_DELTA", target)
            .env("VEPO_DELTA_ID", &sync.delta_id)
            .env("VEPO_BASE_OID", &sync.base_oid)
            .env("VEPO_SLOT", slot_index.to_string())
            .env("VEPO_PORT_OFFSET", (slot_index * 100).to_string())
            .env("COMPOSE_PROJECT_NAME", &sync.compose_project)
            .env("pnpm_config_verify_deps_before_run", "false");
        c.envs(&sync.services);
        // Only legacy daemons need a cache fallback. Keep the live owner's
        // explicit directory even if the MCP server inherited a different one.
        if !sync.services.contains_key("CARGO_TARGET_DIR")
            && repo_root.join("Cargo.toml").is_file()
            && std::env::var_os("CARGO_TARGET_DIR").is_none()
        {
            c.env(
                "CARGO_TARGET_DIR",
                vepo_project::cargo_target::prepare_slot_cargo_target_dir(repo_root, slot_index),
            );
        }
    };
    configure(&mut c);
    #[cfg_attr(not(target_os = "macos"), allow(unused_mut))]
    let mut t_exec = std::time::Instant::now();
    #[cfg_attr(not(target_os = "macos"), allow(unused_mut))]
    let mut out = c.output().map_err(|e| e.to_string())?;
    // The benign probe can pass while the kernel still refuses this run's profile. Then
    // `sandbox-exec` exits before starting the command. Its output alone is not proof, since a
    // command could print the same line, so ask the kernel again with the same profile and a
    // benign program before running the command without a profile.
    #[cfg(target_os = "macos")]
    if let Some(profile) = applied_profile.as_deref() {
        if seatbelt_apply_refused(&out) && macos_seatbelt_profile_blocked(profile, slot_dir) {
            if !readonly_paths.is_empty() {
                return Err(
                    "cannot enforce readonly_paths: outer kernel sandbox blocked nested Seatbelt"
                        .to_string(),
                );
            }
            eprintln!("{NESTED_SEATBELT_WARNING}");
            sandbox_warning = Some(NESTED_SEATBELT_WARNING);
            let mut plain = plain_command();
            configure(&mut plain);
            t_exec = std::time::Instant::now();
            out = plain.output().map_err(|e| e.to_string())?;
        }
    }
    let exec_us = t_exec.elapsed().as_micros() as u64;
    let exec_ms = (exec_us / 1000) as u128;
    let exit_code = {
        use std::os::unix::process::ExitStatusExt;
        out.status
            .code()
            .or_else(|| out.status.signal().map(|s| 128 + s))
            .unwrap_or(-1)
    };
    let chk_res = capture.finish(exit_code);
    let total_us = t_total.elapsed().as_micros() as u64;
    vepo_core::events::record_run(
        Some(repo_root),
        &run_op_id,
        parent_op_id,
        total_us,
        exec_us,
        mount_us,
        vepo_core::events::RunWarmth::Warm,
        true,
        true,
        vepo_core::events::ExitClass::from_exit_code(exit_code),
    );
    let chk = chk_res.map_err(|e| e.to_string())?;
    let mut stderr = String::from_utf8_lossy(&out.stderr).into_owned();
    if let Some(warning) = sandbox_warning {
        stderr = format!("{warning}\n{stderr}");
    }
    Ok(Some(json!({
        "exec": {
            "exit_code": exit_code,
            "stdout": String::from_utf8_lossy(&out.stdout),
            "stderr": stderr,
            "duration_ms": exec_ms,
        },
        "cold_ms": 0,
        "mount_ms": mount_ms,
        "leased": true,
        "slot_index": slot_index,
        "source_files_lifted": [],
        "artifact_files_ignored": [],
        "new_delta_id": chk.delta_id,
        "lifted": chk.lifted,
        "artifacts_ignored": chk.artifacts_ignored,
    })))
}

#[cfg(not(unix))]
fn try_mcp_run_in_lease(
    _repo_root: &Path,
    _target: &str,
    _cmd: &[String],
    _readonly_paths: &[String],
    _parent_op_id: Option<&str>,
) -> Result<Option<Value>, String> {
    Ok(None)
}

fn splice_schema() -> Value {
    json!({"type":"array","minItems":1,"items":{
        "type":"object","additionalProperties":false,
        "required":["path","content"],
        "description":"One original range. Byte offsets are zero-based and half-open. Lines are one-based and inclusive, including their line endings.",
        "properties":{"path":{"type":"string"},"content":{"type":"string"},
            "start_byte":{"type":"integer","minimum":0},"end_byte":{"type":"integer","minimum":0},
            "start_line":{"type":"integer","minimum":1},"end_line":{"type":"integer","minimum":1}},
        "oneOf":[{"required":["start_byte","end_byte"]},{"required":["start_line","end_line"]}]}})
}

// Only ordinary native runs may opt into command tracing.
fn native_run_field(field: &str) -> bool {
    matches!(field, "delta" | "command" | "capture" | "readonly_paths")
}

fn integration_only(args: &Value) -> Result<bool, String> {
    match args.get("integration_only") {
        None | Some(Value::Bool(false)) => Ok(false),
        Some(Value::Bool(true))
            if args["wait_for_integration"] == true
                && args.get("target_ref").is_none()
                && args.get("summary").is_none() =>
        {
            Ok(true)
        }
        Some(Value::Bool(true)) => Err(
            "integration_only requires wait_for_integration and excludes target_ref and summary"
                .into(),
        ),
        _ => Err("integration_only must be boolean".into()),
    }
}

fn tool_definitions() -> Vec<Value> {
    vec![
        json!({
            "name": "vepo_status",
            "description": "Show active Deltas and compare their bases with HEAD (base_relation) and a locally known target (target_relation) without fetching.",
            "inputSchema": { "type": "object", "properties": {
                "summary": {"type":"boolean","description":"Report saved IDs and counts only, skipping ancestry, conflict radar and Slot checks."},
                "integration_only": {"type":"boolean","description":"With --integrate and wait_for_integration, return only the plan matrix. Omit summary and target_ref."},
                "wait_for_integration": {"type":"boolean","description":"With --integrate, wait for the observed batch to finish or be superseded."},
                "target_ref": { "type": "string", "minLength": 1, "description": "Full refs/remotes/... or refs/heads/... ref." }
            }}
        }),
        json!({
            "name": "vepo_delta",
            "description": "Manage named Deltas: action=create|list|drop|rewind|redo|log. Create anchors at HEAD or `base` (or forks `from`); drop requires explicit `delta`.",
            "inputSchema": {
                "type": "object",
                "additionalProperties": false,
                "required": ["action"],
                "properties": {
                    "action": { "type": "string", "enum": ["create", "list", "drop", "rewind", "redo", "log"] },
                    "name": { "type": "string", "description": "Single Delta name for action=create" },
                    "names": { "type": "array", "minItems": 1, "uniqueItems": true, "items": { "type": "string", "minLength": 1 }, "description": "For action=create, fork from one source into these new refs together. Requires from. Omit name, base and force. Returns from, delta_id and names." },
                    "expected_delta_id": { "type": "string", "pattern": "^[0-9a-f]{64}$", "description": "For action=create with from, require this full source Delta ID before creating any refs. Omit base and force." },
                    "delta": { "type": "string", "description": "Target Delta ref for drop/rewind/redo/log" },
                    "from": { "type": "string", "description": "Optional existing delta ref/ID to fork (action=create)" },
                    "base": { "type": "string", "description": "Optional Git ref/SHA to anchor at (action=create)" },
                    "force": { "type": "boolean", "description": "Replace existing ref (create) or recover open Slot changes before drop" },
                    "steps": { "type": "integer", "minimum": 1, "description": "Steps to rewind (action=rewind, default 1)" },
                    "limit": { "type": "integer", "minimum": 1, "description": "Max entries (action=log, default 20)" },
                    "all_dangling": { "type": "boolean", "description": "List recently dropped dangling Deltas (action=log)" }
                }
            }
        }),
        json!({
            "name": "vepo_read",
            "description": "Zero-checkout read of a file in Base ⊕ Delta (supports start_line/end_line slicing, single-symbol read, and compact symbol outline).",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "delta": { "type": "string", "description": "Optional Delta ref/ID or Git rev (defaults to the active Slot, VEPO_DELTA, VEPO_TASK, or HEAD)" },
                    "path": { "type": "string" },
                    "start_line": { "type": "integer" },
                    "end_line": { "type": "integer" },
                    "symbol": { "type": "string" },
                    "outline": { "type": "boolean" }
                },
                "required": ["path"]
            }
        }),
        json!({
            "name": "vepo_grep",
            "description": "Fast VTR7 indexed regex/literal grep across Base ⊕ Delta (or repo-wide symbol definitions with def_only=true). Returns GrepResult schema fields.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "delta": { "type": "string" },
                    "pattern": { "type": "string" },
                    "ignore_case": { "type": "boolean" },
                    "fixed_strings": { "type": "boolean" },
                    "word_regexp": { "type": "boolean" },
                    "context_lines": { "type": "integer" },
                    "files_only": { "type": "boolean" },
                    "glob": { "type": "string" },
                    "path_prefix": { "type": "string" },
                    "max_matches": { "type": "integer" },
                    "max_per_file": { "type": "integer" },
                    "paths": { "type": "array", "items": { "type": "string" } },
                    "def_only": { "type": "boolean" }
                },
                "required": ["pattern"]
            }
        }),
        json!({
            "name": "vepo_find_files",
            "description": "Search indexed paths with delta changes via mmap VTR7 file table. Supports glob, case-insensitive query substring, and path_prefix.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "delta": { "type": "string" },
                    "glob": { "type": "string" },
                    "query": { "type": "string" },
                    "path_prefix": { "type": "string" },
                    "max_results": { "type": "integer" }
                }
            }
        }),
        json!({
            "name": "vepo_diff",
            "description": "Inspect lifted semantic ops and unified diff for a Delta (optionally scoped to paths).",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "delta": { "type": "string" },
                    "paths": { "type": "array", "items": { "type": "string" } }
                }
            }
        }),
        json!({
            "name": "vepo_edit",
            "description": "Edit, delete, rename, or splice files in a Delta without a checkout. Supply content, replace+with, delete=true, rename_to, or splices (with expected_delta_id).",
            "inputSchema": {
                "type": "object", "additionalProperties": false,
                "properties": {
                    "delta": { "type": "string", "description": "Writable Delta name. Omit only to use the active Slot or environment." },
                    "path": { "type": "string" },
                    "content": { "type": "string" },
                    "replace": { "type": "string" },
                    "with": { "type": "string" },
                    "all": { "type": "boolean" },
                    "delete": { "type": "boolean", "description": "Mark `path` deleted in the Delta" },
                    "rename_to": { "type": "string", "description": "Rename/move `path` to this destination path" },
                    "splices": splice_schema(),
                    "expected_digest": { "type": "string", "description": "Require these source bytes at path (BLAKE3 digest or <missing>), including for delete and rename_to. Omit for splices." },
                    "submit": { "type": "boolean", "description": "After a literal edit, submit to the Linux team watcher. Requires expected_delta_id. Unsupported for delete, rename_to and splices." },
                    "expected_delta_id": { "type": "string", "description": "Full delta_id from vepo_read." },
                    "message": { "type": "string" }
                }
            }
        }),
        json!({
            "name": "vepo_batch_edit",
            "description": "Apply sequential edits atomically in one Delta revision. Each expected_digest checks the bytes after preceding edits.",
            "inputSchema": {
                "type": "object", "additionalProperties": false,
                "properties": {
                    "delta": { "type": "string" },
                    "edits": {
                        "type": "array", "minItems": 1,
                        "items": {
                            "type": "object", "additionalProperties": false,
                            "properties": {
                                "path": { "type": "string" },
                                "replace": { "type": "string" },
                                "with": { "type": "string" },
                                "all": { "type": "boolean" },
                                "content": { "type": "string" },
                                "expected_digest": { "type": "string" }
                            },
                            "required": ["path"]
                        }
                    },
                    "submit": { "type": "boolean" },
                    "expected_delta_id": { "type": "string" },
                    "message": { "type": "string" }
                },
                "required": ["edits"]
            }
        }),
        json!({
            "name":"vepo_draft",
            "description":"Private agent edits: list, start, read, edit, undo, fork, publish, drop. Only published Deltas are visible to ordinary tools.",
            "inputSchema":{"type":"object","required":["action"],"additionalProperties":false,
                "properties":{"action":{"type":"string","enum":["list","start","read","edit","fork","publish","undo","drop"]},
                    "name":{"type":"string"},"from":{"type":"string"},"path":{"type":"string"},"child":{"type":"string"},
                    "target":{"type":"string"},"token":{"type":"string"},"edits":splice_schema(),
                    "start_line":{"type":"integer","minimum":1},"end_line":{"type":"integer","minimum":1}}}
        }),
        json!({
            "name":"vepo_syntax",
            "description":"Compare file syntax using Tree-sitter without a checkout across saved Delta IDs and/or draft tokens.",
            "inputSchema":{"type":"object","additionalProperties":false,"required":["paths"],
                "anyOf":[{"required":["deltas"]},{"required":["drafts"]}],
                "properties":{
                    "paths":{"type":"array","minItems":1,"items":{"type":"string"}},
                    "deltas":{"type":"array","minItems":1,"items":{"type":"string","pattern":"^[0-9a-f]{64}$"}},
                    "drafts":{"type":"array","minItems":1,"items":{"type":"object","additionalProperties":false,
                        "required":["name","token"],"properties":{"name":{"type":"string"},"token":{"type":"string","pattern":"^[0-9a-f]{64}$"}}}}
                }}
        }),
        json!({
            "name": "vepo_compose",
            "description": "Combine same-base Deltas. Returns pinned_delta_ids, delta_id, and status (clean, conflicts, ref_exists).",
            "inputSchema": {
                "type": "object",
                "additionalProperties": false,
                "properties": {
                    "deltas": { "type": "array", "minItems": 1, "items": { "type": "string", "minLength": 1 } },
                    "as_ref": { "type": "string", "minLength": 1 }
                },
                "required": ["deltas"]
            }
        }),
        json!({
            "name": "vepo_resolve",
            "description": "Inspect or resolve first-class structural conflicts on a Delta. Omit `conflict_id` to list conflicts; pass `conflict_id` with `side` or `drop: true` to resolve.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "delta": { "type": "string" },
                    "conflict_id": { "type": "string" },
                    "side": { "type": "integer", "minimum": 0 },
                    "drop": { "type": "boolean" }
                }
            }
        }),
        json!({
            "name": "vepo_run",
            "description": "Run a command in a private checkout with capture by default, or a Linux FUSE diagnostic (capture=false with virtual=true or installation).",
            "inputSchema": {
                "type": "object",
                "additionalProperties": false,
                "properties": {
                    "delta": { "type": "string" },
                    "command": { "type": "array", "items": { "type": "string" } },
                    "readonly_paths": { "type": "array", "items": { "type": "string" } },
                    "capture": { "type": "boolean" },
                    "virtual": { "type": "boolean" },
                    "installation": { "type": "string" },
                    "draft_token": { "type": "string" }
                },
                "required": ["command"]
            }
        }),
        json!({
            "name": "vepo_check",
            "description": "Run check_cmd against a named Delta or exact ID in a private checkout.",
            "inputSchema": {
                "type": "object",
                "additionalProperties": false,
                "properties": {
                    "delta": { "type": "string" },
                    "args": { "type": "array", "items": { "type": "string" } }
                }
            }
        }),
        json!({
            "name": "vepo_verify",
            "description": "Check one exact revision or compose several inputs via private checkout (`command`) or Linux `virtual_compute` plan. For a repeatable command with exit 1 for assertions, isolate_budget requests extra checks to find minimal failing subsets of 2–16 distinct revisions.",
            "inputSchema": {
                "type": "object",
                "additionalProperties": false,
                "properties": {
                    "deltas": { "type": "array", "minItems": 1, "items": { "type": "string", "minLength": 1 } },
                    "isolate_budget":{"type":"integer","minimum":1,"maximum":256,"description":"Additional private subset attempts, including the base. Diagnostic only."},
                    "virtual_compute":{"type":"object","required":["steps"],"properties":{"steps":{"type":"array","minItems":1,"items":{"type":"object","required":["name","command"]}}}},
                    "command": { "type": "array", "minItems": 1, "items": { "type": "string" } }
                },
                "required": ["deltas"],
                "oneOf":[{"required":["command"]},{"required":["virtual_compute"]}],
                "not":{"required":["virtual_compute","isolate_budget"]},
                "if":{"required":["isolate_budget"]},
                "then":{"properties":{"deltas":{"minItems":2,"maxItems":16,"uniqueItems":true}}}
            }
        }),
        json!({
            "name": "vepo_export",
            "description": "Export a Delta to a Git branch (and optionally push or open a GitHub PR with pr=true) without touching the working tree.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "delta": { "type": "string" },
                    "branch": { "type": "string" },
                    "message": { "type": "string" },
                    "append": { "type": "boolean" },
                    "force": { "type": "boolean" },
                    "merge_parent": { "type": "string" },
                    "push": { "type": "boolean" },
                    "remote": { "type": "string" },
                    "pr": { "type": "boolean" },
                    "title": { "type": "string" },
                    "body": { "type": "string" },
                    "base": { "type": "string" },
                    "draft": { "type": "boolean" }
                },
                "required": []
            }
        }),
        live::definition(),
        variant_group::definition(),
        json!({
            "name": "vepo_team",
            "description": "Interact with the running Linux team watcher: action=status reads selections and checks; action=submit submits a saved `delta` + `delta_id`.",
            "inputSchema": {
                "type": "object",
                "additionalProperties": false,
                "required": ["action"],
                "properties": {
                    "action": { "type": "string", "enum": ["status", "submit"] },
                    "delta": { "type": "string", "minLength": 1 },
                    "delta_id": { "type": "string", "pattern": "^[0-9a-f]{64}$" }
                }
            }
        }),
    ]
}

/// Why `repo_root` has no Deltas to show. A linked Git worktree does not use its main checkout's
/// store, so say where that store is.
fn no_store_reason(repo_root: &Path) -> String {
    match linked_worktree_note(repo_root) {
        Some(note) => note,
        None => "repo not initialized with vepo".to_string(),
    }
}

/// Set when `repo_root` is a linked Git worktree with no store whose main checkout has one.
fn linked_worktree_note(repo_root: &Path) -> Option<String> {
    let main = vepo_core::store::main_checkout_with_store(repo_root)?;
    let main = main.display();
    Some(format!(
        "no vepo store in this linked Git worktree; the store is in the main checkout {main}, \
         whose Deltas are not visible from here (start the server there: `vepo -C {main} mcp`)"
    ))
}

/// A result for a repository with no store, with the linked-worktree note when it applies.
fn without_store(repo_root: &Path, mut result: Value) -> Value {
    if let Some(note) = linked_worktree_note(repo_root) {
        result["note"] = json!(note);
    }
    result
}

fn maybe_open_existing_store<'s>(
    repo_root: &Path,
    store: &'s mut Option<VepoStore>,
) -> Result<Option<&'s VepoStore>, String> {
    // The eager open at session startup is best effort. A tool that needs the
    // store must distinguish an absent database from one it cannot interpret.
    if store.is_none()
        && repo_root
            .join(".vepo/vepo.db")
            .try_exists()
            .map_err(|e| e.to_string())?
    {
        *store = Some(VepoStore::open(repo_root).map_err(|e| e.to_string())?);
    }
    Ok(store.as_ref())
}

fn ensure_writable_store<'s>(
    repo_root: &Path,
    store: &'s mut Option<VepoStore>,
) -> Result<&'s VepoStore, String> {
    if maybe_open_existing_store(repo_root, store)?.is_none() {
        *store = Some(VepoStore::init(repo_root).map_err(|e| e.to_string())?);
    }
    Ok(store.as_ref().unwrap())
}

/// Run `cmd` in a Slot of Delta `dref`; returns the run outcome as JSON.
#[allow(clippy::too_many_arguments)]
fn run_in_delta_slot(
    repo_root: &Path,
    op_id: &str,
    store: &VepoStore,
    dref: &str,
    cmd: &[String],
    intent: RunIntent,
    readonly_paths: Vec<String>,
    cfg: &vepo_core::VepoConfig,
) -> Result<Value, String> {
    let opts = MountOpts::for_run(cfg, dref, op_id, intent, readonly_paths);
    // This client has never launched project hooks or external backends.
    // Refuse before a checkpoint, sync or child rather than silently enabling
    // commands or reporting a check that skipped a prerequisite.
    if opts.on_mount_hook.is_some() || opts.on_teardown_hook.is_some() {
        return Err("MCP does not support configured checkout hooks. Use the CLI.".into());
    }
    let backend = cfg.backend.as_str();
    if !opts.capture_writes {
        require_private_backend(backend).map_err(|e| e.to_string())?;
    } else if !(matches!(backend, "auto" | "mac-skeleton")
        || cfg!(target_os = "linux") && backend == "linux-overlay")
    {
        return Err("MCP does not support this configured backend. Use the CLI.".into());
    }
    let route = execution::admit(repo_root, dref, backend, intent, &opts, false)?;
    let (d, _pins) = store.retain_input(dref).map_err(|e| e.to_string())?;
    if d.has_conflicts() {
        return Err(format!(
                "cannot run delta `{dref}` with {} unresolved conflict(s); inspect with `vepo_conflicts` and resolve with `vepo_resolve` first",
                d.conflicts.len()
            ));
    }
    if route == Route::TryLease {
        if let Some(leased_val) =
            try_mcp_run_in_lease(repo_root, dref, cmd, &opts.readonly_paths, Some(op_id))?
        {
            return Ok(leased_val);
        }
    }
    vepo_project::lease_client::require_no_transition(repo_root, dref)?;
    if route == Route::Private {
        let purpose = PrivateUse::Build(Some(dref));
        let outcome =
            run_private_checkout(store, repo_root, &d, purpose, &cmd[0], &cmd[1..], &opts)
                .map_err(|e| e.to_string())?;
        return serde_json::to_value(outcome).map_err(|e| e.to_string());
    }
    let dep_view = VirtualView::for_delta(repo_root, &d, store.cas());
    let projector =
        execution::local_projector(&dep_view, backend, false, false).map_err(|e| e.to_string())?;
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
        opts.capture_writes,
    )
    .map_err(|e| e.to_string())?;

    serde_json::to_value(&outcome).map_err(|e| e.to_string())
}

fn is_delta_id(name: &str) -> bool {
    name.len() == 64 && name.bytes().all(|b| b.is_ascii_hexdigit())
}

// Store resolution prefers mutable names, even names that look like full IDs.
// Never accept one of these as a different revision in a pinned tool request.
pub(crate) fn check_pinned_ids(refs: &[&str], pinned: &[String]) -> Result<(), String> {
    if refs.len() != pinned.len() {
        return Err("missing pinned Delta ID".into());
    }
    for (name, id) in refs.iter().zip(pinned) {
        check_pinned_id(name, id)?;
    }
    Ok(())
}

fn check_pinned_id(name: &str, id: &str) -> Result<(), String> {
    if is_delta_id(name) && name != id {
        return Err("a Delta ref shadows an immutable input ID".into());
    }
    Ok(())
}

fn validate_output_name(name: &str) -> Result<(), String> {
    if name.trim().is_empty() || name == "HEAD" || is_delta_id(name) {
        return Err("expected a nonempty Delta name other than HEAD or a full ID".into());
    }
    Ok(())
}

fn fork_delta_refs(store: &VepoStore, args: &Value) -> Result<Value, String> {
    let from = args["from"]
        .as_str()
        .filter(|s| !s.trim().is_empty())
        .ok_or("fork requires a nonempty `from`")?;
    if args.get("base").is_some() || args.get("force").is_some() {
        return Err("omit `base` and `force` when using `names` or `expected_delta_id`".into());
    }
    let expected = args
        .get("expected_delta_id")
        .map(|value| {
            value
                .as_str()
                .filter(|id| is_delta_id(id) && !id.bytes().any(|b| b.is_ascii_uppercase()))
                .map(|id| vepo_core::HashId(id.to_owned()))
                .ok_or("expected_delta_id must be a full lowercase Delta ID")
        })
        .transpose()?;
    let names = match (args.get("names"), args.get("name")) {
        (Some(values), None) => serde_json::from_value::<Vec<String>>(values.clone())
            .map_err(|_| "expected `names` to be an array of strings")?,
        (None, Some(Value::String(name))) => vec![name.clone()],
        _ => return Err("supply either `name` or `names`".into()),
    };
    if names.is_empty() {
        return Err("`names` must not be empty".into());
    }
    for name in &names {
        validate_output_name(name)?;
    }
    let d = store
        .fork_many(from, &names, expected.as_ref())
        .map_err(|e| e.to_string())?;
    if args.get("names").is_some() {
        Ok(json!({"from": from, "delta_id": d.id, "names": names}))
    } else {
        Ok(json!({"name": names[0], "delta_id": d.id}))
    }
}

fn edit_error(error: vepo_direct::DirectError) -> String {
    // A competing writer can win after resolve but before publication.
    match error {
        vepo_direct::DirectError::Store(vepo_core::StoreError::ConcurrentUpdate { .. }) => {
            format!("STALE_READ: {error}")
        }
        _ => error.to_string(),
    }
}

fn edit_target(repo_root: &Path, args: &Value) -> Result<String, String> {
    // Invalid explicit targets must never fall back to a Slot or env ref.
    if args
        .get("delta")
        .is_some_and(|v| v.as_str().is_none_or(|s| s.trim().is_empty()))
    {
        return Err("TARGET_REQUIRED: delta must be a nonblank name".into());
    }
    let dref = resolve_writable_delta(repo_root, args)?;
    if is_delta_id(&dref) {
        return Err("IMMUTABLE_TARGET: fork the revision into a named Delta before editing".into());
    }
    Ok(dref)
}

// Consolidated and legacy calls check the source against the same parent
// that edit_file and rename_file use for their conditional ref update.
fn remove_or_rename(
    repo_root: &Path,
    store: &mut Option<VepoStore>,
    args: &Value,
    source: &str,
    destination: Option<&str>,
) -> Result<Value, String> {
    use vepo_direct::literal;
    let string = |key: &str| {
        args.get(key)
            .map(|v| v.as_str().ok_or_else(|| format!("{key} must be a string")))
            .transpose()
    };
    let expected = string("expected_delta_id")?;
    let digest = string("expected_digest")?;
    let message = string("message")?;
    match args.get("submit") {
        None | Some(Value::Bool(false)) => {}
        Some(Value::Bool(true)) => {
            return Err("submit is unsupported for delete and rename_to".into())
        }
        _ => return Err("submit must be a boolean".into()),
    }
    let dref = edit_target(repo_root, args)?;
    let path = vepo_core::validate_rel_path(source).map_err(|e| e.to_string())?;
    let store = ensure_writable_store(repo_root, store)?;
    let parent = literal::resolve(store, &dref, expected).map_err(edit_error)?;
    if let Some(digest) = digest {
        let root = if destination.is_some() {
            Path::new(&parent.base.repo_root)
        } else {
            repo_root
        };
        let current = VirtualView::for_delta(root, &parent, store.cas())
            .read_file(&path)
            .map_err(edit_error)?;
        literal::check_digest(
            &path,
            current.as_ref().map(|(bytes, _)| bytes.as_slice()),
            digest,
        )
        .map_err(edit_error)?;
    }
    let next = match destination {
        Some(to) => VirtualView::rename_file(
            store,
            &parent,
            Some(&dref),
            &path,
            to,
            "mcp",
            message.unwrap_or("mcp mv"),
        ),
        None => VirtualView::edit_file(
            store,
            repo_root,
            &parent,
            Some(&dref),
            &path,
            None,
            None,
            "mcp",
            message.unwrap_or("mcp rm"),
        ),
    }
    .map_err(edit_error)?;
    Ok(json!({ "delta_id": next.id.0, "ops_count": next.ops.len() }))
}

struct ToolCall<'a> {
    name: &'a str,
    args: &'a Value,
    op_id: &'a str,
    cancellation: Option<&'a AtomicBool>,
}
fn dispatch_tool<'a>(
    repo_root: &Path,
    store: &mut Option<VepoStore>,
    cas: &'a CasStore,
    cached_view: &mut Option<CachedView<'a>>,
    inventory: Option<&mut vepo_core::store::InventoryCache>,
    call: ToolCall<'_>,
) -> Result<Value, String> {
    let ToolCall {
        name,
        args,
        op_id,
        cancellation,
    } = call;
    match name {
        "vepo_delta" => {
            let action = args["action"].as_str().ok_or("missing `action`")?;
            if action != "create"
                && (args.get("names").is_some() || args.get("expected_delta_id").is_some())
            {
                return Err("`names` and `expected_delta_id` require action=create".into());
            }
            let delegated = match action {
                "create" => "vepo_delta_create",
                "list" => "vepo_delta_list",
                "drop" => "vepo_drop",
                "rewind" => "vepo_rewind",
                "redo" => "vepo_redo",
                "log" => "vepo_log",
                other => return Err(format!("unknown delta action `{other}`")),
            };
            dispatch_tool(
                repo_root,
                store,
                cas,
                cached_view,
                inventory,
                ToolCall {
                    name: delegated,
                    args,
                    op_id,
                    cancellation,
                },
            )
        }
        "vepo_team" => {
            let action = args["action"].as_str().ok_or("missing `action`")?;
            match action {
                "status" => team::status(ensure_writable_store(repo_root, store)?, &json!({})),
                "submit" => team::retry(
                    ensure_writable_store(repo_root, store)?,
                    &json!({
                        "delta": args["delta"],
                        "delta_id": args["delta_id"],
                    }),
                ),
                other => Err(format!("unknown team action `{other}`")),
            }
        }
        "vepo_syntax" => {
            let request = serde_json::from_value(args.clone()).map_err(|e| e.to_string())?;
            let report = vepo_project::syntax::run(repo_root, request)?;
            serde_json::to_value(report).map_err(|e| e.to_string())
        }
        "vepo_variant_group" => variant_group::run(repo_root, args),
        "vepo_draft" => {
            let request = serde_json::from_value(args.clone()).map_err(|e| e.to_string())?;
            let response =
                vepo_direct::drafts::run(repo_root, request).map_err(|e| e.to_string())?;
            serde_json::to_value(response).map_err(|e| e.to_string())
        }
        "vepo_splice" => {
            #[derive(Deserialize)]
            #[serde(deny_unknown_fields)]
            struct Request {
                delta: String,
                expected_delta_id: String,
                edits: Vec<vepo_direct::drafts::Splice>,
            }
            let req = Request::deserialize(args).map_err(|e| e.to_string())?;
            if req.delta.trim().is_empty() {
                return Err("TARGET_REQUIRED: delta must be a nonblank name".into());
            }
            if is_delta_id(&req.delta) || req.delta == "HEAD" {
                return Err("IMMUTABLE_TARGET: splice requires a named Delta".into());
            }
            let next = vepo_direct::drafts::splice(
                ensure_writable_store(repo_root, store)?,
                repo_root,
                &req.delta,
                &req.expected_delta_id,
                req.edits,
            )
            .map_err(edit_error)?;
            Ok(json!({"delta_id":next.id}))
        }
        "vepo_delta_create" => {
            let store = ensure_writable_store(repo_root, store)?;
            if args.get("names").is_some() || args.get("expected_delta_id").is_some() {
                return fork_delta_refs(store, args);
            }
            let dname = args["name"].as_str().ok_or("missing `name`")?;
            validate_output_name(dname)?;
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
            if let Some(value) = args.get("from") {
                let from = value.as_str().ok_or("expected a Delta name or ID")?;
                let _publication = store.acquire_pub_lock().map_err(|e| e.to_string())?;
                let d = store.resolve(from).map_err(|e| e.to_string())?;
                check_pinned_id(from, &d.id.0)?;
                if force {
                    store.set_ref(dname, &d.id)
                } else {
                    store.create_ref(dname, &d.id)
                }
                .map_err(|e| e.to_string())?;
                return Ok(json!({ "name": dname, "delta_id": d.id.0 }));
            }
            let base_oid = match args["base"].as_str() {
                Some(rev) => resolve_commit(repo_root, rev).map_err(|e| e.to_string())?,
                None => current_head(repo_root).map_err(|e| e.to_string())?,
            };
            let d = store
                .create_root_delta(
                    dname,
                    BaseRef {
                        repo_root: repo_root.display().to_string(),
                        git_oid: base_oid,
                    },
                    vec![],
                    Provenance::new("mcp", format!("create {dname}")),
                    force,
                )
                .map_err(|e| e.to_string())?;
            Ok(json!({ "name": dname, "delta_id": d.id.0 }))
        }
        "vepo_delta_list" => {
            let Some(store) = maybe_open_existing_store(repo_root, store)? else {
                return Ok(without_store(repo_root, json!({ "deltas": [] })));
            };
            let refs = store
                .list_ref_summaries_with_cache(inventory)
                .map_err(|e| e.to_string())?;
            // Like `vepo list`, a ref whose Delta cannot be loaded fails the listing: leaving it
            // out would tell the caller that the name is free and its work is gone.
            let items = refs
                .into_iter()
                .map(|r| {
                    let d = r.summary.map_err(|e| {
                        format!(
                            "cannot list Deltas: ref `{}` ({}) could not be loaded: {e}",
                            r.name, r.id.0
                        )
                    })?;
                    Ok(json!({
                        "name": r.name,
                        "base_oid": d.base.git_oid,
                        "delta_id": r.id.0,
                        "ops": d.ops,
                        "conflicts": d.conflicts
                    }))
                })
                .collect::<Result<Vec<Value>, String>>()?;
            Ok(json!({ "deltas": items }))
        }
        "vepo_read" => {
            let dref = resolve_default_delta(repo_root, args);
            let path = args["path"].as_str().ok_or("missing `path`")?;
            let cv = get_or_load_cached(repo_root, store, cas, cached_view, &dref, op_id)?;
            if args["outline"].as_bool().unwrap_or(false) {
                let syms = cv.view.read_outline(path).map_err(|e| e.to_string())?;
                return Ok(json!({
                    "path": path,
                    "delta_id": cv.delta_id,
                    "outline": syms
                }));
            }
            if let Some(sym_name) = args["symbol"].as_str() {
                let delta_id = cv.delta_id.clone();
                if !cv.file_cache.contains_key(path) {
                    let loaded = cv
                        .view
                        .read_file(path)
                        .map_err(|e| e.to_string())?
                        .map(|(bytes, _)| (bytes, None));
                    cv.file_cache.insert(path.to_string(), loaded);
                }
                let Some((bytes, _)) = cv.file_cache.get(path).and_then(|o| o.as_ref()) else {
                    return Ok(json!({
                        "path": path,
                        "symbol": sym_name,
                        "exists": false,
                        "delta_id": delta_id
                    }));
                };
                return match cv
                    .view
                    .read_symbol_from_bytes(path, bytes, sym_name)
                    .map_err(|e| e.to_string())?
                {
                    Some((content, start_line, end_line)) => Ok(json!({
                        "path": path,
                        "symbol": sym_name,
                        "exists": true,
                        "delta_id": delta_id,
                        "start_line": start_line,
                        "end_line": end_line,
                        "content": content
                    })),
                    None => Ok(json!({
                        "path": path,
                        "symbol": sym_name,
                        "exists": false,
                        "delta_id": delta_id
                    })),
                };
            }
            let start_opt = args["start_line"].as_u64().map(|v| v as usize);
            let end_opt = args["end_line"].as_u64().map(|v| v as usize);
            if start_opt.is_some() || end_opt.is_some() {
                let start_line = start_opt.unwrap_or(1).max(1);
                let end_line = end_opt.unwrap_or(usize::MAX);
                if end_line < start_line {
                    return Err(format!(
                        "invalid line range: end_line ({end_line}) < start_line ({start_line})"
                    ));
                }
                let delta_id = cv.delta_id.clone();
                if !cv.file_cache.contains_key(path) {
                    let loaded = cv
                        .view
                        .read_file(path)
                        .map_err(|e| e.to_string())?
                        .map(|(bytes, _)| (bytes, None));
                    cv.file_cache.insert(path.to_string(), loaded);
                }
                let Some((bytes, _)) = cv.file_cache.get(path).and_then(|o| o.as_ref()) else {
                    return Ok(json!({
                        "path": path,
                        "exists": false,
                        "delta_id": delta_id
                    }));
                };
                let (content, total_lines) = cv
                    .view
                    .read_lines_range_from_bytes(path, bytes, start_line, end_line)
                    .map_err(|e| e.to_string())?;
                return Ok(json!({
                    "path": path,
                    "exists": true,
                    "delta_id": delta_id,
                    "start_line": start_line,
                    "end_line": end_line.min(total_lines),
                    "total_lines": total_lines,
                    "content": content
                }));
            }
            if !cv.file_cache.contains_key(path) {
                let loaded =
                    cv.view
                        .read_file(path)
                        .map_err(|e| e.to_string())?
                        .map(|(bytes, _)| {
                            let digest = blake3::hash(&bytes).to_hex().to_string();
                            (bytes, Some(digest))
                        });
                cv.file_cache.insert(path.to_string(), loaded);
            }
            let delta_id = cv.delta_id.as_str();
            match cv.file_cache.get_mut(path).and_then(|o| o.as_mut()) {
                Some((bytes, digest_opt)) => {
                    let digest = digest_opt
                        .get_or_insert_with(|| blake3::hash(bytes).to_hex().to_string())
                        .as_str();
                    Ok(json!({
                        "path": path,
                        "exists": true,
                        "delta_id": delta_id,
                        "digest": digest,
                        "content": String::from_utf8_lossy(bytes)
                    }))
                }
                None => Ok(json!({
                    "path": path,
                    "exists": false,
                    "delta_id": delta_id,
                    "digest": null
                })),
            }
        }
        "vepo_grep" => {
            let dref = resolve_default_delta(repo_root, args);
            let pat = args["pattern"].as_str().ok_or("missing `pattern`")?;
            let max = args["max_matches"].as_u64().unwrap_or(100) as usize;
            let mut paths: Vec<String> = args["paths"]
                .as_array()
                .map(|a| {
                    a.iter()
                        .filter_map(|v| v.as_str().map(str::to_string))
                        .collect()
                })
                .unwrap_or_default();
            if let Some(pref) = args["path_prefix"].as_str().filter(|s| !s.is_empty()) {
                paths.push(pref.to_string());
            }
            let cv = get_or_load_cached(repo_root, store, cas, cached_view, &dref, op_id)?;
            let delta_id = cv.delta_id.clone();
            let view = &cv.view;
            if args["def_only"].as_bool().unwrap_or(false) {
                let mut hits = view.find_symbols(pat, &paths).map_err(|e| e.to_string())?;
                let truncated = max > 0 && hits.len() > max;
                if truncated {
                    hits.truncate(max);
                }
                return Ok(json!({
                    "schema_version": vepo_core::SCHEMA_VERSION,
                    "delta_id": delta_id,
                    "observed_view": "bound_delta",
                    "matches": hits,
                    "complete": !truncated,
                    "incomplete_reason": if truncated { Some("max_matches_reached") } else { None },
                    "assumption_id": Value::Null
                }));
            }
            let ignore_case = args["ignore_case"].as_bool().unwrap_or(false);
            let fixed_strings = args["fixed_strings"].as_bool().unwrap_or(false);
            let word_regexp = args["word_regexp"].as_bool().unwrap_or(false);
            let context_lines = args["context_lines"].as_u64().unwrap_or(0).min(5) as usize;
            let files_only = args["files_only"].as_bool().unwrap_or(false);
            let glob = args["glob"].as_str().map(str::to_string);
            let max_per_file = args["max_per_file"].as_u64().unwrap_or(0) as usize;

            if ignore_case
                || fixed_strings
                || word_regexp
                || context_lines > 0
                || files_only
                || glob.is_some()
                || max_per_file > 0
            {
                let opts = vepo_direct::GrepOptions {
                    ignore_case,
                    fixed_strings,
                    word_regexp,
                    context_before: context_lines,
                    context_after: context_lines,
                    files_only,
                    count_only: false,
                    max_matches: max,
                    max_per_file: if max_per_file > 0 { max_per_file } else { 10 },
                    path_filters: paths,
                    globs: glob.into_iter().collect(),
                };
                let hits = view
                    .grep_with_options(pat, &opts)
                    .map_err(|e| e.to_string())?;
                let flat_matches: Vec<Value> = hits
                    .iter()
                    .flat_map(|f| {
                        f.lines.iter().filter(|l| l.is_match).map(move |l| {
                            json!({
                                "path": f.path,
                                "line": l.line_number,
                                "text": l.text,
                                "from_delta": f.from_delta,
                            })
                        })
                    })
                    .collect();
                let truncated = max > 0 && flat_matches.len() >= max;
                return Ok(json!({
                    "schema_version": vepo_core::SCHEMA_VERSION,
                    "delta_id": delta_id,
                    "observed_view": "bound_delta",
                    "matches": flat_matches,
                    "files": hits,
                    "complete": !truncated,
                    "incomplete_reason": if truncated { Some("max_matches_reached") } else { None },
                    "assumption_id": Value::Null
                }));
            }

            let matches = if paths.is_empty() {
                view.grep(pat, max).map_err(|e| e.to_string())?
            } else {
                view.grep_in_paths(pat, max, &paths)
                    .map_err(|e| e.to_string())?
            };
            let truncated = max > 0 && matches.len() >= max;
            Ok(json!({
                "schema_version": vepo_core::SCHEMA_VERSION,
                "delta_id": delta_id,
                "observed_view": "bound_delta",
                "matches": matches,
                "complete": !truncated,
                "incomplete_reason": if truncated { Some("max_matches_reached") } else { None },
                "assumption_id": Value::Null
            }))
        }
        "vepo_find_files" => {
            let dref = resolve_default_delta(repo_root, args);
            let glob = args["glob"].as_str();
            let query = args["query"].as_str();
            let path_prefix = args["path_prefix"].as_str();
            let max_results = args["max_results"].as_u64().unwrap_or(100) as usize;
            let view = get_or_load_view(repo_root, store, cas, cached_view, &dref, op_id)?;
            let res = view
                .find_files(glob, query, path_prefix, max_results)
                .map_err(|e| e.to_string())?;
            let mut out = format!(
                "# {}/{} files (delta={dref}{})\n",
                res.files.len(),
                res.total_matched,
                if res.truncated { "; truncated" } else { "" }
            );
            for (p, from_delta) in &res.files {
                out.push_str(p);
                if *from_delta {
                    out.push_str(" [Δ]");
                }
                out.push('\n');
            }
            Ok(Value::String(out))
        }
        "vepo_edit" | "vepo_batch_edit" => {
            if name == "vepo_edit" {
                let delete = match args.get("delete") {
                    Some(v) => v.as_bool().ok_or("delete must be a boolean")?,
                    None => false,
                };
                let to = args
                    .get("rename_to")
                    .map(|v| v.as_str().ok_or("rename_to must be a string"))
                    .transpose()?;
                if delete || to.is_some() {
                    if (delete && to.is_some())
                        || ["content", "replace", "with", "splices"]
                            .iter()
                            .any(|k| args.get(*k).is_some())
                    {
                        return Err("choose exactly one edit mode".into());
                    }
                    let path = args["path"].as_str().ok_or("missing `path`")?;
                    return remove_or_rename(repo_root, store, args, path, to);
                }
                if let Some(splices) = args.get("splices") {
                    for (key, value) in args.as_object().ok_or("missing arguments")? {
                        match key.as_str() {
                            "delta" | "expected_delta_id" | "splices" => {}
                            "delete" | "submit" if value.as_bool() == Some(false) => {}
                            _ => return Err(format!("unsupported splice field: {key}")),
                        }
                    }
                    let delta = edit_target(repo_root, args)?;
                    let splice_args = json!({
                        "delta": delta,
                        "expected_delta_id": args["expected_delta_id"],
                        "edits": splices.clone(),
                    });
                    return dispatch_tool(
                        repo_root,
                        store,
                        cas,
                        cached_view,
                        inventory,
                        ToolCall {
                            name: "vepo_splice",
                            args: &splice_args,
                            op_id,
                            cancellation,
                        },
                    );
                }
            }
            use vepo_direct::literal;

            #[derive(Deserialize)]
            #[serde(deny_unknown_fields)]
            struct Batch {
                edits: Vec<literal::Edit>,
            }
            #[derive(Deserialize)]
            #[serde(deny_unknown_fields)]
            struct Request<T> {
                #[serde(rename = "delta")]
                _delta: Option<String>,
                expected_delta_id: Option<String>,
                message: Option<String>,
                #[serde(default)]
                submit: bool,
                #[serde(flatten)]
                body: T,
            }

            let dref = edit_target(repo_root, args)?;
            // A null guard must not turn into an unconditional write.
            if args.get("expected_delta_id").is_some_and(Value::is_null) {
                return Err("expected_delta_id must be a string".into());
            }
            let batch = name == "vepo_batch_edit";
            let (items, expected, message, submit) = if batch {
                let req = Request::<Batch>::deserialize(args).map_err(|e| e.to_string())?;
                (
                    req.body.edits,
                    req.expected_delta_id,
                    req.message,
                    req.submit,
                )
            } else {
                let req = Request::<literal::Edit>::deserialize(args).map_err(|e| e.to_string())?;
                (
                    vec![req.body],
                    req.expected_delta_id,
                    req.message,
                    req.submit,
                )
            };

            if submit && expected.is_none() {
                return Err("submit requires expected_delta_id".into());
            }
            let store = ensure_writable_store(repo_root, store)?;
            let parent = literal::resolve(store, &dref, expected.as_deref()).map_err(edit_error)?;
            let count = items.len();
            let default = if batch { "mcp batch edit" } else { "mcp edit" };
            let (next, files) = literal::apply(
                store,
                repo_root,
                &dref,
                &parent,
                items,
                Provenance::new("mcp", message.as_deref().unwrap_or(default)),
            )
            .map_err(edit_error)?;

            let mut digests = files
                .into_iter()
                .map(|(path, bytes)| (path, vepo_core::HashId::from_bytes(&bytes)));
            let mut result = if batch {
                json!({
                    "delta_id": next.id,
                    "parent_delta_id": parent.id,
                    "edits_applied": count,
                    "ops_count": next.ops.len(),
                    "digests": digests.collect::<BTreeMap<_, _>>()
                })
            } else {
                let (path, digest) = digests.next().expect("one published file");
                json!({
                    "delta_id": next.id,
                    "parent_delta_id": parent.id,
                    "digest": digest,
                    "ops_count": next.ops.len(),
                    "ops_for_path": next.ops.iter().filter(|o| o.path == path).collect::<Vec<_>>()
                })
            };
            // Publication succeeded. Preserve its exact ID even if the watcher is unavailable.
            if submit {
                result["submission"] = team::submit(store, &dref, next.id.as_str());
            }
            Ok(result)
        }
        "vepo_compose" => {
            #[derive(Deserialize)]
            #[serde(deny_unknown_fields)]
            struct Compose<'a> {
                #[serde(borrow)]
                deltas: Vec<&'a str>,
                as_ref: Option<&'a str>,
            }
            let Compose { deltas, as_ref } =
                Compose::deserialize(args).map_err(|e| e.to_string())?;
            if deltas.is_empty() || deltas.iter().any(|name| name.trim().is_empty()) {
                return Err("expected nonempty Delta names or IDs".into());
            }
            if args.get("as_ref").is_some_and(Value::is_null) {
                return Err("expected a Delta name".into());
            }
            if let Some(name) = as_ref {
                validate_output_name(name)?;
            }

            let store = ensure_writable_store(repo_root, store)?;
            // Protect inputs and merged bytes from GC until the exclusive name claim.
            // Do not resolve names again, even if a writer moves them during composition.
            let _publication = store.acquire_pub_lock().map_err(|e| e.to_string())?;
            let inputs = store.pin_inputs(&deltas).map_err(|e| e.to_string())?;
            for (name, input) in deltas.iter().zip(&inputs) {
                check_pinned_id(name, &input.id.0)?;
            }
            let composed =
                vepo_direct::compose_pinned(repo_root, store, &inputs, &deltas, None, "mcp")
                    .map_err(|e| e.to_string())?;
            let pinned: Vec<_> = inputs.iter().map(|d| &d.id).collect();
            let mut status = if composed.has_conflicts() {
                "conflicts"
            } else {
                "clean"
            };
            if let Some(name) = as_ref {
                match store.create_ref(name, &composed.id) {
                    Ok(()) => {}
                    Err(vepo_core::StoreError::RefExists(_)) => status = "ref_exists",
                    Err(e) => return Err(e.to_string()),
                }
            }
            Ok(json!({
                "delta_id": composed.id.0,
                "pinned_delta_ids": pinned,
                "base_oid": composed.base.git_oid,
                "as_ref": as_ref.filter(|_| status != "ref_exists"),
                "status": status,
                "clean": !composed.has_conflicts(),
                "ops_count": composed.ops.len(),
                "conflicts": composed.conflicts
            }))
        }
        "vepo_team_submit" => team::retry(ensure_writable_store(repo_root, store)?, args),
        "vepo_team_status" => team::status(ensure_writable_store(repo_root, store)?, args),
        "vepo_live" => {
            let cfg = verify::checked_config(repo_root)?;
            live::run(
                repo_root,
                maybe_open_existing_store(repo_root, store)?.ok_or("missing Vepo store")?,
                args,
                cancellation,
                cfg,
            )
        }
        "vepo_run" => {
            let cfg = verify::checked_config(repo_root)?;
            let virtual_run = args
                .get("virtual")
                .map(|v| v.as_bool().ok_or("virtual must be a boolean"))
                .transpose()?
                .unwrap_or(false);
            let installation = args
                .get("installation")
                .map(|id| id.as_str().ok_or("invalid installation ID"))
                .transpose()?;
            let diagnostic = virtual_run || installation.is_some();
            // A misspelled diagnostic option must not launch a native command.
            for field in args.as_object().ok_or("missing arguments")?.keys() {
                match field.as_str() {
                    "virtual" | "installation" | "draft_token" => {}
                    key if native_run_field(key) => {}
                    _ => return Err(format!("unknown run option: {field}")),
                }
            }
            // Only an omitted target can inherit the active Slot or environment.
            let explicit = args
                .get("delta")
                .map(|value| {
                    value
                        .as_str()
                        .filter(|s| !s.trim().is_empty())
                        .ok_or("invalid delta")
                })
                .transpose()?;
            if !diagnostic && args.get("draft_token").is_some() {
                return Err("draft_token requires installation or virtual true".into());
            }
            let dref = match explicit {
                Some(target) if diagnostic => target.to_owned(),
                _ => resolve_writable_delta(repo_root, args)?,
            };
            let store = if diagnostic {
                maybe_open_existing_store(repo_root, store)?.ok_or("missing Vepo store")?
            } else {
                ensure_writable_store(repo_root, store)?
            };
            let cmd_arr = args["command"].as_array().ok_or("missing `command`")?;
            let cmd: Vec<String> = cmd_arr
                .iter()
                .map(|v| {
                    v.as_str()
                        .map(str::to_string)
                        .ok_or("invalid command argument")
                })
                .collect::<Result<_, _>>()?;
            if cmd.is_empty() {
                return Err("`command` cannot be empty".into());
            }
            let capture = args
                .get("capture")
                .map(|v| v.as_bool().ok_or("capture must be a boolean"))
                .transpose()?
                .unwrap_or(true);
            let readonly_paths: Vec<String> = args
                .get("readonly_paths")
                .map(|v| serde_json::from_value(v.clone()))
                .transpose()
                .map_err(|e| format!("invalid readonly_paths: {e}"))?
                .unwrap_or_default();
            if diagnostic {
                let request = vepo_project::diagnostic::Request {
                    cancellation,
                    target: &dref,
                    draft_token: args
                        .get("draft_token")
                        .map(|s| s.as_str().ok_or("invalid draft token"))
                        .transpose()?,
                    installation,
                    command: &cmd,
                    capture,
                    readonly: readonly_paths,
                };
                let result =
                    vepo_project::diagnostic::run_configured(repo_root, store, request, &cfg)
                        .map_err(|e| format!("{e:#}"))?;
                return serde_json::to_value(result).map_err(|e| e.to_string());
            }
            run_in_delta_slot(
                repo_root,
                op_id,
                store,
                &dref,
                &cmd,
                if capture {
                    RunIntent::Capture
                } else {
                    RunIntent::Build
                },
                readonly_paths,
                &cfg,
            )
        }
        "vepo_export" => {
            let dref = resolve_writable_delta(repo_root, args)?;
            let store = ensure_writable_store(repo_root, store)?;
            let str_arg = |k: &str| {
                args[k]
                    .as_str()
                    .filter(|s| !s.is_empty())
                    .map(str::to_string)
            };
            let pr = args["pr"].as_bool().unwrap_or(false);
            let push = args["push"].as_bool().unwrap_or(false) || pr;
            let requested = str_arg("branch");
            if !push && requested.is_none() {
                return Err("missing `branch` (optional only with push or pr)".into());
            }
            let expected = vepo_project::lease_client::checkpoint_before_read(repo_root, &dref)?;
            let d = vepo_direct::literal::resolve(store, &dref, expected.as_deref())
                .map_err(|e| e.to_string())?;
            let branch = vepo_git::publish::export_branch(store, &dref, &d, requested.as_deref())
                .map_err(|e| e.to_string())?;
            let title = str_arg("title");
            let msg = str_arg("message")
                .or_else(|| title.clone())
                .unwrap_or_else(|| "Export from vepo".to_string());
            let remote = str_arg("remote").unwrap_or_else(|| "origin".to_string());
            let merge_parent = str_arg("merge_parent");
            if d.has_conflicts() {
                return Err(format!(
                    "UNRESOLVED_CONFLICTS: cannot export delta `{dref}` with {} unresolved conflict(s)",
                    d.conflicts.len()
                ));
            }
            let opts = vepo_git::publish::PublishOpts {
                branch: &branch,
                message: &msg,
                force: args["force"].as_bool().unwrap_or(false),
                append: args["append"].as_bool().unwrap_or(false),
                merge_parent: merge_parent.as_deref(),
                push,
                remote: &remote,
                pr: pr.then(|| vepo_git::publish::PrOpts {
                    title,
                    body: args["body"].as_str().map(str::to_string),
                    base: str_arg("base"),
                    draft: args["draft"].as_bool().unwrap_or(false),
                }),
                untrusted: true,
            };
            let o = vepo_git::publish::export_and_publish(repo_root, store, &d, &opts)
                .map_err(|e| e.to_string())?;
            if let Some(err) = &o.pr_error {
                return Err(format!(
                    "exported and pushed `{}` ({}) but no pull request was opened: {err}",
                    o.branch,
                    &o.commit[..o.commit.len().min(12)]
                ));
            }
            Ok(json!({
                "branch": o.branch,
                "commit_oid": o.commit,
                "pushed": o.pushed,
                "remote": o.remote,
                "pr_url": o.pr_url,
                "pr_existed": o.pr_existed,
            }))
        }
        "vepo_status" => {
            if args
                .get("wait_for_integration")
                .is_some_and(|v| !v.is_boolean())
            {
                return Err("wait_for_integration must be boolean".into());
            }
            let requested = args
                .get("target_ref")
                .map(|v| {
                    v.as_str()
                        .filter(|s| !s.trim().is_empty())
                        .ok_or("target_ref must be a nonempty Git ref")
                })
                .transpose()?;
            let mut target = vepo_git::advance::Target::resolve(repo_root, requested);
            if args.get("summary").is_some_and(|v| !v.is_boolean()) {
                return Err("summary must be boolean".into());
            }
            if args["summary"] == true {
                let store = VepoStore::open_repo_readonly(repo_root).map_err(|e| e.to_string())?;
                let report = vepo_core::status_summary::StatusSummary::load_with_cache(
                    repo_root,
                    &store,
                    current_head(repo_root).map_err(|e| e.to_string())?,
                    target.reference,
                    target.oid,
                    inventory,
                )
                .map_err(|e| e.to_string())?;
                return serde_json::to_value(report).map_err(|e| e.to_string());
            }
            let head = current_head(repo_root).unwrap_or_default();
            let Some(store) = maybe_open_existing_store(repo_root, store)? else {
                return Ok(without_store(
                    repo_root,
                    json!({
                        "repo": repo_root.display().to_string(),
                        "head": head,
                        "target_ref": target.reference,
                        "target_oid": target.oid,
                        "deltas": []
                    }),
                ));
            };
            let refs = vepo_git::status::SavedRefs::load(store).map_err(|e| e.to_string())?;
            let mut deltas = Vec::with_capacity(refs.entries.len());
            let mut snapshot = vepo_git::status::HeadStatus::for_report(repo_root, store, &head);
            for (n, id) in &refs.entries {
                let d = store.get_delta(id).map_err(|e| e.to_string())?;
                let status = snapshot.classify(&d);
                let rel = &status.relation;
                let against = if target.oid.as_deref() == Some(head.as_str()) {
                    rel.clone()
                } else {
                    target.relation(&d.base.git_oid)
                };
                deltas.push(json!({
                    "name": n,
                    "delta_id": id.0,
                    "base_oid": d.base.git_oid,
                    "ops": d.ops.len(),
                    "conflicts": d.conflicts.len(),
                    "behind_head": status.behind_head,
                    "landed": status.landed,
                    "rebase_recommended": status.rebase_recommended,
                    "base_relation": rel.label(),
                    "base_commits_ahead": rel.ahead_count(),
                    "base_commits_behind": rel.behind_count(),
                    "target_relation": against.label(),
                    "target_commits_ahead": against.ahead_count(),
                    "target_commits_behind": against.behind_count(),
                    "target_advanced": against.is_behind(),
                }));
            }
            drop(refs);
            Ok(json!({
                "repo": repo_root.display().to_string(),
                "head": head,
                "target_ref": target.reference,
                "target_oid": target.oid,
                "deltas": deltas
            }))
        }
        "vepo_diff" => {
            let dref = resolve_writable_delta(repo_root, args)?;
            let Some(store) = maybe_open_existing_store(repo_root, store)? else {
                return Err(format!(
                    "delta `{dref}` not found ({})",
                    no_store_reason(repo_root)
                ));
            };
            let filter: Vec<String> = args["paths"]
                .as_array()
                .map(|a| {
                    a.iter()
                        .filter_map(|v| v.as_str().map(str::to_string))
                        .collect()
                })
                .unwrap_or_default();
            let d = store.resolve(&dref).map_err(|e| e.to_string())?;
            let view = VirtualView::for_delta(repo_root, &d, store.cas());
            let mut diffs = Vec::new();
            for path in view.touched_paths() {
                if !filter.is_empty()
                    && !filter.iter().any(|f| {
                        path == *f || path.starts_with(&format!("{}/", f.trim_end_matches('/')))
                    })
                {
                    continue;
                }
                let base_str = vepo_direct::read_base_file(repo_root, Some(&d.base.git_oid), &path)
                    .map_err(|e| e.to_string())?
                    .map(|(b, _)| String::from_utf8_lossy(&b).to_string())
                    .unwrap_or_default();
                let new_str = view
                    .read_file(&path)
                    .map_err(|e| e.to_string())?
                    .map(|(b, _)| String::from_utf8_lossy(&b).to_string())
                    .unwrap_or_default();
                let diff = similar::TextDiff::from_lines(&base_str, &new_str);
                let unified = format!("{}", diff.unified_diff().context_radius(3));
                diffs.push(json!({ "path": path, "unified_diff": unified }));
            }
            Ok(json!({
                "delta_id": d.id.0,
                "ops_count": d.ops.len(),
                "conflicts_count": d.conflicts.len(),
                "diffs": diffs
            }))
        }
        "vepo_conflicts" => {
            let dref = resolve_writable_delta(repo_root, args)?;
            let Some(store) = maybe_open_existing_store(repo_root, store)? else {
                return Err(format!(
                    "delta `{dref}` not found ({})",
                    no_store_reason(repo_root)
                ));
            };
            let d = store.resolve(&dref).map_err(|e| e.to_string())?;
            Ok(json!({ "delta_id": d.id.0, "conflicts": d.conflicts }))
        }
        "vepo_resolve" => {
            let dref = resolve_writable_delta(repo_root, args)?;
            if args.get("conflict_id").and_then(Value::as_str).is_none() {
                let Some(store) = maybe_open_existing_store(repo_root, store)? else {
                    return Err(format!(
                        "delta `{dref}` not found ({})",
                        no_store_reason(repo_root)
                    ));
                };
                let d = store.resolve(&dref).map_err(|e| e.to_string())?;
                return Ok(json!({ "delta_id": d.id.0, "conflicts": d.conflicts }));
            }
            let store = ensure_writable_store(repo_root, store)?;
            let cid = args["conflict_id"]
                .as_str()
                .ok_or("missing `conflict_id`")?;
            let side = args
                .get("side")
                .map(|v| {
                    v.as_u64()
                        .and_then(|i| usize::try_from(i).ok())
                        .ok_or("invalid side index")
                })
                .transpose()?;
            let drop_it = args
                .get("drop")
                .map(|v| v.as_bool().ok_or("invalid drop flag"))
                .transpose()?
                .unwrap_or(false);
            let resolved = vepo_direct::resolve_named_conflict(
                store,
                repo_root,
                &dref,
                cid,
                side,
                drop_it,
                Provenance::new("mcp", format!("resolve conflict {cid}")),
            )
            .map_err(|e| e.to_string())?;
            Ok(json!({
                "delta_id": resolved.id.0,
                "remaining_conflicts": resolved.conflicts.len()
            }))
        }
        "vepo_verify" | "vepo_check" => {
            let cfg = verify::checked_config(repo_root)?;
            verify::run(
                repo_root,
                ensure_writable_store(repo_root, store)?,
                call,
                cfg,
            )
        }
        "vepo_rm" => {
            let path = args["path"].as_str().ok_or("missing `path`")?;
            remove_or_rename(repo_root, store, args, path, None)
        }
        "vepo_mv" => {
            let from = args["from"].as_str().ok_or("missing `from`")?;
            let to = args["to"].as_str().ok_or("missing `to`")?;
            remove_or_rename(repo_root, store, args, from, Some(to))
        }
        "vepo_rewind" => {
            let dref = resolve_writable_delta(repo_root, args)?;
            let store = ensure_writable_store(repo_root, store)?;
            let steps = args["steps"].as_u64().unwrap_or(1) as usize;
            let d = store.rewind(&dref, steps).map_err(|e| e.to_string())?;
            Ok(
                json!({ "schema_version": vepo_core::SCHEMA_VERSION, "delta_id": d.id.0, "ops_count": d.ops.len() }),
            )
        }
        "vepo_redo" => {
            let dref = resolve_writable_delta(repo_root, args)?;
            let store = ensure_writable_store(repo_root, store)?;
            match store.redo_op(&dref).map_err(|e| e.to_string())? {
                Some((prev, next)) => Ok(json!({
                    "schema_version": vepo_core::SCHEMA_VERSION,
                    "ref": dref,
                    "previous_delta_id": prev.0,
                    "delta_id": next.0,
                })),
                None => Ok(json!({
                    "schema_version": vepo_core::SCHEMA_VERSION,
                    "ref": dref,
                    "redone": false,
                })),
            }
        }
        "vepo_drop" => {
            // Spec §1.2 & §5.1: destructive `vepo_drop` NEVER inherits an implicit target.
            let dref = args["delta"]
                .as_str()
                .filter(|s| !s.is_empty())
                .ok_or("TARGET_REQUIRED: `vepo_drop` requires an explicit `delta` ref")?;
            let store = ensure_writable_store(repo_root, store)?;
            let Some(initial) = store.get_ref_id(dref).map_err(|e| e.to_string())? else {
                if vepo_core::looks_like_delta_id(dref) {
                    return Err(
                        "IMMUTABLE_TARGET: cannot drop a bare delta_id; specify a ref".into(),
                    );
                }
                return Err(format!("UNKNOWN_REF: ref `{dref}` not found"));
            };
            // Spec §3.3: refuse while the Delta's open Slot holds unsaved work, unless `force`
            // (which saves it as `recovered/<ref>-<time>` first). A saved Slot is closed.
            let force = args["force"].as_bool().unwrap_or(false);
            let prep = vepo_project::lease_client::prepare_drop(repo_root, store, dref, force)?;
            let last_id = prep
                .finish_drop(store, dref, &initial)
                .map_err(|e| format!("{e}{}", prep.recovery_notice()))?
                .ok_or_else(|| {
                    format!(
                        "UNKNOWN_REF: ref `{dref}` not found.{}",
                        prep.recovery_notice()
                    )
                })?;
            Ok(json!({
                "schema_version": vepo_core::SCHEMA_VERSION,
                "dropped_ref": dref,
                "last_delta_id": last_id,
                "closed_slot": prep.closed_slot,
                "recovered_ref": prep.recovered_ref,
                "preserved_dir": prep.preserved_dir,
                "preserved_paths": prep.preserved_paths,
            }))
        }
        "vepo_log" => {
            let store = maybe_open_existing_store(repo_root, store)?
                .ok_or("NOT_INITIALIZED: run `vepo init` first")?;
            let limit = args["limit"].as_u64().unwrap_or(20) as usize;
            if args["all_dangling"].as_bool().unwrap_or(false) {
                let entries: Vec<Value> = store
                    .list_dangling_deltas(limit)
                    .map_err(|e| e.to_string())?
                    .into_iter()
                    .map(|(id, ts)| json!({ "delta_id": id.0, "created_at": ts }))
                    .collect();
                return Ok(
                    json!({ "schema_version": vepo_core::SCHEMA_VERSION, "entries": entries }),
                );
            }
            let dref = resolve_explicit_or_env_or_slot_delta(repo_root, args)
                .ok_or("TARGET_REQUIRED: specify `delta`")?;
            let hist = store.history(&dref, limit).map_err(|e| e.to_string())?;
            let entries: Vec<Value> = hist
                .into_iter()
                .map(|d| {
                    json!({
                        "delta_id": d.id.0,
                        "base_oid": d.base.git_oid,
                        "ops_count": d.ops.len(),
                        "message": d.provenance.message,
                    })
                })
                .collect();
            Ok(json!({ "schema_version": vepo_core::SCHEMA_VERSION, "entries": entries }))
        }
        other => Err(format!("Unknown tool: {other}")),
    }
}

type CachedFileEntry = Option<(Vec<u8>, Option<String>)>;

struct CachedView<'a> {
    delta_id: String,
    view: VirtualView<'a>,
    file_cache: std::collections::HashMap<String, CachedFileEntry>,
}

fn resolve_explicit_or_env_or_slot_delta(repo_root: &Path, args: &Value) -> Option<String> {
    // Spec §1.2 & §5.1 #6: explicit > .vepo-slot-meta > VEPO_DELTA > VEPO_TASK
    args["delta"]
        .as_str()
        .filter(|s| !s.is_empty())
        .map(str::to_string)
        .or_else(|| {
            std::env::current_dir()
                .ok()
                .and_then(|cwd| {
                    vepo_project::lease_client::discover_slot_meta_for_repo(&cwd, repo_root)
                })
                .map(|m| m.delta)
                .filter(|s| !s.is_empty())
        })
        .or_else(|| std::env::var("VEPO_DELTA").ok().filter(|s| !s.is_empty()))
        .or_else(|| std::env::var("VEPO_TASK").ok().filter(|s| !s.is_empty()))
}

fn resolve_default_delta(repo_root: &Path, args: &Value) -> String {
    resolve_explicit_or_env_or_slot_delta(repo_root, args).unwrap_or_else(|| "HEAD".to_string())
}

fn resolve_writable_delta(repo_root: &Path, args: &Value) -> Result<String, String> {
    let delta = resolve_explicit_or_env_or_slot_delta(repo_root, args).ok_or_else(|| {
        "TARGET_REQUIRED: missing `delta` (pass `delta`, run inside a bound workspace, or set `VEPO_DELTA`)".to_string()
    })?;
    if delta == "HEAD" {
        return Err(
            "IMMUTABLE_TARGET: cannot target read-only Git `HEAD` for delta operation; specify a named ref"
                .to_string(),
        );
    }
    // Delta ID syntax is refused unless a ref of exactly that name already exists (one made
    // before such names were reserved).
    if vepo_core::looks_like_delta_id(&delta) && !is_existing_ref(repo_root, &delta)? {
        return Err(format!(
            "IMMUTABLE_TARGET: `{delta}` is an immutable delta_id; create a ref with `vepo fork {delta} <ref>` (MCP: vepo_delta_create with `from`)"
        ));
    }
    Ok(delta)
}

fn is_existing_ref(repo_root: &Path, name: &str) -> Result<bool, String> {
    use vepo_core::StoreError;
    match VepoStore::open_repo_readonly(repo_root) {
        Ok(store) => store
            .get_ref_id(name)
            .map(|id| id.is_some())
            .map_err(|e| e.to_string()),
        Err(StoreError::NotInitialized(_) | StoreError::NotInitializedLinkedWorktree { .. }) => {
            Ok(false)
        }
        Err(e) => Err(e.to_string()),
    }
}

fn get_or_load_cached<'a, 'b>(
    repo_root: &Path,
    store: &mut Option<VepoStore>,
    cas: &'a CasStore,
    cache: &'b mut Option<CachedView<'a>>,
    dref: &str,
    op_id: &str,
) -> Result<&'b mut CachedView<'a>, String> {
    let is_born_git_head =
        dref == "HEAD" && matches!(current_head(repo_root), Ok(ref oid) if oid != "UNBORN");

    // Only a born Git HEAD takes precedence over a Delta. Every other
    // target needs a reliable store lookup before falling back to Git.
    let store = if is_born_git_head {
        None
    } else {
        maybe_open_existing_store(repo_root, store)?
    };

    // Sync any dirty shell edits from an active leased slot before resolving non-Git-HEAD targets.
    if !is_born_git_head {
        match vepo_project::lease_client::checkpoint_active_lease_with_parent(
            repo_root,
            dref,
            std::time::Duration::from_millis(2000),
            Some(op_id),
        ) {
            vepo_project::lease_client::LeaseCheckpointOutcome::NoActiveLease
            | vepo_project::lease_client::LeaseCheckpointOutcome::Ok { .. } => {}
            vepo_project::lease_client::LeaseCheckpointOutcome::Failed(detail) => {
                return Err(format!(
                    "Live checkpoint failed. Inspect the slot or retry before relying on these results. ({detail})"
                ));
            }
            vepo_project::lease_client::LeaseCheckpointOutcome::TimedOut => {
                return Err(
                    "Live checkpoint timed out. The lease may still save pending edits. Check the ref and Slot state. If the lease responds, sync the owning Slot and verify the saved revision before retrying."
                        .to_string(),
                );
            }
        }
    }

    match vepo_git::read_target::resolve_read_target(repo_root, store, dref) {
        Ok(vepo_git::read_target::ResolvedReadTarget::Delta(d)) => {
            check_pinned_id(dref, &d.id.0)?;
            if cache.as_ref().is_some_and(|c| c.delta_id == d.id.0) {
                return Ok(cache.as_mut().unwrap());
            }
            let view = VirtualView::for_delta(repo_root, &d, cas);
            *cache = Some(CachedView {
                delta_id: d.id.0,
                view,
                file_cache: std::collections::HashMap::new(),
            });
            Ok(cache.as_mut().unwrap())
        }
        Ok(vepo_git::read_target::ResolvedReadTarget::GitCommit(oid)) => {
            let cache_key = format!("git:{oid}");
            if cache.as_ref().is_some_and(|c| c.delta_id == cache_key) {
                return Ok(cache.as_mut().unwrap());
            }
            let d = vepo_core::Delta::new(
                vec![],
                BaseRef {
                    repo_root: repo_root.display().to_string(),
                    git_oid: oid,
                },
                vec![],
                vec![],
                Provenance::new("git-ro", format!("read-only git rev {dref}")),
            );
            let view = VirtualView::for_delta(repo_root, &d, cas);
            *cache = Some(CachedView {
                delta_id: cache_key,
                view,
                file_cache: std::collections::HashMap::new(),
            });
            Ok(cache.as_mut().unwrap())
        }
        // Only a target that resolved to nothing is "not found". A store that could not be
        // read, or a Delta row that could not be decoded, keeps its own error.
        // An ambiguous Delta ID prefix keeps its `AMBIGUOUS_TARGET` code at the front.
        Err(e) if e.starts_with("AMBIGUOUS_TARGET") => Err(e),
        Err(e) if !vepo_git::read_target::is_not_found(&e) => {
            Err(format!("cannot resolve `{dref}`: {e}"))
        }
        Err(_) => {
            let env_delta = std::env::var("VEPO_DELTA").unwrap_or_default();
            let env_task = std::env::var("VEPO_TASK").unwrap_or_default();
            let env_slot = std::env::var("VEPO_SLOT_DIR").unwrap_or_default();
            Err(format!(
                "delta or git ref not found: `{dref}` (repo={}, VEPO_DELTA={env_delta:?}, VEPO_TASK={env_task:?}, VEPO_SLOT_DIR={env_slot:?})",
                repo_root.display()
            ))
        }
    }
}

fn get_or_load_view<'a, 'b>(
    repo_root: &Path,
    store: &mut Option<VepoStore>,
    cas: &'a CasStore,
    cache: &'b mut Option<CachedView<'a>>,
    dref: &str,
    op_id: &str,
) -> Result<&'b VirtualView<'a>, String> {
    Ok(&get_or_load_cached(repo_root, store, cas, cache, dref, op_id)?.view)
}

struct RpcCall<'a> {
    inventory: Option<&'a mut vepo_core::store::InventoryCache>,
    id: Value,
    method: &'a str,
    params: &'a Value,
    cancellation: Option<&'a AtomicBool>,
    integration: Option<&'a flow::Flow>,
}
fn handle_rpc_request<'a>(
    repo_root: &Path,
    store: &mut Option<VepoStore>,
    cas: &'a CasStore,
    cached_view: &mut Option<CachedView<'a>>,
    call: RpcCall<'_>,
) -> JsonRpcResp {
    let RpcCall {
        inventory,
        id,
        method,
        params,
        cancellation,
        integration,
    } = call;
    #[cfg(test)]
    {
        static TEST_DATA_DIR: std::sync::OnceLock<std::path::PathBuf> = std::sync::OnceLock::new();
        if std::env::var_os("VEPO_DATA_DIR").is_none() {
            let dir = TEST_DATA_DIR.get_or_init(|| {
                let p = std::env::temp_dir()
                    .join(format!("vepo-mcp-test-events-{}", std::process::id()));
                let _ = std::fs::create_dir_all(&p);
                p
            });
            std::env::set_var("VEPO_DATA_DIR", dir);
        }
    }
    match method {
        "initialize" => {
            let mut result = json!({
                "protocolVersion": "2024-11-05",
                "capabilities": { "tools": {} },
                "serverInfo": { "name": "vepo", "version": env!("CARGO_PKG_VERSION") }
            });
            // Slot guidance only when this server really runs in a Slot; everywhere else the
            // response is unchanged from before it existed.
            let guidance = std::env::current_dir().ok().and_then(|cwd| {
                vepo_project::slot_guidance::slot_guidance_for_cwd(&cwd, &|k| std::env::var_os(k))
            });
            if let Some(g) = guidance {
                result["instructions"] = json!(g);
            }
            JsonRpcResp {
                jsonrpc: "2.0",
                id,
                result: Some(result),
                error: None,
            }
        }
        "ping" => JsonRpcResp {
            jsonrpc: "2.0",
            id,
            result: Some(json!({})),
            error: None,
        },
        "tools/list" => {
            if params.get("cursor").is_some() {
                return JsonRpcResp {
                    jsonrpc: "2.0",
                    id,
                    result: None,
                    error: Some(json!({"code":-32602,"message":"invalid tools cursor"})),
                };
            }
            JsonRpcResp {
                jsonrpc: "2.0",
                id,
                result: Some(json!({"tools": tool_definitions()})),
                error: None,
            }
        }
        "tools/call" => {
            let Some(name) = params
                .get("name")
                .and_then(|v| v.as_str())
                .filter(|s| !s.is_empty())
            else {
                return JsonRpcResp {
                    jsonrpc: "2.0",
                    id,
                    result: None,
                    error: Some(json!({
                        "code": -32602,
                        "message": "Invalid params: `name` must be a non-empty string"
                    })),
                };
            };
            let args = match params.get("arguments") {
                None | Some(Value::Null) => &json!({}),
                Some(v @ Value::Object(_)) => v,
                Some(_) => {
                    return JsonRpcResp {
                        jsonrpc: "2.0",
                        id,
                        result: None,
                        error: Some(json!({
                            "code": -32602,
                            "message": "Invalid params: `arguments` must be an object"
                        })),
                    };
                }
            };
            let op_id = vepo_core::events::new_op_id();
            let t0 = std::time::Instant::now();
            let tool_kind = vepo_core::events::McpToolKind::from_tool_name(name);
            // Diagnostic arguments and errors may contain private commands or draft tokens.
            let trace = !matches!(
                name,
                "vepo_live"
                    | "vepo_verify"
                    | "vepo_check"
                    | "vepo_team"
                    | "vepo_team_submit"
                    | "vepo_team_status"
            ) && args.get("submit") != Some(&Value::Bool(true))
                && (name != "vepo_run"
                    || args
                        .as_object()
                        .is_some_and(|fields| fields.keys().all(|key| native_run_field(key))));
            let matrix = if name == "vepo_status" {
                integration_only(args)
            } else {
                Ok(false)
            };
            let mut res = match &matrix {
                Err(e) => Err(e.clone()),
                Ok(true) => match (integration, store.as_ref()) {
                    (None, _) => Err("integration_only requires --integrate".into()),
                    (_, None) => Err("integration store unavailable".into()),
                    (Some(flow), Some(store)) => flow.matrix_snapshot(store),
                },
                Ok(false) => dispatch_tool(
                    repo_root,
                    store,
                    cas,
                    cached_view,
                    inventory,
                    ToolCall {
                        name,
                        args,
                        op_id: &op_id,
                        cancellation,
                    },
                ),
            };
            // Trace and render the same final result, including any integration feedback.
            if let (Some(flow), Ok(value)) = (integration, &mut res) {
                if value.is_object()
                    && !cancellation.is_some_and(|flag| flag.load(Ordering::Acquire))
                {
                    flow.attach(store.as_ref(), params, value);
                }
            }
            if matrix == Ok(true) {
                // The plan snapshot is internal. Never expose it as a partial
                // repository status, including when the waiter was cancelled.
                res = res.and_then(|mut value| match value.get_mut("integration") {
                    Some(report) => Ok(json!({"integration":report.take()})),
                    None => Err("integration wait cancelled".into()),
                });
            }
            let duration_us = t0.elapsed().as_micros() as u64;
            match res {
                Ok(val) => {
                    vepo_core::events::record_mcp_tool(
                        Some(repo_root),
                        &op_id,
                        tool_kind,
                        vepo_core::events::Outcome::Ok,
                        duration_us,
                    );
                    let text = match &val {
                        Value::String(s) => s.clone(),
                        other => serde_json::to_string(other).unwrap_or_default(),
                    };
                    if trace {
                        vepo_core::trace::record_mcp(
                            Some(repo_root),
                            name,
                            args,
                            true,
                            Some(&text),
                            None,
                            duration_us,
                        );
                    }
                    // Keep text for existing clients. MCP structured results must be objects.
                    let mut result = json!({"content": [{"type": "text", "text": text}]});
                    if val.is_object() {
                        result["structuredContent"] = val;
                    }
                    JsonRpcResp {
                        jsonrpc: "2.0",
                        id,
                        result: Some(result),
                        error: None,
                    }
                }
                Err(msg) => {
                    vepo_core::events::record_mcp_tool(
                        Some(repo_root),
                        &op_id,
                        tool_kind,
                        vepo_core::events::Outcome::from_error_message(&msg),
                        duration_us,
                    );
                    if trace {
                        vepo_core::trace::record_mcp(
                            Some(repo_root),
                            name,
                            args,
                            false,
                            None,
                            Some(&msg),
                            duration_us,
                        );
                    }
                    let code = match msg.split_once(':') {
                        Some((
                            code @ ("STALE_READ" | "TARGET_REQUIRED" | "IMMUTABLE_TARGET"),
                            _,
                        )) => code,
                        _ => "TOOL_ERROR",
                    };
                    JsonRpcResp {
                        jsonrpc: "2.0",
                        id,
                        result: Some(json!({
                            "isError": true,
                            "structuredContent": {"code": code, "message": msg},
                            "content": [{ "type": "text", "text": msg }]
                        })),
                        error: None,
                    }
                }
            }
        }
        other => JsonRpcResp {
            jsonrpc: "2.0",
            id,
            result: None,
            error: Some(json!({ "code": -32601, "message": format!("Unknown method: {other}") })),
        },
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::process::Command;

    #[test]
    fn integration_only_is_explicit_and_requires_a_plan_wait() {
        assert_eq!(integration_only(&json!({})), Ok(false));
        assert_eq!(
            integration_only(&json!({"integration_only":false})),
            Ok(false)
        );
        let args = json!({"wait_for_integration":true,"integration_only":true});
        assert_eq!(integration_only(&args), Ok(true));
        for invalid in [
            json!({"integration_only":true}),
            json!({"integration_only":"true","wait_for_integration":true}),
            json!({"integration_only":true,"wait_for_integration":true,"summary":true}),
            json!({"integration_only":true,"wait_for_integration":true,"target_ref":"refs/heads/main"}),
        ] {
            assert!(integration_only(&invalid).is_err());
        }
        let root = std::env::temp_dir().join(format!("vepo-matrix-test-{}", std::process::id()));
        let cas = CasStore::open_readonly(root.join("missing-integration-test-store"));
        let response = handle_rpc_request(
            &root,
            &mut None,
            &cas,
            &mut None,
            json!(1),
            "tools/call",
            &json!({"name":"vepo_status","arguments":args}),
        );
        let result = response.result.unwrap();
        assert_eq!(result["isError"], true);
        assert!(result["structuredContent"]["message"]
            .as_str()
            .unwrap()
            .contains("--integrate"));
    }

    fn handle_rpc_request<'a>(
        repo_root: &Path,
        store: &mut Option<VepoStore>,
        cas: &'a CasStore,
        cached_view: &mut Option<CachedView<'a>>,
        id: Value,
        method: &str,
        params: &Value,
    ) -> JsonRpcResp {
        super::handle_rpc_request(
            repo_root,
            store,
            cas,
            cached_view,
            RpcCall {
                id,
                method,
                params,
                cancellation: None,
                integration: None,
                inventory: None,
            },
        )
    }
    fn dispatch_tool<'a>(
        repo_root: &Path,
        store: &mut Option<VepoStore>,
        cas: &'a CasStore,
        cached_view: &mut Option<CachedView<'a>>,
        name: &str,
        args: &Value,
        op_id: &str,
    ) -> Result<Value, String> {
        super::dispatch_tool(
            repo_root,
            store,
            cas,
            cached_view,
            None,
            ToolCall {
                name,
                args,
                op_id,
                cancellation: None,
            },
        )
    }
    #[test]
    fn linked_worktree_without_a_store_names_the_main_checkout_store() {
        let root = std::env::temp_dir().join(format!(
            "vepo-mcp-linked-wt-{}-{}",
            std::process::id(),
            std::time::SystemTime::now()
                .duration_since(std::time::UNIX_EPOCH)
                .unwrap()
                .as_nanos()
        ));
        std::fs::create_dir_all(root.join("main")).unwrap();
        let root = root.canonicalize().unwrap();
        let main = root.join("main");
        let wt = root.join("wt");
        let git = |dir: &Path, args: &[&str]| {
            let out = Command::new("git")
                .args(args)
                .current_dir(dir)
                .output()
                .unwrap();
            assert!(out.status.success(), "git {args:?}");
        };
        git(&main, &["init", "-q", "-b", "main"]);
        git(
            &main,
            &[
                "-c",
                "user.name=vepo",
                "-c",
                "user.email=mcp@vepo.test",
                "commit",
                "-q",
                "--allow-empty",
                "-m",
                "one",
            ],
        );
        git(
            &main,
            &["worktree", "add", "-q", "-b", "wt", wt.to_str().unwrap()],
        );

        let call = |dir: &Path, name: &str, args: Value| {
            let mut store = None;
            let cas = CasStore::open_readonly(dir.join(".vepo").join("objects"));
            dispatch_tool(dir, &mut store, &cas, &mut None, name, &args, "op")
        };

        // Neither checkout initialised: results and messages as before.
        assert_eq!(
            call(&wt, "vepo_delta_list", json!({})).unwrap(),
            json!({ "deltas": [] })
        );
        assert_eq!(
            call(&wt, "vepo_diff", json!({ "delta": "d" })).unwrap_err(),
            "delta `d` not found (repo not initialized with vepo)"
        );

        VepoStore::init(&main).unwrap();
        let listed = call(&wt, "vepo_delta_list", json!({})).unwrap();
        assert_eq!(listed["deltas"], json!([]));
        let note = listed["note"].as_str().unwrap();
        let expected = format!("`vepo -C {} mcp`", main.display());
        assert!(note.contains(&expected), "{note}");
        let status = call(&wt, "vepo_status", json!({})).unwrap();
        assert_eq!(status["note"], listed["note"]);
        for tool in ["vepo_diff", "vepo_conflicts"] {
            let err = call(&wt, tool, json!({ "delta": "d" })).unwrap_err();
            assert!(
                err.starts_with("delta `d` not found (no vepo store in this linked Git worktree")
                    && err.contains(&expected),
                "{err}"
            );
        }

        // The main checkout itself is unaffected.
        assert_eq!(
            call(&main, "vepo_delta_list", json!({})).unwrap(),
            json!({ "deltas": [] })
        );
        assert!(call(&main, "vepo_status", json!({})).unwrap()["note"].is_null());
        let _ = std::fs::remove_dir_all(&root);
    }

    #[test]
    fn virtual_source_mcp_frame_bound() {
        let mut frames = &b"{}\n{}"[..];
        assert_eq!(read_frame(&mut frames).unwrap().unwrap(), "{}\n");
        assert_eq!(read_frame(&mut frames).unwrap().unwrap(), "{}");
        assert!(read_frame(&mut frames).unwrap().is_none());
        assert_eq!(
            read_frame(&mut io::BufReader::new(io::repeat(b' ')))
                .unwrap_err()
                .kind(),
            io::ErrorKind::InvalidData
        );
    }

    #[test]
    fn virtual_source_mcp_connection_failure() {
        let mut c = Connection::default();
        let first = c.register(json!(1)).unwrap();
        drop(c.register(json!(2)).unwrap());
        let last = c.register(json!(3)).unwrap();
        assert_eq!(c.calls.len(), 2);
        c.close();
        assert!(first.load(Ordering::Acquire));
        assert!(last.load(Ordering::Acquire));
        assert!(c.register(json!(4)).is_none());
    }

    #[cfg(unix)]
    #[test]
    fn peer_disconnect_closes_descriptors_and_cancels_only_local_requests() {
        let (server, mut remote) = std::os::unix::net::UnixStream::pair().unwrap();
        let _control = server.try_clone().unwrap();
        let client = Client {
            peer: Some(server),
            ..Client::default()
        };
        let sibling = Client::default();
        let register = |c: &Client| c.connection.lock().unwrap().register(json!(1)).unwrap();
        let local = register(&client);
        let other = register(&sibling);
        client.close();
        assert!(local.load(Ordering::Acquire));
        assert!(!other.load(Ordering::Acquire));
        remote.set_nonblocking(true).unwrap();
        assert_eq!(io::Read::read(&mut remote, &mut [0]).unwrap(), 0);
    }

    #[test]
    fn virtual_source_live_mcp_discovery() {
        let root = Path::new(".");
        let cas = CasStore::open_readonly(root.join(".vepo/objects"));
        let list = |p: Value| {
            handle_rpc_request(root, &mut None, &cas, &mut None, json!(1), "tools/list", &p)
        };
        let first = list(json!({})).result.unwrap();
        let tools = first["tools"].as_array().unwrap();
        assert_eq!(tools.len(), 19, "expected single-page <=20 MCP catalog");
        assert!(first.get("nextCursor").is_none());
        assert!(tools.iter().any(|t| t["name"] == "vepo_variant_group"
            && t["inputSchema"]["properties"]["action"]["enum"]
                == json!(["list", "show", "read_batch", "retain", "promote"])
            && t["inputSchema"]["additionalProperties"] == false));
        assert!(tools.iter().any(|t| t["name"] == "vepo_run"
            && t["inputSchema"]["properties"]["virtual"]["type"] == "boolean"
            && t["inputSchema"]["additionalProperties"] == false
            && t["inputSchema"]["properties"].get("sdk_build").is_none()));
        let delta = tools.iter().find(|t| t["name"] == "vepo_delta").unwrap();
        let props = &delta["inputSchema"]["properties"];
        assert_eq!(props["names"]["items"]["type"], "string");
        assert_eq!(props["names"]["uniqueItems"], true);
        assert_eq!(props["expected_delta_id"]["pattern"], "^[0-9a-f]{64}$");
        assert!(!tools.iter().any(|t| t["name"] == "vepo_delta_create"));
        for expected in ["vepo_live", "vepo_team", "vepo_delta", "vepo_resolve"] {
            assert!(
                tools.iter().any(|t| t["name"] == expected),
                "missing consolidated tool {expected}"
            );
        }
        assert!(list(json!({"cursor":"invalid"})).error.is_some());
    }

    static ENV_LOCK: std::sync::Mutex<()> = std::sync::Mutex::new(());

    // A fixture exercising the unbound HEAD default must not inherit the
    // outer "vepo check" job's author. Hold ENV_LOCK until restoration.
    struct Unbound([(&'static str, Option<std::ffi::OsString>); 2]);

    impl Unbound {
        fn fixture(_lock: &std::sync::MutexGuard<'_, ()>) -> Self {
            Self(["VEPO_DELTA", "VEPO_TASK"].map(|key| {
                let old = std::env::var_os(key);
                std::env::remove_var(key);
                (key, old)
            }))
        }
    }

    impl Drop for Unbound {
        fn drop(&mut self) {
            for (key, old) in &self.0 {
                if let Some(value) = old {
                    std::env::set_var(key, value);
                }
            }
        }
    }

    #[test]
    fn mcp_ping_invalid_params_unknown_method_and_vepo_toml_loading() {
        let dir = std::env::temp_dir().join(format!(
            "vepo-mcp-ut-{}",
            std::time::SystemTime::now()
                .duration_since(std::time::UNIX_EPOCH)
                .unwrap()
                .as_nanos()
        ));
        std::fs::create_dir_all(&dir).unwrap();
        assert!(Command::new("git")
            .arg("-C")
            .arg(&dir)
            .args(["init", "-q"])
            .status()
            .unwrap()
            .success());
        Command::new("git")
            .arg("-C")
            .arg(&dir)
            .args(["config", "user.email", "t@t.dev"])
            .status()
            .unwrap();
        Command::new("git")
            .arg("-C")
            .arg(&dir)
            .args(["config", "user.name", "Test"])
            .status()
            .unwrap();
        std::fs::write(
            dir.join("app.txt"),
            "hello
",
        )
        .unwrap();
        std::fs::write(
            dir.join("vepo.toml"),
            r#"[env]
CUSTOM_FROM_TOML = "slot-{{slot}}"
"#,
        )
        .unwrap();
        Command::new("git")
            .arg("-C")
            .arg(&dir)
            .args(["add", "."])
            .status()
            .unwrap();
        Command::new("git")
            .arg("-C")
            .arg(&dir)
            .args(["commit", "-q", "-m", "init"])
            .status()
            .unwrap();

        let mut store = Some(VepoStore::init(&dir).unwrap());
        let cas = CasStore::open_readonly(dir.join(".vepo").join("objects"));
        let mut cache = None;

        // Agents can identify same-base siblings and preview a combination
        // without advancing either input or publishing a new named Delta.
        for name in ["left", "right"] {
            dispatch_tool(
                &dir,
                &mut store,
                &cas,
                &mut cache,
                "vepo_delta_create",
                &json!({"name": name}),
                "test-op",
            )
            .unwrap();
        }
        let before = dispatch_tool(
            &dir,
            &mut store,
            &cas,
            &mut cache,
            "vepo_delta_list",
            &json!({}),
            "test-op",
        )
        .unwrap();
        assert_eq!(before["deltas"][0]["base_oid"].as_str().unwrap().len(), 40);
        let result = dispatch_tool(
            &dir,
            &mut store,
            &cas,
            &mut cache,
            "vepo_compose",
            &json!({"deltas": ["left","right"]}),
            "test-op",
        )
        .unwrap();
        assert_eq!(result["base_oid"], before["deltas"][0]["base_oid"]);
        assert_eq!(result["clean"], true);
        assert_eq!(
            before,
            dispatch_tool(
                &dir,
                &mut store,
                &cas,
                &mut cache,
                "vepo_delta_list",
                &json!({}),
                "test-op",
            )
            .unwrap()
        );
        assert!(dispatch_tool(
            &dir,
            &mut store,
            &cas,
            &mut cache,
            "vepo_compose",
            &json!({"deltas": ["left",null]}),
            "test-op",
        )
        .is_err());

        // 1. `ping` returns empty object result
        let r_ping = handle_rpc_request(
            &dir,
            &mut store,
            &cas,
            &mut cache,
            json!(1),
            "ping",
            &json!({}),
        );
        assert!(r_ping.error.is_none());
        assert_eq!(r_ping.result, Some(json!({})));

        // 2. Missing `name` or non-object `arguments` returns -32602 Invalid params
        let r_bad1 = handle_rpc_request(
            &dir,
            &mut store,
            &cas,
            &mut cache,
            json!(2),
            "tools/call",
            &json!({}),
        );
        assert_eq!(r_bad1.error.unwrap()["code"], -32602);
        let r_bad2 = handle_rpc_request(
            &dir,
            &mut store,
            &cas,
            &mut cache,
            json!(3),
            "tools/call",
            &json!({"name": "vepo_list", "arguments": "not-an-object"}),
        );
        assert_eq!(r_bad2.error.unwrap()["code"], -32602);

        // 3. Unknown method returns -32601
        let r_unk = handle_rpc_request(
            &dir,
            &mut store,
            &cas,
            &mut cache,
            json!(4),
            "no/such",
            &json!({}),
        );
        assert_eq!(r_unk.error.unwrap()["code"], -32601);

        // 4. `vepo_run` loads `vepo.toml` env templates
        let head = vepo_git::current_head(&dir).unwrap();
        store
            .as_ref()
            .unwrap()
            .create_delta(
                Some("d1"),
                vec![],
                vepo_core::BaseRef {
                    repo_root: dir.display().to_string(),
                    git_oid: head,
                },
                vec![],
                vepo_core::Provenance::new("test", "init"),
            )
            .unwrap();
        let r_run = handle_rpc_request(
            &dir,
            &mut store,
            &cas,
            &mut cache,
            json!(6),
            "tools/call",
            &json!({
                "name": "vepo_run",
                "arguments": {
                    "delta": "d1",
                    "capture": false,
                    "command": ["cat", ".env"]
                }
            }),
        );
        let txt = r_run.result.unwrap()["content"][0]["text"]
            .as_str()
            .unwrap()
            .to_string();
        assert!(
            txt.contains("CUSTOM_FROM_TOML=slot-"),
            "expected vepo.toml .env in MCP run: {txt}"
        );

        let _ = std::fs::remove_dir_all(&dir);
    }

    #[test]
    fn mcp_check_runs_check_cmd_without_capturing_writes() {
        let _guard = ENV_LOCK.lock().unwrap();
        let dir = std::env::temp_dir().join(format!(
            "vepo-mcp-check-ut-{}",
            std::time::SystemTime::now()
                .duration_since(std::time::UNIX_EPOCH)
                .unwrap()
                .as_nanos()
        ));
        std::fs::create_dir_all(&dir).unwrap();
        let git = |args: &[&str]| {
            assert!(Command::new("git")
                .arg("-C")
                .arg(&dir)
                .args(args)
                .status()
                .unwrap()
                .success());
        };
        git(&["init", "-q"]);
        git(&["config", "user.email", "t@t.dev"]);
        git(&["config", "user.name", "Test"]);
        std::fs::write(dir.join("app.txt"), "hello\n").unwrap();
        git(&["add", "."]);
        git(&["commit", "-q", "-m", "init"]);

        let mut store = Some(VepoStore::init(&dir).unwrap());
        let cas = CasStore::open_readonly(dir.join(".vepo").join("objects"));
        let mut cache = None;
        dispatch_tool(
            &dir,
            &mut store,
            &cas,
            &mut cache,
            "vepo_delta_create",
            &json!({"name": "d1"}),
            "test-op",
        )
        .unwrap();
        let mut call = |args: Value| {
            dispatch_tool(
                &dir,
                &mut store,
                &cas,
                &mut cache,
                "vepo_check",
                &args,
                "test-op",
            )
        };

        // Not configured: clear error naming the key to add.
        let err = call(json!({"delta": "d1"})).unwrap_err();
        assert!(err.contains("check_cmd"), "{err}");

        std::fs::write(
            dir.join("vepo.toml"),
            "check_cmd = \"echo checked; echo written > written.txt; test -f app.txt\"\n",
        )
        .unwrap();
        let ok = call(json!({"delta": "d1"})).unwrap();
        assert_eq!(ok["exit_code"], 0);
        assert_eq!(ok["passed"], true);
        assert_eq!(ok["status"], "passed");
        assert_eq!(ok["build_inputs"]["delta_id"], ok["delta_id"]);
        assert_eq!(
            ok["build_inputs"]["projected_digest"]
                .as_str()
                .unwrap()
                .len(),
            64
        );
        let pinned = call(json!({"delta": ok["delta_id"]})).unwrap();
        // VEPO_DELTA carries the requested label into the command.
        assert_eq!(ok["build_inputs"]["delta_name"], "d1");
        assert_eq!(pinned["build_inputs"]["delta_name"], ok["delta_id"]);
        assert_ne!(pinned["build_id"], ok["build_id"]);
        assert_eq!(
            call(json!({"delta":"d1"})).unwrap()["build_id"],
            ok["build_id"]
        );
        assert!(call(json!({"delta": "d1", "args": [false]})).is_err());
        assert!(ok["wall_ms"].as_u64().is_some());
        assert!(
            ok["exec"]["stdout"].as_str().unwrap().contains("checked"),
            "{ok}"
        );

        // Extra args are appended to check_cmd; a failing command reports its exit code.
        std::fs::write(dir.join("vepo.toml"), "check_cmd = \"echo got\"\n").unwrap();
        let args_out = call(json!({"delta": "d1", "args": ["a b", "c"]})).unwrap();
        assert!(
            args_out["exec"]["stdout"]
                .as_str()
                .unwrap()
                .contains("got a b c"),
            "{args_out}"
        );
        std::fs::write(dir.join("vepo.toml"), "check_cmd = \"exit 3\"\n").unwrap();
        let failed = call(json!({"delta": "d1"})).unwrap();
        assert_eq!(failed["exit_code"], 3);
        assert_eq!(failed["passed"], false);
        assert_eq!(failed["status"], "failed");
        assert_ne!(failed["build_id"], ok["build_id"]);

        // Changing a synced file changes the projected inputs even with identical
        // command, config, source and server.
        std::fs::write(
            dir.join("vepo.toml"),
            "check_cmd = 'test -f local.txt'\nsync_files = ['local.txt']\n",
        )
        .unwrap();
        std::fs::write(dir.join("local.txt"), "one").unwrap();
        let first = call(json!({"delta":"d1"})).unwrap();
        std::fs::write(dir.join("local.txt"), "two").unwrap();
        let second = call(json!({"delta":"d1"})).unwrap();
        assert_eq!(first["status"], "passed", "{first}");
        assert_eq!(second["status"], "passed", "{second}");
        assert_ne!(first["build_id"], second["build_id"]);
        assert_eq!(first["delta_id"], second["delta_id"]);

        std::fs::write(
            dir.join("vepo.toml"),
            "check_cmd = 'echo changed > app.txt'\n",
        )
        .unwrap();
        let mutated = call(json!({"delta":"d1"})).unwrap();
        assert_eq!(mutated["status"], "mutated");
        assert_eq!(mutated["exit_code"], 0);
        assert_eq!(mutated["passed"], false);

        // Simulate an invalid edit immediately after admission. The admitted
        // command remains available, but freshness must reject the broken file.
        std::fs::write(dir.join("vepo.toml"), "check_cmd = 'true'").unwrap();
        let cfg = verify::checked_config(&dir).unwrap();
        std::fs::write(dir.join("vepo.toml"), "check_cmd = 5").unwrap();
        let err = verify::run(
            &dir,
            store.as_ref().unwrap(),
            ToolCall {
                name: "vepo_check",
                args: &json!({"delta":"d1"}),
                op_id: "test-op",
                cancellation: None,
            },
            cfg,
        )
        .unwrap_err();
        assert!(err.starts_with("INVALID_CONFIG: "), "{err}");

        // Source writes made by the check command are not lifted into the Delta.
        let d = store.as_ref().unwrap().resolve("d1").unwrap();
        assert!(
            d.ops.is_empty(),
            "check must not capture writes: {:?}",
            d.ops
        );

        let _ = std::fs::remove_dir_all(&dir);
    }

    #[test]
    fn mcp_default_head_and_git_sha_resolution_without_delta_arg() {
        let _guard = ENV_LOCK.lock().unwrap();
        let _unbound = Unbound::fixture(&_guard);
        let dir = std::env::temp_dir().join(format!(
            "vepo-mcp-head-ut-{}",
            std::time::SystemTime::now()
                .duration_since(std::time::UNIX_EPOCH)
                .unwrap()
                .as_nanos()
        ));
        std::fs::create_dir_all(dir.join("vue/components")).unwrap();
        assert!(Command::new("git")
            .arg("-C")
            .arg(&dir)
            .args(["init", "-q"])
            .status()
            .unwrap()
            .success());
        Command::new("git")
            .arg("-C")
            .arg(&dir)
            .args(["config", "user.email", "t@t.dev"])
            .status()
            .unwrap();
        Command::new("git")
            .arg("-C")
            .arg(&dir)
            .args(["config", "user.name", "Test"])
            .status()
            .unwrap();
        std::fs::write(
            dir.join("vue/components/CollapsedTagKeys.vue"),
            "<template><Switch label=\"Add a Value Prefix\" /></template>\n",
        )
        .unwrap();
        Command::new("git")
            .arg("-C")
            .arg(&dir)
            .args(["add", "."])
            .status()
            .unwrap();
        Command::new("git")
            .arg("-C")
            .arg(&dir)
            .args(["commit", "-q", "-m", "init"])
            .status()
            .unwrap();

        let mut store = Some(VepoStore::init(&dir).unwrap());
        let cas = CasStore::open_readonly(dir.join(".vepo").join("objects"));
        let head_sha = vepo_git::current_head(&dir).unwrap();
        let mut cache = None;

        // 1. `vepo_grep` with no `delta` arg defaults to HEAD (no `delta or ref not found: HEAD`)
        let r_grep = handle_rpc_request(
            &dir,
            &mut store,
            &cas,
            &mut cache,
            json!(1),
            "tools/call",
            &json!({
                "name": "vepo_grep",
                "arguments": { "pattern": "Add a Value Prefix" }
            }),
        );
        let res_grep = r_grep.result.unwrap();
        assert!(
            res_grep.get("isError").is_none(),
            "vepo_grep default HEAD failed: {res_grep}"
        );
        assert!(res_grep["content"][0]["text"]
            .as_str()
            .unwrap()
            .contains("CollapsedTagKeys.vue"));

        // 2. `vepo_grep` with explicit raw Git commit SHA
        let r_sha = handle_rpc_request(
            &dir,
            &mut store,
            &cas,
            &mut cache,
            json!(2),
            "tools/call",
            &json!({
                "name": "vepo_grep",
                "arguments": { "delta": head_sha, "pattern": "Add a Value Prefix" }
            }),
        );
        let res_sha = r_sha.result.unwrap();
        assert!(
            res_sha.get("isError").is_none(),
            "vepo_grep explicit Git SHA failed: {res_sha}"
        );
        assert!(res_sha["content"][0]["text"]
            .as_str()
            .unwrap()
            .contains("CollapsedTagKeys.vue"));

        // 2b. A pattern that can only match across a newline is an error, never an empty
        // (complete-looking) result, through both the plain and the options code paths.
        for (id, args) in [
            (20, json!({ "pattern": "Value\\nPrefix" })),
            (21, json!({ "pattern": "Value\nPrefix" })),
            (
                22,
                json!({ "pattern": "Value\\nPrefix", "ignore_case": true }),
            ),
            (
                23,
                json!({ "pattern": "Value\nPrefix", "fixed_strings": true }),
            ),
        ] {
            let r = handle_rpc_request(
                &dir,
                &mut store,
                &cas,
                &mut cache,
                json!(id),
                "tools/call",
                &json!({ "name": "vepo_grep", "arguments": args }),
            );
            let res = r.result.unwrap();
            assert_eq!(res["isError"], json!(true), "newline pattern {args}: {res}");
            assert!(
                res["content"][0]["text"]
                    .as_str()
                    .unwrap()
                    .contains("is not allowed in a regex"),
                "newline pattern {args}: {res}"
            );
        }

        // 3. `vepo_read` and `vepo_find_files` without `delta` arg
        let r_read = handle_rpc_request(
            &dir,
            &mut store,
            &cas,
            &mut cache,
            json!(3),
            "tools/call",
            &json!({
                "name": "vepo_read",
                "arguments": { "path": "vue/components/CollapsedTagKeys.vue" }
            }),
        );
        let res_read = r_read.result.unwrap();
        assert!(res_read.get("isError").is_none());
        assert!(res_read["content"][0]["text"]
            .as_str()
            .unwrap()
            .contains("Add a Value Prefix"));

        let r_files = handle_rpc_request(
            &dir,
            &mut store,
            &cas,
            &mut cache,
            json!(4),
            "tools/call",
            &json!({
                "name": "vepo_find_files",
                "arguments": { "query": "CollapsedTagKeys" }
            }),
        );
        let res_files = r_files.result.unwrap();
        assert!(res_files.get("isError").is_none());
        assert!(res_files["content"][0]["text"]
            .as_str()
            .unwrap()
            .contains("CollapsedTagKeys.vue"));

        let _ = std::fs::remove_dir_all(&dir);
    }

    #[test]
    fn read_target_head_collision_ordinary_delta_and_raw_git_sha() {
        let dir = std::env::temp_dir().join(format!(
            "vepo-mcp-target-prec-{}",
            std::time::SystemTime::now()
                .duration_since(std::time::UNIX_EPOCH)
                .unwrap()
                .as_nanos()
        ));
        std::fs::create_dir_all(&dir).unwrap();
        assert!(Command::new("git")
            .arg("-C")
            .arg(&dir)
            .args(["init", "-q"])
            .status()
            .unwrap()
            .success());
        Command::new("git")
            .arg("-C")
            .arg(&dir)
            .args(["config", "user.email", "t@t.dev"])
            .status()
            .unwrap();
        Command::new("git")
            .arg("-C")
            .arg(&dir)
            .args(["config", "user.name", "Test"])
            .status()
            .unwrap();
        std::fs::write(dir.join("file.txt"), "from git head\n").unwrap();
        Command::new("git")
            .arg("-C")
            .arg(&dir)
            .args(["add", "."])
            .status()
            .unwrap();
        Command::new("git")
            .arg("-C")
            .arg(&dir)
            .args(["commit", "-q", "-m", "init"])
            .status()
            .unwrap();

        let store = VepoStore::init(&dir).unwrap();
        let head_sha = vepo_git::current_head(&dir).unwrap();

        // Create a Delta literally named "HEAD" that modifies file.txt
        let d_head = store
            .create_delta(
                Some("HEAD"),
                vec![],
                BaseRef {
                    repo_root: dir.display().to_string(),
                    git_oid: head_sha.clone(),
                },
                vec![],
                Provenance::new("test", "init HEAD delta"),
            )
            .unwrap();
        VirtualView::edit_file(
            &store,
            &dir,
            &d_head,
            Some("HEAD"),
            "file.txt",
            Some(b"from delta named HEAD\n"),
            None,
            "test",
            "shadow attempt",
        )
        .unwrap();

        // Create an ordinary named Delta "feat"
        let d_feat = store
            .create_delta(
                Some("feat"),
                vec![],
                BaseRef {
                    repo_root: dir.display().to_string(),
                    git_oid: head_sha.clone(),
                },
                vec![],
                Provenance::new("test", "init feat"),
            )
            .unwrap();
        VirtualView::edit_file(
            &store,
            &dir,
            &d_feat,
            Some("feat"),
            "file.txt",
            Some(b"from feat delta\n"),
            None,
            "test",
            "edit feat",
        )
        .unwrap();

        let mut store = Some(store);
        let cas = CasStore::open_readonly(dir.join(".vepo").join("objects"));
        let mut cache = None;

        // 1. "HEAD" MUST resolve to born Git HEAD, NOT the Delta named "HEAD"
        let r_head = handle_rpc_request(
            &dir,
            &mut store,
            &cas,
            &mut cache,
            json!(1),
            "tools/call",
            &json!({
                "name": "vepo_read",
                "arguments": { "delta": "HEAD", "path": "file.txt" }
            }),
        );
        let head_body: Value = serde_json::from_str(
            r_head.result.unwrap()["content"][0]["text"]
                .as_str()
                .unwrap(),
        )
        .unwrap();
        assert_eq!(head_body["content"], "from git head\n");
        assert_eq!(head_body["delta_id"], format!("git:{head_sha}"));

        // 2. Ordinary Delta "feat" resolves to the Delta
        let r_feat = handle_rpc_request(
            &dir,
            &mut store,
            &cas,
            &mut cache,
            json!(2),
            "tools/call",
            &json!({
                "name": "vepo_read",
                "arguments": { "delta": "feat", "path": "file.txt" }
            }),
        );
        let feat_body: Value = serde_json::from_str(
            r_feat.result.unwrap()["content"][0]["text"]
                .as_str()
                .unwrap(),
        )
        .unwrap();
        assert_eq!(feat_body["content"], "from feat delta\n");

        // 3. Raw Git SHA resolves to Git commit
        let r_sha = handle_rpc_request(
            &dir,
            &mut store,
            &cas,
            &mut cache,
            json!(3),
            "tools/call",
            &json!({
                "name": "vepo_read",
                "arguments": { "delta": head_sha, "path": "file.txt" }
            }),
        );
        let sha_body: Value = serde_json::from_str(
            r_sha.result.unwrap()["content"][0]["text"]
                .as_str()
                .unwrap(),
        )
        .unwrap();
        assert_eq!(sha_body["content"], "from git head\n");

        let _ = std::fs::remove_dir_all(&dir);
    }

    fn edit_guard_repo() -> std::path::PathBuf {
        let dir = std::env::temp_dir().join(format!(
            "vepo-mcp-edit-guards-{}",
            vepo_core::events::new_op_id()
        ));
        std::fs::create_dir(&dir).unwrap();
        let dir = dir.canonicalize().unwrap();
        std::fs::write(dir.join("a.txt"), "original\n").unwrap();
        for args in [
            &["init", "-q", "-b", "main"][..],
            &["add", "a.txt"],
            &["commit", "-qm", "init"],
        ] {
            assert!(Command::new("git")
                .current_dir(&dir)
                .args(["-c", "user.email=t@e.com", "-c", "user.name=t"])
                .args(args)
                .status()
                .unwrap()
                .success());
        }
        dir
    }

    #[test]
    fn unsupported_store_is_not_empty_or_a_git_fallback() {
        let dir = edit_guard_repo();
        let cas = CasStore::open_readonly(dir.join(".vepo/objects"));
        let mut store = None;
        let mut cache = None;
        let mut call = |name: &str, args: Value| {
            dispatch_tool(&dir, &mut store, &cas, &mut cache, name, &args, "test-op")
        };
        let read = json!({"delta":"main","path":"a.txt"});
        assert_eq!(
            call("vepo_read", read.clone()).unwrap()["content"],
            "original\n"
        );
        drop(VepoStore::init(&dir).unwrap());
        rusqlite::Connection::open(dir.join(".vepo/vepo.db"))
            .unwrap()
            .pragma_update(None, "user_version", 4)
            .unwrap();
        // Even the previously cached Git view cannot answer for a name
        // that might now refer to a Delta.
        for (name, args) in [
            ("vepo_read", read),
            ("vepo_grep", json!({"delta":"main","pattern":"original"})),
            ("vepo_find_files", json!({"delta":"main","glob":"*.txt"})),
            ("vepo_status", json!({})),
            ("vepo_delta_list", json!({})),
            ("vepo_delta_create", json!({"name":"fresh"})),
        ] {
            let err = call(name, args).unwrap_err();
            assert!(
                err.contains("unsupported store schema version 4"),
                "{name}: {err}"
            );
        }
        let head = call("vepo_read", json!({"delta":"HEAD","path":"a.txt"})).unwrap();
        assert_eq!(head["content"], "original\n");
        let _ = std::fs::remove_dir_all(&dir);
    }

    #[test]
    fn splice_guards_reject_unsupported_fields_and_stale_replays() {
        let dir = edit_guard_repo();
        let mut store = Some(VepoStore::init(&dir).unwrap());
        let cas = CasStore::open_readonly(dir.join(".vepo/objects"));
        let mut call = |name: &str, args: &Value| {
            handle_rpc_request(
                &dir,
                &mut store,
                &cas,
                &mut None,
                json!(1),
                "tools/call",
                &json!({"name":name,"arguments":args}),
            )
            .result
            .unwrap()
        };
        for (tool, field) in [("vepo_edit", "splices"), ("vepo_splice", "edits")] {
            let source = json!({"delta":field,"path":"a.txt"});
            let created = call("vepo_delta", &json!({"action":"create","name":field}));
            let before = call("vepo_read", &source);
            let current = &before["structuredContent"];
            assert_eq!(current["content"], "original\n");
            assert_eq!(
                current["delta_id"],
                created["structuredContent"]["delta_id"]
            );
            let mut edit = json!({"delta":field,"expected_delta_id":current["delta_id"]});
            edit[field] =
                json!([{"path":"a.txt","start_byte":0,"end_byte":8,"content":"amended!"}]);
            // Even a matching digest must not silently enable an unsupported guard.
            for (key, value) in [
                ("expected_digest", current["digest"].clone()),
                ("expected_digest", json!(null)),
                ("submit", json!(true)),
                ("delta", json!(null)),
                ("delta", json!("")),
                ("path", json!("a.txt")),
                ("content", json!("overwrite")),
                (
                    if field == "edits" { "splices" } else { "edits" },
                    edit[field].clone(),
                ),
            ] {
                let mut bad = edit.clone();
                bad[key] = value;
                let rejected = call(tool, &bad);
                assert_eq!(rejected["isError"], true, "{tool} {bad}: {rejected}");
                assert_eq!(call("vepo_read", &source), before, "{tool} {bad}");
            }
            let saved = call(tool, &edit);
            assert!(saved.get("isError").is_none(), "{tool}: {saved}");
            let after = call("vepo_read", &source);
            assert_eq!(after["structuredContent"]["content"], "amended!\n");
            assert_eq!(
                after["structuredContent"]["delta_id"],
                saved["structuredContent"]["delta_id"]
            );
            assert_ne!(after["structuredContent"]["delta_id"], current["delta_id"]);

            edit[field][0]["content"] = json!("replayed");
            let stale = call(tool, &edit);
            assert_eq!(stale["isError"], true, "{tool}: {stale}");
            assert_eq!(
                stale["structuredContent"]["code"], "STALE_READ",
                "{tool}: {stale}"
            );
            assert_eq!(call("vepo_read", &source), after);
        }
        let _ = std::fs::remove_dir_all(&dir);
    }

    #[test]
    fn edit_delete_and_rename_check_guards_before_publication() {
        let dir = edit_guard_repo();
        let mut store = Some(VepoStore::init(&dir).unwrap());
        let cas = CasStore::open_readonly(dir.join(".vepo/objects"));
        let mut call = |name: &str, args: &Value| {
            dispatch_tool(&dir, &mut store, &cas, &mut None, name, args, "test-op")
        };
        for (delta, mut edit) in [
            ("remove", json!({"delete":true})),
            ("move", json!({"rename_to":"b.txt"})),
        ] {
            call("vepo_delta", &json!({"action":"create","name":delta})).unwrap();
            let source = json!({"delta":delta,"path":"a.txt"});
            let dest = json!({"delta":delta,"path":"b.txt"});
            let old = call("vepo_read", &source).unwrap();
            call(
                "vepo_edit",
                &json!({"delta":delta,"path":"a.txt","content":"current\n"}),
            )
            .unwrap();
            let current = call("vepo_read", &source).unwrap();
            assert_eq!(current["content"], "current\n");
            let absent = call("vepo_read", &dest).unwrap();
            assert_eq!(absent["exists"], false);
            edit["delta"] = json!(delta);
            edit["path"] = json!("a.txt");
            edit["expected_delta_id"] = current["delta_id"].clone();
            edit["expected_digest"] = current["digest"].clone();

            // Change one precondition at a time. A stale file digest matters
            // even when the caller has refreshed the revision (and vice versa).
            for (field, invalid) in [
                ("expected_delta_id", old["delta_id"].clone()),
                ("expected_digest", old["digest"].clone()),
                ("expected_delta_id", json!(null)),
                ("expected_digest", json!(null)),
                ("expected_delta_id", json!(42)),
                ("expected_digest", json!(42)),
                ("expected_delta_id", json!("short")),
                ("expected_digest", json!("short")),
                ("submit", json!(true)),
            ] {
                let mut bad = edit.clone();
                bad[field] = invalid;
                assert!(call("vepo_edit", &bad).is_err(), "{bad}");
                // Fresh reads include the current full revision ID.
                assert_eq!(call("vepo_read", &source).unwrap(), current, "{bad}");
                assert_eq!(call("vepo_read", &dest).unwrap(), absent, "{bad}");
            }
            let saved = call("vepo_edit", &edit).unwrap();
            assert_ne!(saved["delta_id"], current["delta_id"]);
            let removed = call("vepo_read", &source).unwrap();
            assert_eq!(removed["delta_id"], saved["delta_id"]);
            assert_eq!(removed["exists"], false);
            let target = call("vepo_read", &dest).unwrap();
            assert_eq!(target["delta_id"], saved["delta_id"]);
            if edit.get("rename_to").is_some() {
                assert_eq!(target["content"], current["content"]);
                assert_eq!(target["digest"], current["digest"]);
            } else {
                assert_eq!(target["exists"], false);
            }
        }
        let _ = std::fs::remove_dir_all(&dir);
    }

    #[test]
    fn consolidated_mcp_delta_edit_and_resolve_tools_work_end_to_end() {
        let dir = std::env::temp_dir().join(format!(
            "vepo-mcp-consolidated-{}-{}",
            std::process::id(),
            std::time::SystemTime::now()
                .duration_since(std::time::UNIX_EPOCH)
                .unwrap()
                .as_nanos()
        ));
        std::fs::create_dir_all(&dir).unwrap();
        let p = dir.as_path();
        assert!(Command::new("git")
            .current_dir(p)
            .args(["init", "-q", "-b", "main"])
            .status()
            .unwrap()
            .success());
        assert!(Command::new("git")
            .current_dir(p)
            .args(["config", "user.email", "t@e.com"])
            .status()
            .unwrap()
            .success());
        assert!(Command::new("git")
            .current_dir(p)
            .args(["config", "user.name", "t"])
            .status()
            .unwrap()
            .success());
        std::fs::write(p.join("a.txt"), "hello\n").unwrap();
        assert!(Command::new("git")
            .current_dir(p)
            .args(["add", "."])
            .status()
            .unwrap()
            .success());
        assert!(Command::new("git")
            .current_dir(p)
            .args(["commit", "-qm", "init"])
            .status()
            .unwrap()
            .success());

        let cas = CasStore::open_readonly(p.join(".vepo/objects"));
        let mut store = None;
        let mut cv = None;

        // vepo_delta action=create & list
        let created = dispatch_tool(
            p,
            &mut store,
            &cas,
            &mut cv,
            "vepo_delta",
            &json!({"action": "create", "name": "work"}),
            "op",
        )
        .unwrap();
        assert_eq!(created["name"], "work");
        let listed = dispatch_tool(
            p,
            &mut store,
            &cas,
            &mut cv,
            "vepo_delta",
            &json!({"action": "list"}),
            "op",
        )
        .unwrap();
        assert_eq!(listed["deltas"].as_array().unwrap().len(), 1);

        let mut delta =
            |args: Value| dispatch_tool(p, &mut store, &cas, &mut cv, "vepo_delta", &args, "op");
        let id = &created["delta_id"];
        let stale = "0".repeat(64);
        for mut args in [
            json!({"from":"work","names":[]}),
            json!({"from":"work","names":null}),
            json!({"from":"work","names":"x"}),
            json!({"from":"work","names":["x",42]}),
            json!({"from":"work","names":["x","HEAD"]}),
            json!({"from":"work","names":["x","x"]}),
            json!({"from":"work","names":["x","work"]}),
            json!({"from":"work","names":["x"],"name":"y"}),
            json!({"from":"work","names":["x"],"base":"HEAD"}),
            json!({"from":"work","names":["x"],"force":false}),
            json!({"names":["x"]}),
            json!({"name":"x","expected_delta_id":id}),
            json!({"from":"work","name":"x","expected_delta_id":id,"force":true}),
            json!({"from":"work","name":"x","expected_delta_id":null}),
            json!({"from":"work","name":"x","expected_delta_id":stale}),
            json!({"from":"work","names":["x"],"expected_delta_id":"short"}),
            json!({"from":"work","names":["x"],"expected_delta_id":stale}),
        ] {
            args["action"] = json!("create");
            assert!(delta(args.clone()).is_err(), "{args}");
        }
        assert!(delta(json!({"action":"list","names":["x"]})).is_err());
        let listed = delta(json!({"action":"list"})).unwrap();
        assert_eq!(listed["deltas"].as_array().unwrap().len(), 1);
        assert_eq!(
            delta(
                json!({"action":"create","from":"work","names":["y","x"],"expected_delta_id":id})
            )
            .unwrap(),
            json!({"from":"work","delta_id":id,"names":["y","x"]})
        );
        assert_eq!(
            delta(json!({"action":"create","from":"x","name":"z","expected_delta_id":id})).unwrap(),
            json!({"name":"z","delta_id":id})
        );
        assert_eq!(
            delta(json!({"action":"create","from":id,"names":["w"]})).unwrap(),
            json!({"from":id,"delta_id":id,"names":["w"]})
        );

        // vepo_edit rename_to & delete
        dispatch_tool(
            p,
            &mut store,
            &cas,
            &mut cv,
            "vepo_edit",
            &json!({"delta": "work", "path": "a.txt", "rename_to": "b.txt"}),
            "op",
        )
        .unwrap();
        dispatch_tool(
            p,
            &mut store,
            &cas,
            &mut cv,
            "vepo_edit",
            &json!({"delta": "work", "path": "b.txt", "delete": true}),
            "op",
        )
        .unwrap();

        // vepo_resolve without conflict_id lists conflicts
        let conflicts = dispatch_tool(
            p,
            &mut store,
            &cas,
            &mut cv,
            "vepo_resolve",
            &json!({"delta": "work"}),
            "op",
        )
        .unwrap();
        assert_eq!(conflicts["conflicts"].as_array().unwrap().len(), 0);
        let _ = std::fs::remove_dir_all(&dir);
    }

    #[cfg(unix)]
    #[test]
    fn mcp_read_fails_explicitly_when_live_lease_checkpoint_fails() {
        let text =
            named_read_checkpoint_error(Some(b"{\"ok\":false,\"error\":\"slot dirty lock\"}\n"));
        assert!(
            text.contains("Live checkpoint failed. Inspect the slot or retry before relying on these results."),
            "unexpected error text: {text}"
        );
        assert!(text.contains("slot dirty lock"), "missing detail: {text}");
    }

    #[cfg(unix)]
    #[test]
    fn mcp_read_timeout_explains_that_the_checkpoint_can_still_save() {
        let text = named_read_checkpoint_error(None);
        assert!(text.contains("Live checkpoint timed out"), "{text}");
        assert!(
            text.contains("lease may still save pending edits"),
            "{text}"
        );
        assert!(text.contains("sync the owning Slot"), "{text}");
    }

    #[cfg(unix)]
    fn named_read_checkpoint_error(reply: Option<&'static [u8]>) -> String {
        use std::io::{BufRead, BufReader, Read, Write};
        use std::os::unix::net::UnixListener;

        let dir = std::env::temp_dir().join(format!(
            "vepo-mcp-lease-fail-{}",
            std::time::SystemTime::now()
                .duration_since(std::time::UNIX_EPOCH)
                .unwrap()
                .as_nanos()
        ));
        std::fs::create_dir_all(&dir).unwrap();
        assert!(Command::new("git")
            .arg("-C")
            .arg(&dir)
            .args(["init", "-q"])
            .status()
            .unwrap()
            .success());
        Command::new("git")
            .arg("-C")
            .arg(&dir)
            .args(["config", "user.email", "t@t.dev"])
            .status()
            .unwrap();
        Command::new("git")
            .arg("-C")
            .arg(&dir)
            .args(["config", "user.name", "Test"])
            .status()
            .unwrap();
        std::fs::write(dir.join("file.txt"), "hello\n").unwrap();
        Command::new("git")
            .arg("-C")
            .arg(&dir)
            .args(["add", "."])
            .status()
            .unwrap();
        Command::new("git")
            .arg("-C")
            .arg(&dir)
            .args(["commit", "-q", "-m", "init"])
            .status()
            .unwrap();

        let store = VepoStore::init(&dir).unwrap();
        let head_sha = vepo_git::current_head(&dir).unwrap();
        store
            .create_delta(
                Some("leased-feat"),
                vec![],
                BaseRef {
                    repo_root: dir.display().to_string(),
                    git_oid: head_sha,
                },
                vec![],
                Provenance::new("test", "init"),
            )
            .unwrap();

        let sock = vepo_project::lease_client::lease_sock_path(&dir, "leased-feat");
        let _ = std::fs::remove_file(&sock);
        let listener = UnixListener::bind(&sock).unwrap();
        let handle = std::thread::spawn(move || {
            let (mut stream, _) = listener.accept().unwrap();
            let mut line = String::new();
            let _ = BufReader::new(&stream).read_line(&mut line);
            if let Some(reply) = reply {
                stream.write_all(reply).unwrap();
            } else {
                // Hold the request until the caller's checkpoint timeout closes the connection.
                stream
                    .set_read_timeout(Some(std::time::Duration::from_secs(6)))
                    .unwrap();
                assert_eq!(stream.read(&mut [0]).unwrap(), 0);
            }
        });

        let mut store = Some(store);
        let cas = CasStore::open_readonly(dir.join(".vepo").join("objects"));
        let mut cache = None;
        let resp = handle_rpc_request(
            &dir,
            &mut store,
            &cas,
            &mut cache,
            json!(1),
            "tools/call",
            &json!({
                "name": "vepo_read",
                "arguments": { "delta": "leased-feat", "path": "file.txt" }
            }),
        );
        handle.join().unwrap();
        let _ = std::fs::remove_file(&sock);
        let _ = std::fs::remove_dir_all(&dir);

        let res = resp.result.unwrap();
        assert_eq!(res["isError"], true);
        res["content"][0]["text"].as_str().unwrap().to_owned()
    }

    #[test]
    fn mcp_uninitialized_repo_grep_head_creates_no_vepo_dir() {
        let _guard = ENV_LOCK.lock().unwrap();
        let _unbound = Unbound::fixture(&_guard);
        let dir = std::env::temp_dir().join(format!(
            "vepo-mcp-uninit-{}",
            std::time::SystemTime::now()
                .duration_since(std::time::UNIX_EPOCH)
                .unwrap()
                .as_nanos()
        ));
        std::fs::create_dir_all(dir.join("src")).unwrap();
        assert!(Command::new("git")
            .arg("-C")
            .arg(&dir)
            .args(["init", "-q"])
            .status()
            .unwrap()
            .success());
        Command::new("git")
            .arg("-C")
            .arg(&dir)
            .args(["config", "user.email", "t@t.dev"])
            .status()
            .unwrap();
        Command::new("git")
            .arg("-C")
            .arg(&dir)
            .args(["config", "user.name", "Test"])
            .status()
            .unwrap();
        std::fs::write(
            dir.join("src/lib.rs"),
            "pub fn zero_init_marker() -> usize { 42 }\n",
        )
        .unwrap();
        Command::new("git")
            .arg("-C")
            .arg(&dir)
            .args(["add", "."])
            .status()
            .unwrap();
        Command::new("git")
            .arg("-C")
            .arg(&dir)
            .args(["commit", "-q", "-m", "init"])
            .status()
            .unwrap();

        // Do NOT call VepoStore::init — mirror serve_stdio startup
        let mut store = VepoStore::open(&dir).ok();
        assert!(store.is_none());
        let cas = CasStore::open_readonly(dir.join(".vepo").join("objects"));
        let mut cache = None;

        let r_grep = handle_rpc_request(
            &dir,
            &mut store,
            &cas,
            &mut cache,
            json!(1),
            "tools/call",
            &json!({
                "name": "vepo_grep",
                "arguments": { "pattern": "zero_init_marker" }
            }),
        );
        let res_grep = r_grep.result.unwrap();
        assert!(
            res_grep.get("isError").is_none(),
            "vepo_grep on uninitialized repo failed: {res_grep}"
        );
        assert!(res_grep["content"][0]["text"]
            .as_str()
            .unwrap()
            .contains("src/lib.rs"));

        let r_status = handle_rpc_request(
            &dir,
            &mut store,
            &cas,
            &mut cache,
            json!(2),
            "tools/call",
            &json!({ "name": "vepo_status", "arguments": {} }),
        );
        assert!(r_status.result.unwrap().get("isError").is_none());

        assert!(
            !dir.join(".vepo").exists(),
            "read-only MCP calls must not create .vepo/ in an uninitialized repo"
        );

        let _ = std::fs::remove_dir_all(&dir);
    }

    #[test]
    fn mcp_edit_and_diff_default_delta_from_env() {
        let _guard = ENV_LOCK.lock().unwrap();

        let dir = std::env::temp_dir().join(format!(
            "vepo-mcp-env-delta-{}",
            std::time::SystemTime::now()
                .duration_since(std::time::UNIX_EPOCH)
                .unwrap()
                .as_nanos()
        ));
        std::fs::create_dir_all(&dir).unwrap();
        assert!(Command::new("git")
            .arg("-C")
            .arg(&dir)
            .args(["init", "-q"])
            .status()
            .unwrap()
            .success());
        Command::new("git")
            .arg("-C")
            .arg(&dir)
            .args(["config", "user.email", "t@t.dev"])
            .status()
            .unwrap();
        Command::new("git")
            .arg("-C")
            .arg(&dir)
            .args(["config", "user.name", "Test"])
            .status()
            .unwrap();
        std::fs::write(dir.join("note.txt"), "before\n").unwrap();
        Command::new("git")
            .arg("-C")
            .arg(&dir)
            .args(["add", "."])
            .status()
            .unwrap();
        Command::new("git")
            .arg("-C")
            .arg(&dir)
            .args(["commit", "-q", "-m", "init"])
            .status()
            .unwrap();

        let mut store = VepoStore::open(&dir).ok();
        let cas = CasStore::open_readonly(dir.join(".vepo").join("objects"));
        let mut cache = None;

        // Creating a delta lazily initializes `.vepo/`
        let r_create = handle_rpc_request(
            &dir,
            &mut store,
            &cas,
            &mut cache,
            json!(1),
            "tools/call",
            &json!({
                "name": "vepo_delta_create",
                "arguments": { "name": "env-feat" }
            }),
        );
        assert!(r_create.result.unwrap().get("isError").is_none());

        let prev_delta = std::env::var_os("VEPO_DELTA");
        std::env::set_var("VEPO_DELTA", "env-feat");

        // `vepo_edit` without explicit `delta` arg resolves from VEPO_DELTA
        let r_edit = handle_rpc_request(
            &dir,
            &mut store,
            &cas,
            &mut cache,
            json!(2),
            "tools/call",
            &json!({
                "name": "vepo_edit",
                "arguments": { "path": "note.txt", "replace": "before", "with": "after" }
            }),
        );
        let res_edit = r_edit.result.unwrap();
        assert!(
            res_edit.get("isError").is_none(),
            "vepo_edit using VEPO_DELTA failed: {res_edit}"
        );

        // `vepo_diff` without explicit `delta` arg resolves from VEPO_DELTA
        let r_diff = handle_rpc_request(
            &dir,
            &mut store,
            &cas,
            &mut cache,
            json!(3),
            "tools/call",
            &json!({
                "name": "vepo_diff",
                "arguments": {}
            }),
        );
        let res_diff = r_diff.result.unwrap();
        assert!(
            res_diff.get("isError").is_none(),
            "vepo_diff using VEPO_DELTA failed: {res_diff}"
        );
        let diff_txt = res_diff["content"][0]["text"].as_str().unwrap();
        assert!(
            diff_txt.contains("note.txt"),
            "expected note.txt in diff: {diff_txt}"
        );
        assert!(
            diff_txt.contains("+after"),
            "expected +after in diff: {diff_txt}"
        );

        match prev_delta {
            Some(v) => std::env::set_var("VEPO_DELTA", v),
            None => std::env::remove_var("VEPO_DELTA"),
        }
        let _ = std::fs::remove_dir_all(&dir);
    }

    #[cfg(unix)]
    #[test]
    fn mcp_export_pushes_and_opens_pr_with_fake_gh() {
        use std::os::unix::fs::PermissionsExt;
        let _guard = ENV_LOCK.lock().unwrap();
        let root = std::env::temp_dir().join(format!(
            "vepo-mcp-pr-{}",
            std::time::SystemTime::now()
                .duration_since(std::time::UNIX_EPOCH)
                .unwrap()
                .as_nanos()
        ));
        let dir = root.join("repo");
        let origin = root.join("origin.git");
        std::fs::create_dir_all(&dir).unwrap();
        let git = |cwd: &Path, args: &[&str]| {
            let o = Command::new("git")
                .arg("-C")
                .arg(cwd)
                .args(args)
                .output()
                .unwrap();
            assert!(
                o.status.success(),
                "git {args:?}: {}",
                String::from_utf8_lossy(&o.stderr)
            );
            String::from_utf8_lossy(&o.stdout).trim().to_string()
        };
        git(&dir, &["init", "-q"]);
        git(&dir, &["config", "user.email", "t@t.dev"]);
        git(&dir, &["config", "user.name", "Test"]);
        std::fs::write(dir.join("note.txt"), "before\n").unwrap();
        git(&dir, &["add", "."]);
        git(&dir, &["commit", "-q", "-m", "init"]);
        git(&root, &["init", "-q", "--bare", origin.to_str().unwrap()]);
        git(&dir, &["remote", "add", "origin", origin.to_str().unwrap()]);

        let gh = root.join("fake-gh.sh");
        let log = root.join("gh.log");
        std::fs::write(
            &gh,
            format!(
                "#!/bin/sh\necho \"$PWD|$*\" >> {}\nif [ \"$2\" = view ]; then exit 1; fi\necho https://github.com/o/r/pull/7\n",
                log.display()
            ),
        )
        .unwrap();
        std::fs::set_permissions(&gh, std::fs::Permissions::from_mode(0o755)).unwrap();
        let prev_gh = std::env::var_os("VEPO_GH_BIN");
        std::env::set_var("VEPO_GH_BIN", &gh);

        let mut store = VepoStore::open(&dir).ok();
        let cas = CasStore::open_readonly(dir.join(".vepo").join("objects"));
        let mut cache = None;
        for (name, args) in [
            ("vepo_delta_create", json!({"name": "pr-feat"})),
            (
                "vepo_edit",
                json!({"delta": "pr-feat", "path": "note.txt", "replace": "before", "with": "after"}),
            ),
        ] {
            dispatch_tool(&dir, &mut store, &cas, &mut cache, name, &args, "test-op").unwrap();
        }
        let res = dispatch_tool(
            &dir,
            &mut store,
            &cas,
            &mut cache,
            "vepo_export",
            &json!({"delta": "pr-feat", "push": true, "pr": true, "title": "My PR", "body": "Body text", "base": "main", "draft": true}),
            "test-op",
        );
        std::env::remove_var("VEPO_GH_BIN");
        if let Some(v) = prev_gh {
            std::env::set_var("VEPO_GH_BIN", v);
        }
        let res = res.unwrap();
        assert_eq!(res["branch"], "vepo/pr-feat");
        assert_eq!(res["pushed"], true);
        assert_eq!(res["pr_url"], "https://github.com/o/r/pull/7");
        assert_eq!(git(&origin, &["show", "vepo/pr-feat:note.txt"]), "after");
        let logged = std::fs::read_to_string(&log).unwrap();
        let create = logged.lines().find(|l| l.contains("pr create")).unwrap();
        assert!(create.contains("--head vepo/pr-feat"), "{create}");
        assert!(create.contains("--title My PR"), "{create}");
        assert!(create.contains("--body Body text"), "{create}");
        assert!(create.contains("--base main"), "{create}");
        assert!(create.contains("--draft"), "{create}");
        let cwd = create.split('|').next().unwrap();
        assert_eq!(
            std::fs::canonicalize(cwd).unwrap(),
            std::fs::canonicalize(&dir).unwrap()
        );
        assert!(git(&dir, &["status", "--porcelain", "--untracked-files=no"]).is_empty());

        let _ = std::fs::remove_dir_all(&root);
    }

    #[cfg(unix)]
    #[test]
    fn try_run_in_lease_reports_non_stale_connect_errors() {
        use std::os::unix::fs::PermissionsExt;
        use std::os::unix::net::UnixListener;

        // Serialize with tests that spawn `git` subprocesses so a concurrent `fork()` cannot
        // momentarily inherit `listener`'s fd after `drop(listener)` before `exec()`.
        let _guard = ENV_LOCK.lock().unwrap();

        let dir = std::env::temp_dir().join(format!(
            "vepo-mcp-lease-err-{}",
            std::time::SystemTime::now()
                .duration_since(std::time::UNIX_EPOCH)
                .unwrap()
                .as_nanos()
        ));
        std::fs::create_dir_all(&dir).unwrap();
        // Root bypasses chmod 000 on Unix sockets, which would cause connect() to succeed
        // and block waiting for a daemon response that never arrives.
        if std::os::unix::fs::MetadataExt::uid(&std::fs::metadata(&dir).unwrap()) == 0 {
            let _ = std::fs::remove_dir_all(&dir);
            return;
        }
        let target = "perm-err-delta";
        let sock = vepo_project::lease_client::lease_sock_path(&dir, target);
        let _ = std::fs::remove_file(&sock);

        // Bind a real socket, then chmod 000 so connect() fails with PermissionDenied
        // (not NotFound or ConnectionRefused).
        let listener = UnixListener::bind(&sock).unwrap();
        std::fs::set_permissions(&sock, std::fs::Permissions::from_mode(0o000)).unwrap();

        let cmd = vec!["true".to_string()];
        let res = try_mcp_run_in_lease(&dir, target, &cmd, &[], None);

        // Restore permissions, drop listener (leaving stale socket -> ConnectionRefused),
        // and confirm stale sockets still fall back cleanly with Ok(None).
        let _ = std::fs::set_permissions(&sock, std::fs::Permissions::from_mode(0o600));
        drop(listener);
        // A parallel fork in another test may briefly hold a duplicate
        // listener until exec closes it. Establish the stale fixture before
        // calling the code under test exactly once.
        let deadline = std::time::Instant::now() + std::time::Duration::from_secs(2);
        loop {
            match std::os::unix::net::UnixStream::connect(&sock) {
                Err(e) if e.kind() == std::io::ErrorKind::ConnectionRefused => break,
                Ok(_) if std::time::Instant::now() < deadline => {
                    std::thread::sleep(std::time::Duration::from_millis(10));
                }
                other => panic!("expected a stale listener, got {other:?}"),
            }
        }
        let stale_res = try_mcp_run_in_lease(&dir, target, &cmd, &[], None);
        let _ = std::fs::remove_file(&sock);
        let _ = std::fs::remove_dir_all(&dir);

        let err_msg = res.expect_err(
            "non-stale connect error (PermissionDenied) must be reported, not silently bypassed",
        );
        assert!(
            err_msg.contains("lease socket connect failed"),
            "expected lease socket connect error, got: {err_msg}"
        );
        assert_eq!(
            stale_res,
            Ok(None),
            "stale socket (ConnectionRefused) must still fall back to fresh mount"
        );
    }

    /// A named Delta whose stored row cannot be decoded. The listing used to leave it out and
    /// reads used to call it "not found", both of which say the work does not exist.
    #[test]
    fn unloadable_delta_is_an_error_not_a_missing_delta() {
        let dir = std::env::temp_dir().join(format!(
            "vepo-mcp-unloadable-{}-{}",
            std::process::id(),
            std::time::SystemTime::now()
                .duration_since(std::time::UNIX_EPOCH)
                .unwrap()
                .as_nanos()
        ));
        std::fs::create_dir_all(&dir).unwrap();
        let git = |args: &[&str]| {
            let out = Command::new("git")
                .arg("-C")
                .arg(&dir)
                .args(["-c", "user.name=t", "-c", "user.email=t@example.invalid"])
                .args(args)
                .output()
                .unwrap();
            assert!(out.status.success(), "git {args:?}");
        };
        git(&["init", "-q", "-b", "main"]);
        std::fs::write(dir.join("a.txt"), "a\n").unwrap();
        git(&["add", "."]);
        git(&["commit", "-q", "-m", "init"]);

        let mut store = Some(VepoStore::init(&dir).unwrap());
        let cas = CasStore::open_readonly(dir.join(".vepo").join("objects"));
        let mut cache = None;
        let mut call = |name: &str, args: Value| {
            dispatch_tool(&dir, &mut store, &cas, &mut cache, name, &args, "test-op")
        };
        let mut ids = Vec::new();
        for name in ["good", "broken"] {
            let made = call("vepo_delta_create", json!({"name": name})).unwrap();
            ids.push(made["delta_id"].as_str().unwrap().to_string());
        }
        assert_eq!(
            call("vepo_delta_list", json!({})).unwrap()["deltas"]
                .as_array()
                .unwrap()
                .len(),
            2
        );

        rusqlite::Connection::open(dir.join(".vepo").join("vepo.db"))
            .unwrap()
            .execute(
                "UPDATE deltas SET ops_json = 'not json' WHERE id = ?1",
                [&ids[1]],
            )
            .unwrap();

        let err = call("vepo_delta_list", json!({})).unwrap_err();
        assert!(err.contains("ref `broken`"), "{err}");
        assert!(err.contains(&ids[1]), "{err}");

        // By name and by ID, a read reports why the Delta could not be loaded.
        for target in ["broken", ids[1].as_str()] {
            let err = call("vepo_read", json!({"delta": target, "path": "a.txt"})).unwrap_err();
            assert!(err.contains("cannot resolve"), "{target}: {err}");
            assert!(err.contains("JSON error"), "{target}: {err}");
            assert!(!err.contains("not found"), "{target}: {err}");
        }
        // The other Delta still reads, and a name that resolves to nothing is still "not found".
        assert_eq!(
            call("vepo_read", json!({"delta": "good", "path": "a.txt"})).unwrap()["content"],
            "a\n"
        );
        let err = call("vepo_read", json!({"delta": "nope", "path": "a.txt"})).unwrap_err();
        assert!(err.contains("delta or git ref not found: `nope`"), "{err}");
        let _ = std::fs::remove_dir_all(&dir);
    }
    #[test]
    fn run_and_verify_tools_refuse_an_unparseable_vepo_toml() {
        let dir = std::env::temp_dir().join(format!(
            "vepo-mcp-invalid-config-{}-{}",
            std::process::id(),
            std::time::SystemTime::now()
                .duration_since(std::time::UNIX_EPOCH)
                .unwrap()
                .as_nanos()
        ));
        std::fs::create_dir_all(&dir).unwrap();
        let git = |args: &[&str]| {
            let out = Command::new("git")
                .arg("-C")
                .arg(&dir)
                .args(["-c", "user.name=t", "-c", "user.email=t@example.invalid"])
                .args(args)
                .output()
                .unwrap();
            assert!(out.status.success(), "git {args:?}");
        };
        git(&["init", "-q", "-b", "main"]);
        std::fs::write(dir.join("a.txt"), "a\n").unwrap();
        git(&["add", "."]);
        git(&["commit", "-q", "-m", "init"]);

        let mut store = Some(VepoStore::init(&dir).unwrap());
        let cas = CasStore::open_readonly(dir.join(".vepo").join("objects"));
        let mut cache = None;
        let mut call = |name: &str, args: Value| {
            dispatch_tool(&dir, &mut store, &cas, &mut cache, name, &args, "test-op")
        };
        call("vepo_delta_create", json!({"name": "work"})).unwrap();
        std::fs::write(dir.join("vepo.toml"), "check_cmd = [\"true\"\n").unwrap();

        for (tool, args) in [
            ("vepo_run", json!({"delta": "work", "command": ["true"]})),
            (
                "vepo_run",
                json!({"delta": "work", "command": ["true"], "virtual":true, "capture":false}),
            ),
            ("vepo_check", json!({"delta": "work"})),
            ("vepo_verify", json!({"delta": "work"})),
            ("vepo_live", json!({"delta": "work"})),
        ] {
            let err = call(tool, args).unwrap_err();
            assert!(err.starts_with("INVALID_CONFIG: "), "{tool}: {err}");
            assert!(err.contains("vepo.toml"), "{tool}: {err}");
        }
        // Tools that neither run nor verify keep working with the file as it is.
        assert_eq!(
            call("vepo_read", json!({"delta": "work", "path": "a.txt"})).unwrap()["content"],
            "a\n"
        );
        assert_eq!(
            call("vepo_delta_list", json!({})).unwrap()["deltas"]
                .as_array()
                .unwrap()
                .len(),
            1
        );
        let _ = std::fs::remove_dir_all(&dir);
    }
    #[test]
    fn write_tools_refuse_delta_ids_as_immutable_targets() {
        let dir = std::env::temp_dir().join(format!(
            "vepo-mcp-immutable-target-{}-{}",
            std::process::id(),
            std::time::SystemTime::now()
                .duration_since(std::time::UNIX_EPOCH)
                .unwrap()
                .as_nanos()
        ));
        std::fs::create_dir_all(&dir).unwrap();
        let dir = dir.canonicalize().unwrap();
        for args in [
            &["init", "-q"][..],
            &["config", "user.email", "t@t.dev"],
            &["config", "user.name", "Test"],
            &["commit", "-q", "--allow-empty", "-m", "init"],
        ] {
            assert!(Command::new("git")
                .arg("-C")
                .arg(&dir)
                .args(args)
                .status()
                .unwrap()
                .success());
        }
        let mut store = Some(VepoStore::init(&dir).unwrap());
        let cas = CasStore::open_readonly(dir.join(".vepo").join("objects"));
        let mut cache = None;
        let base = BaseRef {
            repo_root: dir.display().to_string(),
            git_oid: vepo_git::current_head(&dir).unwrap(),
        };
        let (root, tip) = {
            let s = store.as_ref().unwrap();
            let root = s
                .create_root_delta("line", base, vec![], Provenance::new("t", "root"), false)
                .unwrap();
            let tip = s
                .create_delta(
                    Some("line"),
                    vec![root.id.clone()],
                    root.base.clone(),
                    vec![],
                    Provenance::new("t", "tip"),
                )
                .unwrap();
            (root, tip)
        };
        let mut call = |name: &str, args: Value| {
            dispatch_tool(&dir, &mut store, &cas, &mut cache, name, &args, "op")
        };

        // IDs as vepo prints them: full 64 hex digits and the 12-digit short form.
        for id in [tip.id.as_str(), tip.id.short()] {
            for (tool, args) in [
                ("vepo_rewind", json!({ "delta": id, "steps": 1 })),
                ("vepo_redo", json!({ "delta": id })),
                ("vepo_rm", json!({ "delta": id, "path": "a.txt" })),
                (
                    "vepo_mv",
                    json!({ "delta": id, "from": "a.txt", "to": "b.txt" }),
                ),
                ("vepo_drop", json!({ "delta": id })),
            ] {
                let err = call(tool, args).unwrap_err();
                assert!(err.starts_with("IMMUTABLE_TARGET"), "{tool} {id}: {err}");
            }
        }
        // Names that are not ID syntax keep their own errors.
        for name in ["abc123", "fix-auth", "feat/oauth-2", "bbn-plan-a"] {
            let err = call("vepo_drop", json!({ "delta": name })).unwrap_err();
            assert!(err.starts_with("UNKNOWN_REF"), "{name}: {err}");
            let err = call("vepo_rewind", json!({ "delta": name })).unwrap_err();
            assert!(err.contains("not found"), "{name}: {err}");
        }

        // A named ref still rewinds and redoes; nothing above made or moved a ref.
        let rewound = call("vepo_rewind", json!({ "delta": "line", "steps": 1 })).unwrap();
        assert_eq!(rewound["delta_id"], root.id.as_str());
        let redone = call("vepo_redo", json!({ "delta": "line" })).unwrap();
        assert_eq!(redone["previous_delta_id"], root.id.as_str());
        assert_eq!(redone["delta_id"], tip.id.as_str());
        assert_eq!(redone["ref"], "line");
        let again = call("vepo_redo", json!({ "delta": "line" })).unwrap();
        assert_eq!(again["redone"], false);

        // A ref that already has an all-hex name (made before such names were reserved)
        // stays usable.
        {
            let s = VepoStore::open(&dir).unwrap();
            s.set_ref("deadbeef", &tip.id).unwrap();
        }
        let legacy = call("vepo_rewind", json!({ "delta": "deadbeef", "steps": 1 })).unwrap();
        assert_eq!(legacy["delta_id"], root.id.as_str());
        let refs = VepoStore::open(&dir).unwrap().list_refs().unwrap();
        let names: Vec<&str> = refs.iter().map(|(name, _)| name.as_str()).collect();
        assert_eq!(names, ["deadbeef", "line"]);
        let _ = std::fs::remove_dir_all(&dir);
    }
}
