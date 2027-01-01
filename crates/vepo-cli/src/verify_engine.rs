//! Counterfactual verification engine (`vepo verify --mode counterfactual`),
//! candidate comparison (`vepo compare`), structured test parsers, and bounded log storage.
//! Implements §2.2, §3.5, and §6.3 of `docs/INTERFACE_SPEC.md`.

use anyhow::{bail, Context, Result};
use std::collections::{BTreeMap, BTreeSet};
use std::fs;
use std::path::Path;
use std::time::Instant;
use vepo_core::{
    Advisories, CasStore, CompareCandidate, CompareCell, CompareResult, CounterfactualCheck,
    CounterfactualMatrix, CounterfactualSplit, CounterfactualVerdict, Delta, DeltaOp,
    EvidenceLevel, ExecutionMeta, ExecutionPhasesMs, InconclusiveReason, Provenance,
    StandardVerdict, VepoConfig, VepoStore, VerdictRecord, WorkerTier, SCHEMA_VERSION,
};
use vepo_direct::source::Leaf;
use vepo_direct::VirtualView;
use vepo_project::{run_private_checkout, MountOpts, PrivateUse};

/// Persist command output to `<repo>/.vepo/logs/<log_id>.{stdout,stderr,combined}` and return `(log_id, truncated_stdout, truncated_stderr, truncated)`.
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
    let ext = vepo_core::interface::validate_log_stream(stream).map_err(anyhow::Error::msg)?;
    let path = vepo_core::interface::persisted_log_path(repo_root, log_id, ext)
        .filter(|path| path.is_file());
    let Some(path) = path else {
        bail!("log `{log_id}` ({ext}) not found");
    };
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
    pub tests_failed: usize,
    pub passed_test_ids: Vec<String>,
    pub skipped_test_ids: Vec<String>,
    pub setup_or_compile_error: bool,
}

impl ParsedTestOutput {
    /// A successful wrapper must never erase a reported test failure.
    /// Ordinary opaque commands still use their exit status alone.
    fn inconclusive_reason(&self) -> Option<InconclusiveReason> {
        if self.setup_or_compile_error {
            Some(InconclusiveReason::SetupOrCompileError)
        } else if self.tests_executed == 0
            && matches!(
                self.evidence_level,
                Some(EvidenceLevel::StructuredCounts | EvidenceLevel::StructuredTestIds)
            )
        {
            Some(InconclusiveReason::ZeroTestsExecuted)
        } else {
            None
        }
    }

    fn standard_verdict(&self, exit_code: i32) -> StandardVerdict {
        if self.inconclusive_reason().is_some() {
            StandardVerdict::Inconclusive
        } else if exit_code != 0 || self.tests_failed != 0 {
            StandardVerdict::Failed
        } else {
            StandardVerdict::Passed
        }
    }
}

/// libtest emits one summary per test binary, even in terse mode.
/// Do not turn arbitrary lines ending in "--- FAILED" into test IDs.
fn cargo_summary(line: &str) -> Option<(usize, usize)> {
    let (status, counts) = line.strip_prefix("test result: ")?.split_once(". ")?;
    let mut fields = counts.split("; ");
    let passed = fields
        .next()?
        .strip_suffix(" passed")?
        .parse::<usize>()
        .ok()?;
    let failed = fields
        .next()?
        .strip_suffix(" failed")?
        .parse::<usize>()
        .ok()?;
    fields
        .next()?
        .strip_suffix(" ignored")?
        .parse::<usize>()
        .ok()?;
    match (status, failed) {
        ("ok", 0) | ("FAILED", 1..) => Some((passed, failed)),
        _ => None,
    }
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
        let mut counts = None;
        let quiet = cmd_str
            .split_whitespace()
            .any(|arg| matches!(arg, "-q" | "--quiet" | "--format=terse"));
        for line in combined.lines() {
            if let Some((pass, fail)) = cargo_summary(line) {
                let (passed_count, failed_count) = counts.get_or_insert((0_usize, 0_usize));
                *passed_count = passed_count.saturating_add(pass);
                *failed_count = failed_count.saturating_add(fail);
                continue;
            }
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
        if let Some((pass, fail)) = counts {
            // A suite may mix terse and named binaries. Avoid double counting
            // the named rows, or claiming IDs when only totals are available.
            if quiet
                || fail > failed.len()
                || (pass > passed.len() && fail >= failed.len())
                || (passed.is_empty() && failed.is_empty() && skipped.is_empty())
            {
                return ParsedTestOutput {
                    parser: "cargo_test".to_string(),
                    evidence_level: Some(EvidenceLevel::StructuredCounts),
                    tests_executed: pass.saturating_add(fail),
                    tests_failed: fail,
                    setup_or_compile_error,
                    ..Default::default()
                };
            }
        }
        let executed = passed.len() + failed.len();
        if executed > 0 || !skipped.is_empty() || setup_or_compile_error {
            return ParsedTestOutput {
                parser: "cargo_test".to_string(),
                evidence_level: Some(EvidenceLevel::StructuredTestIds),
                tests_executed: executed,
                tests_failed: failed.len(),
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
                tests_failed: failed.len(),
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
                tests_failed: failed.len(),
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
        tests_failed: 0,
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

/// Compute a deterministic content-addressed digest of `Base(git_oid) ⊕ candidate`.
///
/// Two deltas with different `DeltaId`s (e.g. different provenance or algebraically equivalent
/// ops) that project to the exact same files, executable bits, symlinks, and deletions on top of
/// `candidate.base.git_oid` produce the exact same digest. No-op edits that leave a path identical
/// to `base` are omitted so an empty delta and a no-op delta hash identically.
pub fn tree_content_digest(repo_root: &Path, candidate: &Delta, cas: &CasStore) -> String {
    let mut h = blake3::Hasher::new();
    h.update(b"vepo-tree-digest-v1\0");
    h.update(candidate.base.git_oid.as_bytes());
    h.update(b"\0");

    let view = VirtualView::for_delta(repo_root, candidate, cas);
    let base_view =
        VirtualView::new_with_base(repo_root, Some(candidate.base.git_oid.clone()), &[], cas);
    let touched: BTreeSet<String> = view.touched_paths().into_iter().collect();

    for path in touched {
        let is_canonical = vepo_core::validate_rel_path(&path).as_deref() == Ok(path.as_str());
        if !is_canonical {
            // Non-canonical path (e.g. "src//lib.rs"): route to raw-op fallback with a
            // length-prefixed op count so it can never hash equal to an empty delta.
            h.update(&(path.len() as u64).to_le_bytes());
            h.update(path.as_bytes());
            h.update(b"\0noncanon\0");
            let ops: Vec<&DeltaOp> = candidate.ops.iter().filter(|o| o.path == path).collect();
            h.update(&(ops.len() as u64).to_le_bytes());
            for op in ops {
                h.update(op.op_hash().0.as_bytes());
                h.update(b"\0");
            }
            continue;
        }
        match (view.leaf(&path), base_view.leaf(&path)) {
            (Ok(leaf), Ok(base_leaf)) if !matches!(leaf, Leaf::Absent) && leaf == base_leaf => {
                // Path is identical to base (and not an explicit absent tombstone); skip so no-op
                // file/link deltas match clean base trees. Never skip `Leaf::Absent` because an
                // explicit deletion op suppresses `sync_files` even when absent in Git base.
            }
            (Ok(leaf), _) => {
                h.update(&(path.len() as u64).to_le_bytes());
                h.update(path.as_bytes());
                match leaf {
                    Leaf::Absent => {
                        h.update(b"\0absent\0");
                    }
                    Leaf::File(bytes, executable) => {
                        h.update(if executable {
                            b"\0file:1\0"
                        } else {
                            b"\0file:0\0"
                        });
                        h.update(blake3::hash(&bytes).as_bytes());
                    }
                    Leaf::Link(target) => {
                        h.update(b"\0link\0");
                        h.update(blake3::hash(&target).as_bytes());
                    }
                }
            }
            (Err(_), _) => {
                // Fallback for unprojectable paths: hash raw ops for this path with a
                // length-prefixed op count so distinct failing projections never falsely collide.
                h.update(&(path.len() as u64).to_le_bytes());
                h.update(path.as_bytes());
                h.update(b"\0err\0");
                let ops: Vec<&DeltaOp> = candidate.ops.iter().filter(|o| o.path == path).collect();
                h.update(&(ops.len() as u64).to_le_bytes());
                for op in ops {
                    h.update(op.op_hash().0.as_bytes());
                    h.update(b"\0");
                }
            }
        }
    }

    h.finalize().to_hex().to_string()
}

/// Deterministic `pinned_tree_oid` derived from the content-addressed virtual tree digest.
pub fn pinned_tree_oid_for_delta(repo_root: &Path, candidate: &Delta, cas: &CasStore) -> String {
    let digest = tree_content_digest(repo_root, candidate, cas);
    format!("tree_{}", &digest[..16.min(digest.len())])
}

/// Execution environment fingerprint used when recording and looking up verdicts.
/// Includes `cfg.compute_env_fingerprint(command)` plus all execution-affecting `vepo.toml`
/// isolation fields (`setup_cmd`, `readonly_paths`, `sync_files`, `services`).
pub fn verdict_env_fingerprint(cfg: &VepoConfig, command: &[String]) -> String {
    let base_env_fp = cfg.compute_env_fingerprint(command);
    let mut h = blake3::Hasher::new();
    h.update(b"vepo-verdict-env-v1\0");
    h.update(base_env_fp.as_bytes());
    h.update(b"\0");
    if let Some(setup) = &cfg.setup_cmd {
        h.update(b"setup:");
        h.update(&(setup.len() as u64).to_le_bytes());
        h.update(setup.as_bytes());
    }
    h.update(b"\0");
    h.update(&(cfg.readonly_paths.len() as u64).to_le_bytes());
    for p in &cfg.readonly_paths {
        h.update(&(p.len() as u64).to_le_bytes());
        h.update(p.as_bytes());
    }
    h.update(&(cfg.sync_files.len() as u64).to_le_bytes());
    for p in &cfg.sync_files {
        h.update(&(p.len() as u64).to_le_bytes());
        h.update(p.as_bytes());
    }
    h.update(&(cfg.services.len() as u64).to_le_bytes());
    for (name, svc) in &cfg.services {
        h.update(&(name.len() as u64).to_le_bytes());
        h.update(name.as_bytes());
        if let Ok(raw) = serde_json::to_vec(svc) {
            h.update(&(raw.len() as u64).to_le_bytes());
            h.update(&raw);
        }
    }
    h.finalize().to_hex().to_string()
}

/// Content-addressed key uniquely identifying an execution cell:
/// `(candidate.id, tree_content_digest, command, env_fingerprint, setup_cmd, readonly_paths, sync_files, env, services)`.
///
/// Includes `candidate.id` because `run_in_virtual_checkout` exposes `VEPO_DELTA_ID` to the child
/// process, so two content-identical Deltas with distinct IDs receive distinct child environments.
pub fn check_cell_key(
    repo_root: &Path,
    candidate: &Delta,
    cas: &CasStore,
    command: &[String],
    cfg: &VepoConfig,
) -> String {
    let tree_digest = tree_content_digest(repo_root, candidate, cas);
    let env_fp = verdict_env_fingerprint(cfg, command);

    let mut h = blake3::Hasher::new();
    h.update(b"vepo-check-cell-v2\0");
    h.update(&(candidate.id.0.len() as u64).to_le_bytes());
    h.update(candidate.id.0.as_bytes());
    h.update(b"\0");
    h.update(tree_digest.as_bytes());
    h.update(b"\0");
    h.update(&(command.len() as u64).to_le_bytes());
    for arg in command {
        h.update(&(arg.len() as u64).to_le_bytes());
        h.update(arg.as_bytes());
    }
    h.update(b"\0");
    h.update(env_fp.as_bytes());
    h.update(b"\0");
    h.update(&(cfg.env.len() as u64).to_le_bytes());
    for (k, v) in &cfg.env {
        h.update(&(k.len() as u64).to_le_bytes());
        h.update(k.as_bytes());
        h.update(&(v.len() as u64).to_le_bytes());
        h.update(v.as_bytes());
    }
    h.finalize().to_hex().to_string()
}

#[derive(Debug, Clone)]
struct SingleCheckOutcome {
    check: CounterfactualCheck,
    parsed: ParsedTestOutput,
    inputs_changed: bool,
}

/// Execution summary for `vepo compare` showing deduplication savings.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Default)]
pub struct CompareStats {
    pub total_cells: usize,
    pub executed_cells: usize,
    pub deduplicated_cells: usize,
    pub conflict_cells: usize,
}

/// Arbitrary check commands can share exclusive resources (ports, databases, locks).
/// Run one at a time so contention cannot change a verdict. Reuse identical cells.
fn execute_unique_checks(
    jobs: &[(String, &Delta)],
    mut runner: impl FnMut(&str, &Delta) -> Result<SingleCheckOutcome>,
) -> Result<BTreeMap<String, SingleCheckOutcome>> {
    let mut out = BTreeMap::new();
    for (key, delta) in jobs {
        if !out.contains_key(key) {
            out.insert(key.clone(), runner(key, delta)?);
        }
    }
    Ok(out)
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
    let outcome = match parsed.standard_verdict(run_res.exec.exit_code) {
        StandardVerdict::Inconclusive if parsed.setup_or_compile_error => "setup_or_compile_error",
        StandardVerdict::Inconclusive => "inconclusive",
        StandardVerdict::Passed => "pass",
        StandardVerdict::Failed if parsed.tests_failed != 0 => "assertion_fail",
        StandardVerdict::Failed => "nonzero_exit",
    }
    .to_string();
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

/// Look up a previously persisted passing `VerdictRecord` via `VepoStore::find_valid_verdict`.
///
/// Restricted to `required_mode == "standard"` (counterfactual verdicts are refused because
/// split/ablation selectors are not bound into `policy_digest`). Only reuses a verdict when
/// `(candidate_delta_id, pinned_base_oid, pinned_tree_oid, policy_digest, command,
/// deps_fingerprint, env_fingerprint [including services/sync_files/readonly_paths/setup_cmd],
/// mode, min_evidence)` all match strictly and the runner did not mutate inputs.
#[allow(clippy::too_many_arguments, dead_code)]
pub fn lookup_cached_verdict(
    repo_root: &Path,
    store: &VepoStore,
    cfg: &VepoConfig,
    candidate: &Delta,
    policy_digest: &str,
    command: &[String],
    required_mode: &str,
    min_evidence: EvidenceLevel,
) -> Result<Option<VerdictRecord>> {
    if required_mode != "standard" || candidate.has_conflicts() {
        return Ok(None);
    }
    let view = VirtualView::for_delta(repo_root, candidate, store.cas());
    let manifests = collect_manifest_contents(&view);
    let deps_fp = cfg.compute_deps_fingerprint(&manifests);
    let env_fp = verdict_env_fingerprint(cfg, command);
    let tree_oid = pinned_tree_oid_for_delta(repo_root, candidate, store.cas());

    let found = store.find_valid_verdict(
        &tree_oid,
        policy_digest,
        &deps_fp,
        &env_fp,
        required_mode,
        min_evidence,
        Some(&candidate.base.git_oid),
    )?;
    let Some(rec) = found else {
        return Ok(None);
    };
    if rec.candidate_delta_id != candidate.id.0
        || rec.pinned_base_oid != candidate.base.git_oid
        || rec.command != command
        || rec.env_fingerprint != env_fp
        || rec.runner_mutated_inputs
    {
        return Ok(None);
    }
    Ok(Some(rec))
}

/// Execute `--mode counterfactual` verification on a pinned candidate Delta (§3.5 & §6.3).
///
/// Deduplicates primary and ablation checks on
/// `(tree_content_digest, command, env)`.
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
    let env_fp = verdict_env_fingerprint(cfg, command);
    let tree_oid = pinned_tree_oid_for_delta(repo_root, candidate, store.cas());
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

    // Execute `base_plus_test` and `fix_plus_test` once per distinct cell.
    let base_key = check_cell_key(repo_root, &base_plus_test, store.cas(), command, cfg);
    let fix_key = check_cell_key(repo_root, candidate, store.cas(), command, cfg);
    let primary_jobs = vec![
        (base_key.clone(), &base_plus_test),
        (fix_key.clone(), candidate),
    ];
    let mut check_cache = execute_unique_checks(&primary_jobs, |_key, delta| {
        let (check, parsed, inputs_changed) = run_single_check(
            repo_root,
            store,
            "counterfactual",
            None,
            delta,
            command,
            cfg,
        )?;
        Ok(SingleCheckOutcome {
            check,
            parsed,
            inputs_changed,
        })
    })?;

    let base_out = check_cache
        .get(&base_key)
        .context("missing base_plus_test counterfactual outcome")?
        .clone();
    let fix_out = check_cache
        .get(&fix_key)
        .context("missing fix_plus_test counterfactual outcome")?
        .clone();

    let mut base_check = base_out.check;
    base_check.role = "base_plus_test".to_string();
    base_check.removed_op = None;
    base_check.candidate_delta_id = base_plus_test.id.0.clone();
    let base_parsed = base_out.parsed;
    let base_mutated = base_out.inputs_changed;

    let mut fix_check = fix_out.check;
    fix_check.role = "fix_plus_test".to_string();
    fix_check.removed_op = None;
    fix_check.candidate_delta_id = candidate.id.0.clone();
    let fix_parsed = fix_out.parsed;
    let fix_mutated = fix_out.inputs_changed;

    let mut checks = vec![base_check.clone(), fix_check.clone()];
    let mut runner_mutated_inputs = base_mutated || fix_mutated;
    let evidence_level = base_parsed
        .evidence_level
        .unwrap_or(EvidenceLevel::ExitCodeOnly);
    let mut uncertainty_reasons = Vec::new();
    let mut inconclusive_reason = None;

    let mut verdict = if let Some(reason) = base_parsed
        .inconclusive_reason()
        .or_else(|| fix_parsed.inconclusive_reason())
    {
        inconclusive_reason = Some(reason);
        CounterfactualVerdict::Inconclusive
    } else if evidence_level != EvidenceLevel::StructuredTestIds && !allow_opaque_exit_code {
        inconclusive_reason = Some(InconclusiveReason::OpaqueExitCode);
        CounterfactualVerdict::Inconclusive
    } else if base_check.exit_code == 0 {
        CounterfactualVerdict::NotReproduced
    } else if fix_check.exit_code != 0 || fix_parsed.tests_failed != 0 {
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

    // Optional ablation checks (only when requested or --ablate-all with >=2 impl ops).
    // Deduplicated against both
    // `base_plus_test`/`fix_plus_test` and sibling ablations.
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

        if !targets_to_ablate.is_empty() {
            let ablation_prov = Provenance::new("vepo-verify", "ablation");
            let mut planned_ablations: Vec<(String, Delta, String)> =
                Vec::with_capacity(targets_to_ablate.len());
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
                    ablation_prov.clone(),
                );
                pins.put_candidate(&ablated)?;
                let ab_key = check_cell_key(repo_root, &ablated, store.cas(), command, cfg);
                planned_ablations.push((target_op, ablated, ab_key));
            }

            let pending_jobs: Vec<(String, &Delta)> = planned_ablations
                .iter()
                .filter(|(_, _, key)| !check_cache.contains_key(key))
                .map(|(_, delta, key)| (key.clone(), delta))
                .collect();

            if !pending_jobs.is_empty() {
                let new_outcomes = execute_unique_checks(&pending_jobs, |_key, delta| {
                    let (check, parsed, inputs_changed) =
                        run_single_check(repo_root, store, "ablation", None, delta, command, cfg)?;
                    Ok(SingleCheckOutcome {
                        check,
                        parsed,
                        inputs_changed,
                    })
                })?;
                check_cache.extend(new_outcomes);
            }

            for (target_op, ablated, ab_key) in planned_ablations {
                let ab_out = check_cache
                    .get(&ab_key)
                    .context("missing ablation counterfactual outcome")?;
                let mut ab_check = ab_out.check.clone();
                ab_check.role = "ablation".to_string();
                ab_check.removed_op = Some(target_op);
                ab_check.candidate_delta_id = ablated.id.0.clone();
                runner_mutated_inputs |= ab_out.inputs_changed;
                if let Some(reason) = ab_out.parsed.inconclusive_reason() {
                    inconclusive_reason = Some(reason);
                    verdict = CounterfactualVerdict::Inconclusive;
                } else if ab_check.outcome == "pass" && inconclusive_reason.is_none() {
                    verdict = CounterfactualVerdict::AblationPassed;
                }
                checks.push(ab_check);
            }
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

enum PlannedCompareCell {
    Conflict(CompareCell),
    Pending {
        test_source_delta_id: String,
        test_source_ref: Option<String>,
        impl_delta_id: String,
        impl_ref: Option<String>,
        cell_key: String,
    },
}

/// Evaluate competing candidates (`vepo compare [--cross-test] [--test-from]`),
/// deduplicating identical `(tree_content_digest, command, env)` cells and executing
/// unique cells serially.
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
    let (res, stats) = run_compare_with_stats(
        repo_root, store, pins, cfg, candidates, cross_test, test_from, command,
    )?;
    if stats.deduplicated_cells > 0 {
        eprintln!(
            "[vepo compare] executed={} deduplicated={} total={}",
            stats.executed_cells, stats.deduplicated_cells, stats.total_cells
        );
    }
    Ok(res)
}

/// Evaluate competing candidates and return both the `CompareResult` matrix and
/// content-addressed cell deduplication statistics.
#[allow(clippy::too_many_arguments)]
pub fn run_compare_with_stats(
    repo_root: &Path,
    store: &VepoStore,
    pins: &vepo_core::store::ReadPins<'_>,
    cfg: &VepoConfig,
    candidates: &[(Option<String>, Delta)],
    cross_test: bool,
    test_from: Option<(Option<String>, Delta)>,
    command: &[String],
) -> Result<(CompareResult, CompareStats)> {
    let role = if cross_test { "cross_test" } else { "compare" };
    run_compare_with_runner(
        repo_root,
        store,
        pins,
        cfg,
        candidates,
        cross_test,
        test_from,
        command,
        |_key, delta| {
            let (check, parsed, inputs_changed) =
                run_single_check(repo_root, store, role, None, delta, command, cfg)?;
            Ok(SingleCheckOutcome {
                check,
                parsed,
                inputs_changed,
            })
        },
    )
}

#[allow(clippy::too_many_arguments)]
fn run_compare_with_runner<Run>(
    repo_root: &Path,
    store: &VepoStore,
    pins: &vepo_core::store::ReadPins<'_>,
    cfg: &VepoConfig,
    candidates: &[(Option<String>, Delta)],
    cross_test: bool,
    test_from: Option<(Option<String>, Delta)>,
    command: &[String],
    runner: Run,
) -> Result<(CompareResult, CompareStats)>
where
    Run: FnMut(&str, &Delta) -> Result<SingleCheckOutcome>,
{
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
    if let Some((name, source)) = &test_from {
        if !cross_test {
            bail!("--test-from requires --cross-test");
        }
        if !source.ops.iter().any(|op| is_test_op(op, &[], &[])) {
            bail!(
                "--test-from {} has no recognized test edits (try tests/ or *.test.*)",
                name.as_deref().unwrap_or(&source.id.0)
            );
        }
    }
    let cand_summaries: Vec<CompareCandidate> = candidates
        .iter()
        .map(|(r, d)| CompareCandidate {
            ref_name: r.clone(),
            delta_id: d.id.0.clone(),
        })
        .collect();

    let mut planned: Vec<PlannedCompareCell> = Vec::new();
    let mut unique_deltas: Vec<(String, Delta)> = Vec::new();
    let mut seen_keys: BTreeSet<String> = BTreeSet::new();
    let mut conflict_cells = 0usize;

    if !cross_test {
        for (r, d) in candidates {
            let key = check_cell_key(repo_root, d, store.cas(), command, cfg);
            if seen_keys.insert(key.clone()) {
                unique_deltas.push((key.clone(), d.clone()));
            }
            planned.push(PlannedCompareCell::Pending {
                test_source_delta_id: d.id.0.clone(),
                test_source_ref: r.clone(),
                impl_delta_id: d.id.0.clone(),
                impl_ref: r.clone(),
                cell_key: key,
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
        let cross_test_prov = Provenance::new("vepo-compare", "cross_test");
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
                    conflict_cells += 1;
                    planned.push(PlannedCompareCell::Conflict(CompareCell {
                        test_source_delta_id: td.id.0.clone(),
                        test_source_ref: tr.clone(),
                        impl_delta_id: idelta.id.0.clone(),
                        impl_ref: ir,
                        outcome: "conflict".to_string(),
                        exit_code: 3,
                        log_id: String::new(),
                    }));
                    continue;
                }
                let combined = Delta::new(
                    vec![],
                    td.base.clone(),
                    composed.ops,
                    vec![],
                    cross_test_prov.clone(),
                );
                pins.put_candidate(&combined)?;
                let key = check_cell_key(repo_root, &combined, store.cas(), command, cfg);
                if seen_keys.insert(key.clone()) {
                    unique_deltas.push((key.clone(), combined));
                }
                planned.push(PlannedCompareCell::Pending {
                    test_source_delta_id: td.id.0.clone(),
                    test_source_ref: tr.clone(),
                    impl_delta_id: idelta.id.0.clone(),
                    impl_ref: ir,
                    cell_key: key,
                });
            }
        }
    }

    let job_refs: Vec<(String, &Delta)> =
        unique_deltas.iter().map(|(k, d)| (k.clone(), d)).collect();
    let outcomes = execute_unique_checks(&job_refs, runner)?;

    let total_cells = planned.len();
    let executed_cells = unique_deltas.len();
    let executable_cells = total_cells.saturating_sub(conflict_cells);
    let deduplicated_cells = executable_cells.saturating_sub(executed_cells);

    let mut matrix = Vec::with_capacity(total_cells);
    for item in planned {
        match item {
            PlannedCompareCell::Conflict(cell) => matrix.push(cell),
            PlannedCompareCell::Pending {
                test_source_delta_id,
                test_source_ref,
                impl_delta_id,
                impl_ref,
                cell_key,
            } => {
                let out = outcomes
                    .get(&cell_key)
                    .context("missing deduplicated compare outcome")?;
                matrix.push(CompareCell {
                    test_source_delta_id,
                    test_source_ref,
                    impl_delta_id,
                    impl_ref,
                    outcome: out.check.outcome.clone(),
                    exit_code: out.check.exit_code,
                    log_id: out.check.log_id.clone(),
                });
            }
        }
    }

    let stats = CompareStats {
        total_cells,
        executed_cells,
        deduplicated_cells,
        conflict_cells,
    };

    Ok((
        CompareResult {
            schema_version: SCHEMA_VERSION,
            pinned_base_oid: base_oid,
            candidates: cand_summaries,
            matrix,
        },
        stats,
    ))
}

/// Record the original process exit separately from the diagnostic verdict.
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
) -> (VerdictRecord, StandardVerdict) {
    let view = VirtualView::for_delta(repo_root, candidate, store.cas());
    let manifests = collect_manifest_contents(&view);
    let deps_fp = cfg.compute_deps_fingerprint(&manifests);
    let env_fp = verdict_env_fingerprint(cfg, command);
    let tree_oid = pinned_tree_oid_for_delta(repo_root, candidate, store.cas());
    let (log_id, _, _, _) = persist_bounded_log(repo_root, stdout, stderr, 16384);
    let parsed = parse_test_output(command, stdout, stderr, exit_code);
    let evidence_level = parsed.evidence_level.unwrap_or(EvidenceLevel::ExitCodeOnly);
    let std_verdict = parsed.standard_verdict(exit_code);
    let inconclusive_reason = parsed.inconclusive_reason();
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
        inconclusive_reason,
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
    (rec, std_verdict)
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::process::Command;
    use std::sync::atomic::{AtomicUsize, Ordering};
    use tempfile::TempDir;
    use vepo_core::{BaseRef, OpKind, OpTier};

    struct TestRepo {
        _tmp: TempDir,
        root: std::path::PathBuf,
        base_oid: String,
        store: VepoStore,
    }

    impl TestRepo {
        fn new() -> Self {
            let tmp = TempDir::new().unwrap();
            let root = tmp.path().to_path_buf();
            let run_git = |args: &[&str]| {
                let out = Command::new("git")
                    .current_dir(&root)
                    .args(args)
                    .output()
                    .unwrap();
                assert!(
                    out.status.success(),
                    "git {:?} failed: {}",
                    args,
                    String::from_utf8_lossy(&out.stderr)
                );
                String::from_utf8_lossy(&out.stdout).trim().to_string()
            };
            run_git(&["init", "-b", "main"]);
            run_git(&["config", "user.email", "test@example.com"]);
            run_git(&["config", "user.name", "Test"]);
            fs::create_dir_all(root.join("src")).unwrap();
            fs::write(root.join("src/lib.rs"), "pub fn val() -> i32 { 1 }\n").unwrap();
            run_git(&["add", "."]);
            run_git(&["commit", "-m", "initial"]);
            let base_oid = run_git(&["rev-parse", "HEAD"]);
            let store = VepoStore::init(&root).unwrap();
            Self {
                _tmp: tmp,
                root,
                base_oid,
                store,
            }
        }

        fn put_blob_op(&self, path: &str, content: &[u8], executable: bool) -> DeltaOp {
            let blob = self.store.cas().put(content).unwrap();
            DeltaOp {
                path: path.to_string(),
                tier: OpTier::Blob,
                key: "file:*".to_string(),
                op: OpKind::PutBlob {
                    blob,
                    executable,
                    base_hash: None,
                },
            }
        }

        fn make_delta(&self, msg: &str, ops: Vec<DeltaOp>) -> Delta {
            Delta::new(
                vec![],
                BaseRef {
                    repo_root: self.root.display().to_string(),
                    git_oid: self.base_oid.clone(),
                },
                ops,
                vec![],
                Provenance::new("test", msg),
            )
        }
    }

    fn mock_outcome(delta: &Delta, tag: &str, exit_code: i32) -> SingleCheckOutcome {
        SingleCheckOutcome {
            check: CounterfactualCheck {
                role: "mock".to_string(),
                removed_op: None,
                candidate_delta_id: delta.id.0.clone(),
                outcome: if exit_code == 0 {
                    "pass".to_string()
                } else {
                    "nonzero_exit".to_string()
                },
                exit_code,
                tests_executed: 1,
                failed_test_ids: Vec::new(),
                passed_test_ids: vec!["t1".to_string()],
                skipped_test_ids: Vec::new(),
                setup_or_compile_error: false,
                execution: None,
                log_id: format!("log_{tag}"),
            },
            parsed: ParsedTestOutput::default(),
            inputs_changed: false,
        }
    }

    #[test]
    fn read_persisted_log_refuses_ids_that_leave_the_logs_directory() {
        let tmp = TempDir::new().unwrap();
        let vepo = tmp.path().join(".vepo");
        fs::create_dir_all(vepo.join("logs")).unwrap();
        fs::write(vepo.join("logs").join("log_ok.combined"), "kept").unwrap();
        fs::write(vepo.join("outside.combined"), "secret").unwrap();
        fs::write(tmp.path().join("abs.combined"), "secret").unwrap();

        let (chunk, next, eof) =
            read_persisted_log(tmp.path(), "log_ok", "combined", 0, 65536).unwrap();
        assert_eq!((chunk.as_str(), next, eof), ("kept", 4, true));

        let absolute = tmp.path().join("abs");
        for id in ["../outside", absolute.to_str().unwrap()] {
            let err = read_persisted_log(tmp.path(), id, "combined", 0, 65536).unwrap_err();
            assert!(err.to_string().contains("not found"), "{id}: {err}");
        }
    }

    #[test]
    fn read_persisted_log_rejects_unknown_streams() {
        let tmp = TempDir::new().unwrap();
        let logs = tmp.path().join(".vepo").join("logs");
        fs::create_dir_all(&logs).unwrap();
        fs::write(logs.join("log_ok.combined"), "kept").unwrap();
        fs::write(logs.join("log_ok.stderr"), "errs").unwrap();

        let read = |stream: &str| read_persisted_log(tmp.path(), "log_ok", stream, 0, 65536);
        assert_eq!(read("stderr").unwrap().0, "errs");
        for unknown in ["bogus", "STDERR", ""] {
            let err = read(unknown).unwrap_err().to_string();
            assert!(err.contains("unknown log stream"), "{unknown}: {err}");
        }
    }

    #[test]
    fn tree_content_digest_deduplicates_identical_trees_and_separates_differences() {
        let repo = TestRepo::new();
        let cfg = VepoConfig::default();
        let cmd = vec!["cargo".to_string(), "test".to_string()];

        // Two deltas with different provenance / delta_ids but identical resulting content.
        let d_a = repo.make_delta(
            "author A",
            vec![repo.put_blob_op("src/lib.rs", b"pub fn val() -> i32 { 2 }\n", false)],
        );
        let d_b = repo.make_delta(
            "author B",
            vec![repo.put_blob_op("src/lib.rs", b"pub fn val() -> i32 { 2 }\n", false)],
        );
        assert_ne!(d_a.id, d_b.id);
        assert_eq!(
            tree_content_digest(&repo.root, &d_a, repo.store.cas()),
            tree_content_digest(&repo.root, &d_b, repo.store.cas())
        );
        // Distinct delta IDs expose distinct VEPO_DELTA_ID to child processes and must NOT share a check_cell_key.
        assert_ne!(
            check_cell_key(&repo.root, &d_a, repo.store.cas(), &cmd, &cfg),
            check_cell_key(&repo.root, &d_b, repo.store.cas(), &cmd, &cfg)
        );
        // Identical delta ID, tree, and command produce identical check_cell_key.
        assert_eq!(
            check_cell_key(&repo.root, &d_a, repo.store.cas(), &cmd, &cfg),
            check_cell_key(&repo.root, &d_a, repo.store.cas(), &cmd, &cfg)
        );

        // No-op delta matches empty base delta.
        let d_empty = repo.make_delta("empty", vec![]);
        let d_noop = repo.make_delta(
            "noop",
            vec![repo.put_blob_op("src/lib.rs", b"pub fn val() -> i32 { 1 }\n", false)],
        );
        assert_eq!(
            tree_content_digest(&repo.root, &d_empty, repo.store.cas()),
            tree_content_digest(&repo.root, &d_noop, repo.store.cas())
        );

        // Different file bytes -> different digest.
        let d_diff_bytes = repo.make_delta(
            "diff bytes",
            vec![repo.put_blob_op("src/lib.rs", b"pub fn val() -> i32 { 3 }\n", false)],
        );
        assert_ne!(
            tree_content_digest(&repo.root, &d_a, repo.store.cas()),
            tree_content_digest(&repo.root, &d_diff_bytes, repo.store.cas())
        );

        // Different executable bit -> different digest.
        let d_exec = repo.make_delta(
            "exec bit",
            vec![repo.put_blob_op("src/lib.rs", b"pub fn val() -> i32 { 2 }\n", true)],
        );
        assert_ne!(
            tree_content_digest(&repo.root, &d_a, repo.store.cas()),
            tree_content_digest(&repo.root, &d_exec, repo.store.cas())
        );

        // Non-canonical path ("src//lib.rs") must NEVER hash equal to an empty delta.
        let d_noncanon = repo.make_delta(
            "non-canonical path",
            vec![repo.put_blob_op("src//lib.rs", b"pub fn val() -> i32 { 999 }\n", false)],
        );
        assert_ne!(
            tree_content_digest(&repo.root, &d_empty, repo.store.cas()),
            tree_content_digest(&repo.root, &d_noncanon, repo.store.cas())
        );

        // Symlink with same target bytes -> different digest from regular file.
        let d_link = repo.make_delta(
            "symlink",
            vec![DeltaOp {
                path: "src/lib.rs".to_string(),
                tier: OpTier::Blob,
                key: "file:*".to_string(),
                op: OpKind::PutSymlink {
                    target: "pub fn val() -> i32 { 2 }\n".to_string(),
                },
            }],
        );
        assert_ne!(
            tree_content_digest(&repo.root, &d_a, repo.store.cas()),
            tree_content_digest(&repo.root, &d_link, repo.store.cas())
        );

        // Deleted file -> different digest from base.
        let d_del = repo.make_delta(
            "delete",
            vec![DeltaOp {
                path: "src/lib.rs".to_string(),
                tier: OpTier::Blob,
                key: "file:*".to_string(),
                op: OpKind::DeleteFile,
            }],
        );
        assert_ne!(
            tree_content_digest(&repo.root, &d_empty, repo.store.cas()),
            tree_content_digest(&repo.root, &d_del, repo.store.cas())
        );

        // Explicit deletion of an untracked path (absent in Git base) must NEVER hash equal to
        // an empty delta because `sync_files` suppresses syncing explicitly deleted paths.
        let d_del_untracked = repo.make_delta(
            "delete untracked sync_file",
            vec![DeltaOp {
                path: "local.ini".to_string(),
                tier: OpTier::Blob,
                key: "file:*".to_string(),
                op: OpKind::DeleteFile,
            }],
        );
        assert_ne!(
            tree_content_digest(&repo.root, &d_empty, repo.store.cas()),
            tree_content_digest(&repo.root, &d_del_untracked, repo.store.cas()),
            "explicit Leaf::Absent tombstone on untracked path must differ from empty delta"
        );
        let mut cfg_sync = cfg.clone();
        cfg_sync.sync_files.push("local.ini".to_string());
        assert_ne!(
            check_cell_key(&repo.root, &d_empty, repo.store.cas(), &cmd, &cfg_sync),
            check_cell_key(
                &repo.root,
                &d_del_untracked,
                repo.store.cas(),
                &cmd,
                &cfg_sync
            )
        );

        // Different command -> different check_cell_key even on identical tree.
        let cmd2 = vec!["cargo".to_string(), "check".to_string()];
        assert_ne!(
            check_cell_key(&repo.root, &d_a, repo.store.cas(), &cmd, &cfg),
            check_cell_key(&repo.root, &d_a, repo.store.cas(), &cmd2, &cfg)
        );
    }

    #[test]
    fn compare_deduplicates_identical_cells_and_executes_once() {
        let repo = TestRepo::new();
        let cfg = VepoConfig::default();
        let cmd = vec!["echo".to_string(), "ok".to_string()];

        // Two refs pointing to the exact same Delta (same delta.id / VEPO_DELTA_ID) deduplicate,
        // while a content-identical Delta with a distinct delta.id (c2) is NOT falsely merged.
        let c1 = repo.make_delta(
            "cand 1",
            vec![repo.put_blob_op("src/lib.rs", b"pub fn val() -> i32 { 42 }\n", false)],
        );
        let c2 = repo.make_delta(
            "cand 2 (same tree, distinct delta.id)",
            vec![repo.put_blob_op("src/lib.rs", b"pub fn val() -> i32 { 42 }\n", false)],
        );
        let c3 = repo.make_delta(
            "cand 3 (different tree)",
            vec![repo.put_blob_op("src/lib.rs", b"pub fn val() -> i32 { 99 }\n", false)],
        );
        assert_ne!(c1.id, c2.id);
        repo.store.put_delta(&c1).unwrap();
        repo.store.put_delta(&c2).unwrap();
        repo.store.put_delta(&c3).unwrap();
        let (_, pins) = repo
            .store
            .retain_inputs(&[c1.id.0.as_str(), c2.id.0.as_str(), c3.id.0.as_str()])
            .unwrap();

        let candidates = vec![
            (Some("c1".to_string()), c1.clone()),
            (Some("c1-alias".to_string()), c1.clone()),
            (Some("c2".to_string()), c2.clone()),
            (Some("c3".to_string()), c3.clone()),
        ];

        let calls = AtomicUsize::new(0);
        let (res, stats) = run_compare_with_runner(
            &repo.root,
            &repo.store,
            &pins,
            &cfg,
            &candidates,
            false,
            None,
            &cmd,
            |key, delta| {
                let n = calls.fetch_add(1, Ordering::SeqCst);
                Ok(mock_outcome(delta, &format!("{n}_{}", &key[..8]), 0))
            },
        )
        .unwrap();

        assert_eq!(calls.load(Ordering::SeqCst), 3);
        assert_eq!(stats.total_cells, 4);
        assert_eq!(stats.executed_cells, 3);
        assert_eq!(stats.deduplicated_cells, 1);
        assert_eq!(stats.conflict_cells, 0);
        assert_eq!(res.matrix.len(), 4);
        // c1 and c1-alias share the exact same delta.id and deduplicated execution result.
        assert_eq!(res.matrix[0].log_id, res.matrix[1].log_id);
        assert_eq!(res.matrix[0].outcome, res.matrix[1].outcome);
        // c2 has a distinct delta.id (distinct VEPO_DELTA_ID) and must NOT be merged with c1.
        assert_ne!(res.matrix[0].log_id, res.matrix[2].log_id);
        // c3 has its own distinct execution result.
        assert_ne!(res.matrix[0].log_id, res.matrix[3].log_id);
    }

    #[test]
    fn compare_cross_test_deduplicates_identical_composed_trees() {
        let repo = TestRepo::new();
        let cfg = VepoConfig::default();
        let cmd = vec!["cargo".to_string(), "test".to_string()];

        // Two candidates share the exact same test file, with different impl files.
        // Cross-test matrix has 2 test sources x 3 impls (base, c1, c2) = 6 cells,
        // but only 3 unique composed trees: (base+test), (c1+test), (c2+test)!
        let test_op = repo.put_blob_op("tests/regression_test.rs", b"#[test] fn t() {}\n", false);
        let c1 = repo.make_delta(
            "cand 1",
            vec![
                repo.put_blob_op("src/lib.rs", b"pub fn val() -> i32 { 10 }\n", false),
                test_op.clone(),
            ],
        );
        let c2 = repo.make_delta(
            "cand 2",
            vec![
                repo.put_blob_op("src/lib.rs", b"pub fn val() -> i32 { 20 }\n", false),
                test_op,
            ],
        );
        repo.store.put_delta(&c1).unwrap();
        repo.store.put_delta(&c2).unwrap();
        let (_, pins) = repo
            .store
            .retain_inputs(&[c1.id.0.as_str(), c2.id.0.as_str()])
            .unwrap();
        let candidates = vec![(Some("c1".to_string()), c1), (Some("c2".to_string()), c2)];

        let calls = AtomicUsize::new(0);
        let (res, stats) = run_compare_with_runner(
            &repo.root,
            &repo.store,
            &pins,
            &cfg,
            &candidates,
            true,
            None,
            &cmd,
            |key, delta| {
                let n = calls.fetch_add(1, Ordering::SeqCst);
                Ok(mock_outcome(delta, &format!("{n}_{}", &key[..8]), 0))
            },
        )
        .unwrap();

        assert_eq!(stats.total_cells, 6);
        assert_eq!(stats.executed_cells, 3);
        assert_eq!(stats.deduplicated_cells, 3);
        assert_eq!(calls.load(Ordering::SeqCst), 3);
        assert_eq!(res.matrix.len(), 6);
        // Row 0..3 (test from c1) and Row 3..6 (test from c2) match pairwise!
        for i in 0..3 {
            assert_eq!(res.matrix[i].log_id, res.matrix[i + 3].log_id);
        }
        // All 3 unique composed trees got distinct log_ids.
        let unique_logs: BTreeSet<&str> = res.matrix.iter().map(|c| c.log_id.as_str()).collect();
        assert_eq!(unique_logs.len(), 3);
    }

    #[test]
    fn compare_never_collides_different_trees() {
        let repo = TestRepo::new();
        let cfg = VepoConfig::default();
        let cmd = vec!["echo".to_string(), "ok".to_string()];

        let c1 = repo.make_delta(
            "c1",
            vec![repo.put_blob_op("src/lib.rs", b"pub fn val() -> i32 { 101 }\n", false)],
        );
        let c2 = repo.make_delta(
            "c2",
            vec![repo.put_blob_op("src/lib.rs", b"pub fn val() -> i32 { 102 }\n", false)],
        );
        let c3 = repo.make_delta(
            "c3",
            vec![repo.put_blob_op("src/lib.rs", b"pub fn val() -> i32 { 103 }\n", false)],
        );
        repo.store.put_delta(&c1).unwrap();
        repo.store.put_delta(&c2).unwrap();
        repo.store.put_delta(&c3).unwrap();
        let (_, pins) = repo
            .store
            .retain_inputs(&[c1.id.0.as_str(), c2.id.0.as_str(), c3.id.0.as_str()])
            .unwrap();
        let candidates = vec![
            (Some("c1".to_string()), c1),
            (Some("c2".to_string()), c2),
            (Some("c3".to_string()), c3),
        ];

        let calls = AtomicUsize::new(0);
        let (res, stats) = run_compare_with_runner(
            &repo.root,
            &repo.store,
            &pins,
            &cfg,
            &candidates,
            false,
            None,
            &cmd,
            |key, delta| {
                let n = calls.fetch_add(1, Ordering::SeqCst);
                let exit_code = if delta.provenance.message == "c2" {
                    1
                } else {
                    0
                };
                Ok(mock_outcome(
                    delta,
                    &format!("{n}_{}", &key[..8]),
                    exit_code,
                ))
            },
        )
        .unwrap();

        assert_eq!(calls.load(Ordering::SeqCst), 3);
        assert_eq!(stats.executed_cells, 3);
        assert_eq!(stats.deduplicated_cells, 0);
        assert_eq!(res.matrix[0].exit_code, 0);
        assert_eq!(res.matrix[1].exit_code, 1);
        assert_eq!(res.matrix[2].exit_code, 0);
        let unique_logs: BTreeSet<&str> = res.matrix.iter().map(|c| c.log_id.as_str()).collect();
        assert_eq!(unique_logs.len(), 3);
    }

    #[test]
    fn unique_checks_share_an_exclusive_resource_serially() {
        let repo = TestRepo::new();
        let d1 = repo.make_delta(
            "d1",
            vec![repo.put_blob_op("src/lib.rs", b"pub fn val() -> i32 { 11 }\n", false)],
        );
        let d2 = repo.make_delta(
            "d2",
            vec![repo.put_blob_op("src/lib.rs", b"pub fn val() -> i32 { 22 }\n", false)],
        );
        let jobs = vec![("k1".to_string(), &d1), ("k2".to_string(), &d2)];
        let lock = std::fs::File::create(repo.root.join("shared.lock")).unwrap();
        let mut order = Vec::new();
        let outcomes = execute_unique_checks(&jobs, |key, delta| {
            lock.try_lock().unwrap();
            order.push(key.to_owned());
            lock.unlock()?;
            Ok(mock_outcome(delta, key, 0))
        })
        .unwrap();
        assert_eq!(order, ["k1", "k2"]);
        assert_eq!(outcomes.len(), 2);
        assert_eq!(outcomes["k1"].check.log_id, "log_k1");
        assert_eq!(outcomes["k2"].check.log_id, "log_k2");
    }

    #[test]
    fn standard_verdict_requires_consistent_evidence() {
        for (cmd, output) in [
            ("cargo test", "test passes ... ok\ntest broken ... FAILED"),
            ("pytest", "tests/test_app.py::test_broken FAILED"),
            ("vitest", "× broken"),
        ] {
            let parsed = parse_test_output(&[cmd.into()], "", output, 0);
            assert_eq!(parsed.standard_verdict(0), StandardVerdict::Failed, "{cmd}");
        }
        let cmd = ["cargo".to_owned(), "test".to_owned()];
        for output in [
            "test ignored ... ignored",
            "test result: ok. 0 passed; 0 failed; 0 ignored; 2 filtered out",
        ] {
            let parsed = parse_test_output(&cmd, output, "", 0);
            assert_eq!(parsed.standard_verdict(0), StandardVerdict::Inconclusive);
            assert_eq!(
                parsed.inconclusive_reason(),
                Some(InconclusiveReason::ZeroTestsExecuted)
            );
        }
        let parsed = parse_test_output(&cmd, "test case ... ok", "could not compile", 0);
        assert_eq!(parsed.standard_verdict(0), StandardVerdict::Inconclusive);
        assert_eq!(
            parsed.inconclusive_reason(),
            Some(InconclusiveReason::SetupOrCompileError)
        );
        let parsed = parse_test_output(&cmd, "test case ... ok", "", 27);
        assert_eq!(parsed.standard_verdict(27), StandardVerdict::Failed);
        let opaque = parse_test_output(&["true".into()], "", "", 0);
        assert_eq!(opaque.standard_verdict(0), StandardVerdict::Passed);
        assert_eq!(opaque.evidence_level, Some(EvidenceLevel::ExitCodeOnly));
    }

    #[test]
    fn standard_verdict_quiet_cargo_counts_only_summary_rows() {
        let cmd = ["cargo".to_string(), "test".to_string(), "-q".to_string()];
        let success = "test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s";
        let empty = "test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 1 filtered out; finished in 0.00s";
        let output = format!(
            "running 1 test\ntest from_stdout ... FAILED\nnoise --- FAILED\n.\n{success}\n{empty}"
        );
        let passed = parse_test_output(&cmd, &output, "", 0);
        assert_eq!(passed.standard_verdict(0), StandardVerdict::Passed);
        assert_eq!(passed.tests_executed, 1);
        assert_eq!(passed.evidence_level, Some(EvidenceLevel::StructuredCounts));
        assert!(passed.failed_test_ids.is_empty());
        let failure = "test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 2 filtered out; finished in 0.00s";
        let failed = parse_test_output(&cmd, &format!("{success}\n{failure}"), "", 0);
        assert_eq!(failed.standard_verdict(0), StandardVerdict::Failed);
        assert_eq!(failed.tests_executed, 2);
        assert_eq!(failed.tests_failed, 1);
        assert!(failed.failed_test_ids.is_empty());
        let opaque = parse_test_output(&["sh".into(), "check.sh".into()], failure, "", 0);
        assert_eq!(opaque.standard_verdict(0), StandardVerdict::Passed);
        assert_eq!(opaque.evidence_level, Some(EvidenceLevel::ExitCodeOnly));
    }

    #[test]
    fn lookup_cached_verdict_uses_find_valid_verdict_soundly() {
        let repo = TestRepo::new();
        let cfg = VepoConfig::default();
        let cmd = vec!["cargo".to_string(), "test".to_string()];
        let policy_digest =
            compute_ad_hoc_policy_digest("standard", &cmd, EvidenceLevel::StructuredTestIds);

        let d1 = repo.make_delta(
            "d1",
            vec![repo.put_blob_op("src/lib.rs", b"pub fn val() -> i32 { 7 }\n", false)],
        );
        repo.store.put_delta(&d1).unwrap();

        // Initially no cached verdict exists.
        assert!(lookup_cached_verdict(
            &repo.root,
            &repo.store,
            &cfg,
            &d1,
            &policy_digest,
            &cmd,
            "standard",
            EvidenceLevel::StructuredTestIds,
        )
        .unwrap()
        .is_none());

        // Record a passing standard verdict with structured cargo test output.
        let (rec, verdict) = record_standard_verdict(
            &repo.root,
            &repo.store,
            &cfg,
            &d1,
            vec![d1.id.0.clone()],
            None,
            policy_digest.clone(),
            &cmd,
            "test sample::works ... ok\n",
            "",
            0,
            false,
            12,
            Advisories::default(),
        );

        assert_eq!(verdict, StandardVerdict::Passed);
        // Exact match hits cache.
        let hit = lookup_cached_verdict(
            &repo.root,
            &repo.store,
            &cfg,
            &d1,
            &policy_digest,
            &cmd,
            "standard",
            EvidenceLevel::StructuredTestIds,
        )
        .unwrap()
        .expect("expected cached verdict hit");
        assert_eq!(hit.verdict_id, rec.verdict_id);

        // Different command misses cache.
        let other_cmd = vec!["cargo".to_string(), "test".to_string(), "--all".to_string()];
        assert!(lookup_cached_verdict(
            &repo.root,
            &repo.store,
            &cfg,
            &d1,
            &policy_digest,
            &other_cmd,
            "standard",
            EvidenceLevel::StructuredTestIds,
        )
        .unwrap()
        .is_none());

        // Different policy digest misses cache.
        assert!(lookup_cached_verdict(
            &repo.root,
            &repo.store,
            &cfg,
            &d1,
            "different-policy-digest",
            &cmd,
            "standard",
            EvidenceLevel::StructuredTestIds,
        )
        .unwrap()
        .is_none());

        // Different delta_id (even with identical tree) misses strict delta_id check.
        let d1_clone = repo.make_delta(
            "d1_other_provenance",
            vec![repo.put_blob_op("src/lib.rs", b"pub fn val() -> i32 { 7 }\n", false)],
        );
        assert!(lookup_cached_verdict(
            &repo.root,
            &repo.store,
            &cfg,
            &d1_clone,
            &policy_digest,
            &cmd,
            "standard",
            EvidenceLevel::StructuredTestIds,
        )
        .unwrap()
        .is_none());

        // Mutated inputs are never reused.
        let d2 = repo.make_delta(
            "d2",
            vec![repo.put_blob_op("src/lib.rs", b"pub fn val() -> i32 { 8 }\n", false)],
        );
        repo.store.put_delta(&d2).unwrap();
        let _mutated_rec = record_standard_verdict(
            &repo.root,
            &repo.store,
            &cfg,
            &d2,
            vec![d2.id.0.clone()],
            None,
            policy_digest.clone(),
            &cmd,
            "test sample::works ... ok\n",
            "",
            0,
            true,
            12,
            Advisories::default(),
        );
        assert!(lookup_cached_verdict(
            &repo.root,
            &repo.store,
            &cfg,
            &d2,
            &policy_digest,
            &cmd,
            "standard",
            EvidenceLevel::StructuredTestIds,
        )
        .unwrap()
        .is_none());

        // Changing vepo.toml `readonly_paths`, `sync_files`, or `services` invalidates cache.
        let mut cfg_ro = cfg.clone();
        cfg_ro.readonly_paths.push("vendor".to_string());
        assert!(lookup_cached_verdict(
            &repo.root,
            &repo.store,
            &cfg_ro,
            &d1,
            &policy_digest,
            &cmd,
            "standard",
            EvidenceLevel::StructuredTestIds,
        )
        .unwrap()
        .is_none());

        let mut cfg_sync = cfg.clone();
        cfg_sync.sync_files.push(".env.local".to_string());
        assert!(lookup_cached_verdict(
            &repo.root,
            &repo.store,
            &cfg_sync,
            &d1,
            &policy_digest,
            &cmd,
            "standard",
            EvidenceLevel::StructuredTestIds,
        )
        .unwrap()
        .is_none());

        let cfg_svc: VepoConfig = toml::from_str(
            r#"
[services.db]
mode = "cow-file"
env_var = "DATABASE_URL"
path = "data/dev.db"
"#,
        )
        .unwrap();
        assert!(lookup_cached_verdict(
            &repo.root,
            &repo.store,
            &cfg_svc,
            &d1,
            &policy_digest,
            &cmd,
            "standard",
            EvidenceLevel::StructuredTestIds,
        )
        .unwrap()
        .is_none());

        // Counterfactual mode lookup refuses unpinned reuse even if a passing counterfactual
        // VerdictRecord is stored for the same delta/policy/env.
        let cf_policy =
            compute_ad_hoc_policy_digest("counterfactual", &cmd, EvidenceLevel::StructuredTestIds);
        let cf_view = VirtualView::for_delta(&repo.root, &d1, repo.store.cas());
        let cf_manifests = collect_manifest_contents(&cf_view);
        let cf_rec = VerdictRecord {
            schema_version: SCHEMA_VERSION,
            verdict_id: "v_cf_test_12345678".to_string(),
            mode: "counterfactual".to_string(),
            pinned_base_oid: d1.base.git_oid.clone(),
            pinned_delta_ids: vec![d1.id.0.clone()],
            candidate_delta_id: d1.id.0.clone(),
            pinned_tree_oid: pinned_tree_oid_for_delta(&repo.root, &d1, repo.store.cas()),
            policy: None,
            policy_digest: cf_policy.clone(),
            command: cmd.clone(),
            deps_fingerprint: cfg.compute_deps_fingerprint(&cf_manifests),
            env_fingerprint: verdict_env_fingerprint(&cfg, &cmd),
            runner_mutated_inputs: false,
            evidence_level: EvidenceLevel::StructuredTestIds,
            verdict: "reproduced_and_fixed".to_string(),
            exit_code: 0,
            tests_executed: 1,
            failed_test_ids: Vec::new(),
            inconclusive_reason: None,
            log_id: "log_cf_test".to_string(),
            created_at: chrono::Utc::now().to_rfc3339(),
            execution: None,
            advisories: Advisories::default(),
        };
        repo.store.put_verdict(&cf_rec).unwrap();
        assert!(lookup_cached_verdict(
            &repo.root,
            &repo.store,
            &cfg,
            &d1,
            &cf_policy,
            &cmd,
            "counterfactual",
            EvidenceLevel::StructuredTestIds,
        )
        .unwrap()
        .is_none());
    }
}
