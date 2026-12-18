//! End-to-end CLI tests for `vepo compute` (`run`, `batch`, `stats`, `prune`).
mod common;

use serde_json::Value;
use std::fs;
use std::path::Path;
use std::process::Command;
use tempfile::TempDir;

fn vepo(cwd: &Path, args: &[&str]) -> (i32, String, String) {
    let _ = common::ensure_isolated_data_dir();
    let out = Command::new(env!("CARGO_BIN_EXE_vepo"))
        .current_dir(cwd)
        .args(args)
        .env_remove("VEPO_DELTA")
        .env_remove("VEPO_TASK")
        .output()
        .expect("spawn vepo");
    (
        out.status.code().unwrap_or(-1),
        String::from_utf8_lossy(&out.stdout).to_string(),
        String::from_utf8_lossy(&out.stderr).to_string(),
    )
}

fn git(cwd: &Path, args: &[&str]) {
    let st = Command::new("git")
        .current_dir(cwd)
        .args(args)
        .status()
        .unwrap();
    assert!(st.success(), "git {args:?}");
}

fn setup_repo() -> TempDir {
    let dir = TempDir::new().unwrap();
    let p = dir.path();
    git(p, &["init", "-q", "-b", "main"]);
    git(p, &["config", "user.email", "vepo@test.local"]);
    git(p, &["config", "user.name", "vepo"]);
    fs::write(p.join("core.txt"), "core-v1\n").unwrap();
    fs::write(p.join("app.txt"), "app-ok\n").unwrap();

    let plan = serde_json::json!({
        "steps": [
            {
                "name": "build",
                "command": ["sh", "-c", "mkdir -p out && cat core.txt > out/core.out"],
                "inputs": { "PathPrefixes": ["core.txt"] },
                "outputs": ["out"],
                "deps": [],
                "env": {},
                "cacheable": true
            },
            {
                "name": "test",
                "command": ["sh", "-c", "test -f out/core.out && grep -q ok app.txt"],
                "inputs": { "PathPrefixes": ["app.txt"] },
                "outputs": [],
                "deps": ["build"],
                "env": {},
                "cacheable": true
            }
        ]
    });
    fs::write(
        p.join("plan.json"),
        serde_json::to_string_pretty(&plan).unwrap(),
    )
    .unwrap();

    git(p, &["add", "."]);
    git(p, &["commit", "-q", "-m", "init"]);
    assert_eq!(vepo(p, &["init"]).0, 0);
    assert_eq!(vepo(p, &["new", "cand-ok"]).0, 0);
    assert_eq!(vepo(p, &["new", "cand-fail"]).0, 0);
    assert_eq!(
        vepo(
            p,
            &[
                "edit",
                "cand-fail",
                "app.txt",
                "--replace",
                "app-ok",
                "--with",
                "app-fail"
            ]
        )
        .0,
        0
    );
    dir
}

#[test]
fn compute_run_batch_stats_and_prune_end_to_end() {
    let dir = setup_repo();
    let p = dir.path();

    // 1. `vepo compute run` on passing delta (--json)
    let (code, out, err) = vepo(
        p,
        &[
            "compute",
            "run",
            "cand-ok",
            "--plan",
            "plan.json",
            "--jobs",
            "2",
            "--json",
        ],
    );
    assert_eq!(code, 0, "stdout={out} stderr={err}");
    let steps: Vec<Value> = serde_json::from_str(&out).expect("valid step report json");
    assert_eq!(steps.len(), 2);
    assert_eq!(steps[0]["step_name"], "build");
    assert_eq!(steps[0]["exit_code"], 0);
    assert_eq!(steps[0]["status"], "Executed");
    assert!(steps[0]["artifact_digest"].as_str().is_some());
    assert_eq!(steps[1]["step_name"], "test");
    assert_eq!(steps[1]["exit_code"], 0);

    // 2. `vepo compute run` on failing delta exits non-zero even with --json
    let (code, out, err) = vepo(
        p,
        &[
            "compute",
            "run",
            "cand-fail",
            "--plan",
            "plan.json",
            "--json",
        ],
    );
    assert_ne!(code, 0, "failing compute run should exit non-zero");
    let fail_steps: Vec<Value> = serde_json::from_str(&out)
        .unwrap_or_else(|e| panic!("valid json on failing run: {e}; stdout={out} stderr={err}"));
    assert_eq!(fail_steps[0]["status"], "CacheHit");
    assert_ne!(fail_steps[1]["exit_code"], 0);

    // 3. `vepo compute batch` with mixed pass/fail exits 0 with --json so callers inspect verdicts
    let (code, out, err) = vepo(
        p,
        &[
            "compute",
            "batch",
            "cand-ok",
            "cand-fail",
            "--plan",
            "plan.json",
            "--jobs",
            "2",
            "--json",
        ],
    );
    assert_eq!(
        code, 0,
        "batch --json should exit 0; stdout={out} stderr={err}"
    );
    let batch: Value = serde_json::from_str(&out).expect("valid batch report json");
    assert!(batch["reports"]["cand-ok"].is_array());
    assert!(batch["reports"]["cand-fail"].is_array());
    assert_eq!(batch["failed_count"].as_u64(), Some(1));
    assert!(batch["cache_hit_count"].as_u64().unwrap_or(0) >= 2);

    // 4. `vepo compute batch` without --json exits non-zero when any candidate fails
    let (code, out, err) = vepo(
        p,
        &[
            "compute",
            "batch",
            "cand-ok",
            "cand-fail",
            "--plan",
            "plan.json",
            "--jobs",
            "2",
        ],
    );
    assert_ne!(code, 0, "human batch should exit non-zero on failure");
    assert!(out.contains("Summary:"), "stdout={out} stderr={err}");

    // 5. `vepo compute stats --json`
    let (code, out, err) = vepo(p, &["compute", "stats", "--json"]);
    assert_eq!(code, 0, "stdout={out} stderr={err}");
    let stats: Value = serde_json::from_str(&out).expect("valid stats json");
    assert!(stats["action_count"].as_u64().unwrap_or(0) >= 2);
    assert!(stats["artifact_count"].as_u64().unwrap_or(0) >= 1);

    // 6. `vepo compute prune --max-mb 0 --json`
    let (code, out, err) = vepo(p, &["compute", "prune", "--max-mb", "0", "--json"]);
    assert_eq!(code, 0, "stdout={out} stderr={err}");
    let prune: Value = serde_json::from_str(&out).expect("valid prune json");
    assert_eq!(prune["max_bytes"].as_u64(), Some(0));
    assert!(prune["reclaimed_bytes"].is_u64());

    // 7. Unknown / draft delta target is rejected
    let (code, _out, err) = vepo(
        p,
        &["compute", "run", "nonexistent-draft", "--plan", "plan.json"],
    );
    assert_ne!(code, 0);
    assert!(
        err.contains("failed to resolve immutable delta"),
        "stderr={err}"
    );
}

#[test]
fn compute_cache_uses_declared_environment() {
    let dir = setup_repo();
    let plan = serde_json::json!({
        "steps": [{"name": "check", "command": ["sh", "-c", "test \"$MODE\" = good"]}]
    });
    let run = |mode: &str| {
        let mut plan = plan.clone();
        plan["steps"][0]["env"] = serde_json::json!({"MODE":mode});
        fs::write(dir.path().join("plan.json"), plan.to_string()).unwrap();
        let output = Command::new(env!("CARGO_BIN_EXE_vepo"))
            .current_dir(dir.path())
            .args(["compute", "run", "cand-ok", "--plan", "plan.json", "--json"])
            .env_remove("VEPO_DELTA")
            .env_remove("VEPO_TASK")
            .env("MODE", "good")
            .output()
            .unwrap();
        let reports: Vec<Value> =
            serde_json::from_slice(&output.stdout).unwrap_or_else(|_| panic!("{output:?}"));
        (output.status.success(), reports[0].clone())
    };
    let (ok, good) = run("good");
    assert!(ok);
    let (ok, bad) = run("bad");
    assert!(!ok);
    assert_eq!(bad["status"], "Executed");
    assert_ne!(good["recipe_digest"], bad["recipe_digest"]);
    assert_eq!(run("good").1["status"], "CacheHit");
}
