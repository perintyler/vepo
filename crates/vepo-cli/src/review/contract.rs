use super::Args;
use anyhow::Result;
use regex::Regex;
use serde::{Deserialize, Serialize};
use sha2::{Digest, Sha256};
use std::collections::BTreeSet;
use std::path::Path;
use std::sync::LazyLock;

pub const REVIEW_SCHEMA_VERSION: &str = "vepo-review-v1";
pub const MAX_EXCERPT_BYTES: usize = 8192;

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ToolIdentity {
    pub name: String,
    pub version: String,
    pub executable_path: String,
    pub executable_sha256: String,
}

#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct Coverage {
    pub requested_cells: usize,
    pub executed_cells: usize,
    pub passed_cells: usize,
    pub failed_cells: usize,
    pub inconclusive_cells: usize,
    pub conflicted_cells: usize,
    pub skipped_cells: usize,
    pub clean_cache_replays: usize,
    pub materializations: usize,
}

#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct ActualTests {
    pub passed: Vec<String>,
    pub failed: Vec<String>,
    pub skipped: Vec<String>,
    pub total_executed: usize,
    pub parser: String,
}

#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct RowLogs {
    pub log_id: Option<String>,
    pub stdout_excerpt: String,
    pub stderr_excerpt: String,
    pub truncated: bool,
    pub redacted_secrets_count: usize,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ReplayRecipe {
    pub cwd: String,
    pub base_oid: String,
    pub ordered_input_ids: Vec<String>,
    pub env_strip: Vec<String>,
    pub command: Vec<String>,
    pub shell_snippet: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct EvidenceRow {
    pub row_id: String,
    pub role: String,
    pub base_oid: String,
    pub head_id: String,
    pub ordered_input_ids: Vec<String>,
    pub target_observed: String,
    pub composed_id: Option<String>,
    pub command: Vec<String>,
    pub command_digest: String,
    pub input_digest: String,
    pub tool_identity: ToolIdentity,
    pub oracle_sha256: Option<String>,
    pub test_executable_sha256: Option<String>,
    pub test_executable: Option<String>,
    pub expected_tests: Vec<String>,
    pub actual_tests: ActualTests,
    pub exit_code: i32,
    pub status: String,
    pub reuse_source: String,
    pub duration_ms: u64,
    pub runner_mutated_inputs: bool,
    pub logs: RowLogs,
    pub replay_recipe: ReplayRecipe,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct RepairSummary {
    pub repair_id: Option<String>,
    pub summary: String,
    pub verified_on_clean_replay: bool,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Finding {
    pub finding_id: String,
    pub severity: String,
    pub kind: String,
    pub path: Option<String>,
    pub line: Option<usize>,
    pub observed: String,
    pub expected: String,
    pub minimal_reproduction: String,
    pub smallest_verified_repair: RepairSummary,
    pub evidence_row_ids: Vec<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct RepairComparison {
    pub repair_ref: String,
    pub repair_id: String,
    pub status: String,
    pub verified_on_clean_replay: bool,
    pub diff_lines: usize,
    pub row_ids: Vec<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ReviewReport {
    pub schema_version: String,
    pub review_id: String,
    pub base_oid: String,
    pub head_id: String,
    pub head_ref: String,
    pub target_observed: String,
    pub tool_identity: ToolIdentity,
    pub execution_status: String,
    pub reviewer_decision: String,
    pub approval_eligible: bool,
    pub approval_blockers: Vec<String>,
    pub coverage: Coverage,
    pub rows: Vec<EvidenceRow>,
    pub findings: Vec<Finding>,
    pub repairs: Vec<RepairComparison>,
    pub summary: String,
}

pub fn sha256_file(path: &Path) -> Result<String> {
    let mut file = std::fs::File::open(path)?;
    let mut digest = Sha256::new();
    std::io::copy(&mut file, &mut digest)?;
    Ok(format!("{:x}", digest.finalize()))
}

pub fn current_tool_identity() -> Result<ToolIdentity> {
    let exe = std::env::current_exe()?;
    let sha = sha256_file(&exe)?;
    Ok(ToolIdentity {
        name: "vepo".to_string(),
        version: env!("VEPO_BUILD_VERSION").to_string(),
        executable_path: exe.display().to_string(),
        executable_sha256: sha,
    })
}

pub fn command_digest(command: &[String]) -> String {
    let mut h = blake3::Hasher::new();
    for arg in command {
        h.update(arg.as_bytes());
        h.update(b"\0");
    }
    h.finalize().to_hex().to_string()
}

fn strip_ansi(input: &str) -> std::borrow::Cow<'_, str> {
    static CSI: LazyLock<Regex> = LazyLock::new(|| Regex::new(r"\x1b\[[0-?]*[ -/]*[@-~]").unwrap());
    CSI.replace_all(input, "")
}

/// Best-effort filtering for common log formats. Redact before truncation, including
/// unterminated PEM blocks from a command that stopped mid-write.
pub fn redact_secrets(input: &str) -> (String, usize) {
    static SECRET: LazyLock<Regex> = LazyLock::new(|| {
        Regex::new(concat!(
            r"(?s)-----BEGIN [^-\n]*PRIVATE KEY-----.*?(?:-----END [^-\n]*PRIVATE KEY-----|\z)",
            r"|(?:github_pat_|gh[pousr]_)[a-zA-Z0-9_]+|(?:AKIA|ASIA)[A-Z0-9]{16}",
            r"|(?i:bearer)\s+\S+",
            r#"|(?i:api[_-]?key|secret|token|password)["']?\s*[:=]\s*"#,
            r#"(?:"[^"\n]*"?|'[^'\n]*'?|[^\s,;]+)"#,
        ))
        .unwrap()
    });
    let mut count = 0;
    let clean = strip_ansi(input);
    let text = SECRET.replace_all(&clean, |_: &regex::Captures<'_>| {
        count += 1;
        "[REDACTED]"
    });
    (text.into_owned(), count)
}

pub fn parse_actual_tests(command: &[String], stdout: &str, stderr: &str) -> ActualTests {
    let combined = format!("{stdout}\n{stderr}");
    let output = strip_ansi(&combined);
    let mut passed = BTreeSet::new();
    let mut failed = BTreeSet::new();
    let mut skipped = BTreeSet::new();
    // Never credit a custom marker emitted inside a Cargo/pytest test.
    let mut parser = if command
        .windows(2)
        .any(|a| a[0].ends_with("cargo") && a[1] == "test")
        || output.lines().any(|line| {
            line.starts_with("test result:")
                || (line.starts_with("test ") && line.contains(" ... "))
        }) {
        "cargo"
    } else if command.iter().any(|arg| arg.ends_with("pytest")) {
        "pytest"
    } else {
        "exit_code_only"
    };

    for line in output.lines().map(str::trim) {
        let (name, outcome) = if parser == "cargo" {
            let Some((name, result)) = line
                .strip_prefix("test ")
                .and_then(|s| s.rsplit_once(" ... "))
            else {
                continue;
            };
            let outcome = match result {
                "ok" | "FAILED" | "ignored" => result,
                _ if result.starts_with("ignored,") => "ignored",
                _ => continue,
            };
            (
                name.strip_suffix(" - should panic").unwrap_or(name),
                outcome,
            )
        } else if let Some((tag @ ("TEST_PASS" | "TEST_FAIL" | "TEST_SKIP"), name)) =
            line.split_once(':').filter(|_| parser != "pytest")
        {
            parser = "custom";
            (name.trim(), tag)
        } else if line.contains("::") && parser != "custom" {
            // Pytest -v emits "file.py::test PASSED [100%]", -r emits "PASSED file.py::test".
            let mut words = line.split_whitespace();
            let (Some(first), Some(second)) = (words.next(), words.next()) else {
                continue;
            };
            let (name, tag) = if first.contains("::") {
                (first, second)
            } else {
                (second, first)
            };
            if !name.contains("::") || !matches!(tag, "PASSED" | "FAILED" | "SKIPPED" | "ERROR") {
                continue;
            }
            parser = "pytest";
            (name, tag)
        } else {
            continue;
        };
        if name.is_empty() {
            continue;
        }
        let set = match outcome {
            "ok" | "TEST_PASS" | "PASSED" => &mut passed,
            "FAILED" | "TEST_FAIL" | "ERROR" => &mut failed,
            "ignored" | "TEST_SKIP" | "SKIPPED" => &mut skipped,
            _ => continue,
        };
        set.insert(redact_secrets(name).0);
    }
    ActualTests {
        total_executed: passed.len() + failed.len(),
        passed: passed.into_iter().collect(),
        failed: failed.into_iter().collect(),
        skipped: skipped.into_iter().collect(),
        parser: parser.to_owned(),
    }
}

pub fn detect_test_executable(stdout: &str, stderr: &str) -> Option<String> {
    // Cargo writes its own launcher records to stderr. Prefer them over
    // similarly formatted messages from the tests themselves.
    let output = format!("{stderr}\n{stdout}");
    let clean = strip_ansi(&output);
    let mut lines = clean.lines();
    lines.find_map(|line| {
        let running = line.trim().strip_prefix("Running ")?;
        let (_, path) = running.strip_suffix(')')?.split_once(" (")?;
        (!path.is_empty()).then(|| redact_secrets(path).0)
    })
}

pub fn is_setup_or_compile_error(stdout: &str, stderr: &str, observed_tests: bool) -> bool {
    let combined = format!("{stdout}\n{stderr}");
    combined.contains("error[E")
        || combined.contains("could not compile")
        || combined.contains("ModuleNotFoundError:")
        || combined.contains("ImportError:")
        || combined.contains("SyntaxError:")
        || (!observed_tests && combined.contains("No such file or directory"))
        || combined.contains("command not found")
}

// Libtest can run several test binaries (including an empty doctest suite).
// Count individual successes, including duplicate names across those binaries.
fn contradictory_summary(stdout: &str, stderr: &str) -> bool {
    let mut reported = 0usize;
    let mut observed = 0;
    let mut saw_summary = false;
    for stream in [stdout, stderr] {
        for line in strip_ansi(stream).lines().map(str::trim) {
            if line.starts_with("test ") && line.ends_with(" ... ok") {
                observed += 1;
            }
            if let Some(summary) = line.strip_prefix("test result: ") {
                saw_summary = true;
                let Some(count) = summary
                    .strip_prefix("ok. ")
                    .and_then(|text| text.split_once(" passed; 0 failed;"))
                    .and_then(|(n, _)| n.parse::<usize>().ok())
                    .and_then(|n| reported.checked_add(n))
                else {
                    return true;
                };
                reported = count;
            }
        }
    }
    saw_summary && reported != observed
}

#[allow(clippy::too_many_arguments)]
pub fn classify_row_status(
    exit_code: i32,
    base_oid: &str,
    target_observed: &str,
    runner_mutated_inputs: bool,
    timed_out: bool,
    missing_tool: bool,
    expected_tests: &[String],
    actual_tests: &ActualTests,
    stdout: &str,
    stderr: &str,
) -> String {
    if !target_observed.eq_ignore_ascii_case(base_oid) {
        return "target_changed".to_string();
    }
    if timed_out {
        return "timeout".to_string();
    }
    if missing_tool {
        return "missing_tool".to_string();
    }
    if runner_mutated_inputs
        || is_setup_or_compile_error(stdout, stderr, actual_tests.total_executed > 0)
    {
        return "inconclusive".into();
    }
    if exit_code != 0 {
        return "failed".into();
    }
    if actual_tests.total_executed == 0
        && (!expected_tests.is_empty() || actual_tests.parser != "exit_code_only")
    {
        return "missing_test".into();
    }
    if !actual_tests.failed.is_empty()
        || contradictory_summary(stdout, stderr)
        || expected_tests
            .iter()
            .any(|t| !actual_tests.passed.contains(t) || actual_tests.skipped.contains(t))
    {
        return "false_pass_detected".into();
    }
    "passed".into()
}

pub fn bounded_redacted_logs(
    log_id: Option<String>,
    stdout: &str,
    stderr: &str,
    max_bytes: usize,
) -> RowLogs {
    let (mut stdout_excerpt, c1) = redact_secrets(stdout);
    let (mut stderr_excerpt, c2) = redact_secrets(stderr);
    let truncated = stdout_excerpt.len() > max_bytes || stderr_excerpt.len() > max_bytes;
    stdout_excerpt.truncate(stdout_excerpt.floor_char_boundary(max_bytes));
    stderr_excerpt.truncate(stderr_excerpt.floor_char_boundary(max_bytes));
    RowLogs {
        log_id,
        stdout_excerpt,
        stderr_excerpt,
        truncated,
        redacted_secrets_count: c1 + c2,
    }
}

pub fn shell_quote(arg: &str) -> String {
    format!("'{}'", arg.replace('\'', "'\\''"))
}

pub fn build_replay_recipe(
    cwd: &Path,
    base_oid: &str,
    ordered_input_ids: Vec<String>,
    args: &Args,
    tool_path: &str,
    head_id: &str,
) -> ReplayRecipe {
    // Keep the caller's Vepo store, since it contains the immutable Delta IDs.
    let env_strip = [
        "GIT_DIR",
        "GIT_WORK_TREE",
        "GIT_INDEX_FILE",
        "GIT_OBJECT_DIRECTORY",
        "GIT_ALTERNATE_OBJECT_DIRECTORIES",
        "CARGO_TARGET_DIR",
        "CARGO_BUILD_BUILD_DIR",
    ];
    let mut parts = vec![format!("cd {} && env", shell_quote(&cwd.to_string_lossy()))];
    parts.extend(env_strip.iter().map(|name| format!("-u {name}")));
    for key in ["VEPO_DATA_DIR", "VEPO_SKELETON_DIR"] {
        if let Ok(path) = std::env::var(key) {
            parts.push(format!("{key}={}", shell_quote(&path)));
        }
    }
    parts.push(format!(
        "{} review {} --base {} --timeout-secs {} --replay-clean --json",
        shell_quote(tool_path),
        shell_quote(head_id),
        shell_quote(base_oid),
        args.timeout_secs
    ));
    for id in &args.repairs {
        parts.push(format!("--repair={}", shell_quote(id)));
    }
    for name in &args.expect_tests {
        parts.push(format!("--expect-test={}", shell_quote(name)));
    }
    parts.push("--".into());
    parts.extend(args.command.iter().map(|arg| shell_quote(arg)));
    ReplayRecipe {
        cwd: cwd.display().to_string(),
        base_oid: base_oid.to_string(),
        ordered_input_ids,
        env_strip: env_strip.into_iter().map(String::from).collect(),
        command: args.command.clone(),
        shell_snippet: parts.join(" "),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn quotes_shell_arguments_losslessly() {
        for arg in ["", "name with spaces", "it's $HOME", "line\nbreak"] {
            let out = std::process::Command::new("sh")
                .arg("-c")
                .arg(format!("printf %s {}", shell_quote(arg)))
                .output()
                .unwrap();
            assert!(out.status.success());
            assert_eq!(out.stdout, arg.as_bytes());
        }
    }

    #[test]
    fn missing_file_diagnostic_depends_on_observed_tests() {
        for (code, output, expected) in [
            (0, "test needed ... ok", "passed"),
            (101, "test needed ... FAILED", "failed"),
            (101, "", "inconclusive"),
        ] {
            let diagnostic = "No such file or directory (os error 2)";
            let actual = parse_actual_tests(&[], output, diagnostic);
            assert_eq!(
                classify_row_status(
                    code,
                    "base",
                    "base",
                    false,
                    false,
                    false,
                    &["needed".into()],
                    &actual,
                    output,
                    diagnostic
                ),
                expected
            );
        }
    }

    #[test]
    fn zero_exit_cannot_mask_failures_or_ignored_tests() {
        for (output, expected) in [
            ("TEST_PASS:needed\nTEST_FAIL:another", "false_pass_detected"),
            (
                "test needed ... ok\ntest another ... FAILED",
                "false_pass_detected",
            ),
            ("TEST_PASS:needed\ntest needed ... ignored", "missing_test"),
            (
                "test needed ... ok\ntest result: FAILED",
                "false_pass_detected",
            ),
            ("test needed_extra ... ok", "false_pass_detected"),
            ("test needed ... TEST_PASS", "missing_test"),
            ("TEST_PASS:needed\nerror[E001]: bad setup", "inconclusive"),
            ("\x1b[32mtest needed ... ok\x1b[0m", "passed"),
        ] {
            let actual = parse_actual_tests(&[], output, "");
            assert_eq!(
                classify_row_status(
                    0,
                    "base",
                    "base",
                    false,
                    false,
                    false,
                    &["needed".into()],
                    &actual,
                    output,
                    ""
                ),
                expected,
                "{output}"
            );
        }
    }

    #[test]
    fn redacts_quoted_assignments_and_unterminated_keys_before_truncation() {
        let raw = "TOKEN='value with spaces'\n-----BEGIN RSA PRIVATE KEY-----\ndontshow";
        let logs = bounded_redacted_logs(None, raw, "🦀", 3);
        assert_eq!(logs.stdout_excerpt, "[RE");
        assert_eq!(logs.stderr_excerpt, "");
        assert!(logs.truncated);
        assert_eq!(
            redact_secrets(raw),
            ("[REDACTED]\n[REDACTED]".to_owned(), 2)
        );
    }

    #[test]
    fn redacts_tokens_and_secrets() {
        let raw = "ghp_1234567890abcdef1234567890abcdef1234\nAuthorization: Bearer eyJhbGciOiJIUzI1NiJ9.payload.sig\nAPI_KEY=supersecretvalue123";
        let (clean, n) = redact_secrets(raw);
        assert!(n >= 3, "expected >=3 redactions, got {n}: {clean}");
        assert!(!clean.contains("ghp_"));
        assert!(!clean.contains("eyJhbGci"));
        assert!(!clean.contains("supersecretvalue123"));
    }

    #[test]
    fn checks_cargo_summary_totals_across_suites() {
        let empty = "test result: ok. 0 passed; 0 failed; 0 ignored;";
        let nonempty = "test result: ok. 1 passed; 0 failed; 0 ignored;";
        let output = format!("test needed ... ok\n{empty}");
        assert!(contradictory_summary(&output, ""));
        assert!(!contradictory_summary(&format!("{output}\n{nonempty}"), ""));
        assert!(contradictory_summary(
            "test needed ... ok",
            "test result: ok. 1 passed; 1 failed;"
        ));
        assert!(!contradictory_summary("test needed ... ok", ""));
    }

    #[test]
    fn recognizes_pytest_outcomes_and_redacts_test_metadata() {
        let pytest = parse_actual_tests(
            &["pytest".into()],
            "tests.py::test_one PASSED [50%]\ntests.py::test_two FAILED [100%]",
            "",
        );
        assert_eq!(pytest.passed, ["tests.py::test_one"]);
        assert_eq!(pytest.failed, ["tests.py::test_two"]);
        let custom = parse_actual_tests(&[], "TEST_PASS:TOKEN=privatevalue", "");
        assert_eq!(custom.passed, ["[REDACTED]"]);
        assert_eq!(
            detect_test_executable(
                "Running other (fake)",
                "Running unittests src/lib.rs (a path (test)/lib)"
            ),
            Some("a path (test)/lib".into())
        );
    }

    #[test]
    fn detects_false_pass_when_wrong_test_runs() {
        let out =
            "running 1 test\ntest only_b ... ok\ntest result: ok. 1 passed; 0 failed; 0 ignored;";
        let actual = parse_actual_tests(&["cargo".into(), "test".into()], out, "");
        assert_eq!(actual.passed, vec!["only_b"]);
        let st = classify_row_status(
            0,
            "bdc22236ce88c6dbc837ad171d0616c3f5586160",
            "bdc22236ce88c6dbc837ad171d0616c3f5586160",
            false,
            false,
            false,
            &["only_a".into()],
            &actual,
            out,
            "",
        );
        assert_eq!(st, "false_pass_detected");
    }
}
