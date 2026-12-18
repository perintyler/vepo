//! Counterfactual verification engine (`vepo verify --mode counterfactual`),
//! candidate comparison (`vepo compare`), structured test parsers, and bounded log storage.
//! Implements §2.2, §3.5, and §6.3 of `docs/INTERFACE_SPEC.md`.

use anyhow::{bail, Context, Result};
use std::collections::{BTreeMap, BTreeSet};
use std::fs;
use std::path::Path;
use std::time::Instant;
use vepo_core::{
    Advisories, CompareCandidate, CompareCell, CompareResult, CounterfactualCheck,
    CounterfactualMatrix, CounterfactualSplit, CounterfactualVerdict, Delta, DeltaOp,
    EvidenceLevel, ExecutionMeta, ExecutionPhasesMs, InconclusiveReason, Provenance,
    StandardVerdict, VepoConfig, VepoStore, VerdictRecord, WorkerTier, SCHEMA_VERSION,
};
use vepo_direct::VirtualView;
use vepo_project::{run_private_checkout, MountOpts, PrivateUse};

/// Persist command output to `<repo>/.vepo/logs/<log_id>.log` and return `(log_id, truncated_stdout, truncated_stderr, truncated)`.
pub fn persist_bounded_log(
    repo_root: &Path,
    stdout: &str,
    stderr: &str,
    max_inline_bytes: usize,
) -> (String, String, String, bool) {
    let mut h = blake3::Hasher::new();
    h.update(stdout.as_bytes());
    h.update(b"\0");
    h.update(stderr.as_bytes());
    h.update(
        std::time::SystemTime::now()
            .duration_since(std::time::UNIX_EPOCH)
            .map(|d| d.as_nanos())
            .unwrap_or(0)
            .to_le_bytes()
            .as_slice(),
    );
    let log_id = format!("log_{}", &h.finalize().to_hex()[..16]);
    let logs_dir = repo_root.join(".vepo").join("logs");
    let _ = fs::create_dir_all(&logs_dir);
    let _ = fs::write(logs_dir.join(format!("{log_id}.stdout")), stdout.as_bytes());
    let _ = fs::write(logs_dir.join(format!("{log_id}.stderr")), stderr.as_bytes());
    let combined = format!("{stdout}{stderr}");
    let _ = fs::write(
        logs_dir.join(format!("{log_id}.combined")),
        combined.as_bytes(),
    );

    let trunc_out = stdout.len() > max_inline_bytes;
    let trunc_err = stderr.len() > max_inline_bytes;
    let inline_out = if trunc_out {
        stdout[..stdout.floor_char_boundary(max_inline_bytes)].to_string()
    } else {
        stdout.to_string()
    };
    let inline_err = if trunc_err {
        stderr[..stderr.floor_char_boundary(max_inline_bytes)].to_string()
    } else {
        stderr.to_string()
    };
    (log_id, inline_out, inline_err, trunc_out || trunc_err)
}

/// Read a chunk of a persisted log file (`vepo logs <log_id>` / `vepo_logs`).
pub fn read_persisted_log(
    repo_root: &Path,
    log_id: &str,
    stream: &str,
    offset: usize,
    limit: usize,
) -> Result<(String, usize, bool)> {
    let ext = match stream {
        "stdout" => "stdout",
        "stderr" => "stderr",
        _ => "combined",
    };
    let path = repo_root
        .join(".vepo")
        .join("logs")
        .join(format!("{log_id}.{ext}"));
    if !path.is_file() {
        bail!("log `{log_id}` ({ext}) not found");
    }
    let bytes = fs::read(&path)?;
    let start = offset.min(bytes.len());
    let end = start.saturating_add(limit).min(bytes.len());
    let chunk = String::from_utf8_lossy(&bytes[start..end]).to_string();
    let eof = end >= bytes.len();
    Ok((chunk, end, eof))
}

#[derive(Debug, Clone, Default)]
pub struct ParsedTestOutput {
    pub parser: String,
    pub evidence_level: Option<EvidenceLevel>,
    pub tests_executed: usize,
    pub failed_test_ids: Vec<String>,
    pub passed_test_ids: Vec<String>,
    pub skipped_test_ids: Vec<String>,
    pub setup_or_compile_error: bool,
}

/// Parse structured test output from `cargo test`, `pytest`, or `vitest`/`jest`.
/// Falls back to `ExitCodeOnly` for opaque commands.
pub fn parse_test_output(
    command: &[String],
    stdout: &str,
    stderr: &str,
    exit_code: i32,
) -> ParsedTestOutput {
    let combined = format!("{stdout}\n{stderr}");
    let cmd_str = command.join(" ");

    // Detect compile/import/syntax setup errors before test execution
    let setup_or_compile_error = combined.contains("error[E")
        || combined.contains("could not compile")
        || combined.contains("ModuleNotFoundError:")
        || combined.contains("ImportError:")
        || combined.contains("SyntaxError:")
        || combined.contains("ERROR collecting ")
        || combined.contains("Cannot find module ");

    // 1. Cargo test parser (`test foo::bar ... ok` / `FAILED` / `ignored`)
    if cmd_str.contains("cargo") && cmd_str.contains("test") {
        let mut passed = Vec::new();
        let mut failed = Vec::new();
        let mut skipped = Vec::new();
        for line in combined.lines() {
            let t = line.trim();
            if let Some(rest) = t.strip_prefix("test ") {
                if let Some((name, status)) = rest.rsplit_once(" ... ") {
                    match status.trim() {
                        "ok" => passed.push(name.trim().to_string()),
                        "FAILED" => failed.push(name.trim().to_string()),
                        s if s.starts_with("ignored") => skipped.push(name.trim().to_string()),
                        _ => {}
                    }
                }
            }
        }
        let executed = passed.len() + failed.len();
        if executed > 0 || !skipped.is_empty() || setup_or_compile_error {
            return ParsedTestOutput {
                parser: "cargo_test".to_string(),
                evidence_level: Some(EvidenceLevel::StructuredTestIds),
                tests_executed: executed,
                failed_test_ids: failed,
                passed_test_ids: passed,
                skipped_test_ids: skipped,
                setup_or_compile_error,
            };
        }
    }

    // 2. Pytest parser (`PASSED path::test_x`, `FAILED path::test_x`, `path::test_x PASSED/FAILED`)
    if cmd_str.contains("pytest") {
        let mut passed = Vec::new();
        let mut failed = Vec::new();
        let mut skipped = Vec::new();
        for line in combined.lines() {
            let t = line.trim();
            if let Some(rest) = t.strip_prefix("FAILED ") {
                let id = rest.split_whitespace().next().unwrap_or(rest).to_string();
                if !failed.contains(&id) {
                    failed.push(id);
                }
            } else if let Some(rest) = t.strip_prefix("PASSED ") {
                let id = rest.split_whitespace().next().unwrap_or(rest).to_string();
                if !passed.contains(&id) {
                    passed.push(id);
                }
            } else if t.contains("::") && (t.ends_with(" PASSED") || t.contains(" PASSED ")) {
                if let Some(id) = t.split_whitespace().next() {
                    if !passed.contains(&id.to_string()) {
                        passed.push(id.to_string());
                    }
                }
            } else if t.contains("::") && (t.ends_with(" FAILED") || t.contains(" FAILED ")) {
                if let Some(id) = t.split_whitespace().next() {
                    if !failed.contains(&id.to_string()) {
                        failed.push(id.to_string());
                    }
                }
            } else if t.contains("::") && t.contains(" SKIPPED") {
                if let Some(id) = t.split_whitespace().next() {
                    skipped.push(id.to_string());
                }
            }
        }
        let executed = passed.len() + failed.len();
        if executed > 0 || !skipped.is_empty() || setup_or_compile_error {
            return ParsedTestOutput {
                parser: "pytest".to_string(),
                evidence_level: Some(EvidenceLevel::StructuredTestIds),
                tests_executed: executed,
                failed_test_ids: failed,
                passed_test_ids: passed,
                skipped_test_ids: skipped,
                setup_or_compile_error,
            };
        }
    }

    // 3. Vitest / Jest parser (`✓ ...` / `× ...` / `FAIL ...`)
    if cmd_str.contains("vitest") || cmd_str.contains("jest") || cmd_str.contains("pnpm test") {
        let mut passed = Vec::new();
        let mut failed = Vec::new();
        for line in combined.lines() {
            let t = line.trim();
            if let Some(rest) = t.strip_prefix("✓ ").or_else(|| t.strip_prefix("✔ ")) {
                passed.push(rest.trim().to_string());
            } else if let Some(rest) = t.strip_prefix("× ").or_else(|| t.strip_prefix("✕ ")) {
                failed.push(rest.trim().to_string());
            }
        }
        let executed = passed.len() + failed.len();
        if executed > 0 || setup_or_compile_error {
            return ParsedTestOutput {
                parser: "vitest_jest".to_string(),
                evidence_level: Some(EvidenceLevel::StructuredTestIds),
                tests_executed: executed,
                failed_test_ids: failed,
                passed_test_ids: passed,
                skipped_test_ids: Vec::new(),
                setup_or_compile_error,
            };
        }
    }

    let _ = exit_code;
    ParsedTestOutput {
        parser: "opaque".to_string(),
        evidence_level: Some(EvidenceLevel::ExitCodeOnly),
        tests_executed: 0,
        failed_test_ids: Vec::new(),
        passed_test_ids: Vec::new(),
        skipped_test_ids: Vec::new(),
        setup_or_compile_error,
    }
}

/// Heuristic test-op classification (path-based + AST declaration key heuristic).
pub fn is_test_op(
    op: &DeltaOp,
    explicit_test_paths: &[String],
    explicit_test_ops: &[String],
) -> bool {
    let op_id = format!("{}::{}", op.path, op.key);
    if !explicit_test_ops.is_empty() {
        return explicit_test_ops
            .iter()
            .any(|x| x == &op_id || x == &op.key);
    }
    if !explicit_test_paths.is_empty() {
        return explicit_test_paths.iter().any(|p| op.path.contains(p));
    }
    let p = op.path.to_ascii_lowercase();
    if p.starts_with("tests/")
        || p.contains("/tests/")
        || p.contains("__tests__/")
        || p.ends_with("_test.rs")
        || p.ends_with("_test.go")
        || p.ends_with("_test.py")
        || p.contains("/test_")
        || p.starts_with("test_")
        || p.contains(".test.")
        || p.contains(".spec.")
    {
        return true;
    }
    // Same-file Rust `#[cfg(test)]` / test function heuristic
    let k = op.key.to_ascii_lowercase();
    k.contains("test") && (op.path.ends_with(".rs") || op.path.ends_with(".py"))
}

/// Collect root and nested dependency manifests from a `VirtualView` for `deps_fingerprint`.
pub fn collect_manifest_contents(view: &VirtualView<'_>) -> BTreeMap<String, Vec<u8>> {
    let mut map: BTreeMap<String, Vec<u8>> = BTreeMap::new();
    if let Ok(res) = view.find_files(None, None, None, 50_000) {
        for (rel, _) in res.files {
            if VepoConfig::is_dependency_manifest_path(&rel) {
                if let Ok(Some((bytes, _))) = view.read_file(&rel) {
                    map.insert(rel, bytes);
                }
            }
        }
    }
    map
}

/// Compute a deterministic `policy_digest` for an ad-hoc command or named policy.
pub fn compute_ad_hoc_policy_digest(
    mode: &str,
    command: &[String],
    min_evidence: EvidenceLevel,
) -> String {
    let p = vepo_core::VerificationPolicy {
        mode: mode.to_string(),
        command: command.to_vec(),
        min_evidence,
        history_sensitive: false,
        reruns_on_flaky: 0,
        timeout_sec: 300,
    };
    p.policy_digest()
}

pub(crate) fn diagnostic_opts(cfg: &VepoConfig) -> MountOpts {
    MountOpts {
        readonly_paths: cfg.readonly_paths.clone(),
        setup_cmd: cfg.setup_cmd.clone(),
        sync_files: cfg.sync_files.clone(),
        env_templates: cfg.env.clone(),
        services: cfg.services.clone(),
        stream_output: false,
        ..Default::default()
    }
}

/// Run a single candidate Delta in a private virtual checkout and return a `CounterfactualCheck`.
#[allow(clippy::too_many_arguments)]
fn run_single_check(
    repo_root: &Path,
    store: &VepoStore,
    role: &str,
    removed_op: Option<String>,
    candidate: &Delta,
    command: &[String],
    cfg: &VepoConfig,
) -> Result<(CounterfactualCheck, ParsedTestOutput, bool)> {
    let t0 = Instant::now();
    let opts = diagnostic_opts(cfg);
    let run_res = run_private_checkout(
        store,
        repo_root,
        candidate,
        PrivateUse::Diagnostic,
        &command[0],
        &command[1..],
        &opts,
    )?;
    let elapsed_ms = t0.elapsed().as_millis() as u64;
    let stdout_str = &run_res.exec.stdout;
    let stderr_str = &run_res.exec.stderr;
    let (log_id, _, _, _) = persist_bounded_log(repo_root, stdout_str, stderr_str, 16384);
    let parsed = parse_test_output(command, stdout_str, stderr_str, run_res.exec.exit_code);
    let outcome = if parsed.setup_or_compile_error {
        "setup_or_compile_error".to_string()
    } else if run_res.exec.exit_code == 0 {
        "pass".to_string()
    } else if !parsed.failed_test_ids.is_empty() {
        "assertion_fail".to_string()
    } else {
        "nonzero_exit".to_string()
    };
    let check = CounterfactualCheck {
        role: role.to_string(),
        removed_op,
        candidate_delta_id: candidate.id.0.clone(),
        outcome,
        exit_code: run_res.exec.exit_code,
        tests_executed: parsed.tests_executed,
        failed_test_ids: parsed.failed_test_ids.clone(),
        passed_test_ids: parsed.passed_test_ids.clone(),
        skipped_test_ids: parsed.skipped_test_ids.clone(),
        setup_or_compile_error: parsed.setup_or_compile_error,
        execution: Some(ExecutionMeta {
            worker_tier: WorkerTier::Cold,
            previous_delta_id: None,
            changed_paths_count: candidate.ops.len(),
            reuse_reason: "private_verify_checkout".to_string(),
            deps_synced: false,
            total_ms: elapsed_ms,
            phases_ms: ExecutionPhasesMs {
                acquire: 0,
                project: 0,
                deps: 0,
                exec: elapsed_ms,
                capture: 0,
                cleanup: 0,
            },
        }),
        log_id,
    };
    Ok((
        check,
        parsed,
        run_res
            .inputs_changed
            .context("missing private input observation")?,
    ))
}

/// Execute `--mode counterfactual` verification on a pinned candidate Delta (§3.5 & §6.3).
#[allow(clippy::too_many_arguments)]
pub fn run_counterfactual_verify(
    repo_root: &Path,
    store: &VepoStore,
    pins: &vepo_core::store::ReadPins<'_>,
    cfg: &VepoConfig,
    candidate: &Delta,
    pinned_delta_ids: Vec<String>,
    policy_name: Option<String>,
    policy_digest: String,
    command: &[String],
    test_paths: &[String],
    test_ops_filter: &[String],
    explicit_test_ids: &[String],
    ablate_ops: &[String],
    ablate_all: bool,
    allow_opaque_exit_code: bool,
    advisories: Advisories,
) -> Result<CounterfactualMatrix> {
    let mut test_ops = Vec::new();
    let mut impl_ops = Vec::new();
    for op in &candidate.ops {
        if is_test_op(op, test_paths, test_ops_filter) {
            test_ops.push(op.clone());
        } else {
            impl_ops.push(op.clone());
        }
    }

    let view = VirtualView::for_delta(repo_root, candidate, store.cas());
    let manifests = collect_manifest_contents(&view);
    let deps_fp = cfg.compute_deps_fingerprint(&manifests);
    let env_fp = cfg.compute_env_fingerprint(command);
    let tree_oid = format!("tree_{}", &candidate.id.0[..16.min(candidate.id.0.len())]);
    let verdict_id = format!(
        "v_{}",
        &blake3::hash(
            format!(
                "cf:{}:{}:{}:{}",
                candidate.id.0,
                policy_digest,
                deps_fp,
                chrono::Utc::now().timestamp_nanos_opt().unwrap_or(0)
            )
            .as_bytes()
        )
        .to_hex()[..16]
    );

    let split = CounterfactualSplit {
        method: if !test_ops_filter.is_empty() || !test_paths.is_empty() {
            "explicit_selector".to_string()
        } else {
            "path_and_ast_heuristic".to_string()
        },
        test_ops: test_ops
            .iter()
            .map(|o| format!("{}::{}", o.path, o.key))
            .collect(),
        impl_ops: impl_ops
            .iter()
            .map(|o| format!("{}::{}", o.path, o.key))
            .collect(),
        regression_test_ids: explicit_test_ids.to_vec(),
    };

    if test_ops.is_empty() || impl_ops.is_empty() {
        let reason = if test_ops.is_empty() {
            InconclusiveReason::NoTestOps
        } else {
            InconclusiveReason::NoImplOps
        };
        return Ok(CounterfactualMatrix {
            schema_version: SCHEMA_VERSION,
            verdict_id,
            mode: "counterfactual".to_string(),
            pinned_base_oid: candidate.base.git_oid.clone(),
            pinned_delta_ids,
            candidate_delta_id: candidate.id.0.clone(),
            pinned_tree_oid: tree_oid,
            policy: policy_name,
            policy_digest,
            command: command.to_vec(),
            deps_fingerprint: deps_fp,
            env_fingerprint: env_fp,
            runner_mutated_inputs: false,
            evidence_level: EvidenceLevel::ExitCodeOnly,
            runner_parser: "none".to_string(),
            split,
            verdict: CounterfactualVerdict::Inconclusive,
            uncertainty_reasons: vec![format!("{reason:?}")],
            checks: Vec::new(),
            inconclusive_reason: Some(reason),
            advisories,
        });
    }

    // 1. Construct private `base + test_ops` candidate (never mutates author refs)
    let base_plus_test = Delta::new(
        vec![],
        candidate.base.clone(),
        test_ops.clone(),
        vec![],
        Provenance::new("vepo-verify", "counterfactual base_plus_test"),
    );
    pins.put_candidate(&base_plus_test)?;

    let (base_check, base_parsed, base_mutated) = run_single_check(
        repo_root,
        store,
        "base_plus_test",
        None,
        &base_plus_test,
        command,
        cfg,
    )?;

    let (fix_check, fix_parsed, fix_mutated) = run_single_check(
        repo_root,
        store,
        "fix_plus_test",
        None,
        candidate,
        command,
        cfg,
    )?;

    let mut checks = vec![base_check.clone(), fix_check.clone()];
    let mut runner_mutated_inputs = base_mutated || fix_mutated;
    let evidence_level = base_parsed
        .evidence_level
        .unwrap_or(EvidenceLevel::ExitCodeOnly);
    let mut uncertainty_reasons = Vec::new();
    let mut inconclusive_reason = None;

    let mut verdict = if base_check.setup_or_compile_error || fix_check.setup_or_compile_error {
        inconclusive_reason = Some(InconclusiveReason::SetupOrCompileError);
        CounterfactualVerdict::Inconclusive
    } else if evidence_level == EvidenceLevel::ExitCodeOnly && !allow_opaque_exit_code {
        inconclusive_reason = Some(InconclusiveReason::OpaqueExitCode);
        CounterfactualVerdict::Inconclusive
    } else if base_check.exit_code == 0 {
        CounterfactualVerdict::NotReproduced
    } else if fix_check.exit_code != 0 {
        CounterfactualVerdict::StillFailing
    } else if evidence_level == EvidenceLevel::StructuredTestIds {
        // Verify that target regression test IDs failed on base and passed on fix
        let f_base: BTreeSet<&str> = base_check
            .failed_test_ids
            .iter()
            .map(String::as_str)
            .collect();
        let p_fix: BTreeSet<&str> = fix_check
            .passed_test_ids
            .iter()
            .map(String::as_str)
            .collect();
        if base_check.tests_executed == 0 || f_base.is_empty() {
            inconclusive_reason = Some(InconclusiveReason::ZeroTestsExecuted);
            CounterfactualVerdict::Inconclusive
        } else if !explicit_test_ids.is_empty()
            && !explicit_test_ids
                .iter()
                .any(|t| f_base.contains(t.as_str()))
        {
            CounterfactualVerdict::NotReproduced
        } else if f_base.iter().all(|t| p_fix.contains(t)) {
            CounterfactualVerdict::ReproducedAndFixed
        } else {
            inconclusive_reason = Some(InconclusiveReason::ZeroTestsExecuted);
            CounterfactualVerdict::Inconclusive
        }
    } else {
        // Opaque exit code opted in
        uncertainty_reasons.push("opaque_exit_code_cannot_prove_same_test_id".to_string());
        CounterfactualVerdict::ReproducedAndFixed
    };

    // Optional ablation checks (only when requested or --ablate-all with >=2 impl ops)
    if verdict == CounterfactualVerdict::ReproducedAndFixed {
        let targets_to_ablate: Vec<String> = if !ablate_ops.is_empty() {
            ablate_ops.to_vec()
        } else if ablate_all && impl_ops.len() >= 2 {
            impl_ops
                .iter()
                .map(|o| format!("{}::{}", o.path, o.key))
                .collect()
        } else {
            Vec::new()
        };

        for target_op in targets_to_ablate {
            let remaining: Vec<DeltaOp> = candidate
                .ops
                .iter()
                .filter(|o| format!("{}::{}", o.path, o.key) != target_op && o.key != target_op)
                .cloned()
                .collect();
            let ablated = Delta::new(
                vec![],
                candidate.base.clone(),
                remaining,
                vec![],
                Provenance::new("vepo-verify", format!("ablation without {target_op}")),
            );
            pins.put_candidate(&ablated)?;
            let (ab_check, _, ab_mut) = run_single_check(
                repo_root,
                store,
                "ablation",
                Some(target_op),
                &ablated,
                command,
                cfg,
            )?;
            runner_mutated_inputs |= ab_mut;
            if ab_check.exit_code == 0 {
                verdict = CounterfactualVerdict::AblationPassed;
            }
            checks.push(ab_check);
        }
    }

    // Persist VerdictRecord in SQLite store
    let rec = VerdictRecord {
        schema_version: SCHEMA_VERSION,
        verdict_id: verdict_id.clone(),
        mode: "counterfactual".to_string(),
        pinned_base_oid: candidate.base.git_oid.clone(),
        pinned_delta_ids: pinned_delta_ids.clone(),
        candidate_delta_id: candidate.id.0.clone(),
        pinned_tree_oid: tree_oid.clone(),
        policy: policy_name.clone(),
        policy_digest: policy_digest.clone(),
        command: command.to_vec(),
        deps_fingerprint: deps_fp.clone(),
        env_fingerprint: env_fp.clone(),
        runner_mutated_inputs,
        evidence_level,
        verdict: serde_json::to_value(verdict)
            .ok()
            .and_then(|v| v.as_str().map(str::to_string))
            .unwrap_or_else(|| "inconclusive".to_string()),
        exit_code: verdict.exit_code().as_i32(),
        tests_executed: fix_parsed.tests_executed,
        failed_test_ids: fix_parsed.failed_test_ids,
        inconclusive_reason,
        log_id: fix_check.log_id.clone(),
        created_at: chrono::Utc::now().to_rfc3339(),
        execution: fix_check.execution.clone(),
        advisories: advisories.clone(),
    };
    let _ = store.put_verdict(&rec);

    Ok(CounterfactualMatrix {
        schema_version: SCHEMA_VERSION,
        verdict_id,
        mode: "counterfactual".to_string(),
        pinned_base_oid: candidate.base.git_oid.clone(),
        pinned_delta_ids,
        candidate_delta_id: candidate.id.0.clone(),
        pinned_tree_oid: tree_oid,
        policy: policy_name,
        policy_digest,
        command: command.to_vec(),
        deps_fingerprint: deps_fp,
        env_fingerprint: env_fp,
        runner_mutated_inputs,
        evidence_level,
        runner_parser: base_parsed.parser,
        split,
        verdict,
        uncertainty_reasons,
        checks,
        inconclusive_reason,
        advisories,
    })
}

/// Evaluate competing candidates (`vepo compare [--cross-test] [--test-from]`).
#[allow(clippy::too_many_arguments)]
pub fn run_compare(
    repo_root: &Path,
    store: &VepoStore,
    pins: &vepo_core::store::ReadPins<'_>,
    cfg: &VepoConfig,
    candidates: &[(Option<String>, Delta)],
    cross_test: bool,
    test_from: Option<(Option<String>, Delta)>,
    command: &[String],
) -> Result<CompareResult> {
    if candidates.is_empty() {
        bail!("vepo compare requires at least one candidate");
    }
    let base_oid = candidates[0].1.base.git_oid.clone();
    if candidates
        .iter()
        .chain(test_from.iter())
        .any(|(_, d)| d.base.git_oid != base_oid || d.has_conflicts())
    {
        bail!("compare requires resolved candidates on one Git base");
    }
    let cand_summaries: Vec<CompareCandidate> = candidates
        .iter()
        .map(|(r, d)| CompareCandidate {
            ref_name: r.clone(),
            delta_id: d.id.0.clone(),
        })
        .collect();

    let mut matrix = Vec::new();
    if !cross_test {
        for (r, d) in candidates {
            let (chk, _, _) = run_single_check(repo_root, store, "compare", None, d, command, cfg)?;
            matrix.push(CompareCell {
                test_source_delta_id: d.id.0.clone(),
                test_source_ref: r.clone(),
                impl_delta_id: d.id.0.clone(),
                impl_ref: r.clone(),
                outcome: chk.outcome,
                exit_code: chk.exit_code,
                log_id: chk.log_id,
            });
        }
    } else {
        let mut test_sources: Vec<(Option<String>, Delta)> = candidates.to_vec();
        if let Some(tf) = test_from {
            test_sources.push(tf);
        }
        let base_delta = Delta::new(
            vec![],
            candidates[0].1.base.clone(),
            vec![],
            vec![],
            Provenance::new("vepo-compare", "base"),
        );
        for (tr, td) in &test_sources {
            let t_ops: Vec<DeltaOp> = td
                .ops
                .iter()
                .filter(|o| is_test_op(o, &[], &[]))
                .cloned()
                .collect();
            if t_ops.is_empty() {
                continue;
            }
            let test_only = Delta::new(
                vec![],
                td.base.clone(),
                t_ops,
                vec![],
                Provenance::new("vepo-compare", "test_only"),
            );
            // Apply test_only to base and to every candidate implementation
            let mut impls: Vec<(Option<String>, Delta)> =
                vec![(Some("base".to_string()), base_delta.clone())];
            impls.extend(candidates.iter().cloned());
            for (ir, idelta) in impls {
                let composed = vepo_core::compose_deltas(&[&idelta, &test_only]);
                if !composed.is_clean() {
                    matrix.push(CompareCell {
                        test_source_delta_id: td.id.0.clone(),
                        test_source_ref: tr.clone(),
                        impl_delta_id: idelta.id.0.clone(),
                        impl_ref: ir,
                        outcome: "conflict".to_string(),
                        exit_code: 3,
                        log_id: String::new(),
                    });
                    continue;
                }
                let combined = Delta::new(
                    vec![],
                    td.base.clone(),
                    composed.ops,
                    vec![],
                    Provenance::new("vepo-compare", "cross_test"),
                );
                pins.put_candidate(&combined)?;
                let (chk, _, _) = run_single_check(
                    repo_root,
                    store,
                    "cross_test",
                    None,
                    &combined,
                    command,
                    cfg,
                )?;
                matrix.push(CompareCell {
                    test_source_delta_id: td.id.0.clone(),
                    test_source_ref: tr.clone(),
                    impl_delta_id: idelta.id.0.clone(),
                    impl_ref: ir,
                    outcome: chk.outcome,
                    exit_code: chk.exit_code,
                    log_id: chk.log_id,
                });
            }
        }
    }

    Ok(CompareResult {
        schema_version: SCHEMA_VERSION,
        pinned_base_oid: base_oid,
        candidates: cand_summaries,
        matrix,
    })
}

/// Convert a `StandardVerdict` run into a persisted `VerdictRecord`.
#[allow(clippy::too_many_arguments)]
pub fn record_standard_verdict(
    repo_root: &Path,
    store: &VepoStore,
    cfg: &VepoConfig,
    candidate: &Delta,
    pinned_delta_ids: Vec<String>,
    policy_name: Option<String>,
    policy_digest: String,
    command: &[String],
    stdout: &str,
    stderr: &str,
    exit_code: i32,
    runner_mutated_inputs: bool,
    elapsed_ms: u64,
    advisories: Advisories,
) -> VerdictRecord {
    let view = VirtualView::for_delta(repo_root, candidate, store.cas());
    let manifests = collect_manifest_contents(&view);
    let deps_fp = cfg.compute_deps_fingerprint(&manifests);
    let env_fp = cfg.compute_env_fingerprint(command);
    let tree_oid = format!("tree_{}", &candidate.id.0[..16.min(candidate.id.0.len())]);
    let (log_id, _, _, _) = persist_bounded_log(repo_root, stdout, stderr, 16384);
    let parsed = parse_test_output(command, stdout, stderr, exit_code);
    let evidence_level = parsed.evidence_level.unwrap_or(EvidenceLevel::ExitCodeOnly);
    let std_verdict = if parsed.setup_or_compile_error {
        StandardVerdict::Inconclusive
    } else if exit_code == 0 {
        StandardVerdict::Passed
    } else {
        StandardVerdict::Failed
    };
    let verdict_id = format!(
        "v_{}",
        &blake3::hash(
            format!(
                "std:{}:{}:{}",
                candidate.id.0,
                policy_digest,
                chrono::Utc::now().timestamp_nanos_opt().unwrap_or(0)
            )
            .as_bytes()
        )
        .to_hex()[..16]
    );
    let rec = VerdictRecord {
        schema_version: SCHEMA_VERSION,
        verdict_id,
        mode: "standard".to_string(),
        pinned_base_oid: candidate.base.git_oid.clone(),
        pinned_delta_ids,
        candidate_delta_id: candidate.id.0.clone(),
        pinned_tree_oid: tree_oid,
        policy: policy_name,
        policy_digest,
        command: command.to_vec(),
        deps_fingerprint: deps_fp,
        env_fingerprint: env_fp,
        runner_mutated_inputs,
        evidence_level,
        verdict: match std_verdict {
            StandardVerdict::Passed => "passed".to_string(),
            StandardVerdict::Failed => "failed".to_string(),
            StandardVerdict::Inconclusive => "inconclusive".to_string(),
        },
        exit_code,
        tests_executed: parsed.tests_executed,
        failed_test_ids: parsed.failed_test_ids,
        inconclusive_reason: if parsed.setup_or_compile_error {
            Some(InconclusiveReason::SetupOrCompileError)
        } else {
            None
        },
        log_id,
        created_at: chrono::Utc::now().to_rfc3339(),
        execution: Some(ExecutionMeta {
            worker_tier: WorkerTier::Cold,
            previous_delta_id: None,
            changed_paths_count: candidate.ops.len(),
            reuse_reason: "private_verify_checkout".to_string(),
            deps_synced: false,
            total_ms: elapsed_ms,
            phases_ms: ExecutionPhasesMs {
                acquire: 0,
                project: 0,
                deps: 0,
                exec: elapsed_ms,
                capture: 0,
                cleanup: 0,
            },
        }),
        advisories,
    };
    let _ = store.put_verdict(&rec);
    rec
}
