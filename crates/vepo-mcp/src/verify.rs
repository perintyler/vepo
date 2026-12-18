//! A private check is evidence for exactly one pinned source. Its fingerprint
//! identifies the declared inputs, not a hermetic environment or a cache key.
use super::*;
use std::sync::OnceLock;

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Request {
    deltas: Vec<String>,
    command: Vec<String>,
}

fn digest(value: impl Serialize) -> Result<String, String> {
    let bytes = serde_json::to_vec(&value).map_err(|e| e.to_string())?;
    Ok(blake3::hash(&bytes).to_hex().to_string())
}

fn server_digest() -> Result<&'static str, String> {
    static HASH: OnceLock<Result<String, String>> = OnceLock::new();
    HASH.get_or_init(|| {
        #[cfg(target_os = "linux")]
        let executable = Ok("/proc/self/exe");
        #[cfg(not(target_os = "linux"))]
        let executable = std::env::current_exe();
        let mut file = executable
            .and_then(std::fs::File::open)
            .map_err(|e| e.to_string())?;
        let mut hash = blake3::Hasher::new();
        std::io::copy(&mut file, &mut hash).map_err(|e| e.to_string())?;
        Ok(hash.finalize().to_hex().to_string())
    })
    .as_deref()
    .map_err(String::clone)
}

pub(super) fn run(repo: &Path, store: &VepoStore, call: ToolCall<'_>) -> Result<Value, String> {
    let ToolCall {
        name,
        args,
        op_id,
        cancellation,
    } = call;
    let started = std::time::Instant::now();
    let cfg = vepo_core::VepoConfig::load(repo);
    let check = name == "vepo_check";
    let Request { deltas, command } = if check {
        #[derive(Deserialize)]
        #[serde(deny_unknown_fields)]
        struct Check {
            #[serde(default)]
            delta: String,
            #[serde(default)]
            args: Vec<String>,
        }
        let check_args = Check::deserialize(args).map_err(|e| e.to_string())?;
        if args.get("delta").is_some() && check_args.delta.trim().is_empty() {
            return Err("invalid check target".into());
        }
        let command = cfg
            .check_argv(&check_args.args)
            .ok_or("no `check_cmd` configured in vepo.toml")?;
        let target = resolve_explicit_or_env_or_slot_delta(repo, args)
            .ok_or("TARGET_REQUIRED: missing `delta`")?;
        Request {
            deltas: vec![target],
            command,
        }
    } else {
        Request::deserialize(args).map_err(|e| e.to_string())?
    };
    if deltas.is_empty() || deltas.iter().any(|s| s.trim().is_empty()) {
        return Err("expected at least one non-empty Delta ref or ID".into());
    }
    if command.first().is_none_or(String::is_empty) || command.iter().any(|s| s.contains('\0')) {
        return Err("invalid verification command".into());
    }

    let refs: Vec<_> = deltas.iter().map(String::as_str).collect();
    let mut opts = MountOpts::for_run(&cfg, refs[0], op_id, RunIntent::Diagnostic, Vec::new());
    if opts.on_mount_hook.is_some() || opts.on_teardown_hook.is_some() {
        return Err("MCP does not support configured checkout hooks. Use the CLI.".into());
    }
    if check {
        // Preserve check's live Slot checkpoint before resolving a named target.
        execution::admit(
            repo,
            refs[0],
            &cfg.backend,
            RunIntent::Diagnostic,
            &opts,
            false,
        )?;
        vepo_project::lease_client::require_no_transition(repo, refs[0])?;
    } else {
        opts.delta_name = None;
    }
    let (pinned, source, _pins) = if let [name] = refs.as_slice() {
        // Do not recompose a preview: run its exact ID, retaining blobs until completion.
        let (d, pins) = store.retain_input(name).map_err(|e| e.to_string())?;
        (vec![d.id.0.clone()], d, pins)
    } else {
        vepo_direct::compose_retained(repo, store, &refs, "mcp-verify")
            .map_err(|e| e.to_string())?
    };
    super::check_pinned_ids(&refs, &pinned)?;
    // Hash argv and config instead of reflecting potentially sensitive values.
    let config_digest = digest(&cfg)?;
    let server = server_digest()?;
    let finish = |status: &str, mut report: Value| -> Result<Value, String> {
        let inputs = json!({
            "protocol": "vepo-verify-v1",
            "tool": name,
            "base_oid": source.base.git_oid,
            "delta_id": source.id.0,
            "pinned_delta_ids": pinned,
            "command_digest": digest(&command)?,
            "config_digest": config_digest,
            "server_digest": server,
            "delta_name": opts.delta_name,
            "projected_digest": report["input_digest"],
        });
        report["delta_id"] = json!(source.id.0);
        report["base_oid"] = json!(source.base.git_oid);
        report["pinned_delta_ids"] = json!(pinned);
        report["build_id"] = json!(digest(&inputs)?);
        report["build_inputs"] = inputs;
        report["publication_eligible"] = json!(false);
        report["status"] = json!(status);
        report["verified"] = json!(status == "passed");
        if check {
            report["passed"] = json!(status == "passed");
            report["wall_ms"] = json!(started.elapsed().as_millis() as u64);
        }
        Ok(report)
    };
    let cancelled = || cancellation.is_some_and(|flag| flag.load(Ordering::Acquire));
    if cancelled() {
        return finish("cancelled", json!({}));
    }
    if source.has_conflicts() {
        return finish(
            "conflicts",
            json!({"reason": "conflicts", "conflicts":source.conflicts}),
        );
    }
    let outcome = require_private_backend(&cfg.backend).and_then(|_| {
        run_private_checkout(
            store,
            repo,
            &source,
            PrivateUse::Diagnostic,
            &command[0],
            &command[1..],
            &opts,
        )
    });
    // The private runner is synchronous. A cancellation during the command
    // discards its result after cleanup, without stopping sibling checks.
    let outcome = match outcome {
        Ok(o) => o,
        Err(_) if cancelled() => return finish("cancelled", json!({})),
        Err(e) => return finish("error", json!({"reason": e.to_string()})),
    };

    // A deleted or newly ambiguous input is also stale. Read a fresh snapshot
    // of the entire selection while the publication guard protects against GC.
    let current = digest(vepo_core::VepoConfig::load(repo))? == config_digest && {
        let _guard = store.acquire_pub_lock().map_err(|e| e.to_string())?;
        store
            .pin_inputs(&refs)
            .is_ok_and(|now| now.iter().map(|d| &d.id.0).eq(pinned.iter()))
    };
    if cancelled() {
        return finish("cancelled", json!({"input_digest": outcome.input_digest}));
    }
    let status = match (current, outcome.inputs_changed, outcome.exec.exit_code) {
        (false, ..) => "stale",
        (_, Some(true), _) => "mutated",
        (_, Some(false), 0) => "passed",
        (_, None, _) => "error",
        _ => "failed",
    };
    // Keep the legacy check and verify output shapes.
    let mut report = if check {
        json!(outcome)
    } else {
        json!({"stdout": outcome.exec.stdout, "stderr": outcome.exec.stderr, "input_digest": outcome.input_digest})
    };
    report["runner_mutated_inputs"] = json!(outcome.inputs_changed);
    report["exit_code"] = json!(outcome.exec.exit_code);
    finish(status, report)
}
