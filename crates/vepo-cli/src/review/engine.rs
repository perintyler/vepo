use super::{contract::*, runner, Args};
use crate::verify_engine::tree_content_digest;
use anyhow::{ensure, Context, Result};
use std::{collections::BTreeSet, fs, path::Path};
use vepo_core::{Delta, Provenance, VepoConfig, VepoStore};
use vepo_direct::VirtualView;

struct Review<'a> {
    root: &'a Path,
    store: &'a VepoStore,
    cfg: VepoConfig,
    args: &'a Args,
    base: &'a str,
    tool: ToolIdentity,
    rows: Vec<EvidenceRow>,
}

impl Review<'_> {
    fn run(&mut self, role: &str, delta: &Delta, replay_id: &str) {
        let control = role == "base_control";
        let mut args = self.args.clone();
        if delta.id.0 != args.head {
            args.repairs.clear();
        }
        if control {
            args.expect_tests.clear();
        }
        let id = if control {
            self.base.to_owned()
        } else {
            delta.id.0.clone()
        };
        let inputs = vec![id.clone()];
        let recipe = build_replay_recipe(
            self.root,
            self.base,
            inputs.clone(),
            &args,
            &self.tool.executable_path,
            replay_id,
        );
        let target = vepo_git::resolve_commit(self.root, args.base.as_deref().unwrap_or("HEAD"))
            .unwrap_or_default();
        let mut row = EvidenceRow {
            row_id: format!("row_{:02}_{role}", self.rows.len() + 1),
            role: role.into(),
            base_oid: self.base.into(),
            head_id: id,
            ordered_input_ids: inputs,
            target_observed: target,
            composed_id: None,
            command: args.command.clone(),
            command_digest: command_digest(&args.command),
            input_digest: tree_content_digest(self.root, delta, self.store.cas()),
            tool_identity: self.tool.clone(),
            oracle_sha256: None,
            test_executable_sha256: None,
            test_executable: None,
            expected_tests: args.expect_tests.clone(),
            actual_tests: ActualTests::default(),
            exit_code: -1,
            status: "inconclusive".into(),
            reuse_source: "unknown".into(),
            duration_ms: 0,
            runner_mutated_inputs: false,
            logs: RowLogs::default(),
            replay_recipe: recipe,
        };
        if delta.has_conflicts() {
            row.status = "conflict".into();
        } else if row.target_observed != self.base || delta.base.git_oid != self.base {
            row.status = "target_changed".into();
        } else {
            match runner::run(self.root, self.store, &self.cfg, delta, &args) {
                Err(err) => {
                    row.logs =
                        bounded_redacted_logs(None, "", &format!("{err:#}"), MAX_EXCERPT_BYTES)
                }
                Ok(run) => {
                    row.reuse_source = if role == "clean_replay" {
                        "clean_replay"
                    } else {
                        "cold"
                    }
                    .into();
                    let (stdout, _) = redact_secrets(&run.stdout);
                    let (stderr, _) = redact_secrets(&run.stderr);
                    row.actual_tests = parse_actual_tests(&args.command, &stdout, &stderr);
                    row.test_executable = detect_test_executable(&stdout, &stderr);
                    row.oracle_sha256 = run.oracle_sha256;
                    row.test_executable_sha256 = run.test_executable_sha256;
                    row.exit_code = run.exit_code;
                    row.duration_ms = run.duration_ms;
                    row.runner_mutated_inputs = run.mutated;
                    if let Some(digest) = run.input_digest {
                        row.input_digest = digest;
                    }
                    row.logs =
                        bounded_redacted_logs(None, &run.stdout, &run.stderr, MAX_EXCERPT_BYTES);
                    row.status = classify_row_status(
                        run.exit_code,
                        self.base,
                        &row.target_observed,
                        run.mutated,
                        run.timed_out,
                        run.missing_tool,
                        &args.expect_tests,
                        &row.actual_tests,
                        &run.stdout,
                        &run.stderr,
                    );
                    if row.status == "passed"
                        && (row.oracle_sha256.is_none()
                            || (row.test_executable.is_some()
                                && row.test_executable_sha256.is_none()))
                    {
                        row.status = "inconclusive".into();
                    }
                }
            }
        }
        self.rows.push(row);
    }

    fn candidate(&mut self, role: &str, delta: &Delta) {
        let index = self.rows.len();
        self.run(role, delta, &delta.id.0);
        let first = &self.rows[index];
        if matches!(
            first.status.as_str(),
            "passed" | "failed" | "false_pass_detected"
        ) && (self.args.replay_clean || role == "repair_candidate")
        {
            self.run("clean_replay", delta, &delta.id.0);
            let (before, after) = self.rows.split_at_mut(index + 1);
            let first = &before[index];
            let replay = &mut after[0];
            if matches!(
                replay.status.as_str(),
                "passed" | "failed" | "false_pass_detected"
            ) && (first.input_digest != replay.input_digest
                || first.oracle_sha256 != replay.oracle_sha256)
            {
                replay.status = "stale_identity".into();
            } else if replay.status == "passed"
                && (first.status != "passed"
                    || first.actual_tests.passed != replay.actual_tests.passed)
            {
                replay.status = "inconclusive".into();
            }
        }
    }
}
fn compute_diff_lines(root: &Path, store: &VepoStore, from: &Delta, to: &Delta) -> usize {
    let cas = store.cas();
    let from_view = VirtualView::for_delta(root, from, cas);
    let to_view = VirtualView::for_delta(root, to, cas);
    let mut paths: BTreeSet<String> = BTreeSet::new();
    paths.extend(from_view.touched_paths());
    paths.extend(to_view.touched_paths());

    let mut changed_lines = 0usize;
    for path in paths {
        let a = from_view
            .read_file(&path)
            .ok()
            .flatten()
            .map(|(b, _)| String::from_utf8_lossy(&b).to_string())
            .unwrap_or_default();
        let b = to_view
            .read_file(&path)
            .ok()
            .flatten()
            .map(|(b, _)| String::from_utf8_lossy(&b).to_string())
            .unwrap_or_default();
        if a == b {
            continue;
        }
        let diff = similar::TextDiff::from_lines(&a, &b);
        for change in diff.iter_all_changes() {
            if change.tag() != similar::ChangeTag::Equal {
                changed_lines += 1;
            }
        }
    }
    changed_lines
}

fn extract_location(row: &EvidenceRow, head_delta: &Delta) -> (Option<String>, Option<usize>) {
    let combined = format!("{}\n{}", row.logs.stderr_excerpt, row.logs.stdout_excerpt);
    for line in combined.lines() {
        for token in line.split_whitespace() {
            let clean = token.trim_matches(|c: char| matches!(c, '(' | ')' | ',' | '\'' | '"'));
            let mut parts = clean.split(':');
            if let (Some(file), Some(line_str)) = (parts.next(), parts.next()) {
                if (file.ends_with(".rs") || file.ends_with(".py") || file.ends_with(".ts"))
                    && !file.starts_with("http")
                {
                    if let Ok(line_no) = line_str.parse::<usize>() {
                        return (Some(file.to_string()), Some(line_no));
                    }
                }
            }
        }
    }
    let fallback_path = head_delta.ops.first().map(|op| op.path.clone());
    (fallback_path, None)
}

fn no_repair_summary() -> RepairSummary {
    RepairSummary {
        repair_id: None,
        summary: "no verified repair provided".to_string(),
        verified_on_clean_replay: false,
    }
}

fn compute_coverage(rows: &[EvidenceRow]) -> Coverage {
    let mut cov = Coverage {
        requested_cells: rows.len(),
        ..Default::default()
    };
    for row in rows {
        if row.status == "conflict" {
            cov.conflicted_cells += 1;
            continue;
        }
        if row.reuse_source != "unknown" {
            cov.materializations += 1;
        }
        let launched = row.reuse_source != "unknown" && row.status != "missing_tool";
        if launched {
            cov.executed_cells += 1;
        } else {
            cov.skipped_cells += 1;
        }
        if launched && row.reuse_source == "clean_replay" {
            cov.clean_cache_replays += 1;
        }
        match row.status.as_str() {
            "passed" => cov.passed_cells += 1,
            "failed" => cov.failed_cells += 1,
            _ => cov.inconclusive_cells += 1,
        }
    }
    cov
}

pub fn execute_review(root: &Path, args: &Args) -> Result<ReviewReport> {
    let cfg = VepoConfig::load_checked(root)?;
    ensure!(!args.command[0].is_empty(), "empty oracle command");
    for value in args
        .command
        .iter()
        .chain(&args.expect_tests)
        .chain(&args.repairs)
        .chain([&args.head])
    {
        ensure!(
            redact_secrets(value).1 == 0,
            "review arguments are recorded verbatim. Remove sensitive values"
        );
    }
    vepo_project::require_private_backend(&cfg.backend)?;
    let store = VepoStore::open(root)?;
    let names: Vec<_> = std::iter::once(&args.head)
        .chain(&args.repairs)
        .map(String::as_str)
        .collect();
    let (deltas, _pins) = store.retain_inputs(&names)?;
    let head = &deltas[0];
    let base = &head.base.git_oid;
    let initial_head = vepo_git::current_head(root)?;
    let control = Delta::new(
        vec![],
        head.base.clone(),
        vec![],
        vec![],
        Provenance::new("vepo-review", "base"),
    );
    let mut pinned = args.clone();
    pinned.head = head.id.0.clone();
    pinned.repairs = deltas[1..].iter().map(|d| d.id.0.clone()).collect();
    let mut review = Review {
        root,
        store: &store,
        cfg,
        args: &pinned,
        base,
        tool: current_tool_identity()?,
        rows: vec![],
    };
    review.run("base_control", &control, &head.id.0);
    review.candidate("head_candidate", head);
    let head_end = review.rows.len();
    let reproduced = review.rows[0].status == "passed"
        && matches!(
            review.rows[1].status.as_str(),
            "failed" | "false_pass_detected"
        )
        && review.rows[1..head_end]
            .iter()
            .all(|row| row.status == review.rows[1].status);
    let mut repairs = Vec::new();
    for (name, delta) in args.repairs.iter().zip(&deltas[1..]) {
        let start = review.rows.len();
        review.candidate("repair_candidate", delta);
        let rows = &review.rows[start..];
        repairs.push(RepairComparison {
            repair_ref: name.clone(),
            repair_id: delta.id.0.clone(),
            status: rows.last().unwrap().status.clone(),
            verified_on_clean_replay: reproduced
                && rows.len() == 2
                && rows.iter().all(|r| r.status == "passed"),
            diff_lines: compute_diff_lines(root, &store, head, delta),
            row_ids: rows.iter().map(|r| r.row_id.clone()).collect(),
        });
    }
    let mut rows = review.rows;
    let observed = vepo_git::resolve_commit(root, args.base.as_deref().unwrap_or("HEAD"))?;
    let moved = observed != *base || vepo_git::current_head(root)? != initial_head;
    let stale = names.iter().zip(&deltas).any(|(name, d)| {
        (name.len() == 64 && name.bytes().all(|b| b.is_ascii_hexdigit()) && **name != d.id.0)
            || !store.resolve(name).is_ok_and(|now| now.id == d.id)
    });
    if moved || stale {
        for row in &mut rows {
            row.status = if moved {
                "target_changed"
            } else {
                "stale_identity"
            }
            .into();
        }
        for repair in &mut repairs {
            repair.verified_on_clean_replay = false;
            repair.status = "inconclusive".into();
        }
    }
    let coverage = compute_coverage(&rows);
    let approval_blockers: Vec<_> = rows
        .iter()
        .filter(|r| r.status != "passed")
        .map(|r| format!("{}: {}", r.row_id, r.status))
        .collect();
    let approval_eligible = approval_blockers.is_empty();
    let mut findings = vec![];
    if let Some(row) = rows[1..head_end].iter().find(|r| r.status != "passed") {
        let kind = match (row.status.as_str(), rows[0].status.as_str()) {
            ("failed", "passed") => "regression",
            ("failed", "failed") => "pre_existing",
            ("false_pass_detected", _) => "false_pass",
            ("failed", _) => "inconclusive",
            (other, _) => other,
        };
        let (path, line) = extract_location(row, head);
        let mut evidence_row_ids: Vec<_> =
            rows[..head_end].iter().map(|r| r.row_id.clone()).collect();
        let mut smallest_verified_repair = no_repair_summary();
        if reproduced && !moved && !stale {
            if let Some(best) = repairs
                .iter()
                .filter(|r| r.verified_on_clean_replay)
                .min_by_key(|r| (r.diff_lines, &r.repair_id))
            {
                evidence_row_ids.extend(best.row_ids.clone());
                smallest_verified_repair = RepairSummary {
                    repair_id: Some(best.repair_id.clone()),
                    summary: format!("{} changed lines, passed twice", best.diff_lines),
                    verified_on_clean_replay: true,
                };
            }
        }
        findings.push(Finding {
            finding_id: "finding_01".into(),
            severity: "high".into(),
            kind: kind.into(),
            path,
            line,
            observed: format!(
                "{} (exit {}), passed {:?}, failed {:?}",
                row.status, row.exit_code, row.actual_tests.passed, row.actual_tests.failed
            ),
            expected: format!("successful oracle with tests {:?}", args.expect_tests),
            minimal_reproduction: row.replay_recipe.shell_snippet.clone(),
            smallest_verified_repair,
            evidence_row_ids,
        });
    }
    let (execution_status, reviewer_decision) = if approval_eligible {
        ("completed", "ready_for_human_review")
    } else if rows[1].status == "conflict" {
        ("conflict", "inconclusive")
    } else if findings
        .iter()
        .any(|f| matches!(f.kind.as_str(), "regression" | "false_pass"))
    {
        ("failed", "reject")
    } else {
        ("inconclusive", "inconclusive")
    };
    let report = ReviewReport {
        schema_version: REVIEW_SCHEMA_VERSION.into(),
        review_id: blake3::hash(&serde_json::to_vec(&rows)?)
            .to_hex()
            .to_string(),
        base_oid: base.clone(),
        head_id: head.id.0.clone(),
        head_ref: args.head.clone(),
        target_observed: observed,
        tool_identity: review.tool,
        execution_status: execution_status.into(),
        reviewer_decision: reviewer_decision.into(),
        approval_eligible,
        approval_blockers,
        coverage,
        rows,
        findings,
        repairs,
        summary: format!("{} repairs compared", args.repairs.len()),
    };
    if let Some(out) = &args.out {
        if let Some(parent) = out.parent() {
            fs::create_dir_all(parent)?;
        }
        fs::create_dir(out).context("use a new review output directory")?;
        fs::write(out.join("report.json"), serde_json::to_vec_pretty(&report)?)?;
        fs::write(
            out.join("replay.sh"),
            format!(
                "#!/bin/sh\nset -eu\n{}\n",
                report.rows[1].replay_recipe.shell_snippet
            ),
        )?;
    }
    Ok(report)
}
