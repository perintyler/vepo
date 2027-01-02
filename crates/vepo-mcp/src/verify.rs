//! A private check is evidence for exactly one pinned source. Its fingerprint
//! identifies the declared inputs, not a hermetic environment or a cache key.
use super::*;
use std::sync::{Mutex, OnceLock};
use vepo_project::compute::{ComputeEngine, ComputeError, ComputePlan, StepReport, StepStatus};

// Reject explicit null rather than silently selecting a private checkout.
pub(crate) fn virtual_plan<'de, D: serde::Deserializer<'de>>(
    d: D,
) -> Result<Option<ComputePlan>, D::Error> {
    ComputePlan::deserialize(d).map(Some)
}

#[derive(Deserialize)]
#[serde(deny_unknown_fields)]
struct Request {
    deltas: Vec<String>,
    isolate_budget: Option<usize>,
    #[serde(default)]
    command: Vec<String>,
    #[serde(default, deserialize_with = "virtual_plan")]
    virtual_compute: Option<ComputePlan>,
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

pub(super) fn checked_config(repo: &Path) -> Result<vepo_core::VepoConfig, String> {
    vepo_core::VepoConfig::load_checked(repo).map_err(|e| e.to_string())
}

pub(super) fn run(
    repo: &Path,
    store: &VepoStore,
    call: ToolCall<'_>,
    cfg: vepo_core::VepoConfig,
) -> Result<Value, String> {
    verify(repo, store, call, cfg, None)
}

// One entry per integration session. Never keep Merkle trees for an
// unbounded series of branch tips. In-flight workers retain their own Arc.
#[derive(Default)]
pub(super) struct SelectedCache(Mutex<Option<SelectedEntry>>);

struct SelectedEntry {
    target: String,
    profile: String,
    engine: Arc<ComputeEngine>,
}

impl SelectedCache {
    fn get(
        &self,
        repo: &Path,
        target: &str,
        profile: &str,
    ) -> Result<Arc<ComputeEngine>, ComputeError> {
        let mut current = self.0.lock().unwrap_or_else(|e| e.into_inner());
        if let Some(entry) = current.as_ref() {
            if entry.target == target && entry.profile == profile {
                return Ok(Arc::clone(&entry.engine));
            }
        }
        let engine = Arc::new(ComputeEngine::open_selected_temporary(repo)?);
        *current = Some(SelectedEntry {
            target: target.to_owned(),
            profile: profile.to_owned(),
            engine: Arc::clone(&engine),
        });
        Ok(engine)
    }
}

#[derive(Clone, Copy)]
struct Integration<'a> {
    ids: &'a [String],
    target: &'a str,
    profile: &'a str,
    selected_compute: Option<&'a ComputePlan>,
    selected: &'a SelectedCache,
    isolate_budget: Option<usize>,
    fresh: &'a dyn Fn() -> Result<(), String>,
    active: &'a dyn Fn() -> bool,
}

// The selected executor hashes installation_id as part of every recipe.
// Bind even a warm hit to the trusted plan and tool profile, independently
// of the author revisions. Native selected steps never mount an installation.
fn scoped_selected(plan: &ComputePlan, profile: &str) -> Result<ComputePlan, String> {
    let mut scoped = plan.clone();
    for step in &mut scoped.steps {
        step.toolchain.installation_id = Some(digest((
            "vepo.integration.selected.v1",
            profile,
            &step.toolchain.installation_id,
        ))?);
    }
    Ok(scoped)
}

#[allow(clippy::too_many_arguments)]
pub(super) fn integrate(
    repo: &Path,
    store: &VepoStore,
    names: &[String],
    ids: &[String],
    target: &str,
    plan: &flow::Plan,
    profile: &str,
    selected: &SelectedCache,
    fresh: &dyn Fn() -> Result<(), String>,
    active: &dyn Fn() -> bool,
) -> Result<Value, String> {
    blake3::Hash::from_hex(profile).map_err(|_| "invalid integration profile")?;
    // Native selected execution is authorized only by the session plan.
    // Never accept it from a tool request or silently fall back to a checkout.
    let selected_compute = plan
        .selected_compute
        .as_ref()
        .map(|p| scoped_selected(p, profile))
        .transpose()?;
    let args = match (&plan.virtual_compute, &selected_compute) {
        (None, Some(_)) if plan.command.is_empty() && plan.isolate_budget.is_none() => {
            json!({"deltas": names})
        }
        (_, Some(_)) => return Err("ambiguous selected integration plan".into()),
        (Some(compute), None) => json!({"deltas":names, "virtual_compute":compute}),
        (None, None) => json!({"deltas":names, "command":plan.command}),
    };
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
        checked_config(repo)?,
        Some(Integration {
            ids,
            target,
            profile,
            isolate_budget: plan.isolate_budget,
            selected_compute: selected_compute.as_ref(),
            selected,
            fresh,
            active,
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

// Bind evidence to the ordered action keys and immutable output identities.
// Cache hits must have the same build ID as the corresponding cold executions.
fn compute_report(
    id: &str,
    plan: &ComputePlan,
    steps: &[StepReport],
    background: bool,
) -> Result<(&'static str, Value), String> {
    let order = plan.validate_virtual().map_err(|e| e.to_string())?;
    if steps.is_empty()
        || steps.len() != order.len()
        || steps
            .iter()
            .zip(order)
            .any(|(s, i)| s.delta_id != id || s.step_name != plan.steps[i].name)
    {
        return Err("incomplete or mismatched computation".into());
    }
    let keys: Vec<_> = steps
        .iter()
        .map(|s| (&s.compute_key, &s.artifact_digest))
        .collect();
    let failure = steps
        .iter()
        .find(|s| s.exit_code != 0 && s.status != StepStatus::SkippedFailedDep);
    if failure.is_none()
        && steps
            .iter()
            .any(|s| s.status == StepStatus::SkippedFailedDep)
    {
        return Err("computation skipped a required step".into());
    }
    let mut report = json!({
        "input_digest": digest(keys)?,
        "exit_code":failure.map_or(0,|s|s.exit_code),
    });
    if background {
        // Never put output, argv, environment, or arbitrary step names on
        // the shared candidate list. Flow scopes detail to the exact author.
        report["steps"] = Value::Array(
            steps
                .iter()
                .map(|s| {
                    json!({
                        "compute_key":s.compute_key,"artifact_digest":s.artifact_digest,
                        "status":s.status,"exit_code":s.exit_code,
                    })
                })
                .collect(),
        );
        if let Some(detail) = failure.and_then(|s| failure_detail(&s.stderr)) {
            report["detail"] = json!(detail);
        }
    } else {
        report["steps"] = json!(steps);
    }
    Ok((
        if failure.is_some() {
            "failed"
        } else {
            "passed"
        },
        report,
    ))
}

fn finalize_compute_report(
    (status, report): (&'static str, Value),
    current: impl FnOnce() -> Result<bool, String>,
    cancelled: impl Fn() -> bool,
) -> Result<(&'static str, Value), String> {
    // Formatting steps can take time, and current() can block on the
    // publication lock. Discard the entire step report in either race.
    if cancelled() {
        return Ok(("cancelled", json!({})));
    }
    let fresh = current();
    if cancelled() {
        return Ok(("cancelled", json!({})));
    }
    Ok((if fresh? { status } else { "stale" }, report))
}

fn dependencies_match(repo: &Path, store: &VepoStore, source: &vepo_core::Delta) -> bool {
    use vepo_project::MacWarmSkeletonProjector as Projector;
    let view = VirtualView::for_delta(repo, source, store.cas());
    let expected = Projector::compute_dep_env_key_from_view(&view);
    expected == Projector::compute_dep_inputs_key_from_host_files(repo)
        && expected == Projector::compute_dep_env_key_from_host(repo)
}

// Protect the gap between composing a candidate and registering its GC root.
// Never hold the publication lock while the command runs.
fn compose_selection(
    repo: &Path,
    store: &VepoStore,
    pins: &vepo_core::store::ReadPins<'_>,
    inputs: &[vepo_core::Delta],
    refs: &[&str],
) -> Result<vepo_core::Delta, String> {
    let _guard = store.acquire_pub_lock().map_err(|e| e.to_string())?;
    let source = vepo_direct::compose_pinned(repo, store, inputs, refs, None, "mcp-verify")
        .map_err(|e| e.to_string())?;
    pins.keep(&source).map_err(|e| e.to_string())?;
    Ok(source)
}

fn isolation_selection(
    names: &[String],
    inputs: &[vepo_core::Delta],
) -> Result<BTreeMap<String, vepo_core::HashId>, String> {
    let mut selection = BTreeMap::new();
    for (name, input) in names.iter().zip(inputs) {
        if input.has_conflicts() || selection.values().any(|id| id == &input.id) {
            return Err("isolation requires distinct resolved Delta revisions".into());
        }
        selection.insert(name.clone(), input.id.clone());
    }
    Ok(selection)
}

fn subset_candidate(
    repo: &Path,
    store: &VepoStore,
    pins: &vepo_core::store::ReadPins<'_>,
    selection: &BTreeMap<String, vepo_core::HashId>,
    subset: &[String],
    base: &BaseRef,
) -> Result<vepo_core::Delta, String> {
    let inputs = subset
        .iter()
        .map(|name| store.get_delta(&selection[name]))
        .collect::<Result<Vec<_>, _>>()
        .map_err(|e| e.to_string())?;
    match inputs.len() {
        0 => {
            let base = vepo_core::Delta::new(
                vec![],
                base.clone(),
                vec![],
                vec![],
                Provenance::new("mcp-verify", "isolation base"),
            );
            pins.put_candidate(&base).map_err(|e| e.to_string())?;
            Ok(base)
        }
        1 => Ok(inputs.into_iter().next().unwrap()),
        _ => compose_selection(
            repo,
            store,
            pins,
            &inputs,
            &subset.iter().map(String::as_str).collect::<Vec<_>>(),
        ),
    }
}

fn verify(
    repo: &Path,
    store: &VepoStore,
    call: ToolCall<'_>,
    cfg: vepo_core::VepoConfig,
    integration: Option<Integration<'_>>,
) -> Result<Value, String> {
    let ToolCall {
        name,
        args,
        op_id,
        cancellation,
    } = call;
    let started = std::time::Instant::now();
    let check = name == "vepo_check";
    let Request {
        deltas,
        mut isolate_budget,
        command,
        virtual_compute,
    } = if check {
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
            isolate_budget: None,
            virtual_compute: None,
            command,
        }
    } else {
        Request::deserialize(args).map_err(|e| e.to_string())?
    };
    if deltas.is_empty() || deltas.iter().any(|s| s.trim().is_empty()) {
        return Err("expected at least one non-empty Delta ref or ID".into());
    }
    let selected_compute = integration.and_then(|i| i.selected_compute);
    let compute = selected_compute.or(virtual_compute.as_ref());
    let execution_mode = if selected_compute.is_some() {
        "selected"
    } else {
        "virtual"
    };
    if let Some(plan) = compute {
        if args.get("command").is_some() || plan.steps.is_empty() {
            return Err("expected either command or a nonempty virtual_compute plan".into());
        }
        plan.validate_virtual().map_err(|e| e.to_string())?;
    } else if command.first().is_none_or(String::is_empty)
        || command.iter().any(|s| s.contains('\0'))
    {
        return Err("invalid verification command".into());
    }

    if args.get("isolate_budget").is_some()
        && (!matches!(isolate_budget, Some(1..=256))
            || !(2..=16).contains(&deltas.len())
            || compute.is_some()
            || integration.is_some())
    {
        return Err(
            "isolate_budget requires 1 to 256 extra attempts, a private command and 2 to 16 Deltas"
                .into(),
        );
    }
    let refs: Vec<_> = deltas.iter().map(String::as_str).collect();
    // Only the explicit plan can supply executable behavior for background work.
    let mut opts = if integration.is_some() || compute.is_some() {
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
    let mut selection = BTreeMap::new();
    let (pinned, mut source, pins) = if let Some(background) = integration {
        let ids = background.ids;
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
        // Only the trusted plan can request background diagnostics. Aliases
        // and rebased candidates still get their normal full check, but a
        // subset of the original revisions would not explain that result.
        if let Some(budget) = background.isolate_budget.filter(|budget| {
            (1..=256).contains(budget)
                && compute.is_none()
                && (2..=16).contains(&inputs.len())
                && inputs[0].base.git_oid == background.target
        }) {
            if let Ok(distinct) = isolation_selection(&deltas, &inputs) {
                selection = distinct;
                isolate_budget = Some(budget);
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
    } else if isolate_budget.is_some() {
        let (inputs, pins) = store.retain_inputs(&refs).map_err(|e| e.to_string())?;
        check_alignment(repo, &inputs)?;
        selection = isolation_selection(&deltas, &inputs)?;
        let source = compose_selection(repo, store, &pins, &inputs, &refs)?;
        (inputs.into_iter().map(|d| d.id.0).collect(), source, pins)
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
    let command_digest = match compute {
        Some(plan) => digest((execution_mode, plan))?,
        None => digest(&command)?,
    };
    let finish = |status: &str, mut report: Value| -> Result<Value, String> {
        let inputs = json!({
            "protocol": "vepo-verify-v1",
            "tool": name,
            "base_oid": source.base.git_oid,
            "delta_id": source.id.0,
            "pinned_delta_ids": pinned,
            "command_digest": command_digest,
            "config_digest": config_digest,
            "server_digest": server,
            "delta_name": opts.delta_name,
            "projected_digest": report["input_digest"],
        });
        if compute.is_some() {
            report["execution"] = json!(execution_mode);
        }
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
    // A deleted or newly ambiguous input is also stale. Read a fresh snapshot
    // of the entire selection while the publication guard protects against GC.
    let current = || -> Result<bool, String> {
        Ok(digest(checked_config(repo)?)? == config_digest && {
            let _guard = store.acquire_pub_lock().map_err(|e| e.to_string())?;
            store
                .pin_inputs(&refs)
                .is_ok_and(|now| now.iter().map(|d| &d.id.0).eq(pinned.iter()))
        })
    };
    if let Some(plan) = compute {
        // Share only the compute engine. Each call resolves
        // its own source, retains its own pins and builds its own report.
        let run = |engine: &ComputeEngine| {
            engine.run_plan_with_cancel(store, source.id.as_str(), plan, cancellation)
        };
        let result = match integration {
            Some(i) if selected_compute.is_some() => i
                .selected
                .get(repo, i.target, i.profile)
                .and_then(|engine| run(&engine)),
            _ => ComputeEngine::open_virtual(repo).and_then(|engine| run(&engine)),
        };
        if cancelled() {
            return finish("cancelled", json!({}));
        }
        let steps = match result {
            Ok(steps) => steps,
            Err(e) => return finish("error", json!({"reason":e.to_string()})),
        };
        let result = compute_report(source.id.as_str(), plan, &steps, integration.is_some())?;
        let (status, report) = finalize_compute_report(result, current, cancelled)?;
        return finish(status, report);
    }
    if (integration.is_some() || isolate_budget.is_some())
        && !dependencies_match(repo, store, &source)
    {
        return Err(if integration.is_some() {
            "integration needs matching local dependency inputs"
        } else {
            "isolation needs matching local dependency inputs"
        }
        .into());
    }
    let run = |candidate: &vepo_core::Delta| {
        run_private_checkout(
            store,
            repo,
            candidate,
            PrivateUse::Diagnostic,
            &command[0],
            &command[1..],
            &opts,
        )
    };
    let outcome = require_private_backend(&cfg.backend).and_then(|_| run(&source));
    // The private runner is synchronous. A cancellation during the command
    // discards its result after cleanup, without stopping sibling checks.
    let outcome = match outcome {
        Ok(o) => o,
        Err(_) if cancelled() => return finish("cancelled", json!({})),
        Err(e) => return finish("error", json!({"reason": e.to_string()})),
    };

    let fresh = current()?;
    if cancelled() {
        return finish("cancelled", json!({"input_digest": outcome.input_digest}));
    }
    let status = match (fresh, outcome.inputs_changed, outcome.exec.exit_code) {
        (false, ..) => "stale",
        (_, Some(true), _) => "mutated",
        (_, Some(false), 0) => "passed",
        (_, None, _) => "error",
        _ => "failed",
    };
    let mut isolation = None;
    if let Some(budget) =
        isolate_budget.filter(|_| status == "failed" && outcome.exec.exit_code == 1)
    {
        use vepo_project::isolation::{classify, diagnose_until};
        // Use the in-memory result. Never persist or return subset output.
        let full = classify(&cfg, &outcome, true);
        if full["outcome"] == "fail" {
            let observed = (
                pinned.clone(),
                json!({"candidate_id": source.id.0,"check":full}),
            );
            // Composition and dependency checks can take time. Recheck the
            // session immediately before execution. A failed check must stop
            // the entire search even if the target subsequently moves back.
            let superseded = std::cell::Cell::new(false);
            let session_changed = || integration.is_some_and(|i| (i.fresh)().is_err());
            isolation = diagnose_until(
                &deltas,
                &selection,
                budget,
                std::iter::once(observed),
                |subset| {
                    let candidate =
                        subset_candidate(repo, store, &pins, &selection, subset, &source.base)
                            .map_err(std::io::Error::other)?;
                    if candidate.has_conflicts()
                        || !dependencies_match(repo, store, &candidate)
                        || cancelled()
                    {
                        return Err(std::io::Error::other("subset unavailable").into());
                    }
                    if session_changed() {
                        superseded.set(true);
                        return Err(std::io::Error::other("superseded").into());
                    }
                    let result = run(&candidate)?;
                    Ok(json!({"candidate_id":candidate.id.0,"check":classify(&cfg,&result,true)}))
                },
                || {
                    cancelled()
                        || superseded.get()
                        // Check shutdown and replacement before preparation.
                        // Revalidate the target and profile just before execution.
                        || integration.is_some_and(|i| !(i.active)())
                        || !current().unwrap_or(false)
                },
            );
            let fresh = current();
            if cancelled() {
                return finish("cancelled", json!({"input_digest":outcome.input_digest}));
            }
            if !fresh? || isolation.is_none() || session_changed() {
                return finish("stale", json!({"input_digest":outcome.input_digest}));
            }
        }
    }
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
    if let Some(mut diagnosis) = isolation {
        // Session feedback is attached to many reads. Reserve per-subset
        // observations for explicit verification requests.
        if integration.is_some() {
            if let Some(summary) = diagnosis.as_object_mut() {
                summary.remove("observations");
            }
        }
        report["isolation"] = diagnosis;
    }
    report["runner_mutated_inputs"] = json!(outcome.inputs_changed);
    report["exit_code"] = json!(outcome.exec.exit_code);
    finish(status, report)
}

#[cfg(test)]
mod integration_flow {
    use super::*;

    #[test]
    fn selected_engine_reuses_one_target_and_profile_at_a_time() {
        let repo =
            std::env::temp_dir().join(format!("vepo-selected-{}", vepo_core::events::new_op_id()));
        std::fs::create_dir(&repo).unwrap();
        {
            let cache = SelectedCache::default();
            let first = cache.get(&repo, "base", "one").unwrap();
            let same = cache.get(&repo, "base", "one").unwrap();
            assert!(Arc::ptr_eq(&first, &same));
            let next = cache.get(&repo, "base", "two").unwrap();
            assert!(!Arc::ptr_eq(&first, &next));
            let moved = cache.get(&repo, "tip", "two").unwrap();
            assert!(!Arc::ptr_eq(&next, &moved));
            let back = cache.get(&repo, "base", "one").unwrap();
            assert!(!Arc::ptr_eq(&first, &back));
        }
        std::fs::remove_dir_all(repo).unwrap();
    }

    #[test]
    fn selected_compute_is_plan_only_and_scoped_to_each_profile() {
        let steps = json!({"steps":[
            {"name":"a","command":["/bin/true"]},
            {"name":"b","command":["/bin/false"]}
        ]});
        assert!(Request::deserialize(&json!({"deltas":["a"],"selected_compute":steps})).is_err());
        let plan: ComputePlan = serde_json::from_value(steps).unwrap();
        let first = scoped_selected(&plan, "one").unwrap();
        assert_eq!(first, scoped_selected(&plan, "one").unwrap());
        let second = scoped_selected(&plan, "two").unwrap();
        for (a, b) in first.steps.iter().zip(second.steps) {
            assert!(a.toolchain.installation_id.is_some());
            assert_ne!(a.toolchain.installation_id, b.toolchain.installation_id);
        }
        assert!(plan
            .steps
            .iter()
            .all(|s| s.toolchain.installation_id.is_none()));
    }

    #[test]
    fn virtual_cancellation_discards_output_before_and_during_freshness_check() {
        let result = || {
            (
                "passed",
                json!({"steps":[{"stdout":"private"}],"exit_code":0}),
            )
        };
        let discarded = ("cancelled", json!({}));
        assert_eq!(
            finalize_compute_report(result(), || panic!("already cancelled"), || true).unwrap(),
            discarded
        );

        let flag = AtomicBool::new(false);
        let (entered, wait_for_check) = std::sync::mpsc::channel();
        let (release, blocked) = std::sync::mpsc::channel();
        let cancelled = || flag.load(Ordering::Acquire);
        std::thread::scope(|scope| {
            let worker = scope.spawn(move || {
                let current = || {
                    entered.send(()).unwrap();
                    blocked.recv().unwrap();
                    Ok(true)
                };
                finalize_compute_report(result(), current, cancelled)
            });
            wait_for_check.recv().unwrap();
            flag.store(true, Ordering::Release);
            release.send(()).unwrap();
            assert_eq!(worker.join().unwrap().unwrap(), discarded);
        });
    }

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
    fn virtual_results_are_complete_exact_and_redacted() {
        let plan: ComputePlan = serde_json::from_value(json!({"steps":[
            {"name":"sensitive","command":["/bin/false"]},
            {"name":"second","deps":["sensitive"],"command":["/bin/true"]}
        ]}))
        .unwrap();
        let mut failure = StepReport {
            delta_id: "revision".into(),
            step_name: "sensitive".into(),
            compute_key: "key".into(),
            recipe_digest: "recipe".into(),
            input_digest: "input".into(),
            status: StepStatus::Executed,
            exit_code: 27,
            stdout: "private".into(),
            stderr: "private\nVEPO_FEEDBACK: fix me".into(),
            duration_ms: 1,
            cpu_ms: 1,
            artifact_digest: None,
        };
        let skipped = StepReport {
            step_name: "second".into(),
            status: StepStatus::SkippedFailedDep,
            exit_code: -1,
            ..failure.clone()
        };
        assert!(compute_report("revision", &plan, std::slice::from_ref(&failure), true).is_err());
        let reports = [failure.clone(), skipped.clone()];
        assert!(compute_report("other", &plan, &reports, true).is_err());
        let (status, r) = compute_report("revision", &plan, &reports, true).unwrap();
        assert_eq!(status, "failed");
        assert_eq!(r["exit_code"], 27);
        assert_eq!(r["detail"], "fix me");
        assert!(!r.to_string().contains("private"));
        assert!(!r.to_string().contains("sensitive"));
        failure.exit_code = 0;
        assert!(compute_report("revision", &plan, &[failure, skipped], true).is_err());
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
