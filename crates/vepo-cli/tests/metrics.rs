#![cfg(unix)]

mod common;

use std::fs;
use std::io::Write;
use std::os::unix::fs::PermissionsExt;
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};
use tempfile::TempDir;
use vepo_core::events::{Event, EventKind, Language, Outcome, SaveOrigin, SlotBypassSurface};

fn vepo_bin() -> &'static str {
    let _ = common::ensure_isolated_data_dir();
    env!("CARGO_BIN_EXE_vepo")
}

fn run_vepo(
    cwd: &Path,
    data_dir: &Path,
    args: &[&str],
    extra_env: &[(&str, &str)],
    stdin_data: Option<&str>,
) -> (i32, String, String) {
    let mut cmd = Command::new(vepo_bin());
    cmd.current_dir(cwd)
        .env("VEPO_DATA_DIR", data_dir)
        .env_remove("VEPO_EVENTS")
        .args(args)
        .stdout(Stdio::piped())
        .stderr(Stdio::piped());
    common::clear_slot_environment(&mut cmd);
    for (k, v) in extra_env {
        cmd.env(k, v);
    }
    if stdin_data.is_some() {
        cmd.stdin(Stdio::piped());
    } else {
        cmd.stdin(Stdio::null());
    }
    let mut child = cmd.spawn().expect("spawn vepo");
    if let Some(data) = stdin_data {
        child
            .stdin
            .as_mut()
            .unwrap()
            .write_all(data.as_bytes())
            .unwrap();
    }
    let out = child.wait_with_output().expect("wait vepo");
    (
        out.status.code().unwrap_or(-1),
        String::from_utf8_lossy(&out.stdout).to_string(),
        String::from_utf8_lossy(&out.stderr).to_string(),
    )
}

fn setup_git_repo() -> TempDir {
    let dir = TempDir::new().unwrap();
    let p = dir.path();
    let git = |args: &[&str]| {
        let st = Command::new("git")
            .current_dir(p)
            .args(args)
            .status()
            .unwrap();
        assert!(st.success(), "git {args:?} failed");
    };
    git(&["init", "-b", "main"]);
    git(&["config", "user.email", "test@vepo.dev"]);
    git(&["config", "user.name", "Test"]);
    fs::create_dir_all(p.join("src")).unwrap();
    fs::write(
        p.join("src/lib.ts"),
        "export function alpha() {\n  return 1;\n}\n\nexport function beta() {\n  return 2;\n}\n",
    )
    .unwrap();
    for i in 0..5 {
        fs::write(
            p.join(format!("src/f{i}.ts")),
            format!("export function f{i}() {{ return {i}; }}\n"),
        )
        .unwrap();
    }
    git(&["add", "."]);
    git(&["commit", "-m", "initial"]);
    dir
}

fn read_all_events(data_dir: &Path) -> Vec<Event> {
    let ev_dir = data_dir.join("events");
    if !ev_dir.is_dir() {
        return Vec::new();
    }
    let mut events = Vec::new();
    let mut files: Vec<PathBuf> = fs::read_dir(&ev_dir)
        .unwrap()
        .flatten()
        .map(|e| e.path())
        .filter(|p| p.extension().and_then(|e| e.to_str()) == Some("jsonl"))
        .collect();
    files.sort();
    for path in files {
        let raw = fs::read_to_string(&path).unwrap();
        for line in raw.lines().filter(|l| !l.trim().is_empty()) {
            let ev: Event = serde_json::from_str(line)
                .unwrap_or_else(|e| panic!("invalid JSON line in {}: {e}\n{line}", path.display()));
            events.push(ev);
        }
    }
    events
}

#[test]
fn compute_batch_records_one_anonymous_summary_for_a_mixed_jsonl_report() {
    use serde_json::{json, Value};

    let repo = setup_git_repo();
    let data = TempDir::new().unwrap();
    let run = |args: &[&str]| {
        let (rc, out, err) = run_vepo(repo.path(), data.path(), args, &[], None);
        assert_eq!(rc, 0, "{args:?}: {out} {err}");
        out
    };
    run(&["init"]);
    run(&["new", "private-a"]);
    run(&["new", "private-b"]);
    run(&[
        "edit",
        "private-b",
        "src/f1.ts",
        "--replace",
        "return 1;",
        "--with",
        "return 2;",
    ]);
    let plan = json!({"steps": [
        {"name": "private-shared", "command": ["sh", "-c", "echo private-output"],
         "inputs": {"PathPrefixes": ["src/f0.ts"]}, "cacheable": true},
        {"name": "private-check", "command": ["sh", "-c", "grep -q 'return 1;' src/f1.ts"],
         "inputs": {"PathPrefixes": ["src/f1.ts"]}, "deps": ["private-shared"], "cacheable": false}
    ]});
    fs::write(repo.path().join("private-plan.json"), plan.to_string()).unwrap();

    // One worker makes the second shared step a batch hit, never an in-flight join.
    let args = [
        "compute",
        "batch",
        "private-a",
        "private-b",
        "--plan",
        "private-plan.json",
        "--jobs",
        "1",
        "--batch-only",
        "private-shared",
        "--jsonl",
    ];
    let out = run(&args);
    let complete: Value = serde_json::from_str(out.lines().next_back().unwrap()).unwrap();
    assert_eq!(complete["type"], "complete");
    let batch = &complete["batch"];
    assert_eq!(batch["reports"]["private-b"][0]["status"], "BatchHit");
    assert_eq!(
        batch["reports"]["private-b"][0]["stdout"],
        "private-output\n"
    );
    assert_eq!(batch["reports"]["private-b"][1]["exit_code"], 1);
    assert_eq!(batch["failed_count"], 1);
    assert_eq!(batch["executed_count"], 3);

    let expected = json!({
        "candidates": 2, "failed_steps": 1,
        "wall_ms": batch["total_wall_ms"], "child_cpu_ms": batch["total_cpu_ms"],
        "steps": {"executed": 3, "cache_hit": 0, "batch_hit": 1,
                  "inflight_coalesced": 0, "early_cutoff": 0, "skipped_failed_dep": 0}
    });
    let mut event = expected.clone();
    event["kind"] = json!("compute_batch");
    let summaries: Vec<_> = read_all_events(data.path())
        .into_iter()
        .filter(|e| matches!(e.kind, EventKind::ComputeBatch { .. }))
        .map(|e| serde_json::to_value(e.kind).unwrap())
        .collect();
    assert_eq!(summaries, [event]);
    let stats: Value = serde_json::from_str(&run(&["stats", "--json"])).unwrap();
    let mut total = expected;
    total["batches"] = json!(1);
    assert_eq!(stats["compute_batch"], total);
    for entry in fs::read_dir(data.path().join("events")).unwrap() {
        let raw = fs::read_to_string(entry.unwrap().path()).unwrap();
        assert!(!raw.contains("private-"));
        for label in ["private-a", "private-b"] {
            let step = &batch["reports"][label][0];
            for field in ["delta_id", "compute_key"] {
                assert!(!raw.contains(step[field].as_str().unwrap()));
            }
        }
    }
    let off = TempDir::new().unwrap();
    let (rc, _, err) = run_vepo(
        repo.path(),
        off.path(),
        &args,
        &[("VEPO_EVENTS", "off")],
        None,
    );
    assert_eq!(rc, 0, "{err}");
    assert!(!off.path().join("events").exists());
}

#[test]
fn slot_command_events_distinguish_implicit_sync_without_targets_or_hook_input() {
    let repo = setup_git_repo();
    let data = TempDir::new().unwrap();
    let run = |args: &[&str], input| run_vepo(repo.path(), data.path(), args, &[], input).0;
    assert_eq!(run(&["init"], None), 0);
    assert_eq!(
        run(
            &["slot", "sync", "--from-hook"],
            Some(r#"{"unused":"private-hook-marker"}"#)
        ),
        0
    );
    assert_ne!(run(&["slot", "sync", "private-target-marker"], None), 0);
    let events = read_all_events(data.path());
    let rows = serde_json::to_value(&events).unwrap();
    let slots: Vec<_> = rows
        .as_array()
        .unwrap()
        .iter()
        .filter(|e| e["command"] == "slot")
        .collect();
    assert_eq!(slots.len(), 2);
    assert_eq!(slots[0]["slot_operation"], "sync_hook");
    assert_eq!(slots[1]["slot_operation"], "sync");
    assert!(!rows.to_string().contains("private-"));
    assert!(rows[0].get("slot_operation").is_none());
}

#[test]
#[ignore = "child process of the concurrent-append test below; it sets VEPO_TEST_WORKER_ID"]
fn append_worker_helper() {
    let worker_id: u64 = std::env::var("VEPO_TEST_WORKER_ID")
        .unwrap()
        .parse()
        .unwrap();
    for i in 0..1000u64 {
        let ev = vepo_core::events::make_event(
            None,
            format!("w{worker_id:02}-{i:04}"),
            None,
            EventKind::Command {
                command: vepo_core::events::CommandKind::Read,
                slot_operation: None,
                outcome: Outcome::Ok,
                duration_us: 100 + i,
            },
        );
        vepo_core::events::record(&ev);
    }
}

#[test]
fn eight_processes_appending_1000_events_each_lose_none() {
    let data_dir = TempDir::new().unwrap();
    let exe = std::env::current_exe().unwrap();
    let mut children = Vec::new();
    for w in 0..8 {
        let child = Command::new(&exe)
            .args(["--exact", "append_worker_helper", "--ignored"])
            .env("VEPO_DATA_DIR", data_dir.path())
            .env_remove("VEPO_EVENTS")
            .env("VEPO_TEST_WORKER_ID", w.to_string())
            .stdout(Stdio::null())
            .stderr(Stdio::piped())
            .spawn()
            .expect("spawn worker");
        children.push(child);
    }
    for child in children {
        let out = child.wait_with_output().unwrap();
        assert!(
            out.status.success(),
            "worker failed: {}",
            String::from_utf8_lossy(&out.stderr)
        );
    }
    let events = read_all_events(data_dir.path());
    assert_eq!(events.len(), 8000, "expected 8000 events with zero loss");
    let mut ids: Vec<String> = events.into_iter().map(|e| e.op_id).collect();
    ids.sort();
    ids.dedup();
    assert_eq!(ids.len(), 8000, "expected 8000 distinct op_ids");
}

#[test]
fn privacy_marker_never_appears_in_events_dir() {
    let repo = setup_git_repo();
    let data_dir = TempDir::new().unwrap();
    let marker = "VEPO_PRIVACY_MARKER_9F3A7C";
    let delta_name = format!("delta-{marker}");
    let secret_file = format!("src/{marker}.ts");
    let missing_file = format!("missing/{marker}.ts");

    assert_eq!(
        run_vepo(repo.path(), data_dir.path(), &["init"], &[], None).0,
        0
    );
    assert_eq!(
        run_vepo(
            repo.path(),
            data_dir.path(),
            &["new", &delta_name],
            &[],
            None
        )
        .0,
        0
    );
    assert_eq!(
        run_vepo(
            repo.path(),
            data_dir.path(),
            &["edit", &delta_name, &secret_file, "--stdin"],
            &[],
            Some(&format!("export const secret = '{marker}';\n")),
        )
        .0,
        0
    );
    // Error-producing path containing the marker
    let (rc_err, _, _) = run_vepo(
        repo.path(),
        data_dir.path(),
        &["read", &delta_name, &missing_file],
        &[],
        None,
    );
    assert_ne!(rc_err, 0);

    // Ordinary run with marker in command argument
    assert_eq!(
        run_vepo(
            repo.path(),
            data_dir.path(),
            &[
                "run",
                &delta_name,
                "--",
                "sh",
                "-c",
                &format!("echo {marker} > /dev/null")
            ],
            &[],
            None,
        )
        .0,
        0
    );

    // Leased run with marker in delta name and command argument
    assert_eq!(
        run_vepo(
            repo.path(),
            data_dir.path(),
            &["lease", "start", &delta_name],
            &[],
            None,
        )
        .0,
        0
    );
    assert_eq!(
        run_vepo(
            repo.path(),
            data_dir.path(),
            &[
                "run",
                &delta_name,
                "--",
                "sh",
                "-c",
                &format!("printf 'export const leased = \"{marker}\";\\n' >> {secret_file}"),
            ],
            &[],
            None,
        )
        .0,
        0
    );
    assert_eq!(
        run_vepo(
            repo.path(),
            data_dir.path(),
            &["lease", "end", &delta_name],
            &[],
            None,
        )
        .0,
        0
    );

    // MCP server calls with marker in delta name, path, and error path
    let mcp_input = format!(
        "{}\n{}\n{}\n",
        serde_json::json!({
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {
                "name": "vepo_read",
                "arguments": { "delta": delta_name, "path": secret_file }
            }
        }),
        serde_json::json!({
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/call",
            "params": {
                "name": "vepo_read",
                "arguments": { "delta": delta_name, "path": missing_file }
            }
        }),
        serde_json::json!({
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {
                "name": "vepo_run",
                "arguments": {
                    "delta": delta_name,
                    "cmd": ["sh", "-c", format!("echo {marker}")]
                }
            }
        }),
    );
    assert_eq!(
        run_vepo(
            repo.path(),
            data_dir.path(),
            &["mcp"],
            &[],
            Some(&mcp_input)
        )
        .0,
        0
    );

    let events = read_all_events(data_dir.path());
    assert!(
        events
            .iter()
            .any(|e| matches!(e.kind, EventKind::Command { .. })),
        "expected command events"
    );
    assert!(
        events
            .iter()
            .any(|e| matches!(e.kind, EventKind::Run { .. })),
        "expected run events"
    );
    assert!(
        events
            .iter()
            .any(|e| matches!(e.kind, EventKind::Save { .. })),
        "expected save events"
    );
    assert!(
        events
            .iter()
            .any(|e| matches!(e.kind, EventKind::McpTool { .. })),
        "expected mcp_tool events"
    );

    // Scan every file in the events directory for the marker
    for entry in fs::read_dir(data_dir.path().join("events")).unwrap() {
        let path = entry.unwrap().path();
        let contents = fs::read_to_string(&path).unwrap();
        assert!(
            !contents.contains(marker),
            "privacy violation: marker found in {}",
            path.display()
        );
    }
}

#[test]
fn vepo_events_off_creates_no_files_and_suppresses_lease_request() {
    let repo = setup_git_repo();
    let data_dir = TempDir::new().unwrap();
    let off = &[("VEPO_EVENTS", "off")];

    assert_eq!(
        run_vepo(repo.path(), data_dir.path(), &["init"], off, None).0,
        0
    );
    assert_eq!(
        run_vepo(repo.path(), data_dir.path(), &["new", "d1"], off, None).0,
        0
    );
    assert_eq!(
        run_vepo(
            repo.path(),
            data_dir.path(),
            &["run", "d1", "--", "sh", "-c", "echo hi > src/new.ts"],
            off,
            None,
        )
        .0,
        0
    );
    assert!(
        !data_dir.path().join("events").exists(),
        "VEPO_EVENTS=off must not create events directory or files"
    );

    // Start a lease with recording ON, then run a mutating command with VEPO_EVENTS=off:
    // the client must tell the daemon not to record for that request.
    assert_eq!(
        run_vepo(
            repo.path(),
            data_dir.path(),
            &["lease", "start", "d1"],
            &[],
            None
        )
        .0,
        0
    );
    let before_count = read_all_events(data_dir.path()).len();
    assert_eq!(
        run_vepo(
            repo.path(),
            data_dir.path(),
            &["run", "d1", "--", "sh", "-c", "echo off > src/off_edit.ts"],
            off,
            None,
        )
        .0,
        0
    );
    let after_count = read_all_events(data_dir.path()).len();
    assert_eq!(
        before_count, after_count,
        "VEPO_EVENTS=off on a leased run must suppress both client run and daemon save events"
    );
    assert_eq!(
        run_vepo(
            repo.path(),
            data_dir.path(),
            &["lease", "end", "d1"],
            off,
            None
        )
        .0,
        0
    );
    // Give the lease daemon a brief moment to finish exiting and verify it did NOT emit
    // a bogus `cmd:lease` event on exit.
    std::thread::sleep(std::time::Duration::from_millis(100));
    assert_eq!(
        read_all_events(data_dir.path()).len(),
        after_count,
        "lease daemon exit must not record a bogus cmd:lease event"
    );
}

#[test]
fn readonly_data_dir_never_breaks_commands() {
    let repo = setup_git_repo();
    let data_dir = TempDir::new().unwrap();
    let ev_dir = data_dir.path().join("events");
    fs::create_dir_all(&ev_dir).unwrap();
    fs::set_permissions(&ev_dir, fs::Permissions::from_mode(0o500)).unwrap();
    fs::set_permissions(data_dir.path(), fs::Permissions::from_mode(0o500)).unwrap();

    let rc1 = run_vepo(repo.path(), data_dir.path(), &["init"], &[], None).0;
    let rc2 = run_vepo(repo.path(), data_dir.path(), &["new", "ro-test"], &[], None).0;
    let rc3 = run_vepo(
        repo.path(),
        data_dir.path(),
        &["read", "ro-test", "src/lib.ts"],
        &[],
        None,
    )
    .0;
    let rc4 = run_vepo(
        repo.path(),
        data_dir.path(),
        &["run", "ro-test", "--", "true"],
        &[],
        None,
    )
    .0;

    // Restore permissions before asserting so TempDir cleans up cleanly even on failure
    let _ = fs::set_permissions(data_dir.path(), fs::Permissions::from_mode(0o700));
    let _ = fs::set_permissions(&ev_dir, fs::Permissions::from_mode(0o700));

    assert_eq!(rc1, 0);
    assert_eq!(rc2, 0);
    assert_eq!(rc3, 0);
    assert_eq!(rc4, 0);
}

#[test]
fn leased_run_produces_exactly_one_run_and_one_save_and_counts_only_delta_diff() {
    let repo = setup_git_repo();
    let data_dir = TempDir::new().unwrap();

    assert_eq!(
        run_vepo(repo.path(), data_dir.path(), &["init"], &[], None).0,
        0
    );
    assert_eq!(
        run_vepo(repo.path(), data_dir.path(), &["new", "work"], &[], None).0,
        0
    );

    // Pre-populate Delta with 5 modified files (src/f0.ts .. src/f4.ts)
    for i in 0..5 {
        let path = format!("src/f{i}.ts");
        assert_eq!(
            run_vepo(
                repo.path(),
                data_dir.path(),
                &[
                    "edit",
                    "work",
                    &path,
                    "--replace",
                    &format!("return {i};"),
                    "--with",
                    &format!("return {i} + 10;")
                ],
                &[],
                None,
            )
            .0,
            0
        );
    }

    assert_eq!(
        run_vepo(
            repo.path(),
            data_dir.path(),
            &["lease", "start", "work"],
            &[],
            None
        )
        .0,
        0
    );

    // Clear events dir so we inspect only the leased runs below
    let _ = fs::remove_dir_all(data_dir.path().join("events"));

    // 1. Leased run with a single declaration edit on src/lib.ts (into a Delta holding 5 earlier edits)
    assert_eq!(
        run_vepo(
            repo.path(),
            data_dir.path(),
            &[
                "run",
                "work",
                "--",
                "sh",
                "-c",
                "printf 'export function alpha() {\\n  return 100;\\n}\\n\\nexport function beta() {\\n  return 2;\\n}\\n' > src/lib.ts",
            ],
            &[],
            None,
        )
        .0,
        0
    );

    let evs1 = read_all_events(data_dir.path());
    let runs1: Vec<&Event> = evs1
        .iter()
        .filter(|e| matches!(e.kind, EventKind::Run { .. }))
        .collect();
    let saves1: Vec<&Event> = evs1
        .iter()
        .filter(|e| matches!(e.kind, EventKind::Save { .. }))
        .collect();
    assert_eq!(
        runs1.len(),
        1,
        "leased run must produce exactly 1 run event"
    );
    assert_eq!(
        saves1.len(),
        1,
        "leased run must produce exactly 1 save event"
    );
    assert_eq!(
        saves1[0].parent_op_id.as_deref(),
        Some(runs1[0].op_id.as_str()),
        "save event should link to run op_id via run_id"
    );
    match &runs1[0].kind {
        EventKind::Run {
            leased, capture, ..
        } => {
            assert!(*leased);
            assert!(*capture);
        }
        _ => unreachable!(),
    }
    match &saves1[0].kind {
        EventKind::Save {
            origin,
            outcome,
            files_added,
            files_modified,
            files_deleted,
            tiers_by_lang,
            ..
        } => {
            assert_eq!(*origin, SaveOrigin::LeaseCheckpoint);
            assert_eq!(*outcome, Outcome::Ok);
            assert_eq!(*files_added, 0);
            assert_eq!(
                *files_modified, 1,
                "must count only the 1 changed file, not earlier 5"
            );
            assert_eq!(*files_deleted, 0);
            let ts = tiers_by_lang
                .get(&Language::TypeScript)
                .copied()
                .unwrap_or_default();
            assert_eq!(ts.declaration, 1, "only src/lib.ts edit should be counted");
            assert_eq!(ts.line, 0);
            assert_eq!(ts.blob, 0);
        }
        _ => unreachable!(),
    }

    // 2. Clean checkpoint (no changes) must produce 0 save events
    let _ = fs::remove_dir_all(data_dir.path().join("events"));
    assert_eq!(
        run_vepo(
            repo.path(),
            data_dir.path(),
            &["lease", "checkpoint", "work"],
            &[],
            None
        )
        .0,
        0
    );
    let clean_saves = read_all_events(data_dir.path())
        .into_iter()
        .filter(|e| matches!(e.kind, EventKind::Save { .. }))
        .count();
    assert_eq!(clean_saves, 0, "clean checkpoint must not record a save");

    // 3. Second edit to the already-edited file src/lib.ts
    let _ = fs::remove_dir_all(data_dir.path().join("events"));
    assert_eq!(
        run_vepo(
            repo.path(),
            data_dir.path(),
            &[
                "run",
                "work",
                "--",
                "sh",
                "-c",
                "printf 'export function alpha() {\\n  return 200;\\n}\\n\\nexport function beta() {\\n  return 2;\\n}\\n' > src/lib.ts",
            ],
            &[],
            None,
        )
        .0,
        0
    );
    let saves3: Vec<Event> = read_all_events(data_dir.path())
        .into_iter()
        .filter(|e| matches!(e.kind, EventKind::Save { .. }))
        .collect();
    assert_eq!(saves3.len(), 1);
    match &saves3[0].kind {
        EventKind::Save {
            files_added,
            files_modified,
            files_deleted,
            ..
        } => {
            assert_eq!((*files_added, *files_modified, *files_deleted), (0, 1, 0));
        }
        _ => unreachable!(),
    }

    // 3b. Edit beta() while leaving alpha() modified — must not re-count alpha()
    let _ = fs::remove_dir_all(data_dir.path().join("events"));
    assert_eq!(
        run_vepo(
            repo.path(),
            data_dir.path(),
            &[
                "run",
                "work",
                "--",
                "sh",
                "-c",
                "printf 'export function alpha() {\\n  return 200;\\n}\\n\\nexport function beta() {\\n  return 200;\\n}\\n' > src/lib.ts",
            ],
            &[],
            None,
        )
        .0,
        0
    );
    let saves3b: Vec<Event> = read_all_events(data_dir.path())
        .into_iter()
        .filter(|e| matches!(e.kind, EventKind::Save { .. }))
        .collect();
    assert_eq!(saves3b.len(), 1);
    match &saves3b[0].kind {
        EventKind::Save {
            files_added,
            files_modified,
            files_deleted,
            tiers_by_lang,
            ..
        } => {
            assert_eq!((*files_added, *files_modified, *files_deleted), (0, 1, 0));
            let ts = tiers_by_lang
                .get(&Language::TypeScript)
                .copied()
                .unwrap_or_default();
            assert_eq!(
                ts.declaration, 1,
                "must count only newly modified beta(), not untouched alpha()"
            );
            assert_eq!(ts.line, 0);
            assert_eq!(ts.blob, 0);
        }
        _ => unreachable!(),
    }

    // 4. Revert src/lib.ts back to base content
    let _ = fs::remove_dir_all(data_dir.path().join("events"));
    assert_eq!(
        run_vepo(
            repo.path(),
            data_dir.path(),
            &[
                "run",
                "work",
                "--",
                "sh",
                "-c",
                "printf 'export function alpha() {\\n  return 1;\\n}\\n\\nexport function beta() {\\n  return 2;\\n}\\n' > src/lib.ts",
            ],
            &[],
            None,
        )
        .0,
        0
    );
    let saves4: Vec<Event> = read_all_events(data_dir.path())
        .into_iter()
        .filter(|e| matches!(e.kind, EventKind::Save { .. }))
        .collect();
    assert_eq!(saves4.len(), 1);
    match &saves4[0].kind {
        EventKind::Save {
            files_added,
            files_modified,
            files_deleted,
            tiers_by_lang,
            ..
        } => {
            assert_eq!((*files_added, *files_modified, *files_deleted), (0, 1, 0));
            assert!(tiers_by_lang.is_empty(), "revert to base lifts 0 ops");
        }
        _ => unreachable!(),
    }

    // 5. Deletion of src/f0.ts
    let _ = fs::remove_dir_all(data_dir.path().join("events"));
    assert_eq!(
        run_vepo(
            repo.path(),
            data_dir.path(),
            &["run", "work", "--", "rm", "src/f0.ts"],
            &[],
            None,
        )
        .0,
        0
    );
    let saves5: Vec<Event> = read_all_events(data_dir.path())
        .into_iter()
        .filter(|e| matches!(e.kind, EventKind::Save { .. }))
        .collect();
    assert_eq!(saves5.len(), 1);
    match &saves5[0].kind {
        EventKind::Save {
            files_added,
            files_modified,
            files_deleted,
            ..
        } => {
            assert_eq!((*files_added, *files_modified, *files_deleted), (0, 0, 1));
        }
        _ => unreachable!(),
    }

    assert_eq!(
        run_vepo(
            repo.path(),
            data_dir.path(),
            &["lease", "end", "work"],
            &[],
            None
        )
        .0,
        0
    );
}

#[test]
fn process_exit_records_command_and_excluded_commands_do_not() {
    let repo = setup_git_repo();
    let data_dir = TempDir::new().unwrap();

    // Excluded commands: --version, --help, help-all
    assert_eq!(
        run_vepo(repo.path(), data_dir.path(), &["--version"], &[], None).0,
        0
    );
    assert_eq!(
        run_vepo(repo.path(), data_dir.path(), &["--help"], &[], None).0,
        0
    );
    assert_eq!(
        run_vepo(repo.path(), data_dir.path(), &["help-all"], &[], None).0,
        0
    );
    assert!(
        read_all_events(data_dir.path()).is_empty(),
        "--version, --help, help-all must not record events"
    );

    assert_eq!(
        run_vepo(repo.path(), data_dir.path(), &["init"], &[], None).0,
        0
    );
    assert_eq!(
        run_vepo(repo.path(), data_dir.path(), &["new", "d"], &[], None).0,
        0
    );
    let _ = fs::remove_dir_all(data_dir.path().join("events"));

    // Command ending through process::exit (non-zero child exit)
    let (rc, _, _) = run_vepo(
        repo.path(),
        data_dir.path(),
        &["run", "d", "--", "false"],
        &[],
        None,
    );
    assert_ne!(rc, 0);
    let events = read_all_events(data_dir.path());
    let cmds: Vec<&Event> = events
        .iter()
        .filter(|e| matches!(e.kind, EventKind::Command { .. }))
        .collect();
    assert_eq!(
        cmds.len(),
        1,
        "process::exit path must still record command event"
    );
    match &cmds[0].kind {
        EventKind::Command { outcome, .. } => {
            assert_eq!(*outcome, Outcome::CommandFailed);
        }
        _ => unreachable!(),
    }
}

#[test]
fn default_data_dir_untouched_by_test_helpers() {
    let fake_home = TempDir::new().unwrap();
    let repo = setup_git_repo();
    let isolated = common::ensure_isolated_data_dir();

    let st = Command::new(vepo_bin())
        .current_dir(repo.path())
        .env("HOME", fake_home.path())
        .env("VEPO_DATA_DIR", isolated)
        .args(["init"])
        .status()
        .unwrap();
    assert!(st.success());

    let default_dir = fake_home.path().join(".local").join("share").join("vepo");
    assert!(
        !default_dir.exists(),
        "default data directory {} must remain untouched when test helpers run",
        default_dir.display()
    );
}

#[test]
fn private_check_and_build_report_distinct_contexts_without_command_details() {
    let repo = setup_git_repo();
    let data = TempDir::new().unwrap();
    let home = TempDir::new().unwrap();
    let marker = "private_context_marker_b818";
    let run = |args: &[&str]| {
        let (code, out, err) = run_vepo(
            repo.path(),
            data.path(),
            args,
            &[("HOME", home.path().to_str().unwrap())],
            None,
        );
        assert_eq!(code, 0, "{args:?}: {out} {err}");
        out
    };
    run(&["init"]);
    run(&["new", marker]);
    fs::write(
        repo.path().join("vepo.toml"),
        format!("check_cmd = 'echo {marker}'\n"),
    )
    .unwrap();
    run(&["check", marker]);
    run(&["run", marker, "--no-capture", "--", "echo", marker]);

    for entry in fs::read_dir(data.path().join("events")).unwrap() {
        assert!(!fs::read_to_string(entry.unwrap().path())
            .unwrap()
            .contains(marker));
    }
    let records: Vec<_> = read_all_events(data.path())
        .into_iter()
        .filter(|ev| matches!(ev.kind, EventKind::Run { .. }))
        .map(|ev| serde_json::to_value(ev).unwrap())
        .collect();
    assert_eq!(records.len(), 2);
    for (ev, context) in records.iter().zip(["private_diagnostic", "private_build"]) {
        assert_eq!(ev["context"], context);
        assert_eq!(ev["leased"], false);
        assert_eq!(ev["capture"], false);
    }

    // Unclassified rows from older and newer writers still contribute to
    // the cold aggregate. Never infer a private job from capture=false.
    let mut row = records[0].clone();
    let mut selector = row["build"]["sha"].as_str().unwrap().to_owned();
    if row["build"]["dirty"] == true {
        selector.push_str("-dirty");
    }
    row["build"] = serde_json::json!({"sha":"legacy","dirty":false});
    row.as_object_mut().unwrap().remove("context");
    row["op_id"] = "old-run".into();
    let file = data
        .path()
        .join("events")
        .join(format!("{}.jsonl", chrono::Utc::now().format("%Y-%m-%d")));
    let mut log = fs::OpenOptions::new()
        .create(true)
        .append(true)
        .open(file)
        .unwrap();
    writeln!(log, "{row}").unwrap();
    row["context"] = "future_context".into();
    row["op_id"] = "future-run".into();
    writeln!(log, "{row}").unwrap();
    drop(log);

    let stats: serde_json::Value = serde_json::from_str(&run(&["stats", "--json"])).unwrap();
    assert_eq!(stats["run_overhead"]["cold"]["samples"], 4);
    assert_eq!(stats["run_context"]["unclassified"]["samples"], 2);
    let cmp: serde_json::Value =
        serde_json::from_str(&run(&["stats", "--compare", &selector, "legacy", "--json"])).unwrap();
    for name in ["private_diagnostic", "private_build"] {
        assert_eq!(stats["run_context"][name]["samples"], 1);
        let op = &cmp["operations"][format!("run_context:{name}")];
        assert_eq!(op["a"]["samples"], 1);
        assert_eq!(op["b"]["samples"], 0);
    }
    assert_eq!(
        cmp["operations"]["run_context:unclassified"]["b"]["samples"],
        2
    );
}

#[test]
fn vepo_stats_writes_nothing_and_reports_summary_json_and_compare() {
    let repo = setup_git_repo();
    let empty_data = TempDir::new().unwrap();

    // 1. `vepo stats` on a non-existent events dir succeeds and creates nothing
    let (rc0, out0, _) = run_vepo(repo.path(), empty_data.path(), &["stats"], &[], None);
    assert_eq!(rc0, 0);
    assert!(out0.contains("Commands: 0"));
    assert!(
        !empty_data.path().join("events").exists(),
        "vepo stats must write nothing"
    );

    // 2. Write synthetic events spanning two builds (20 samples for build A, 10 for build B)
    let data_dir = TempDir::new().unwrap();
    let ev_dir = data_dir.path().join("events");
    fs::create_dir_all(&ev_dir).unwrap();
    let today = chrono::Utc::now().format("%Y-%m-%d").to_string();
    let ev_file = ev_dir.join(format!("{today}.jsonl"));
    let mut lines = String::new();
    let now = chrono::Utc::now();

    for i in 1..=20u64 {
        let cmd_ev = Event {
            schema: 1,
            time: now,
            build: vepo_core::events::EventBuild {
                sha: "aaaaaaa".into(),
                dirty: false,
            },
            repo_id: Some("r1".into()),
            op_id: format!("a-cmd-{i}"),
            parent_op_id: None,
            kind: EventKind::Command {
                command: vepo_core::events::CommandKind::Read,
                slot_operation: None,
                outcome: if i == 20 {
                    Outcome::NotFound
                } else {
                    Outcome::Ok
                },
                duration_us: i * 100,
            },
        };
        lines.push_str(&serde_json::to_string(&cmd_ev).unwrap());
        lines.push('\n');

        let run_ev = Event {
            schema: 1,
            time: now,
            build: vepo_core::events::EventBuild {
                sha: "aaaaaaa".into(),
                dirty: false,
            },
            repo_id: Some("r1".into()),
            op_id: format!("a-run-{i}"),
            parent_op_id: None,
            kind: EventKind::Run {
                total_us: 10_000 + i * 100,
                exec_us: 10_000,
                mount_us: 500,
                warmth: vepo_core::events::RunWarmth::Warm,
                context: vepo_core::events::RunContext::Projected,
                leased: true,
                capture: true,
                exit_class: vepo_core::events::ExitClass::Zero,
            },
        };
        lines.push_str(&serde_json::to_string(&run_ev).unwrap());
        lines.push('\n');
    }
    for i in 1..=10u64 {
        let cmd_ev = Event {
            schema: 1,
            time: now,
            build: vepo_core::events::EventBuild {
                sha: "bbbbbbb".into(),
                dirty: true,
            },
            repo_id: Some("r1".into()),
            op_id: format!("b-cmd-{i}"),
            parent_op_id: None,
            kind: EventKind::Command {
                command: vepo_core::events::CommandKind::Read,
                slot_operation: None,
                outcome: Outcome::Ok,
                duration_us: i * 200,
            },
        };
        lines.push_str(&serde_json::to_string(&cmd_ev).unwrap());
        lines.push('\n');
    }
    // Add one large save with TypeScript tiers
    let mut tiers = std::collections::BTreeMap::new();
    tiers.insert(
        Language::TypeScript,
        vepo_core::events::TierCounts {
            declaration: 3,
            line: 1,
            blob: 0,
        },
    );
    let save_ev = Event {
        schema: 1,
        time: now,
        build: vepo_core::events::EventBuild {
            sha: "aaaaaaa".into(),
            dirty: false,
        },
        repo_id: Some("r1".into()),
        op_id: "a-save-1".into(),
        parent_op_id: None,
        kind: EventKind::Save {
            origin: SaveOrigin::LeaseCheckpoint,
            outcome: Outcome::Ok,
            duration_us: 5000,
            files_added: 100,
            files_modified: 1,
            files_deleted: 0,
            tiers_by_lang: tiers,
            large_change: true,
            large_delete: false,
        },
    };
    lines.push_str(&serde_json::to_string(&save_ev).unwrap());
    lines.push('\n');
    fs::write(&ev_file, &lines).unwrap();
    let before_bytes = fs::read(&ev_file).unwrap();

    // 3. Human output
    let (rc_h, out_h, _) = run_vepo(repo.path(), data_dir.path(), &["stats"], &[], None);
    assert_eq!(rc_h, 0);
    assert!(out_h.contains("Commands: 30"));
    assert!(out_h.contains("aaaaaaa (clean)"));
    assert!(out_h.contains("bbbbbbb (dirty)"));
    assert!(out_h.contains("n/a (0 samples)")); // cold & warm have 0 samples
    assert!(out_h.contains("typescript"));
    assert!(out_h.contains("75.0%"));
    assert!(out_h.contains("not_found"));
    assert!(out_h.contains("large: 1"));

    // 4. JSON output
    let (rc_j, out_j, _) = run_vepo(
        repo.path(),
        data_dir.path(),
        &["stats", "--json"],
        &[],
        None,
    );
    assert_eq!(rc_j, 0);
    let v: serde_json::Value = serde_json::from_str(out_j.trim()).unwrap();
    assert_eq!(v["schema"], 1);
    assert_eq!(v["commands_total"], 30);
    assert_eq!(v["run_overhead"]["leased"]["p50_us"], 1000);
    assert_eq!(v["run_overhead"]["leased"]["p95_us"], 1900);
    assert_eq!(v["run_context"]["leased"]["p95_us"], 1900);
    assert!(v["run_overhead"]["cold"]["p50_us"].is_null());
    assert_eq!(v["saves"]["large_saves"], 1);

    // 5. Compare output: clean selector excludes dirty build B; `-dirty` selects it,
    //    and `run_overhead:leased` is included in compare rows.
    let (rc_c, out_c, _) = run_vepo(
        repo.path(),
        data_dir.path(),
        &["stats", "--compare", "aaaaaaa", "bbbbbbb-dirty"],
        &[],
        None,
    );
    assert_eq!(rc_c, 0);
    assert!(out_c.contains("cmd:read"));
    assert!(out_c.contains("run_overhead:leased"));
    assert!(out_c.contains("n/a (10 samples)"));

    let (rc_cj, out_cj, _) = run_vepo(
        repo.path(),
        data_dir.path(),
        &["stats", "--compare", "aaaaaaa", "bbbbbbb-dirty", "--json"],
        &[],
        None,
    );
    assert_eq!(rc_cj, 0);
    let cj: serde_json::Value = serde_json::from_str(out_cj.trim()).unwrap();
    assert_eq!(cj["schema"], 1);
    assert_eq!(cj["operations"]["cmd:read"]["a"]["p50_us"], 1000);
    assert_eq!(cj["operations"]["cmd:read"]["a"]["p95_us"], 1900);
    assert_eq!(cj["operations"]["run_overhead:leased"]["a"]["p50_us"], 1000);
    assert_eq!(cj["operations"]["run_context:leased"]["a"]["p50_us"], 1000);
    assert!(cj["operations"]["cmd:read"]["b"]["p50_us"].is_null());
    assert_eq!(cj["operations"]["cmd:read"]["b"]["samples"], 10);

    // Clean selector `bbbbbbb` must NOT match dirty build `bbbbbbb`
    let (rc_clean_only, out_clean_only, _) = run_vepo(
        repo.path(),
        data_dir.path(),
        &["stats", "--compare", "aaaaaaa", "bbbbbbb", "--json"],
        &[],
        None,
    );
    assert_eq!(rc_clean_only, 0);
    let co: serde_json::Value = serde_json::from_str(out_clean_only.trim()).unwrap();
    assert_eq!(co["operations"]["cmd:read"]["b"]["samples"], 0);

    // Huge `--since` must return an error cleanly, never panic
    let (rc_huge, _, _) = run_vepo(
        repo.path(),
        data_dir.path(),
        &["stats", "--since", "1000000000d"],
        &[],
        None,
    );
    assert_ne!(rc_huge, 0);

    // Verify `vepo stats` wrote nothing to the events file
    assert_eq!(fs::read(&ev_file).unwrap(), before_bytes);
}

#[test]
fn named_mcp_read_attributes_its_checkpoint_to_the_tool_operation() {
    let repo = setup_git_repo();
    let data = TempDir::new().unwrap();
    let (rc, stdout, stderr) = run_vepo(
        repo.path(),
        data.path(),
        &["slot", "create", "read-capture", "--json"],
        &[("VEPO_LEASE_AUTOSAVE_SECS", "0")],
        None,
    );
    assert_eq!(rc, 0, "{stderr}");
    let created: serde_json::Value = serde_json::from_str(&stdout).unwrap();
    let slot = Path::new(created["path"].as_str().unwrap());
    let previous = created["delta_id"].as_str().unwrap();
    fs::write(slot.join("read-fixture.txt"), "pending\n").unwrap();

    let read = |target: &str| {
        let request = serde_json::json!({
            "jsonrpc": "2.0", "id": 1, "method": "tools/call",
            "params": {
                "name": "vepo_read",
                "arguments": {"delta": target, "path": "read-fixture.txt"}
            }
        });
        let (rc, stdout, stderr) = run_vepo(
            repo.path(),
            data.path(),
            &["mcp"],
            &[],
            Some(&format!("{request}\n")),
        );
        assert_eq!(rc, 0, "{stderr}");
        let reply: serde_json::Value = serde_json::from_str(&stdout).unwrap();
        assert!(reply["result"]["structuredContent"].is_object(), "{reply}");
        reply["result"]["structuredContent"].clone()
    };

    assert_eq!(read(previous)["exists"], false);
    assert!(!read_all_events(data.path())
        .iter()
        .any(|e| matches!(e.kind, EventKind::Save { .. })));
    let saved = read("read-capture");
    assert_ne!(saved["delta_id"], previous);
    assert_eq!(saved["content"], "pending\n");
    let events = read_all_events(data.path());

    let (rc, _, stderr) = run_vepo(
        repo.path(),
        data.path(),
        &["slot", "remove", "read-capture"],
        &[],
        None,
    );
    assert_eq!(rc, 0, "{stderr}");
    let saves: Vec<_> = events
        .iter()
        .filter(|e| {
            matches!(
                e.kind,
                EventKind::Save {
                    origin: SaveOrigin::LeaseCheckpoint,
                    ..
                }
            )
        })
        .collect();
    assert_eq!(saves.len(), 1);
    let read_event = events
        .iter()
        .rev()
        .find(|e| matches!(e.kind, EventKind::McpTool { .. }))
        .unwrap();
    assert_eq!(
        saves[0].parent_op_id.as_deref(),
        Some(read_event.op_id.as_str())
    );
}

#[test]
fn untrusted_lease_run_id_is_sanitized_and_head_moved_records_head_moved_outcome() {
    use std::io::{BufRead, BufReader};
    use std::os::unix::net::UnixStream;

    let repo = setup_git_repo();
    let data_dir = TempDir::new().unwrap();

    // Create a second commit on another branch so we can switch HEAD inside the slot
    let git = |cwd: &Path, args: &[&str]| {
        let st = Command::new("git")
            .current_dir(cwd)
            .args(args)
            .status()
            .unwrap();
        assert!(st.success(), "git {args:?} failed");
    };
    git(repo.path(), &["checkout", "-b", "other"]);
    fs::write(repo.path().join("other.txt"), "other\n").unwrap();
    git(repo.path(), &["add", "."]);
    git(repo.path(), &["commit", "-m", "other"]);
    let other_sha = String::from_utf8(
        Command::new("git")
            .current_dir(repo.path())
            .args(["rev-parse", "HEAD"])
            .output()
            .unwrap()
            .stdout,
    )
    .unwrap()
    .trim()
    .to_string();
    git(repo.path(), &["checkout", "main"]);

    assert_eq!(
        run_vepo(repo.path(), data_dir.path(), &["init"], &[], None).0,
        0
    );
    assert_eq!(
        run_vepo(repo.path(), data_dir.path(), &["new", "guard"], &[], None).0,
        0
    );
    assert_eq!(
        run_vepo(
            repo.path(),
            data_dir.path(),
            &["lease", "start", "guard"],
            &[],
            None
        )
        .0,
        0
    );

    let slot_path = run_vepo(
        repo.path(),
        data_dir.path(),
        &["slot", "path", "guard"],
        &[],
        None,
    )
    .1
    .trim()
    .to_string();
    let sock_path = vepo_project::lease_client::lease_sock_path(repo.path(), "guard");

    // 1. Edit a file in the slot and send a raw socket checkpoint with a secret marker in `run_id`
    let _ = fs::remove_dir_all(data_dir.path().join("events"));
    fs::write(
        Path::new(&slot_path).join("src/lib.ts"),
        "export const x = 99;\n",
    )
    .unwrap();
    let bad_marker = "MARKER_secret/path/customer-acme.ts";
    {
        let mut s = UnixStream::connect(&sock_path).unwrap();
        let req = serde_json::json!({
            "op": "checkpoint",
            "capture": true,
            "run_id": bad_marker,
        });
        writeln!(s, "{req}").unwrap();
        s.flush().unwrap();
        let mut line = String::new();
        BufReader::new(s).read_line(&mut line).unwrap();
        let resp: serde_json::Value = serde_json::from_str(line.trim()).unwrap();
        assert_eq!(resp["ok"], true);
    }
    let evs = read_all_events(data_dir.path());
    let saves: Vec<&Event> = evs
        .iter()
        .filter(|e| matches!(e.kind, EventKind::Save { .. }))
        .collect();
    assert_eq!(saves.len(), 1);
    assert_eq!(
        saves[0].parent_op_id, None,
        "non-hex client run_id must be rejected"
    );
    for entry in fs::read_dir(data_dir.path().join("events")).unwrap() {
        let content = fs::read_to_string(entry.unwrap().path()).unwrap();
        assert!(
            !content.contains(bad_marker),
            "untrusted run_id leaked into event log"
        );
    }

    // 2. Move Git HEAD inside the slot to `other` commit and trigger a checkpoint -> must record `head_moved`
    let _ = fs::remove_dir_all(data_dir.path().join("events"));
    git(Path::new(&slot_path), &["checkout", "--detach", &other_sha]);
    let (rc_cp, _, _) = run_vepo(
        repo.path(),
        data_dir.path(),
        &["lease", "checkpoint", "guard"],
        &[],
        None,
    );
    assert_ne!(rc_cp, 0);
    let evs_hm = read_all_events(data_dir.path());
    let hm_saves: Vec<&Event> = evs_hm
        .iter()
        .filter(|e| matches!(e.kind, EventKind::Save { .. }))
        .collect();
    assert_eq!(hm_saves.len(), 1);
    match &hm_saves[0].kind {
        EventKind::Save { outcome, .. } => {
            assert_eq!(
                *outcome,
                Outcome::HeadMoved,
                "HEAD-moved refusal must be classified as head_moved, not lease"
            );
        }
        _ => unreachable!(),
    }

    let _ = run_vepo(
        repo.path(),
        data_dir.path(),
        &["lease", "end", "guard", "--no-capture"],
        &[],
        None,
    );
}

#[test]
fn slot_bypass_event_recorded_once_per_surface_without_paths() {
    let repo = setup_git_repo();
    let data = TempDir::new().unwrap();
    let slot = TempDir::new().unwrap();
    let slot_sub = slot.path().join("sub");
    fs::create_dir_all(&slot_sub).unwrap();
    let sock = slot.path().join("lease.sock");
    fs::write(&sock, "").unwrap();
    let (slot_s, sock_s) = (slot.path().to_str().unwrap(), sock.to_str().unwrap());
    let lease = [("VEPO_SLOT_DIR", slot_s), ("VEPO_LEASE_SOCK", sock_s)];

    let bypasses = |data: &Path| -> Vec<Event> {
        read_all_events(data)
            .into_iter()
            .filter(|e| matches!(e.kind, EventKind::SlotBypass { .. }))
            .collect()
    };

    // Outside the Slot, CLI surface: exactly one event, no path fields anywhere in the line.
    run_vepo(repo.path(), data.path(), &["status"], &lease, None);
    let evs = bypasses(data.path());
    assert_eq!(evs.len(), 1, "{evs:?}");
    assert_eq!(
        evs[0].kind,
        EventKind::SlotBypass {
            surface: SlotBypassSurface::Cli
        }
    );
    let raw: String = fs::read_dir(data.path().join("events"))
        .unwrap()
        .flatten()
        .map(|e| fs::read_to_string(e.path()).unwrap())
        .collect();
    let line = raw.lines().find(|l| l.contains("slot_bypass")).unwrap();
    assert!(!line.contains(slot_s) && !line.contains(repo.path().to_str().unwrap()));
    assert!(line.contains(r#""surface":"cli""#));

    // MCP surface.
    run_vepo(
        repo.path(),
        data.path(),
        &["mcp"],
        &lease,
        Some("{\"jsonrpc\":\"2.0\",\"id\":1,\"method\":\"initialize\",\"params\":{}}\n"),
    );
    // rg shim surface (argv[0] == rg).
    let bin_dir = TempDir::new().unwrap();
    let rg = bin_dir.path().join("rg");
    std::os::unix::fs::symlink(vepo_bin(), &rg).unwrap();
    let _ = Command::new(&rg)
        .arg("alpha")
        .current_dir(repo.path())
        .env("VEPO_DATA_DIR", data.path())
        .env_remove("VEPO_EVENTS")
        .envs(lease)
        .stdin(Stdio::null())
        .output();
    let mut surfaces: Vec<_> = bypasses(data.path())
        .into_iter()
        .map(|e| match e.kind {
            EventKind::SlotBypass { surface } => surface,
            _ => unreachable!(),
        })
        .collect();
    surfaces.sort();
    assert_eq!(
        surfaces,
        vec![
            SlotBypassSurface::Cli,
            SlotBypassSurface::RgShim,
            SlotBypassSurface::Mcp
        ]
    );

    // `vepo stats --json` surfaces the counts.
    let (_, out, _) = run_vepo(
        repo.path(),
        data.path(),
        &["stats", "--all", "--json"],
        &[],
        None,
    );
    let v: serde_json::Value = serde_json::from_str(&out).unwrap();
    assert_eq!(v["slot_bypasses"]["cli"], 1);
    assert_eq!(v["slot_bypasses"]["rg_shim"], 1);
    assert_eq!(v["slot_bypasses"]["mcp"], 1);

    // Inside the Slot: none. No lease env: none. Metrics off: none.
    let data2 = TempDir::new().unwrap();
    run_vepo(&slot_sub, data2.path(), &["status"], &lease, None);
    run_vepo(repo.path(), data2.path(), &["status"], &[], None);
    assert!(bypasses(data2.path()).is_empty());
    let data3 = TempDir::new().unwrap();
    let mut off = lease.to_vec();
    off.push(("VEPO_EVENTS", "off"));
    run_vepo(repo.path(), data3.path(), &["status"], &off, None);
    assert!(read_all_events(data3.path()).is_empty());
    assert!(!data3.path().join("events").exists());
}

fn bypass_surfaces(data: &Path) -> Vec<SlotBypassSurface> {
    read_all_events(data)
        .into_iter()
        .filter_map(|e| match e.kind {
            EventKind::SlotBypass { surface } => Some(surface),
            _ => None,
        })
        .collect()
}

#[test]
fn host_side_commands_and_host_mcp_never_record_bypass() {
    let repo = setup_git_repo();
    let data = TempDir::new().unwrap();
    let slot = TempDir::new().unwrap();
    let sock = slot.path().join("lease.sock");
    fs::write(&sock, "").unwrap();
    let (slot_s, sock_s) = (slot.path().to_str().unwrap(), sock.to_str().unwrap());
    let meta = serde_json::json!({
        "delta": "d1", "sock_path": sock_s, "slot_dir": slot_s,
        "repo_root": repo.path().canonicalize().unwrap(),
    });
    fs::write(slot.path().join(".vepo-slot-meta"), meta.to_string()).unwrap();
    let lease = [("VEPO_SLOT_DIR", slot_s), ("VEPO_LEASE_SOCK", sock_s)];
    let init = "{\"jsonrpc\":\"2.0\",\"id\":1,\"method\":\"initialize\",\"params\":{}}\n";

    for args in [
        &["slot", "ls"][..],
        &["stats", "--all"][..],
        &["gc", "--dry-run"][..],
        &["setup", "nonexistent-target"][..],
    ] {
        run_vepo(repo.path(), data.path(), args, &lease, None);
    }
    // `vepo mcp` started from the Slot's host repo (primary checkout) is a host-side server.
    run_vepo(repo.path(), data.path(), &["mcp"], &lease, Some(init));
    assert_eq!(
        bypass_surfaces(data.path()),
        vec![],
        "host-side must not count"
    );

    // Real agent work from the primary checkout still counts, once per process.
    run_vepo(
        repo.path(),
        data.path(),
        &["grep", "d1", "alpha"],
        &lease,
        None,
    );
    run_vepo(repo.path(), data.path(), &["diff", "nope"], &lease, None);
    assert_eq!(
        bypass_surfaces(data.path()),
        vec![SlotBypassSurface::Cli, SlotBypassSurface::Cli]
    );

    // An MCP server started somewhere else entirely does count.
    let elsewhere = TempDir::new().unwrap();
    let data2 = TempDir::new().unwrap();
    run_vepo(
        elsewhere.path(),
        data2.path(),
        &["--repo", repo.path().to_str().unwrap(), "mcp"],
        &lease,
        Some(init),
    );
    assert_eq!(bypass_surfaces(data2.path()), vec![SlotBypassSurface::Mcp]);
}

/// Runs the real generated Codex shim (`vepo setup codex --shim-dir`) against a fake `codex`.
/// `fake_body` is the shell the fake codex executes (cwd = the shim's cwd, the primary checkout).
fn run_codex_shim_session(fake_body: &str) -> (TempDir, Vec<SlotBypassSurface>, String) {
    let repo = setup_git_repo();
    let data = TempDir::new().unwrap();
    let home = TempDir::new().unwrap();
    let shim_dir = TempDir::new().unwrap();
    let fake_dir = TempDir::new().unwrap();
    let vepo_dir = Path::new(vepo_bin()).parent().unwrap().to_path_buf();
    let base_env = |c: &mut Command| {
        c.env("HOME", home.path())
            .env("VEPO_DATA_DIR", data.path())
            .env("VEPO_SKELETON_DIR", home.path().join(".vepo"))
            .env("XDG_CACHE_HOME", home.path().join(".cache"))
            .env_remove("VEPO_EVENTS")
            .env_remove("VEPO_LEASE_SOCK")
            .env_remove("VEPO_SLOT_DIR");
    };
    let vepo = |args: &[&str]| {
        let mut c = Command::new(vepo_bin());
        base_env(&mut c);
        let out = c.current_dir(repo.path()).args(args).output().unwrap();
        assert!(
            out.status.success(),
            "vepo {args:?}: {}",
            String::from_utf8_lossy(&out.stderr)
        );
    };
    vepo(&["init"]);
    vepo(&[
        "setup",
        "codex",
        "--shim-dir",
        shim_dir.path().to_str().unwrap(),
    ]);
    let fake = fake_dir.path().join("codex");
    fs::write(&fake, format!("#!/usr/bin/env bash\n{fake_body}\n")).unwrap();
    fs::set_permissions(&fake, fs::Permissions::from_mode(0o755)).unwrap();
    // Setup events (from the commands above, no lease env) are not what we assert on.
    let _ = fs::remove_dir_all(data.path().join("events"));

    let path = format!(
        "{}:{}:{}",
        shim_dir.path().display(),
        fake_dir.path().display(),
        std::env::var("PATH").unwrap_or_default()
    );
    let mut c = Command::new(shim_dir.path().join("codex"));
    base_env(&mut c);
    let out = c
        .current_dir(repo.path())
        .env("PATH", format!("{}:{path}", vepo_dir.display()))
        .env("VEPO_BIN", vepo_bin())
        .env("VEPO_TASK", "shim-task")
        .env("VEPO_REAL_CODEX", &fake)
        .env("VEPO_CODEX_AUTO_TRUST", "0")
        .stdin(Stdio::null())
        .output()
        .unwrap();
    let stderr = String::from_utf8_lossy(&out.stderr).to_string();
    assert!(out.status.success(), "shim failed: {stderr}");
    let surfaces = bypass_surfaces(data.path());
    drop((shim_dir, fake_dir, home));
    (data, surfaces, stderr)
}

#[test]
fn codex_shim_well_behaved_session_records_no_bypass() {
    // A session that stays in its Slot (-C <slot>), plus Codex starting `vepo mcp` from the
    // primary checkout and the shim's own `slot env` / `slot remove` calls.
    let (_data, surfaces, stderr) = run_codex_shim_session(
        r#"
echo "lease=${VEPO_SLOT_DIR:-unset}" >&2
[ -n "${VEPO_LEASE_SOCK:-}" ] || { echo "no lease env" >&2; exit 9; }
printf '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}\n' | vepo mcp >/dev/null
( cd "$VEPO_SLOT_DIR" && vepo status >/dev/null )
"#,
    );
    assert!(stderr.contains("lease="), "{stderr}");
    assert_eq!(
        surfaces,
        vec![],
        "false slot_bypass from a normal shim session"
    );
}

#[test]
fn codex_shim_misbehaving_session_records_one_bypass() {
    let (_data, surfaces, stderr) = run_codex_shim_session(
        r#"
vepo grep shim-task alpha >/dev/null || true
vepo diff shim-task >/dev/null || true
"#,
    );
    // Each misbehaving vepo process counts once.
    assert_eq!(
        surfaces,
        vec![SlotBypassSurface::Cli, SlotBypassSurface::Cli],
        "{stderr}"
    );
}
