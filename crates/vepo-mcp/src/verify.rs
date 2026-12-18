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
    verify(repo, store, call, None)
}

#[derive(Clone, Copy)]
struct Integration<'a> {
    ids: &'a [String],
    target: &'a str,
    profile: &'a str,
}

pub(super) fn integrate(
    repo: &Path,
    store: &VepoStore,
    names: &[String],
    ids: &[String],
    target: &str,
    command: &[String],
    profile: &str,
) -> Result<Value, String> {
    blake3::Hash::from_hex(profile).map_err(|_| "invalid integration profile")?;
    let args = json!({"deltas": names, "command": command});
    let call = ToolCall {
        name: "vepo_integrate",
        args: &args,
        op_id: &vepo_core::events::new_op_id(),
        cancellation: None,
    };
    verify(
        repo,
        store,
        call,
        Some(Integration {
            ids,
            target,
            profile,
        }),
    )
}

// A common commit alone is insufficient if a saved Delta names a different
// checkout. Resolve aliases before comparing the roots.
fn check_alignment(repo: &Path, inputs: &[vepo_core::Delta]) -> Result<(), String> {
    let root = repo.canonicalize().map_err(|e| e.to_string())?;
    let oid = &inputs
        .first()
        .ok_or("empty integration selection")?
        .base
        .git_oid;
    if !matches!(oid.len(), 40 | 64) || !oid.bytes().all(|b| b.is_ascii_hexdigit()) {
        return Err("integration requires a full base commit ID".into());
    }
    for d in inputs {
        if &d.base.git_oid != oid {
            return Err("integration requires a common base commit".into());
        }
        if std::fs::canonicalize(&d.base.repo_root).map_err(|e| e.to_string())? != root {
            return Err("integration input belongs to a different repository".into());
        }
    }
    Ok(())
}

// Request an owned dependency copy without automatic package installation.
// Freshness is checked separately before accepting that copy.
fn integration_opts() -> MountOpts {
    MountOpts {
        capture_writes: false,
        writable_deps: true,
        ..Default::default()
    }
}

fn record_build(
    report: &mut Value,
    mut inputs: Value,
    profile: Option<&str>,
) -> Result<(), String> {
    if let Some(profile) = profile {
        inputs["profile"] = json!(profile);
    }
    report["build_id"] = json!(digest(&inputs)?);
    report["build_inputs"] = inputs;
    Ok(())
}

// A trusted integration checker can explicitly share one diagnostic with
// session participants. Never fall back to copying raw output.
fn failure_detail(stderr: &str) -> Option<&str> {
    let message = stderr
        .lines()
        .find_map(|line| line.strip_prefix("VEPO_FEEDBACK: "))?
        .trim();
    let detail = message[..message.floor_char_boundary(1024)].trim_end();
    (!detail.is_empty()).then_some(detail)
}

fn verify(
    repo: &Path,
    store: &VepoStore,
    call: ToolCall<'_>,
    integration: Option<Integration<'_>>,
) -> Result<Value, String> {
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
    // Only the explicit plan can supply executable behavior for background work.
    let mut opts = if integration.is_some() {
        integration_opts()
    } else {
        MountOpts::for_run(&cfg, refs[0], op_id, RunIntent::Diagnostic, Vec::new())
    };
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
    let (pinned, mut source, pins) = if let Some(Integration { ids, .. }) = integration {
        let (inputs, pins) = store.retain_inputs(&refs).map_err(|e| e.to_string())?;
        if !inputs.iter().map(|d| &d.id.0).eq(ids) {
            return Err("integration inputs changed".into());
        }
        check_alignment(repo, &inputs)?;
        for (name, d) in refs.iter().zip(&inputs) {
            validate_output_name(name)?;
            if store.get_ref_id(name).map_err(|e| e.to_string())?.as_ref() != Some(&d.id)
                || d.ops.is_empty()
                || d.has_conflicts()
            {
                return Err(format!(
                    "expected a named, nonempty, resolved Delta: {name}"
                ));
            }
        }
        let source = if inputs.len() == 1 {
            inputs.into_iter().next().unwrap()
        } else {
            let _guard = store.acquire_pub_lock().map_err(|e| e.to_string())?;
            let composed =
                vepo_direct::compose_pinned(repo, store, &inputs, &refs, None, "mcp-integrate")
                    .map_err(|e| e.to_string())?;
            pins.keep(&composed).map_err(|e| e.to_string())?;
            composed
        };
        (ids.to_vec(), source, pins)
    } else if let [name] = refs.as_slice() {
        // Do not recompose a preview: run its exact ID, retaining blobs until completion.
        let (d, pins) = store.retain_input(name).map_err(|e| e.to_string())?;
        (vec![d.id.0.clone()], d, pins)
    } else {
        vepo_direct::compose_retained(repo, store, &refs, "mcp-verify")
            .map_err(|e| e.to_string())?
    };
    super::check_pinned_ids(&refs, &pinned)?;
    if let Some(Integration { target, .. }) = integration {
        use vepo_git::ancestry::{base_relation, BaseRelation};
        match base_relation(repo, &source.base.git_oid, target) {
            BaseRelation::Same => (),
            BaseRelation::Behind { .. } if source.has_conflicts() => (),
            BaseRelation::Behind { .. } => {
                // Protect staged blobs until the derived Delta is a GC root.
                // Only read pins survive into execution. No ref ever moves.
                let _guard = store.acquire_pub_lock().map_err(|e| e.to_string())?;
                source = vepo_project::rebase_delta_onto(
                    repo,
                    store,
                    "integration",
                    &source,
                    target,
                    target,
                )
                .map_err(|e| e.to_string())?;
                pins.keep(&source).map_err(|e| e.to_string())?;
            }
            rel => return Err(rel.describe("integration target")),
        }
    }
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
        record_build(&mut report, inputs, integration.map(|i| i.profile))?;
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
        if integration.is_some() {
            let paths: Vec<_> = source.conflicts.iter().map(|c| &c.path).collect();
            return finish("conflicts", json!({"paths": paths}));
        }
        return finish(
            "conflicts",
            json!({"reason": "conflicts", "conflicts":source.conflicts}),
        );
    }
    if integration.is_some() && source.ops.is_empty() {
        return finish("integrated", json!({}));
    }
    if integration.is_some() {
        use vepo_project::MacWarmSkeletonProjector as Projector;
        let view = VirtualView::for_delta(repo, &source, store.cas());
        let expected = Projector::compute_dep_env_key_from_view(&view);
        if expected != Projector::compute_dep_inputs_key_from_host_files(repo)
            || expected != Projector::compute_dep_env_key_from_host(repo)
        {
            return Err("integration needs matching local dependency inputs".into());
        }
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
    let mut report = if integration.is_some() {
        json!({"input_digest": outcome.input_digest})
    } else if check {
        json!(outcome)
    } else {
        json!({"stdout": outcome.exec.stdout, "stderr": outcome.exec.stderr, "input_digest": outcome.input_digest})
    };
    if integration.is_some() && status == "failed" {
        if let Some(detail) = failure_detail(&outcome.exec.stderr) {
            report["detail"] = json!(detail);
        }
    }
    report["runner_mutated_inputs"] = json!(outcome.inputs_changed);
    report["exit_code"] = json!(outcome.exec.exit_code);
    finish(status, report)
}

#[cfg(test)]
mod integration_flow {
    use super::*;

    #[test]
    fn only_the_first_explicit_stderr_diagnostic_is_shared() {
        assert_eq!(
            failure_detail(
                "private\nVEPO_FEEDBACK:   expected 2  \r\nVEPO_FEEDBACK: second\nprivate"
            ),
            Some("expected 2")
        );
        assert_eq!(failure_detail("log: VEPO_FEEDBACK: secret"), None);
        assert_eq!(failure_detail("VEPO_FEEDBACK:  \nprivate"), None);
        let prefix = "x".repeat(1023);
        let stderr = format!("VEPO_FEEDBACK: {prefix}é");
        assert_eq!(failure_detail(&stderr), Some(prefix.as_str()));
    }

    #[test]
    fn profile_changes_integration_build_id_only() {
        let inputs = json!({"tool": "vepo_verify"});
        let mut report = json!({});
        record_build(&mut report, inputs.clone(), None).unwrap();
        assert_eq!(report["build_inputs"], inputs);
        assert_eq!(report["build_id"], digest(&inputs).unwrap());

        let a = digest("first").unwrap();
        let b = digest("second").unwrap();
        record_build(&mut report, inputs.clone(), Some(&a)).unwrap();
        let first = report["build_id"].clone();
        record_build(&mut report, inputs, Some(&b)).unwrap();
        assert_eq!(report["build_inputs"]["profile"], b);
        assert_ne!(report["build_id"], first);
        assert_eq!(report["build_id"], digest(&report["build_inputs"]).unwrap());
    }

    #[test]
    fn background_mount_skips_setup_and_host_overlays() {
        let opts = integration_opts();
        assert!(opts.writable_deps && !opts.install_diverged_deps);
        assert!(!opts.capture_writes && !opts.keep_artifacts);
        assert!(opts.setup_cmd.is_none() && opts.services.is_empty());
        assert!(opts.on_mount_hook.is_none() && opts.on_teardown_hook.is_none());
        assert!(opts.sync_files.is_empty() && opts.env_templates.is_empty());
    }

    #[test]
    fn require_one_repo_and_one_full_base_before_composing() {
        let repo = std::env::current_dir().unwrap();
        let input = |path: &Path, git_oid: String| {
            vepo_core::Delta::new(
                vec![],
                BaseRef {
                    repo_root: path.display().to_string(),
                    git_oid,
                },
                vec![],
                vec![],
                Provenance::new("test", "alignment"),
            )
        };
        let oid = "a".repeat(40);
        let pair = |path: &Path, other: String| {
            check_alignment(&repo, &[input(&repo, oid.clone()), input(path, other)])
        };
        assert!(pair(&repo.join("."), oid.clone()).is_ok());
        assert!(pair(&repo, "b".repeat(40)).is_err());
        assert!(pair(repo.parent().unwrap(), oid.clone()).is_err());
        assert!(check_alignment(&repo, &[input(&repo, "HEAD".into())]).is_err());
    }
}
