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

#[cfg(unix)]
#[test]
fn killed_producer_cannot_publish_partial_outputs() {
    let dir = setup_repo();
    let p = dir.path();
    let path = p.join("plan.json");
    let mut plan: Value = serde_json::from_slice(&fs::read(&path).unwrap()).unwrap();
    plan["steps"][0]["command"][2] =
        Value::from("mkdir out && echo partial > out/core.out && kill -KILL $$");
    fs::write(&path, plan.to_string()).unwrap();
    for _ in 0..2 {
        let (code, out, err) = vepo(
            p,
            &["compute", "run", "cand-ok", "--plan", "plan.json", "--json"],
        );
        assert_eq!(code, 128 + libc::SIGKILL, "stdout={out} stderr={err}");
        let steps: Vec<Value> = serde_json::from_str(&out).unwrap();
        assert_eq!(steps[0]["status"], "Executed");
        assert!(steps[0]["artifact_digest"].is_null());
        assert_eq!(steps[1]["status"], "SkippedFailedDep");
        let (code, stats, err) = vepo(p, &["compute", "stats", "--json"]);
        assert_eq!(code, 0, "{err}");
        let stats: Value = serde_json::from_str(&stats).unwrap();
        assert_eq!(stats["action_count"], 0);
        assert_eq!(stats["artifact_count"], 0);
    }
}

#[test]
fn selected_inputs_and_virtual_are_mutually_exclusive() {
    let repo = setup_repo();
    for command in ["run", "batch"] {
        let (code, _, err) = vepo(
            repo.path(),
            &[
                "compute",
                command,
                "cand-ok",
                "--plan",
                "plan.json",
                "--virtual",
                "--selected-inputs",
            ],
        );
        assert_eq!(code, 2, "{command}: {err}");
        assert!(
            err.contains("--virtual") && err.contains("--selected-inputs"),
            "{err}"
        );
    }
}

#[cfg(unix)]
#[test]
fn selected_inputs_project_delta_files_and_only_upstream_artifacts() {
    use std::os::unix::fs::PermissionsExt;

    let repo = setup_repo();
    let root = repo.path();
    let run = |args: &[&str]| {
        let (code, out, err) = vepo(root, args);
        assert_eq!(code, 0, "{args:?}: {out} {err}");
        out
    };
    fs::create_dir(root.join("src")).unwrap();
    fs::write(root.join("src/base"), "base\n").unwrap();
    fs::write(root.join("src/old"), "obsolete\n").unwrap();
    fs::write(root.join("src-extra"), "prefix near miss\n").unwrap();
    let tool = root.join("src/build");
    fs::write(&tool, "#!/bin/sh\ncat src/base src/new\n").unwrap();
    fs::set_permissions(&tool, fs::Permissions::from_mode(0o755)).unwrap();
    git(root, &["add", "src", "src-extra"]);
    git(root, &["commit", "-qm", "executable fixture"]);
    run(&["new", "selected"]);
    run(&[
        "edit",
        "selected",
        "src/base",
        "--replace",
        "base",
        "--with",
        "edited",
    ]);
    run(&["rm", "selected", "src/old"]);
    fs::write(root.join("src/new"), "added\n").unwrap();
    run(&["edit", "selected", "src/new", "--file", "src/new"]);
    run(&["fork", "selected", "peer"]);
    run(&[
        "edit",
        "peer",
        "app.txt",
        "--replace",
        "app-ok",
        "--with",
        "peer",
    ]);

    // The producer must see the saved file modes and bytes. Its scratch file
    // must not be projected alongside its declared artifact in the consumer.
    fs::set_permissions(&tool, fs::Permissions::from_mode(0o644)).unwrap();
    for path in ["src/base", "src/new", "app.txt"] {
        fs::write(root.join(path), "dirty\n").unwrap();
    }
    let plan = serde_json::json!({"steps": [
        {
            "name": "build",
            "inputs": {"PathPrefixes": ["src"]},
            "command": ["sh", "-ec", "find . -print | LC_ALL=C sort; mkdir out; ./src/build > out/data; echo private > scratch"],
            "outputs": ["out"]
        },
        {
            "name": "test",
            "inputs": {"Globs": ["app*.txt"]},
            "command": ["sh", "-ec", "find . -print | LC_ALL=C sort; cat out/data app.txt; echo local > app.txt"],
            "deps": ["build"]
        }
    ]});
    fs::write(root.join("plan.json"), plan.to_string()).unwrap();
    let check = |steps: &Value, app: &str| {
        assert_eq!(
            steps[0]["stdout"], ".\n./src\n./src/base\n./src/build\n./src/new\n",
            "{steps}"
        );
        assert!(steps[0]["artifact_digest"].is_string(), "{steps}");
        assert_eq!(steps[1]["exit_code"], 0, "{steps}");
        assert_eq!(
            steps[1]["stdout"],
            format!(".\n./app.txt\n./out\n./out/data\nedited\nadded\n{app}\n")
        );
    };
    let selected = |targets: &[&str]| -> Value {
        let mut args = vec!["compute"];
        args.extend_from_slice(targets);
        args.extend(["--selected-inputs", "--plan", "plan.json", "--json"]);
        serde_json::from_str(&run(&args)).unwrap()
    };
    check(&selected(&["run", "selected"]), "app-ok");
    let batch = selected(&["batch", "selected", "peer"]);
    assert_eq!(batch["failed_count"], 0, "{batch}");
    check(&batch["reports"]["selected"], "app-ok");
    check(&batch["reports"]["peer"], "peer");
    for path in ["src/base", "src/new", "app.txt"] {
        assert_eq!(fs::read_to_string(root.join(path)).unwrap(), "dirty\n");
    }
    assert_eq!(
        fs::read_to_string(root.join("src/old")).unwrap(),
        "obsolete\n"
    );
    assert_eq!(fs::metadata(tool).unwrap().permissions().mode() & 0o111, 0);
    assert!(!root.join("out").exists());
    assert!(!root.join("scratch").exists());
}

#[cfg(unix)]
#[test]
fn selected_inputs_preserve_links_without_implicitly_selecting_targets() {
    let repo = setup_repo();
    let root = repo.path();
    std::os::unix::fs::symlink("app.txt", root.join("alias")).unwrap();
    git(root, &["add", "alias"]);
    git(root, &["commit", "-qm", "relative symlink"]);
    assert_eq!(vepo(root, &["new", "links"]).0, 0);
    fs::write(root.join("app.txt"), "dirty\n").unwrap();

    let probe = [
        "sh",
        "-ec",
        "test -L alias; readlink alias; if test -e alias; then cat alias; else echo dangling; fi",
    ];
    let plan = serde_json::json!({"steps": [
        {"name": "link", "inputs": {"PathPrefixes": ["alias"]}, "command": probe},
        {"name": "both", "inputs": {"PathPrefixes": ["alias", "app.txt"]}, "command": probe},
        {"name": "empty", "inputs": {"Globs": ["missing/*.txt"]}, "command": ["find", ".", "-print"]}
    ]});
    fs::write(root.join("plan.json"), plan.to_string()).unwrap();
    let (code, out, err) = vepo(
        root,
        &[
            "compute",
            "run",
            "links",
            "--selected-inputs",
            "--plan",
            "plan.json",
            "--json",
        ],
    );
    assert_eq!(code, 0, "{out} {err}");
    let steps: Value = serde_json::from_str(&out).unwrap();
    assert_eq!(steps[0]["stdout"], "app.txt\ndangling\n");
    assert_eq!(steps[1]["stdout"], "app.txt\napp-ok\n");
    assert_eq!(steps[2]["stdout"], ".\n");
}

#[test]
fn native_compute_run_and_batch_accept_hexadecimal_ref_names() {
    let dir = setup_repo();
    let root = dir.path();
    let store = vepo_core::VepoStore::open(root).unwrap();
    let name = "ab".repeat(32);
    let id = store.resolve("cand-ok").unwrap().id;
    store.create_ref(&name, &id).unwrap();
    for command in ["run", "batch"] {
        let (code, out, err) = vepo(
            root,
            &["compute", command, &name, "--plan", "plan.json", "--json"],
        );
        assert_eq!(code, 0, "{command}: {err}");
        let report: Value = serde_json::from_str(&out).unwrap();
        let steps = if command == "run" {
            &report
        } else {
            &report["reports"][&name]
        };
        assert_eq!(steps[0]["delta_id"], id.as_str());
        assert_eq!(steps[1]["exit_code"], 0);
    }
}

#[test]
fn batch_runs_retained_choices_without_resolving_or_moving_same_named_refs() {
    use serde_json::json;

    let dir = setup_repo();
    let p = dir.path();
    let store = vepo_core::VepoStore::open_readonly(p).unwrap();
    let parent = store.resolve("cand-ok").unwrap().id;
    let before = store.list_refs().unwrap();
    let cli = |args: &[&str]| -> Value {
        let (rc, out, err) = vepo(p, args);
        assert_eq!(rc, 0, "{args:?}: {out} {err}");
        serde_json::from_str(&out).unwrap()
    };
    // cand-fail already exists with different bytes. The other choice has no ref.
    let variants = json!([
        {"name":"cand-fail","edits":[{"path":"app.txt","replace":"app-ok","with":"red"}]},
        {"name":"blue","edits":[{"path":"app.txt","replace":"app-ok","with":"blue"}]}
    ]);
    fs::write(p.join("variants.json"), variants.to_string()).unwrap();
    let mut fork = vec!["fork", "cand-ok", "--expected-delta-id", parent.as_str()];
    fork.extend(["--variants", "variants.json", "--retain-group", "--json"]);
    let receipt = cli(&fork);
    let group = receipt["group"].as_str().unwrap();
    let shown = cli(&["variant-group", "show", group, "--json"]);
    let choices = &shown["variants"];
    assert_ne!(
        choices[0]["delta_id"],
        store.resolve("cand-fail").unwrap().id.as_str()
    );

    let gate = TempDir::new().unwrap();
    let marker = gate.path().join("started");
    let plan = json!({"steps":[{
        "name":"inspect", "inputs":{"PathPrefixes":["app.txt"]}, "cacheable":false,
        "env":{"MARKER":marker}, "command":["sh", "-ec", "touch \"$MARKER\"; cat app.txt"]
    }]});
    fs::write(p.join("plan.json"), plan.to_string()).unwrap();
    let batch = |selection: &[&str]| {
        let mut args = vec!["compute", "batch"];
        args.extend_from_slice(selection);
        args.extend(["--plan", "plan.json", "--json"]);
        vepo(p, &args)
    };
    // Validate the whole selection before starting any command. cand-ok is
    // a real ref, but it isn't a choice in this group.
    for selection in [
        &["--variant-group", group, "blue", "cand-ok"][..],
        &["--variant-group", group, "blue", "blue"],
        &["--variant-group", group],
        &["--all-choices"],
        &["--all-choices", "cand-ok"],
        &["--variant-group", group, "--all-choices", "blue"],
        &[],
    ] {
        let (rc, out, err) = batch(selection);
        assert_ne!(rc, 0, "{selection:?}: {out} {err}");
        assert!(out.is_empty(), "{out}");
        assert!(!marker.exists(), "{selection:?}");
    }

    let inspect = |selection: &[&str], expected: &[usize]| {
        let (rc, out, err) = batch(selection);
        assert_eq!(rc, 0, "{selection:?}: {out} {err}");
        fs::remove_file(&marker).expect("each valid selection must run the command");
        let report: Value = serde_json::from_str(&out).unwrap();
        assert_eq!(report["failed_count"], 0);
        let reports = &report["reports"];
        assert_eq!(reports.as_object().unwrap().len(), expected.len());
        for &i in expected {
            let (label, content) = [("cand-fail", "red\n"), ("blue", "blue\n")][i];
            let step = &reports[label][0];
            assert_eq!(step["delta_id"], choices[i]["delta_id"]);
            assert_eq!(step["stdout"], content);
        }
        assert_eq!(store.list_refs().unwrap(), before);
        report
    };
    inspect(&["--variant-group", group, "blue"], &[1]);
    inspect(&["--variant-group", group, "blue", "cand-fail"], &[1, 0]);
    let all = inspect(&["--variant-group", group, "--all-choices"], &[0, 1]);

    let mut promote = vec!["variant-group", "promote", group, "--from", "cand-ok"];
    promote.extend([
        "--expected-delta-id",
        parent.as_str(),
        "cand-fail",
        "--as",
        "selected",
        "--json",
    ]);
    let selected = cli(&promote);
    let id = &all["reports"]["cand-fail"][0]["delta_id"];
    assert_eq!(&selected["variants"][0]["delta_id"], id);
    assert_eq!(
        store.resolve("selected").unwrap().id.as_str(),
        id.as_str().unwrap()
    );
}

#[test]
fn batch_only_steps_share_results_within_one_invocation_and_leave_persistent_cache_alone() {
    let dir = setup_repo();
    let p = dir.path();
    let run = |args: &[&str]| {
        let (rc, out, err) = vepo(p, args);
        assert_eq!(rc, 0, "{args:?}: {out} {err}");
        out
    };
    run(&["fork", "cand-ok", "peer"]);
    run(&["edit", "peer", "unrelated.txt", "--file", "core.txt"]);
    let ordinary = ["compute", "run", "cand-ok", "--plan", "plan.json", "--json"];
    // Warm build and test, then add a step that has never had a persistent record.
    let warm: Vec<Value> = serde_json::from_str(&run(&ordinary)).unwrap();
    let store = vepo_project::compute::ComputeStore::open(p).unwrap();
    let test_records = || {
        store
            .lookup_by_recipe(warm[1]["recipe_digest"].as_str().unwrap(), 2)
            .unwrap()
    };
    let original = test_records();
    assert_eq!(original.len(), 1);
    let path = p.join("plan.json");
    let mut plan: Value = serde_json::from_slice(&fs::read(&path).unwrap()).unwrap();
    let mut lint = plan["steps"][1].clone();
    lint["name"] = "lint".into();
    lint["command"][2] = "cat out/core.out app.txt".into();
    plan["steps"].as_array_mut().unwrap().push(lint);
    fs::write(path, plan.to_string()).unwrap();

    for format in ["--json", "--jsonl"] {
        let out = run(&[
            "compute",
            "batch",
            "cand-ok",
            "peer",
            "--plan",
            "plan.json",
            "--jobs",
            "1",
            "--batch-only",
            "test",
            "--batch-only",
            "lint",
            format,
        ]);
        let batch: Value = if format == "--jsonl" {
            let events: Vec<Value> = out
                .lines()
                .map(|line| serde_json::from_str(line).unwrap())
                .collect();
            let (complete, steps) = events.split_last().unwrap();
            assert_eq!(complete["type"], "complete");
            assert_eq!(steps.len(), 6);
            assert_eq!(
                steps
                    .iter()
                    .filter(|e| e["report"]["status"] == "BatchHit")
                    .count(),
                2
            );
            complete["batch"].clone()
        } else {
            serde_json::from_str(&out).unwrap()
        };
        assert_eq!(batch["failed_count"], 0);
        assert_eq!(batch["executed_count"], 2);
        assert_eq!(batch["cache_hit_count"], 4);
        for name in ["build", "test", "lint"] {
            let [a, b] = ["cand-ok", "peer"].map(|label| {
                batch["reports"][label]
                    .as_array()
                    .unwrap()
                    .iter()
                    .find(|step| step["step_name"] == name)
                    .unwrap()
            });
            assert_ne!(a["delta_id"], b["delta_id"]);
            assert_eq!(a["compute_key"], b["compute_key"]);
            assert_eq!(a["stdout"], b["stdout"]);
            if name == "lint" {
                assert_eq!(a["stdout"], "core-v1\napp-ok\n");
            }
            let statuses = [a["status"].as_str().unwrap(), b["status"].as_str().unwrap()];
            if name == "build" {
                assert_eq!(statuses, ["CacheHit", "CacheHit"]);
            } else {
                assert_eq!(statuses, ["Executed", "BatchHit"], "{name}: {batch}");
            }
        }
        let stats: Value = serde_json::from_str(&run(&["compute", "stats", "--json"])).unwrap();
        assert_eq!(stats["action_count"], 2);
        assert_eq!(test_records(), original);
    }
    let normal: Vec<Value> = serde_json::from_str(&run(&ordinary)).unwrap();
    for step in normal {
        assert_eq!(
            step["status"],
            if step["step_name"] == "lint" {
                "Executed"
            } else {
                "CacheHit"
            }
        );
    }
}

fn warm_program_plan() -> Value {
    let build = r#"cat > runner-v1.sh <<'END'
#!/bin/sh
set -eu
cmp ./runner-v1.sh "$0"
if [ ! "$0" -ef ./runner-v1.sh ] && chmod u+w "$0" 2>/dev/null; then exit 73; fi
printf '%s\n' "$0" "$1"
cat app.txt
END
chmod +x runner-v1.sh"#;
    serde_json::json!({"steps":[
        {"name":"build","command":["sh","-ec",build],"inputs":{"PathPrefixes":["core.txt"]},"outputs":["runner-v1.sh"]},
        {"name":"test","command":["./runner-v1.sh","test"],"inputs":{"PathPrefixes":["app.txt"]},"deps":["build"]},
        {"name":"lint","command":["./runner-v1.sh","lint"],"inputs":{"PathPrefixes":["app.txt"]},"deps":["build"]}
    ]})
}

fn warm_program_supported() -> bool {
    cfg!(target_os = "macos")
        && Command::new("/usr/bin/sandbox-exec")
            .args(["-p", "(version 1)(allow default)", "/usr/bin/true"])
            .output()
            .is_ok_and(|out| out.status.success())
}

#[test]
fn warm_program_rejects_unsupported_hosts_and_invalid_steps_before_execution() {
    use serde_json::json;
    let dir = setup_repo();
    let root = dir.path();
    let reject = |plan: Value, name: &str, reason: &str| {
        fs::write(root.join("plan.json"), plan.to_string()).unwrap();
        let (rc, out, err) = vepo(
            root,
            &[
                "compute",
                "batch",
                "cand-ok",
                "--plan",
                "plan.json",
                "--warm-program",
                name,
                "--json",
            ],
        );
        assert_ne!(rc, 0, "{out} {err}");
        assert!(err.contains(reason), "{err}");
        let (rc, stats, err) = vepo(root, &["compute", "stats", "--json"]);
        assert_eq!(rc, 0, "{err}");
        assert_eq!(
            serde_json::from_str::<Value>(&stats).unwrap()["action_count"],
            0
        );
    };
    if !warm_program_supported() {
        reject(warm_program_plan(), "test", "Seatbelt");
        return;
    }
    reject(warm_program_plan(), "missing", "unknown warm-program step");
    reject(warm_program_plan(), "build", "exactly one dependency");
    let mut multi = warm_program_plan();
    multi["steps"][2]["deps"] = json!(["build", "test"]);
    reject(multi, "lint", "exactly one dependency");
    for program in [
        "runner-v1.sh",
        "./dir/tool",
        "./.",
        "./..",
        "./has space",
        "./café",
    ] {
        let mut plan = warm_program_plan();
        plan["steps"][1]["command"][0] = json!(program);
        reject(plan, "test", "./NAME");
    }
    let mut plan = warm_program_plan();
    plan["steps"][0]["outputs"] = json!(["runner-v1.sh/nested"]);
    reject(plan, "test", "output root");
}

#[cfg(target_os = "macos")]
#[test]
fn warm_program_uses_a_protected_stable_executable_and_separate_recipe() {
    use std::os::unix::fs::PermissionsExt;
    if !warm_program_supported() {
        return;
    }
    let dir = setup_repo();
    let root = dir.path();
    fs::write(root.join("plan.json"), warm_program_plan().to_string()).unwrap();
    let run = |label: &str, warm: bool| {
        let mut args = vec![
            "compute",
            "batch",
            label,
            "--plan",
            "plan.json",
            "--jobs",
            "1",
            "--json",
        ];
        if warm {
            args.extend(["--warm-program", "test", "--warm-program", "lint"]);
        }
        let (rc, out, err) = vepo(root, &args);
        assert_eq!(rc, 0, "{out} {err}");
        let batch: Value = serde_json::from_str(&out).unwrap();
        assert_eq!(batch["failed_count"], 0, "{batch}");
        batch["reports"][label].as_array().unwrap().clone()
    };
    let normal = run("cand-ok", false);
    let warm = run("cand-ok", true);
    let changed = run("cand-fail", true);
    let cached = run("cand-ok", true);
    let store = vepo_project::compute::ComputeStore::open(root).unwrap();
    let artifact = store
        .cas()
        .artifact_dir(normal[0]["artifact_digest"].as_str().unwrap())
        .canonicalize()
        .unwrap();
    let path = warm[1]["stdout"].as_str().unwrap().lines().next().unwrap();
    assert!(Path::new(path).is_absolute());
    assert!(Path::new(path)
        .canonicalize()
        .unwrap()
        .starts_with(artifact));
    assert_eq!(
        fs::metadata(path).unwrap().permissions().mode() & 0o777,
        0o555
    );
    assert_eq!(warm[0]["status"], "CacheHit");
    for i in 1..=2 {
        let name = warm[i]["step_name"].as_str().unwrap();
        assert_ne!(normal[i]["recipe_digest"], warm[i]["recipe_digest"]);
        assert_ne!(normal[i]["compute_key"], warm[i]["compute_key"]);
        assert_eq!(warm[i]["status"], "Executed");
        assert_eq!(warm[i]["stdout"], format!("{path}\n{name}\napp-ok\n"));
        assert_eq!(changed[i]["status"], "Executed");
        assert_eq!(changed[i]["stdout"], format!("{path}\n{name}\napp-fail\n"));
        assert_eq!(cached[i]["status"], "CacheHit");
        assert_eq!(cached[i]["stdout"], warm[i]["stdout"]);
    }
}

#[test]
fn batch_only_all_bypasses_warm_actions_and_runs_uncacheable_steps_per_candidate() {
    let dir = setup_repo();
    let p = dir.path();
    let run = |args: &[&str]| {
        let (rc, out, err) = vepo(p, args);
        assert_eq!(rc, 0, "{args:?}: {out} {err}");
        out
    };
    run(&["fork", "cand-ok", "peer"]);
    run(&["edit", "peer", "unrelated.txt", "--file", "core.txt"]);
    let path = p.join("plan.json");
    let mut plan: Value = serde_json::from_slice(&fs::read(&path).unwrap()).unwrap();
    let steps = plan["steps"].as_array_mut().unwrap();
    let mut test = steps.pop().unwrap();
    fs::write(&path, plan.to_string()).unwrap();

    // Warm just the producer. Comparing the entire record also detects a hit-count update.
    let ordinary = ["compute", "run", "cand-ok", "--plan", "plan.json", "--json"];
    let warm: Value = serde_json::from_str(&run(&ordinary)).unwrap();
    let store = vepo_project::compute::ComputeStore::open(p).unwrap();
    let records = |step: &Value| {
        store
            .lookup_by_recipe(step["recipe_digest"].as_str().unwrap(), 2)
            .unwrap()
    };
    let original = records(&warm[0]);
    assert_eq!(original.len(), 1);

    test["command"][2] = "cat out/core.out app.txt".into();
    let mut probe = test.clone();
    probe["name"] = "probe".into();
    probe["cacheable"] = false.into();
    probe["command"][2] = "cat app.txt".into();
    plan["steps"].as_array_mut().unwrap().extend([test, probe]);
    fs::write(&path, plan.to_string()).unwrap();

    let mut args = vec!["compute", "batch", "cand-ok", "peer", "--plan", "plan.json"];
    args.extend(["--jobs", "1", "--batch-only-all", "--json"]);
    let batch: Value = serde_json::from_str(&run(&args)).unwrap();
    assert_eq!(batch["failed_count"], 0, "{batch}");
    for (label, status) in [("cand-ok", "Executed"), ("peer", "BatchHit")] {
        let steps = batch["reports"][label].as_array().unwrap();
        assert_eq!(steps.len(), 3);
        let find = |name: &str| steps.iter().find(|s| s["step_name"] == name).unwrap();
        assert_eq!(find("build")["status"], status);
        assert_eq!(find("build")["compute_key"], warm[0]["compute_key"]);
        assert_eq!(find("test")["status"], status);
        assert_eq!(find("test")["stdout"], "core-v1\napp-ok\n");
        assert_eq!(find("probe")["status"], "Executed");
        assert_eq!(find("probe")["stdout"], "app-ok\n");
        assert!(records(find("test")).is_empty());
        assert!(records(find("probe")).is_empty());
    }
    assert_eq!(records(&warm[0]), original);

    args.extend(["--batch-only", "build"]);
    let (rc, out, err) = vepo(p, &args);
    assert_eq!(rc, 2, "{out} {err}");
    args.truncate(args.len() - 2);
    plan["steps"][1]["inputs"] =
        serde_json::json!({"Observed":{"always_keyed":["app.txt"],"ignored":[]}});
    fs::write(path, plan.to_string()).unwrap();
    let (rc, out, err) = vepo(p, &args);
    assert_ne!(rc, 0, "{out} {err}");
    assert!(err.contains("explicit inputs"), "{err}");
}

#[test]
fn batch_only_rejects_unknown_uncacheable_and_observed_steps() {
    let dir = setup_repo();
    let p = dir.path();
    let path = p.join("plan.json");
    let original: Value = serde_json::from_slice(&fs::read(&path).unwrap()).unwrap();
    let mut uncacheable = original.clone();
    uncacheable["steps"][1]["cacheable"] = false.into();
    let mut observed = original.clone();
    observed["steps"][1]["inputs"] =
        serde_json::json!({"Observed":{"always_keyed":["app.txt"],"ignored":[]}});
    for (name, plan) in [
        ("missing", original),
        ("test", uncacheable),
        ("test", observed),
    ] {
        fs::write(&path, plan.to_string()).unwrap();
        let (rc, out, err) = vepo(
            p,
            &[
                "compute",
                "batch",
                "cand-ok",
                "--plan",
                "plan.json",
                "--batch-only",
                name,
                "--json",
            ],
        );
        assert_ne!(rc, 0, "{out} {err}");
    }
}

#[test]
fn batch_jsonl_preserves_aliases_and_dependency_order_across_workers() {
    let dir = setup_repo();
    let p = dir.path();
    let store = vepo_core::VepoStore::open(p).unwrap();
    for (source, alias) in [("cand-ok", "ok-copy"), ("cand-fail", "fail-copy")] {
        store
            .create_ref(alias, &store.resolve(source).unwrap().id)
            .unwrap();
    }

    // Make the producer fail for one pair. The other pair must consume its actual output.
    let path = p.join("plan.json");
    let mut plan: Value = serde_json::from_slice(&fs::read(&path).unwrap()).unwrap();
    plan["steps"][0]["inputs"] = serde_json::json!({"PathPrefixes": ["app.txt"]});
    plan["steps"][0]["command"][2] =
        Value::from("grep -q ok app.txt && mkdir out && cat app.txt > out/core.out");
    plan["steps"][1]["inputs"] = serde_json::json!({"PathPrefixes": ["core.txt"]});
    plan["steps"][1]["command"][2] = Value::from("cat out/core.out");
    fs::write(path, plan.to_string()).unwrap();

    let labels = ["cand-ok", "cand-fail", "ok-copy", "fail-copy"];
    let ids = labels.map(|label| store.resolve(label).unwrap().id);
    for warm in [false, true] {
        let mut args = vec!["compute", "batch"];
        args.extend(labels);
        args.extend(["--plan", "plan.json", "--jobs", "2", "--jsonl"]);
        let (code, out, err) = vepo(p, &args);
        assert_eq!(code, 0, "stdout={out} stderr={err}");
        let events: Vec<Value> = out
            .lines()
            .map(|line| serde_json::from_str(line).unwrap())
            .collect();
        let (complete, steps) = events.split_last().unwrap();
        assert_eq!(complete["type"], "complete");
        assert_eq!(steps.len(), labels.len() * 2);
        assert!(steps.iter().all(|event| event["type"] == "step"));
        let batch = &complete["batch"];
        assert_eq!(batch["failed_count"], 4); // Two failed builds and two skips.
        let reports = &batch["reports"];
        assert_eq!(reports.as_object().unwrap().len(), labels.len());

        // Independent labels may interleave. Each label must replay the same
        // ordered reports in the final aggregate, including skipped dependents.
        for (label, id) in labels.into_iter().zip(&ids) {
            let streamed: Vec<_> = steps
                .iter()
                .filter(|event| event["label"] == label)
                .map(|event| &event["report"])
                .collect();
            assert_eq!(streamed.len(), 2, "{label}");
            assert_eq!(reports[label].as_array().unwrap().len(), 2);
            assert_eq!(streamed[0]["step_name"], "build");
            assert_eq!(streamed[1]["step_name"], "test");
            for (i, report) in streamed.iter().enumerate() {
                assert_eq!(report["delta_id"], id.as_str());
                assert_eq!(*report, &reports[label][i]);
            }
            if matches!(label, "cand-fail" | "fail-copy") {
                assert_eq!(streamed[0]["exit_code"], 1);
                assert!(streamed[0]["artifact_digest"].is_null());
                assert_eq!(streamed[1]["status"], "SkippedFailedDep");
                assert_eq!(streamed[1]["exit_code"], -1);
            } else {
                assert!(streamed[0]["artifact_digest"].is_string());
                assert_eq!(
                    streamed[0]["artifact_digest"],
                    reports["cand-ok"][0]["artifact_digest"]
                );
                assert_eq!(streamed[1]["stdout"], "app-ok\n");
                for report in streamed {
                    assert_eq!(report["exit_code"], 0);
                    if warm {
                        assert_eq!(report["status"], "CacheHit");
                    }
                }
            }
        }
        for i in 0..2 {
            let executions = ["cand-ok", "ok-copy"]
                .iter()
                .filter(|&&label| reports[label][i]["status"] == "Executed")
                .count();
            assert_eq!(executions, usize::from(!warm));
        }
    }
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

#[cfg(not(target_os = "linux"))]
#[test]
fn virtual_compute_cannot_return_a_native_cache_hit() {
    let dir = setup_repo();
    let run = ["compute", "run", "cand-ok", "--plan", "plan.json"];
    let (code, out, err) = vepo(dir.path(), &run);
    assert_eq!(code, 0, "{out} {err}");
    let mut args = run.to_vec();
    args.push("--virtual");
    let (code, out, err) = vepo(dir.path(), &args);
    assert_ne!(code, 0, "{out} {err}");
    assert!(err.to_lowercase().contains("linux"), "{err}");
}

// Explicit acceptance gate. An unavailable mount, namespace or tool is a failure.
#[cfg(target_os = "linux")]
#[test]
#[ignore = "requires Linux FUSE, bubblewrap, user namespaces and /usr/bin/python3"]
fn virtual_compute_shares_only_visible_inputs() {
    use serde_json::json;

    let dir = setup_repo();
    let p = dir.path();
    let step = |name: &str, visible: &str, body: &str| {
        let probe = r#"
from pathlib import Path
assert Path.cwd() == Path('/work')
[mount] = [line for line in Path('/proc/self/mountinfo').read_text().splitlines()
           if line.split()[4] == '/work']
assert mount.split(' - ')[1].split()[0] == 'fuse', mount
assert not Path('plan.json').exists()
assert not Path('private').exists()
Path('private').write_text('only this action')
"#;
        json!({
            "name": name,
            "command": ["/usr/bin/python3", "-IB", "-c", format!("{probe}{body}")],
            "inputs": {"PathPrefixes": [visible]},
            "env": {"VEPO_FROZEN_HOST_ID": "a".repeat(64)}
        })
    };
    let mut producer = step(
        "build",
        "core.txt",
        r#"
assert not Path('app.txt').exists()
Path('out').mkdir()
Path('out/core').write_text(Path('core.txt').read_text().split('#')[0])
"#,
    );
    producer["outputs"] = json!(["out"]);
    let mut check = step(
        "check",
        "app.txt",
        r#"
assert not Path('core.txt').exists()
assert Path('out/core').read_text() == 'core-v1\n'
print(Path('app.txt').read_text().strip())
"#,
    );
    check["deps"] = json!(["build"]);
    let mut isolation = step(
        "isolation",
        "missing",
        r#"
assert not Path('app.txt').exists()
for change in (lambda: Path('out/core').write_text('bad'),
               lambda: Path('out/new').touch(),
               lambda: Path('out').rename('renamed')):
    try:
        change()
    except PermissionError:
        continue
    raise AssertionError('mutable upstream artifact')
assert Path('out/core').read_text() == 'core-v1\n'
"#,
    );
    isolation["deps"] = json!(["build"]);
    let mut plan = json!({"steps": [producer, check, isolation]});
    let batch = |plan: &Value| {
        fs::write(p.join("plan.json"), plan.to_string()).unwrap();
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
                "--virtual",
                "--json",
            ],
        );
        assert_eq!(code, 0, "{out} {err}");
        let result: Value = serde_json::from_str(&out).unwrap();
        assert_eq!(result["failed_count"], 0, "{result}");
        result
    };

    // Distinct app inputs, identical build and isolation inputs.
    let cold = batch(&plan);
    assert_eq!(cold["executed_count"], 4, "{cold}");
    let a = &cold["reports"]["cand-ok"];
    let b = &cold["reports"]["cand-fail"];
    assert_ne!(a[0]["delta_id"], b[0]["delta_id"]);
    assert_eq!(a[0]["compute_key"], b[0]["compute_key"]);
    assert!(a[0]["artifact_digest"].is_string());
    assert_eq!(a[0]["artifact_digest"], b[0]["artifact_digest"]);
    assert_eq!(a[1]["stdout"], "app-ok\n");
    assert_eq!(b[1]["stdout"], "app-fail\n");
    assert_eq!(batch(&plan)["executed_count"], 0);
    assert!(!p.join("out").exists());
    let bases = p.join(".vepo/compute/bases");
    assert!(!bases.exists() || fs::read_dir(bases).unwrap().next().is_none());

    let edit = |file: &str, from: &str, to: &str| {
        let (code, out, err) = vepo(
            p,
            &["edit", "cand-ok", file, "--replace", from, "--with", to],
        );
        assert_eq!(code, 0, "{out} {err}");
    };
    edit("app.txt", "app-ok", "app-next");
    let changed = batch(&plan);
    assert_eq!(changed["executed_count"], 1);
    assert_eq!(changed["reports"]["cand-ok"][1]["stdout"], "app-next\n");
    edit("core.txt", "core-v1\n", "core-v1\n# comment\n");
    let cutoff = batch(&plan);
    assert_eq!(cutoff["executed_count"], 1);
    assert_eq!(cutoff["early_cutoff_count"], 2);
    let build = &cutoff["reports"]["cand-ok"][0];
    assert_ne!(build["compute_key"], a[0]["compute_key"]);
    assert_eq!(build["artifact_digest"], a[0]["artifact_digest"]);

    // The ordinary run path must agree with the batch for this exact revision.
    let run = |name: &str| {
        vepo(
            p,
            &[
                "run",
                name,
                "--virtual",
                "--no-capture",
                "--plan",
                "plan.json",
            ],
        )
    };
    let (code, out, err) = run("cand-ok");
    assert_eq!(code, 0, "{out} {err}");
    assert!(out.contains("app-next"), "{out}");
    assert!(err.contains(build["delta_id"].as_str().unwrap()), "{err}");
    assert!(err.contains("check cache_hit"), "{err}");
    edit("core.txt", "core-v1", "core-v2");
    let (code, out, err) = run("cand-ok");
    assert_ne!(code, 0, "{out} {err}");
    assert!(err.contains("AssertionError"), "{err}");
    let (code, out, err) = run("cand-fail");
    assert_eq!(code, 0, "{out} {err}");
    assert!(out.contains("app-fail"), "{out}");
    edit("core.txt", "core-v2", "core-v1");
    assert_eq!(batch(&plan)["executed_count"], 0);

    // Without an explicit immutable host binding, even identical inputs must run.
    for step in plan["steps"].as_array_mut().unwrap() {
        step["env"] = json!({});
    }
    assert_eq!(batch(&plan)["executed_count"], 6);
    assert_eq!(batch(&plan)["executed_count"], 6);

    // A virtual diagnostic must reject a mutable ref shadowing an exact ID.
    let store = vepo_core::VepoStore::open(p).unwrap();
    let id = store.resolve("cand-ok").unwrap().id;
    store
        .create_ref(id.as_str(), &store.resolve("cand-fail").unwrap().id)
        .unwrap();
    let (code, out, err) = run(id.as_str());
    assert_ne!(code, 0, "{out} {err}");
    assert!(err.contains("shadows immutable input ID"), "{err}");

    // A no-op must not seal tracked source or a prior step's artifact.
    for output in ["core.txt", "out/", "out/core"] {
        let collision = json!({"steps": [
            plan["steps"][0],
            {
                "name": "noop",
                "command": ["/bin/true"],
                "inputs": {"PathPrefixes": ["core.txt"]},
                "deps": ["build"],
                "outputs": [output]
            }
        ]});
        fs::write(p.join("plan.json"), collision.to_string()).unwrap();
        let (code, out, err) = run("cand-ok");
        assert_ne!(code, 0, "{output}: {out} {err}");
        assert!(err.contains("artifact path collides"), "{output}: {err}");
    }
}

#[cfg(target_os = "linux")]
#[test]
#[ignore = "requires Linux FUSE, bubblewrap and user namespaces"]
fn virtual_plan_interrupts_blocked_report_output() -> anyhow::Result<()> {
    use std::{
        os::fd::AsRawFd,
        process::Stdio,
        time::{Duration, Instant},
    };

    let dir = setup_repo();
    for redirect in ["", " >&2"] {
        let plan = serde_json::json!({"steps": [{
            "name": "large",
            "command": ["/bin/sh", "-c", format!("head -c 524288 /dev/zero{redirect}")]
        }]});
        fs::write(dir.path().join("plan.json"), plan.to_string())?;
        let mut child = Command::new(env!("CARGO_BIN_EXE_vepo"))
            .current_dir(dir.path())
            .env_remove("VEPO_DELTA")
            .env_remove("VEPO_TASK")
            .args([
                "run",
                "cand-ok",
                "--virtual",
                "--no-capture",
                "--plan",
                "plan.json",
            ])
            .stdout(Stdio::piped())
            .stderr(Stdio::piped())
            .spawn()?;
        // Wait for report emission and keep both pipes open without draining.
        let fd = if redirect.is_empty() {
            child.stdout.as_ref().unwrap().as_raw_fd()
        } else {
            child.stderr.as_ref().unwrap().as_raw_fd()
        };
        let mut poll = libc::pollfd {
            fd,
            events: libc::POLLIN,
            revents: 0,
        };
        // SAFETY: child owns the open descriptor and remains unreaped.
        let ready = unsafe { libc::poll(&mut poll, 1, 30_000) };
        std::thread::sleep(Duration::from_millis(100));
        assert!(
            child.try_wait()?.is_none(),
            "report exited before cancellation"
        );
        // SAFETY: this is our own child and its pid cannot be reused before wait.
        let signal = unsafe { libc::kill(child.id() as i32, libc::SIGTERM) };
        let deadline = Instant::now() + Duration::from_secs(5);
        let status = loop {
            if let Some(status) = child.try_wait()? {
                break status;
            }
            if Instant::now() >= deadline {
                child.kill()?;
                child.wait()?;
                panic!("interrupted report blocked on pipe {redirect:?}");
            }
            std::thread::sleep(Duration::from_millis(20));
        };
        assert_eq!(ready, 1);
        assert_ne!(poll.revents & libc::POLLIN, 0);
        assert_eq!(signal, 0);
        assert_eq!(status.code(), Some(1));
    }
    Ok(())
}
