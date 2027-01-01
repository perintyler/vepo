use std::fs;
use std::io::Write;
use std::path::Path;
use std::process::{Command, Stdio};
use tempfile::TempDir;

mod common;

fn vepo_bin() -> &'static str {
    let _ = common::ensure_isolated_data_dir();
    env!("CARGO_BIN_EXE_vepo")
}

fn run_cmd(
    cwd: &Path,
    bin: &str,
    args: &[&str],
    stdin_data: Option<&str>,
) -> (i32, String, String) {
    let mut cmd = Command::new(bin);
    cmd.current_dir(cwd)
        .args(args)
        .stdout(Stdio::piped())
        .stderr(Stdio::piped());
    common::clear_slot_environment(&mut cmd);
    if std::env::var_os("VEPO_CACHE_DIR").is_none() {
        let test_cache = std::env::temp_dir().join(format!("vepo-qa-cache-{}", std::process::id()));
        cmd.env("VEPO_CACHE_DIR", test_cache);
    }
    if stdin_data.is_some() {
        cmd.stdin(Stdio::piped());
    }
    let mut child = cmd.spawn().expect("spawn failed");
    if let Some(data) = stdin_data {
        child
            .stdin
            .as_mut()
            .unwrap()
            .write_all(data.as_bytes())
            .unwrap();
    }
    let out = child.wait_with_output().unwrap();
    (
        out.status.code().unwrap_or(-1),
        String::from_utf8_lossy(&out.stdout).to_string(),
        String::from_utf8_lossy(&out.stderr).to_string(),
    )
}

#[test]
fn qa_w10_w13_keep_artifacts_and_missing_workspace_node_modules() {
    let dir = TempDir::new().unwrap();
    let p = dir.path();

    run_cmd(p, "git", &["init", "-b", "main"], None);
    run_cmd(p, "git", &["config", "user.email", "qa@vepo.local"], None);
    run_cmd(p, "git", &["config", "user.name", "QA"], None);

    fs::create_dir_all(p.join("packages/sdk/src")).unwrap();
    fs::create_dir_all(p.join("node_modules/fake-lib")).unwrap();
    fs::create_dir_all(p.join("packages/sdk/node_modules")).unwrap();
    fs::write(
        p.join(".gitignore"),
        "node_modules/\n**/node_modules/\n**/dist/\n",
    )
    .unwrap();
    fs::write(
        p.join("pnpm-workspace.yaml"),
        "packages:\n  - 'packages/*'\n",
    )
    .unwrap();
    fs::write(p.join("pnpm-lock.yaml"), "lockfileVersion: '9.0'\n").unwrap();
    fs::write(
        p.join("package.json"),
        "{\"name\":\"qa-mono\",\"private\":true}\n",
    )
    .unwrap();
    fs::write(
        p.join("packages/sdk/package.json"),
        "{\"name\":\"@qa/sdk\",\"dependencies\":{\"fake-lib\":\"1.0.0\"}}\n",
    )
    .unwrap();
    fs::write(p.join("packages/sdk/src/index.txt"), "v1\n").unwrap();
    fs::write(
        p.join("node_modules/fake-lib/index.js"),
        "module.exports = 1;\n",
    )
    .unwrap();
    fs::write(
        p.join("vepo.toml"),
        "setup_cmd = \"mkdir -p packages/new-pkg/node_modules/dep && printf ok > packages/new-pkg/node_modules/dep/index.txt\"\n",
    )
    .unwrap();

    run_cmd(p, "git", &["add", "."], None);
    run_cmd(p, "git", &["commit", "-m", "C1"], None);

    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "feat"], None).0, 0);

    // 1. `--no-capture --keep-artifacts` persists `packages/sdk/dist/` while lifting 0 source files!
    let (rc_build, _, err_build) = run_cmd(
        p,
        vepo_bin(),
        &[
            "run",
            "--no-capture",
            "--keep-artifacts",
            "feat",
            "--",
            "sh",
            "-c",
            "mkdir -p packages/sdk/dist && printf built-ok > packages/sdk/dist/out.txt && printf stray > stray.txt",
        ],
        None,
    );
    assert_eq!(rc_build, 0, "keep-artifacts build failed: {err_build}");
    assert!(
        err_build.contains("lifted=0"),
        "expected lifted=0 under --no-capture --keep-artifacts: {err_build}"
    );
    // Stray source file must NOT be lifted into the Delta
    assert_ne!(
        run_cmd(p, vepo_bin(), &["read", "feat", "stray.txt"], None).0,
        0,
        "stray source write leaked under --no-capture --keep-artifacts"
    );
    // Subsequent `--no-capture` run must see cached `packages/sdk/dist/out.txt`!
    let (rc_use, out_use, err_use) = run_cmd(
        p,
        vepo_bin(),
        &[
            "run",
            "--no-capture",
            "feat",
            "--",
            "cat",
            "packages/sdk/dist/out.txt",
        ],
        None,
    );
    assert_eq!(rc_use, 0, "cached dist/ missing on next run: {err_use}");
    assert_eq!(out_use, "built-ok");

    // 2. Newly-merged workspace package missing host `node_modules` triggers `setup_cmd` automatically!
    fs::create_dir_all(p.join("packages/new-pkg")).unwrap();
    fs::write(
        p.join("packages/new-pkg/package.json"),
        "{\"name\":\"@qa/new-pkg\",\"dependencies\":{\"dep\":\"1.0.0\"}}\n",
    )
    .unwrap();
    run_cmd(p, "git", &["add", "."], None);
    run_cmd(p, "git", &["commit", "-m", "C2 add new-pkg"], None);
    let (_, c2, _) = run_cmd(p, "git", &["rev-parse", "HEAD"], None);
    assert_eq!(
        run_cmd(p, vepo_bin(), &["new", "wave2", "--base", c2.trim()], None).0,
        0
    );
    let (rc_ws, out_ws, err_ws) = run_cmd(
        p,
        vepo_bin(),
        &[
            "run",
            "--no-capture",
            "wave2",
            "--",
            "cat",
            "packages/new-pkg/node_modules/dep/index.txt",
        ],
        None,
    );
    assert_eq!(
        rc_ws, 0,
        "missing workspace node_modules setup failed: {err_ws}"
    );
    assert_eq!(out_ws, "ok");
    assert!(!p.join("packages/new-pkg/node_modules").exists());
}

#[test]
fn qa_pty_queue_varargs_export_push_and_ecosystem_cache_parity() {
    let dir = TempDir::new().unwrap();
    let p = dir.path();

    run_cmd(p, "git", &["init", "-b", "main"], None);
    run_cmd(p, "git", &["config", "user.email", "qa@vepo.local"], None);
    run_cmd(p, "git", &["config", "user.name", "QA"], None);
    fs::write(
        p.join("go.mod"),
        "module example.com/demo

go 1.22
",
    )
    .unwrap();
    fs::write(
        p.join("Makefile"),
        "all:
	@true
",
    )
    .unwrap();
    fs::write(
        p.join("build.gradle.kts"),
        "plugins {}
",
    )
    .unwrap();
    run_cmd(p, "git", &["add", "."], None);
    run_cmd(p, "git", &["commit", "-m", "initial"], None);

    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "d1"], None).0, 0);

    // 1. `--pty` allocates a real TTY even under piped capture
    let (rc_pty, out_pty, err_pty) = run_cmd(
        p,
        vepo_bin(),
        &[
            "run",
            "--no-capture",
            "--pty",
            "d1",
            "--",
            "sh",
            "-c",
            "test -t 1 && echo IS_TTY_OK",
        ],
        None,
    );
    assert_eq!(rc_pty, 0, "--pty failed: out={out_pty:?} err={err_pty:?}");
    assert!(
        out_pty.contains("IS_TTY_OK"),
        "expected TTY output: {out_pty}"
    );

    // 2. Ecosystem cache parity (GOCACHE, CCACHE_DIR, GRADLE_USER_HOME)
    let out_env = Command::new(vepo_bin())
        .current_dir(p)
        .env_remove("GOCACHE")
        .env_remove("CCACHE_DIR")
        .env_remove("GRADLE_USER_HOME")
        .args([
            "run",
            "--no-capture",
            "d1",
            "--",
            "sh",
            "-c",
            "printf \'%s|%s|%s\' \"$GOCACHE\" \"$CCACHE_DIR\" \"$GRADLE_USER_HOME\"",
        ])
        .output()
        .unwrap();
    assert!(out_env.status.success());
    let env_str = String::from_utf8_lossy(&out_env.stdout);
    assert!(env_str.contains("go-build"), "missing GOCACHE: {env_str}");
    assert!(env_str.contains("ccache"), "missing CCACHE_DIR: {env_str}");
    assert!(
        env_str.contains("gradle"),
        "missing GRADLE_USER_HOME: {env_str}"
    );

    // 3. `vepo export --push` pushes to a local bare remote
    let bare = TempDir::new().unwrap();
    run_cmd(bare.path(), "git", &["init", "--bare"], None);
    run_cmd(
        p,
        "git",
        &["remote", "add", "origin", bare.path().to_str().unwrap()],
        None,
    );
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "d1", "hello.txt", "--stdin"],
            Some(
                "hi
"
            )
        )
        .0,
        0
    );
    let (rc_push, _, err_push) = run_cmd(
        p,
        vepo_bin(),
        &[
            "export",
            "d1",
            "--branch",
            "pr/d1",
            "--push",
            "-m",
            "push test",
        ],
        None,
    );
    assert_eq!(rc_push, 0, "export --push failed: {err_push}");
    let (rc_ref, _, _) = run_cmd(bare.path(), "git", &["rev-parse", "refs/heads/pr/d1"], None);
    assert_eq!(rc_ref, 0, "pushed branch not found on bare remote");

    // 4. `vepo queue` trailing `-- <cmd>...` syntax with A+B semantic incompatibility bisection
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "qa"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "qb"], None).0, 0);
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "qa", "a.txt", "--stdin"],
            Some(
                "a
"
            )
        )
        .0,
        0
    );
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "qb", "b.txt", "--stdin"],
            Some(
                "b
"
            )
        )
        .0,
        0
    );
    let (rc_q, out_q, err_q) = run_cmd(
        p,
        vepo_bin(),
        &[
            "queue",
            "qa",
            "qb",
            "--json",
            "--",
            "sh",
            "-c",
            "! (test -f a.txt && test -f b.txt)",
        ],
        None,
    );
    assert_eq!(rc_q, 0, "queue -- failed: {err_q}");
    let qv: serde_json::Value = serde_json::from_str(&out_q).unwrap();
    assert_eq!(qv["accepted"], serde_json::json!(["qa"]));
    assert_eq!(qv["incompatible"][0]["delta"], serde_json::json!("qb"));

    // 5. P0-2 [30-§3]: default `--backend auto` with pyproject.toml + CMakeLists.txt never auto-hijacks Lima and always outputs stdout
    fs::write(p.join("pyproject.toml"), "[project]\nname = \"pydemo\"\n").unwrap();
    fs::write(
        p.join("CMakeLists.txt"),
        "cmake_minimum_required(VERSION 3.20)\n",
    )
    .unwrap();
    let (rc_auto, out_auto, err_auto) = run_cmd(
        p,
        vepo_bin(),
        &[
            "run",
            "--no-capture",
            "d1",
            "--",
            "sh",
            "-c",
            "printf AUTO_OUT_OK",
        ],
        None,
    );
    assert_eq!(rc_auto, 0, "auto backend failed: {err_auto}");
    assert_eq!(out_auto, "AUTO_OUT_OK");
    assert!(
        !p.join(".vepo/vm-stage").exists(),
        "auto backend must never stage into Lima VM"
    );
}

#[test]
fn p0_3_conflicts_survive_rebase_and_block_run_and_mcp_run() {
    let dir = TempDir::new().unwrap();
    let p = dir.path();

    run_cmd(p, "git", &["init", "-b", "main"], None);
    run_cmd(p, "git", &["config", "user.email", "qa@vepo.local"], None);
    run_cmd(p, "git", &["config", "user.name", "QA"], None);
    fs::write(p.join("s.ts"), "export function value() { return 0; }\n").unwrap();
    run_cmd(p, "git", &["add", "."], None);
    run_cmd(p, "git", &["commit", "-m", "C1"], None);

    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "a"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "b"], None).0, 0);
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "a", "s.ts", "--stdin"],
            Some("export function value() { return 1; }\n"),
        )
        .0,
        0
    );
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "b", "s.ts", "--stdin"],
            Some("export function value() { return 2; }\n"),
        )
        .0,
        0
    );
    assert_eq!(
        run_cmd(p, vepo_bin(), &["compose", "a", "b", "--as", "m"], None).0,
        0
    );

    // 1. `vepo run` on conflicted ref MUST refuse with exit 2
    let (rc_run, _, err_run) = run_cmd(
        p,
        vepo_bin(),
        &["run", "--no-capture", "m", "--", "cat", "s.ts"],
        None,
    );
    assert_eq!(
        rc_run, 2,
        "vepo run on conflicted ref must exit 2: {err_run}"
    );

    // 2. MCP `vepo_run` on conflicted ref MUST return isError: true
    let req = "{\"jsonrpc\":\"2.0\",\"id\":1,\"method\":\"tools/call\",\"params\":{\"name\":\"vepo_run\",\"arguments\":{\"delta\":\"m\",\"command\":[\"cat\",\"s.ts\"],\"capture\":false}}}\n";
    let (rc_mcp, out_mcp, _) = run_cmd(p, vepo_bin(), &["mcp"], Some(req));
    assert_eq!(rc_mcp, 0);
    let resp: serde_json::Value = serde_json::from_str(out_mcp.trim()).unwrap();
    assert_eq!(resp["result"]["isError"], serde_json::json!(true));

    // 3. `vepo rebase` MUST preserve unresolved conflicts, and `land`/`export` MUST still refuse!
    fs::write(p.join("other.txt"), "upstream\n").unwrap();
    run_cmd(p, "git", &["add", "."], None);
    run_cmd(p, "git", &["commit", "-m", "C2"], None);
    let (rc_reb, out_reb, err_reb) =
        run_cmd(p, vepo_bin(), &["rebase", "m", "--onto", "HEAD"], None);
    assert_eq!(rc_reb, 0, "rebase failed: {err_reb}");
    assert!(
        out_reb.contains("1 conflicts"),
        "rebase dropped conflicts: {out_reb}"
    );
    assert_ne!(
        run_cmd(p, vepo_bin(), &["land", "m", "-m", "nope"], None).0,
        0
    );
    assert_ne!(
        run_cmd(p, vepo_bin(), &["export", "m", "--branch", "bad"], None).0,
        0
    );
}

#[cfg(target_os = "macos")]
#[test]
fn p0_4_seatbelt_blocks_linked_worktree_git_common_dir_and_env_bypass() {
    let dir = TempDir::new().unwrap();
    let main_repo = dir.path().join("main");
    let wt_repo = dir.path().join("wt");
    fs::create_dir_all(&main_repo).unwrap();

    run_cmd(&main_repo, "git", &["init", "-b", "main"], None);
    run_cmd(
        &main_repo,
        "git",
        &["config", "user.email", "qa@vepo.local"],
        None,
    );
    run_cmd(&main_repo, "git", &["config", "user.name", "QA"], None);
    fs::write(main_repo.join("a.txt"), "a\n").unwrap();
    run_cmd(&main_repo, "git", &["add", "."], None);
    run_cmd(&main_repo, "git", &["commit", "-m", "init"], None);
    assert_eq!(
        run_cmd(
            &main_repo,
            "git",
            &["worktree", "add", wt_repo.to_str().unwrap(), "-b", "wtb"],
            None,
        )
        .0,
        0
    );

    assert_eq!(run_cmd(&wt_repo, vepo_bin(), &["init"], None).0, 0);
    assert_eq!(run_cmd(&wt_repo, vepo_bin(), &["new", "d"], None).0, 0);

    let out = Command::new(vepo_bin())
        .current_dir(&wt_repo)
        .env("VEPO_IN_SANDBOX", "1")
        .args([
            "run",
            "--no-capture",
            "d",
            "--",
            "sh",
            "-c",
            "echo ESCAPED > .git/hooks/vepo-probe",
        ])
        .output()
        .unwrap();
    let stderr = String::from_utf8_lossy(&out.stderr);
    if !stderr.contains("outer kernel sandbox blocked nested sandbox-exec") {
        assert!(
            !out.status.success(),
            "linked-worktree .git/hooks write must be denied!"
        );
        assert!(!main_repo.join(".git/hooks/vepo-probe").exists());
    }
}

#[test]
fn p0_5_tracked_under_build_chmod_and_nested_gitignore_roots() {
    let dir = TempDir::new().unwrap();
    let p = dir.path();

    run_cmd(p, "git", &["init", "-b", "main"], None);
    run_cmd(p, "git", &["config", "user.email", "qa@vepo.local"], None);
    run_cmd(p, "git", &["config", "user.name", "QA"], None);
    fs::create_dir_all(p.join("build")).unwrap();
    fs::create_dir_all(p.join("packages/a")).unwrap();
    fs::create_dir_all(p.join("packages/b")).unwrap();
    fs::write(p.join("build/script.sh"), "echo orig\n").unwrap();
    fs::write(p.join("run.sh"), "#!/bin/sh\necho hi\n").unwrap();
    fs::write(p.join("packages/a/.gitignore"), "*.gen.ts\n/out\n").unwrap();
    run_cmd(p, "git", &["add", "."], None);
    run_cmd(p, "git", &["commit", "-m", "init"], None);

    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "d"], None).0, 0);

    let (rc, _, err) = run_cmd(
        p,
        vepo_bin(),
        &[
            "run",
            "d",
            "--",
            "sh",
            "-c",
            "printf 'echo EDITED\\n' > build/script.sh && chmod +x run.sh && printf 'export const g=1;\\n' > packages/b/api.gen.ts && mkdir -p out && printf 'ok\\n' > out/o.txt",
        ],
        None,
    );
    assert_eq!(rc, 0, "p0_5 run failed: {err}");

    let (rc_b, out_b, _) = run_cmd(p, vepo_bin(), &["read", "d", "build/script.sh"], None);
    assert_eq!(rc_b, 0);
    assert_eq!(out_b, "echo EDITED\n");

    let (rc_g, out_g, _) = run_cmd(p, vepo_bin(), &["read", "d", "packages/b/api.gen.ts"], None);
    assert_eq!(rc_g, 0);
    assert_eq!(out_g, "export const g=1;\n");
    let (rc_o, out_o, _) = run_cmd(p, vepo_bin(), &["read", "d", "out/o.txt"], None);
    assert_eq!(rc_o, 0);
    assert_eq!(out_o, "ok\n");

    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["export", "d", "--branch", "exp-mode", "-m", "mode"],
            None
        )
        .0,
        0
    );
    let (_, ls_tree, _) = run_cmd(p, "git", &["ls-tree", "exp-mode", "run.sh"], None);
    assert!(
        ls_tree.starts_with("100755 "),
        "chmod +x lost on export: {ls_tree}"
    );
}

#[test]
fn p1_3_chained_mv_add_add_rebase_and_split_collision_guard() {
    let dir = TempDir::new().unwrap();
    let p = dir.path();

    run_cmd(p, "git", &["init", "-b", "main"], None);
    run_cmd(p, "git", &["config", "user.email", "qa@vepo.local"], None);
    run_cmd(p, "git", &["config", "user.name", "QA"], None);
    fs::write(p.join("a.txt"), "hello chained mv\n").unwrap();
    fs::write(p.join("app.py"), "def base():\n    return 0\n").unwrap();
    run_cmd(p, "git", &["add", "."], None);
    run_cmd(p, "git", &["commit", "-m", "C1"], None);

    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "m"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "keep"], None).0, 0);

    // 1. [20-N7] Chained `mv a.txt b.txt; mv b.txt c.txt` must preserve content in read & export!
    assert_eq!(
        run_cmd(p, vepo_bin(), &["mv", "m", "a.txt", "b.txt"], None).0,
        0
    );
    assert_eq!(
        run_cmd(p, vepo_bin(), &["mv", "m", "b.txt", "c.txt"], None).0,
        0
    );
    let (rc_r, out_r, err_r) = run_cmd(p, vepo_bin(), &["read", "m", "c.txt"], None);
    assert_eq!(rc_r, 0, "chained mv read failed: {err_r}");
    assert_eq!(out_r, "hello chained mv\n");
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["export", "m", "--branch", "exp-mv", "-m", "mv"],
            None
        )
        .0,
        0
    );
    let (rc_show, out_show, _) = run_cmd(p, "git", &["show", "exp-mv:c.txt"], None);
    assert_eq!(rc_show, 0);
    assert_eq!(out_show, "hello chained mv\n");

    // 2. [20-prior-split] `split --into keep` must refuse to overwrite existing ref `keep`
    assert_ne!(
        run_cmd(
            p,
            vepo_bin(),
            &[
                "split",
                "m",
                "--into",
                "keep",
                "--op",
                "c.txt::file:rename:a.txt"
            ],
            None
        )
        .0,
        0
    );

    // 3. [20-N4] Add/add on same function during rebase MUST emit a rebase conflict (not duplicate!)
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "add-d"], None).0, 0);
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "add-d", "app.py", "--stdin"],
            Some("def base():\n    return 0\n\ndef util():\n    return \"mine\"\n"),
        )
        .0,
        0
    );
    fs::write(
        p.join("app.py"),
        "def base():\n    return 0\n\ndef util():\n    return \"upstream\"\n",
    )
    .unwrap();
    run_cmd(p, "git", &["add", "."], None);
    run_cmd(p, "git", &["commit", "-m", "C2 upstream adds util"], None);
    let (rc_reb, out_reb, _) = run_cmd(p, vepo_bin(), &["rebase", "add-d", "--onto", "HEAD"], None);
    assert_eq!(rc_reb, 0);
    assert!(
        out_reb.contains("1 conflicts"),
        "add/add rebase must report conflict instead of duplicating: {out_reb}"
    );
}

#[test]
fn slot_primitive_hooks_parallel_compose_and_codex_launcher() {
    use std::path::PathBuf;

    let dir = TempDir::new().unwrap();
    let p = dir.path();

    // Fresh Git repo WITHOUT running `vepo init` — `vepo slot create` must auto-init!
    assert_eq!(run_cmd(p, "git", &["init", "-q"], None).0, 0);
    run_cmd(p, "git", &["config", "user.email", "t@t.dev"], None);
    run_cmd(p, "git", &["config", "user.name", "Test"], None);
    fs::create_dir_all(p.join("src")).unwrap();
    fs::write(
        p.join("src/utils.ts"),
        "export function base() {\n  return 0;\n}\n",
    )
    .unwrap();
    run_cmd(p, "git", &["add", "."], None);
    run_cmd(p, "git", &["commit", "-q", "-m", "init"], None);

    // 1. `vepo slot create agent-a` prints ONLY the slot directory path to stdout
    let (rc_a, out_a, err_a) = run_cmd(p, vepo_bin(), &["slot", "create", "agent-a"], None);
    assert_eq!(rc_a, 0, "slot create agent-a failed: {err_a}");
    let slot_a = PathBuf::from(out_a.trim());
    assert!(slot_a.is_dir(), "slot_a must be a directory: {out_a}");
    assert_eq!(
        out_a.lines().count(),
        1,
        "slot create stdout must be a single bare path line: {out_a:?}"
    );

    // `vepo slot path` & `vepo slot ls --json` report the active slot
    let (rc_p, out_p, _) = run_cmd(p, vepo_bin(), &["slot", "path", "agent-a"], None);
    assert_eq!(rc_p, 0);
    assert_eq!(out_p.trim(), slot_a.to_string_lossy());

    let (rc_ls, out_ls, _) = run_cmd(p, vepo_bin(), &["slot", "ls", "--json"], None);
    assert_eq!(rc_ls, 0);
    assert!(
        out_ls.contains("\"delta\": \"agent-a\""),
        "ls json: {out_ls}"
    );

    // 2. Edit inside slot_a, then run `vepo slot sync --from-hook` FROM INSIDE slot_a/src
    //    with Codex-style JSON stdin `{"cwd": "<slot_a>/src"}` (no `-C <repo>`!)
    fs::write(
        slot_a.join("src/utils.ts"),
        "export function base() {\n  return 0;\n}\n\nexport function foo() {\n  return 1;\n}\n",
    )
    .unwrap();
    let hook_payload_a = serde_json::json!({
        "cwd": slot_a.join("src").to_string_lossy(),
        "hook_event_name": "PostToolUse"
    })
    .to_string();
    let (rc_sync, _, err_sync) = run_cmd(
        &slot_a.join("src"),
        vepo_bin(),
        &["slot", "sync", "--from-hook"],
        Some(&hook_payload_a),
    );
    assert_eq!(rc_sync, 0, "slot sync --from-hook failed: {err_sync}");

    // Confirm the edit was lifted into Delta `agent-a`
    let (rc_ra, out_ra, _) = run_cmd(p, vepo_bin(), &["read", "agent-a", "src/utils.ts"], None);
    assert_eq!(rc_ra, 0);
    assert!(
        out_ra.contains("export function foo()"),
        "expected foo(): {out_ra}"
    );

    // Non-slot cwd in --from-hook must exit 0 quietly
    let (rc_noop, _, err_noop) = run_cmd(
        p,
        vepo_bin(),
        &["slot", "sync", "--from-hook"],
        Some(r#"{"cwd": "/tmp"}"#),
    );
    assert_eq!(
        rc_noop, 0,
        "non-slot hook should be a quiet no-op: {err_noop}"
    );

    // 3. Parallel slot `agent-b` adds disjoint function `bar()` in the same file
    let (rc_b, out_b, err_b) = run_cmd(p, vepo_bin(), &["slot", "create", "agent-b"], None);
    assert_eq!(rc_b, 0, "slot create agent-b failed: {err_b}");
    let slot_b = PathBuf::from(out_b.trim());
    assert!(slot_b.is_dir());
    assert_ne!(
        slot_a, slot_b,
        "parallel slots must get distinct directories"
    );

    fs::write(
        slot_b.join("src/utils.ts"),
        "export function base() {\n  return 0;\n}\n\nexport function bar() {\n  return 2;\n}\n",
    )
    .unwrap();

    // Remove slot_b via `--from-hook` using `worktree_path` (Claude Code contract)
    let hook_remove_b = serde_json::json!({
        "worktree_path": slot_b.to_string_lossy()
    })
    .to_string();
    let (rc_rmb, _, err_rmb) = run_cmd(
        &slot_b,
        vepo_bin(),
        &["slot", "remove", "--from-hook"],
        Some(&hook_remove_b),
    );
    assert_eq!(rc_rmb, 0, "slot remove --from-hook failed: {err_rmb}");

    // Remove slot_a by Delta name
    let (rc_rma, _, err_rma) = run_cmd(p, vepo_bin(), &["slot", "remove", "agent-a"], None);
    assert_eq!(rc_rma, 0, "slot remove agent-a failed: {err_rma}");

    // Compose agent-a + agent-b -> zero conflicts, both functions present!
    let (rc_comp, out_comp, err_comp) = run_cmd(
        p,
        vepo_bin(),
        &["compose", "agent-a", "agent-b", "--as", "combined"],
        None,
    );
    assert_eq!(rc_comp, 0, "compose failed: {out_comp} {err_comp}");
    assert!(
        out_comp.contains("0 conflicts"),
        "expected 0 conflicts: {out_comp}"
    );
    let (rc_rc, out_rc, _) = run_cmd(p, vepo_bin(), &["read", "combined", "src/utils.ts"], None);
    assert_eq!(rc_rc, 0);
    assert!(out_rc.contains("export function foo()") && out_rc.contains("export function bar()"));

    // 4. End-to-end test of `scripts/vepo-codex` with a stub `CODEX_BIN`
    let stub_codex = p.join("stub-codex.sh");
    fs::write(
        &stub_codex,
        r#"#!/usr/bin/env bash
set -euo pipefail
DIR=""
while [ $# -gt 0 ]; do
  if [ "$1" = "-C" ]; then DIR="$2"; shift 2; else shift; fi
done
printf 'export function codexHelper() {\n  return 42;\n}\n' > "$DIR/src/codex.ts"
"#,
    )
    .unwrap();
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        fs::set_permissions(&stub_codex, fs::Permissions::from_mode(0o755)).unwrap();
    }
    let launcher = PathBuf::from(env!("CARGO_MANIFEST_DIR"))
        .parent()
        .unwrap()
        .parent()
        .unwrap()
        .join("scripts/vepo-codex");
    let out_codex = Command::new("bash")
        .arg(&launcher)
        .args(["codex-task", "--exec", "--", "add helper"])
        .current_dir(p)
        .env("VEPO_BIN", vepo_bin())
        .env("CODEX_BIN", &stub_codex)
        .output()
        .unwrap();
    assert!(
        out_codex.status.success(),
        "vepo-codex failed:\nSTDOUT: {}\nSTDERR: {}",
        String::from_utf8_lossy(&out_codex.stdout),
        String::from_utf8_lossy(&out_codex.stderr)
    );
    let (rc_cx, out_cx, _) = run_cmd(p, vepo_bin(), &["read", "codex-task", "src/codex.ts"], None);
    assert_eq!(rc_cx, 0);
    assert!(
        out_cx.contains("codexHelper"),
        "expected codexHelper: {out_cx}"
    );

    // Ensure no active slots leaked
    let (rc_end_ls, out_end_ls, _) = run_cmd(p, vepo_bin(), &["slot", "ls", "--json"], None);
    assert_eq!(rc_end_ls, 0);
    assert_eq!(
        out_end_ls.trim(),
        "[]",
        "all slots must be released: {out_end_ls}"
    );
}

#[test]
fn wave1_merge_driver_curated_help_and_worktrunk_slot_shim() {
    use std::path::PathBuf;

    let dir = TempDir::new().unwrap();
    let p = dir.path();

    // 1. `vepo merge-driver`: clean semantic merge (exit 0) and true conflict (exit 1 + markers)
    let base = p.join("base.ts");
    let ours = p.join("ours.ts");
    let theirs = p.join("theirs.ts");
    let out_file = p.join("merged.ts");
    fs::write(&base, "export function a() {\n  return 1;\n}\n").unwrap();
    fs::write(
        &ours,
        "export function a() {\n  return 1;\n}\n\nexport function b() {\n  return 2;\n}\n",
    )
    .unwrap();
    fs::write(
        &theirs,
        "export function a() {\n  return 1;\n}\n\nexport function c() {\n  return 3;\n}\n",
    )
    .unwrap();
    let (rc_clean, _, err_clean) = run_cmd(
        p,
        vepo_bin(),
        &[
            "merge-driver",
            base.to_str().unwrap(),
            ours.to_str().unwrap(),
            theirs.to_str().unwrap(),
            "src/lib.ts",
            "--output",
            out_file.to_str().unwrap(),
        ],
        None,
    );
    assert_eq!(rc_clean, 0, "clean semantic merge must exit 0: {err_clean}");
    let merged = fs::read_to_string(&out_file).unwrap();
    assert!(
        merged.contains("export function b()") && merged.contains("export function c()"),
        "merged output missing functions: {merged}"
    );

    // True conflict on same line -> exit 1 with conflict markers
    let ours_c = p.join("ours_c.ts");
    let theirs_c = p.join("theirs_c.ts");
    fs::write(&ours_c, "export function a() {\n  return 10;\n}\n").unwrap();
    fs::write(&theirs_c, "export function a() {\n  return 20;\n}\n").unwrap();
    let (rc_conf, _, _) = run_cmd(
        p,
        vepo_bin(),
        &[
            "merge-driver",
            base.to_str().unwrap(),
            ours_c.to_str().unwrap(),
            theirs_c.to_str().unwrap(),
            "src/lib.ts",
        ],
        None,
    );
    assert_eq!(rc_conf, 1, "conflicting merge-driver must exit 1");
    let conflicted = fs::read_to_string(&ours_c).unwrap();
    assert!(
        conflicted.contains("<<<<<<<"),
        "expected conflict markers: {conflicted}"
    );

    // 2. Curated default `--help` hides power-user commands while `help-all` lists them
    let (rc_h, out_h, _) = run_cmd(p, vepo_bin(), &["--help"], None);
    assert_eq!(rc_h, 0);
    assert!(out_h.contains("slot") && out_h.contains("merge-driver") && out_h.contains("help-all"));
    assert!(
        !out_h.contains("\n  unrecord"),
        "hidden commands should not clutter default --help: {out_h}"
    );
    let (rc_ha, out_ha, _) = run_cmd(p, vepo_bin(), &["help-all"], None);
    assert_eq!(rc_ha, 0);
    assert!(out_ha.contains("unrecord") && out_ha.contains("lease"));

    // 3. `vepo-wt config shell init` emits shell wrapper
    let wt_script = PathBuf::from(env!("CARGO_MANIFEST_DIR"))
        .parent()
        .unwrap()
        .parent()
        .unwrap()
        .join("scripts/vepo-wt");
    let out_init = Command::new("bash")
        .arg(&wt_script)
        .args(["config", "shell", "init"])
        .output()
        .unwrap();
    assert!(out_init.status.success());
    let init_s = String::from_utf8_lossy(&out_init.stdout);
    assert!(init_s.contains("wt()") && init_s.contains("cd \"$dir\""));
}

#[test]
fn wave2_export_append_3way_resolve_side_and_symlinks() {
    let dir = TempDir::new().unwrap();
    let p = dir.path();

    assert_eq!(run_cmd(p, "git", &["init", "-q"], None).0, 0);
    run_cmd(p, "git", &["config", "user.email", "t@t.dev"], None);
    run_cmd(p, "git", &["config", "user.name", "Test"], None);
    fs::write(p.join("notes.txt"), "line1\nline2\nline3\nline4\nline5\n").unwrap();
    fs::write(p.join("target.txt"), "hello-symlink\n").unwrap();
    run_cmd(p, "git", &["add", "."], None);
    run_cmd(p, "git", &["commit", "-q", "-m", "init"], None);
    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);

    // 1. [20-N6] `export --append` 3-way merge on diverged branch tip:
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "d1"], None).0, 0);
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &[
                "edit",
                "d1",
                "notes.txt",
                "--replace",
                "line5",
                "--with",
                "line5-delta"
            ],
            None,
        )
        .0,
        0
    );
    assert_eq!(
        run_cmd(p, "git", &["checkout", "-q", "-b", "pr-1"], None).0,
        0
    );
    fs::write(
        p.join("notes.txt"),
        "line1-branch\nline2\nline3\nline4\nline5\n",
    )
    .unwrap();
    run_cmd(p, "git", &["add", "notes.txt"], None);
    run_cmd(p, "git", &["commit", "-q", "-m", "branch edit line1"], None);
    assert_eq!(run_cmd(p, "git", &["checkout", "-q", "-"], None).0, 0);

    let (rc_app, _, err_app) = run_cmd(
        p,
        vepo_bin(),
        &[
            "export",
            "d1",
            "--branch",
            "pr-1",
            "--append",
            "-m",
            "append delta",
        ],
        None,
    );
    assert_eq!(rc_app, 0, "disjoint 3-way --append must succeed: {err_app}");
    let (_, merged_branch, _) = run_cmd(p, "git", &["show", "pr-1:notes.txt"], None);
    assert!(
        merged_branch.contains("line1-branch") && merged_branch.contains("line5-delta"),
        "3-way --append must preserve BOTH branch and delta edits: {merged_branch}"
    );

    // Conflicting --append on same line must FAIL instead of clobbering!
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "d2"], None).0, 0);
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &[
                "edit",
                "d2",
                "notes.txt",
                "--replace",
                "line1",
                "--with",
                "line1-conflict"
            ],
            None,
        )
        .0,
        0
    );
    let (rc_conf, _, err_conf) = run_cmd(
        p,
        vepo_bin(),
        &[
            "export", "d2", "--branch", "pr-1", "--append", "-m", "conflict",
        ],
        None,
    );
    assert_ne!(
        rc_conf, 0,
        "conflicting --append must fail instead of clobbering"
    );
    assert!(
        err_conf.contains("append conflict"),
        "expected conflict msg: {err_conf}"
    );

    // 2. [20-N8] Symlink capture in `vepo run` -> materialize in next `vepo run` -> export mode `120000`
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "sym-d"], None).0, 0);
    let (rc_ln, _, err_ln) = run_cmd(
        p,
        vepo_bin(),
        &["run", "sym-d", "--", "ln", "-s", "target.txt", "link.txt"],
        None,
    );
    assert_eq!(rc_ln, 0, "ln -s in vepo run failed: {err_ln}");
    let (rc_chk, out_chk, err_chk) = run_cmd(
        p,
        vepo_bin(),
        &["run", "--no-capture", "sym-d", "--", "readlink", "link.txt"],
        None,
    );
    assert_eq!(rc_chk, 0, "readlink in next vepo run failed: {err_chk}");
    assert_eq!(out_chk.trim(), "target.txt");
    let (rc_exp, _, err_exp) = run_cmd(
        p,
        vepo_bin(),
        &[
            "export",
            "sym-d",
            "--branch",
            "sym-branch",
            "-m",
            "add symlink",
        ],
        None,
    );
    assert_eq!(rc_exp, 0, "export symlink failed: {err_exp}");
    let (_, ls_tree, _) = run_cmd(p, "git", &["ls-tree", "sym-branch", "link.txt"], None);
    assert!(
        ls_tree.starts_with("120000 "),
        "exported symlink must have Git mode 120000: {ls_tree}"
    );
}

#[test]
fn wave3_multi_base_slots_get_distinct_indices() {
    let dir = TempDir::new().unwrap();
    let p = dir.path();

    assert_eq!(run_cmd(p, "git", &["init", "-q"], None).0, 0);
    run_cmd(p, "git", &["config", "user.email", "t@t.dev"], None);
    run_cmd(p, "git", &["config", "user.name", "Test"], None);
    fs::write(p.join("a.txt"), "v1\n").unwrap();
    run_cmd(p, "git", &["add", "."], None);
    run_cmd(p, "git", &["commit", "-q", "-m", "c1"], None);
    let (_, c1, _) = run_cmd(p, "git", &["rev-parse", "HEAD"], None);
    let c1 = c1.trim().to_string();

    fs::write(p.join("a.txt"), "v2\n").unwrap();
    run_cmd(p, "git", &["add", "."], None);
    run_cmd(p, "git", &["commit", "-q", "-m", "c2"], None);

    // Pin two concurrent slots on DIFFERENT base commits (c1 vs HEAD=c2)
    let (rc1, out1, err1) = run_cmd(
        p,
        vepo_bin(),
        &["slot", "create", "on-c1", "--base", &c1, "--json"],
        None,
    );
    assert_eq!(rc1, 0, "slot create on-c1 failed: {err1}");
    let j1: serde_json::Value = serde_json::from_str(&out1).unwrap();

    let (rc2, out2, err2) = run_cmd(p, vepo_bin(), &["slot", "create", "on-c2", "--json"], None);
    assert_eq!(rc2, 0, "slot create on-c2 failed: {err2}");
    let j2: serde_json::Value = serde_json::from_str(&out2).unwrap();

    assert_ne!(
        j1["slot_index"], j2["slot_index"],
        "concurrent slots on different bases MUST receive distinct slot_index / PORT_OFFSET: j1={j1}, j2={j2}"
    );
    assert_ne!(j1["compose_project"], j2["compose_project"]);

    let _ = run_cmd(p, vepo_bin(), &["slot", "remove", "on-c1"], None);
    let _ = run_cmd(p, vepo_bin(), &["slot", "remove", "on-c2"], None);
}

#[test]
fn wave4_status_recognizes_already_landed_delta() {
    let dir = TempDir::new().unwrap();
    let p = dir.path();

    assert_eq!(run_cmd(p, "git", &["init", "-q"], None).0, 0);
    run_cmd(p, "git", &["config", "user.email", "t@t.dev"], None);
    run_cmd(p, "git", &["config", "user.name", "Test"], None);
    fs::write(
        p.join("hello.txt"),
        "v1
",
    )
    .unwrap();
    run_cmd(p, "git", &["add", "."], None);
    run_cmd(p, "git", &["commit", "-q", "-m", "init"], None);
    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);

    assert_eq!(run_cmd(p, vepo_bin(), &["new", "feat"], None).0, 0);
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "feat", "hello.txt", "--stdin"],
            Some(
                "v2
"
            )
        )
        .0,
        0
    );
    // Land WITHOUT `--delete`, leaving ref `feat` pointing at the old base commit
    assert_eq!(
        run_cmd(p, vepo_bin(), &["land", "feat", "-m", "land feat"], None).0,
        0
    );

    let (rc_s, out_s, _) = run_cmd(p, vepo_bin(), &["status"], None);
    assert_eq!(rc_s, 0);
    assert!(!out_s.contains("vepo drop"), "{out_s}");
    assert!(
        out_s.contains("[saved changes match local HEAD]"),
        "status must recognize already-landed delta: {out_s}"
    );
    let (rc_j, out_j, _) = run_cmd(p, vepo_bin(), &["status", "--json"], None);
    assert_eq!(rc_j, 0);
    let j: serde_json::Value = serde_json::from_str(&out_j).unwrap();
    assert_eq!(j["deltas"][0]["landed"], true);
    assert_eq!(j["deltas"][0]["behind_head"], false);
}

#[test]
fn export_append_iterative_same_delta_edits_same_function_without_false_conflict() {
    let dir = TempDir::new().unwrap();
    let p = dir.path();

    assert_eq!(run_cmd(p, "git", &["init", "-q"], None).0, 0);
    run_cmd(p, "git", &["config", "user.email", "t@t.dev"], None);
    run_cmd(p, "git", &["config", "user.name", "Test"], None);
    fs::write(
        p.join("fn.ts"),
        "export function calc() {
  return 1;
}
",
    )
    .unwrap();
    run_cmd(p, "git", &["add", "."], None);
    run_cmd(p, "git", &["commit", "-q", "-m", "init"], None);
    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);

    // Round 1: export Delta `feat` to `pr-self`
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "feat"], None).0, 0);
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &[
                "edit",
                "feat",
                "fn.ts",
                "--replace",
                "return 1;",
                "--with",
                "return 2;"
            ],
            None,
        )
        .0,
        0
    );
    let (rc1, _, err1) = run_cmd(
        p,
        vepo_bin(),
        &["export", "feat", "--branch", "pr-self", "-m", "round 1"],
        None,
    );
    assert_eq!(rc1, 0, "round 1 export failed: {err1}");
    let (_, c1, _) = run_cmd(p, "git", &["rev-parse", "pr-self"], None);

    // Round 2: edit the EXACT SAME LINE of the same function in `feat` and `export --append`
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &[
                "edit",
                "feat",
                "fn.ts",
                "--replace",
                "return 2;",
                "--with",
                "return 3;"
            ],
            None,
        )
        .0,
        0
    );
    let (rc2, _, err2) = run_cmd(
        p,
        vepo_bin(),
        &[
            "export",
            "feat",
            "--branch",
            "pr-self",
            "--append",
            "-m",
            "round 2 review fix",
        ],
        None,
    );
    assert_eq!(
        rc2, 0,
        "iterative same-delta --append on same function must NOT falsely conflict: {err2}"
    );
    let (_, c2_parent, _) = run_cmd(p, "git", &["rev-parse", "pr-self^"], None);
    assert_eq!(
        c2_parent.trim(),
        c1.trim(),
        "round 2 commit must be a fast-forward child of round 1"
    );
    let (_, content_r2, _) = run_cmd(p, "git", &["show", "pr-self:fn.ts"], None);
    assert!(
        content_r2.contains("return 3;"),
        "expected return 3: {content_r2}"
    );

    // Also verify `--replace` / `--with` accept values starting with `- ` (e.g. markdown bullets)
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "feat", "README.md", "--stdin"],
            Some(
                "- old bullet
"
            )
        )
        .0,
        0
    );
    let (rc_md, _, err_md) = run_cmd(
        p,
        vepo_bin(),
        &[
            "edit",
            "feat",
            "README.md",
            "--replace",
            "- old bullet",
            "--with",
            "- new bullet",
        ],
        None,
    );
    assert_eq!(
        rc_md, 0,
        "--replace starting with `- ` must parse cleanly: {err_md}"
    );
    let (_, md_out, _) = run_cmd(p, vepo_bin(), &["read", "feat", "README.md"], None);
    assert_eq!(
        md_out,
        "- new bullet
"
    );

    // Verify `vepo read --line-numbers` / `-N` with `--lines`
    let (rc_ln, out_ln, err_ln) = run_cmd(
        p,
        vepo_bin(),
        &["read", "feat", "fn.ts", "--line-numbers", "--lines", "2:3"],
        None,
    );
    assert_eq!(rc_ln, 0, "read --line-numbers failed: {err_ln}");
    assert_eq!(
        out_ln,
        "2:   return 3;
3: }
"
    );
}

#[test]
fn ux_review_subdir_name_validation_diff_null_trailers_exit127_and_slot_from_hook() {
    let dir = TempDir::new().unwrap();
    let p = dir.path();

    assert_eq!(run_cmd(p, "git", &["init", "-q"], None).0, 0);
    run_cmd(p, "git", &["config", "user.email", "t@t.dev"], None);
    run_cmd(p, "git", &["config", "user.name", "Test"], None);
    fs::create_dir_all(p.join("src/nested")).unwrap();
    fs::write(p.join("src/nested/app.py"), "def greet():\n    return 1\n").unwrap();
    run_cmd(p, "git", &["add", "."], None);
    run_cmd(p, "git", &["commit", "-q", "-m", "init"], None);

    // #4: Uninitialized error mentions `vepo init`
    let (rc_uninit, _, err_uninit) = run_cmd(p, vepo_bin(), &["status"], None);
    assert_ne!(rc_uninit, 0);
    assert!(
        err_uninit.contains("vepo init"),
        "expected hint: {err_uninit}"
    );

    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);

    // #4: Subdirectory discovery (`cd src/nested && vepo status`)
    let (rc_sub, out_sub, err_sub) = run_cmd(&p.join("src/nested"), vepo_bin(), &["status"], None);
    assert_eq!(rc_sub, 0, "subdir status failed: {err_sub}");
    assert!(
        out_sub.contains("Deltas:"),
        "subdir status output: {out_sub}"
    );

    // #9: Invalid Delta name rejected up front
    let (rc_bad, _, err_bad) = run_cmd(p, vepo_bin(), &["new", "a/b c"], None);
    assert_ne!(rc_bad, 0, "space in delta name must fail");
    assert!(err_bad.contains("invalid delta name"), "err: {err_bad}");

    // #12: New file diff header shows `--- /dev/null`
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["new", "feat-a", "--author", "codex-1"],
            None
        )
        .0,
        0
    );
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "feat-a", "NOTES.md", "--stdin"],
            Some("hello\n")
        )
        .0,
        0
    );
    let (rc_diff, out_diff, _) = run_cmd(p, vepo_bin(), &["diff", "feat-a"], None);
    assert_eq!(rc_diff, 0);
    assert!(
        out_diff.contains("--- /dev/null\n+++ b/NOTES.md"),
        "new file diff must use --- /dev/null: {out_diff}"
    );

    // #8: Missing command in `vepo run` exits 127 (not 71)
    let (rc_127, _, err_127) = run_cmd(
        p,
        vepo_bin(),
        &[
            "run",
            "--no-capture",
            "feat-a",
            "--",
            "nonexistent-vepo-cmd-xyz",
        ],
        None,
    );
    assert_eq!(
        rc_127, 127,
        "missing command must exit 127, got {rc_127}: {err_127}"
    );

    // #10: `vepo land` includes Vepo-Delta and Vepo-Agent trailers
    assert_eq!(
        run_cmd(p, vepo_bin(), &["land", "feat-a", "--delete"], None).0,
        0
    );
    let (_, log_msg, _) = run_cmd(p, "git", &["log", "-1", "--pretty=%B"], None);
    assert!(
        log_msg.contains("Vepo-Delta: feat-a") && log_msg.contains("Vepo-Agent: codex-1"),
        "expected provenance trailers: {log_msg}"
    );

    // #15: `vepo slot create --from-hook` reads Claude `WorktreeCreate` JSON without python
    let (rc_sc, out_sc, err_sc) = run_cmd(
        p,
        vepo_bin(),
        &["slot", "create", "--from-hook"],
        Some(r#"{"name": "claude-hook-slot"}"#),
    );
    assert_eq!(rc_sc, 0, "slot create --from-hook failed: {err_sc}");
    let slot_dir = std::path::PathBuf::from(out_sc.trim());
    assert!(slot_dir.is_dir());

    // #7: `git status --porcelain` inside slot has NO `.vepo-*` noise
    let (_, slot_gs, _) = run_cmd(&slot_dir, "git", &["status", "--porcelain"], None);
    assert!(
        !slot_gs.contains(".vepo-"),
        "slot git status must not show .vepo-* markers: {slot_gs}"
    );

    let (rc_sr, _, err_sr) = run_cmd(
        &slot_dir,
        vepo_bin(),
        &["slot", "remove", "--from-hook", "--drop"],
        Some(&serde_json::json!({"worktree_path": slot_dir.to_string_lossy()}).to_string()),
    );
    assert_eq!(rc_sr, 0, "slot remove --from-hook failed: {err_sr}");

    // #16: `vepo compose --fail-on-conflict` exits 2 on conflict
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "c1"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "c2"], None).0, 0);
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &[
                "edit",
                "c1",
                "src/nested/app.py",
                "--replace",
                "return 1",
                "--with",
                "return 2"
            ],
            None
        )
        .0,
        0
    );
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &[
                "edit",
                "c2",
                "src/nested/app.py",
                "--replace",
                "return 1",
                "--with",
                "return 3"
            ],
            None
        )
        .0,
        0
    );
    let (rc_fc, _, _) = run_cmd(
        p,
        vepo_bin(),
        &["compose", "c1", "c2", "--as", "c12", "--fail-on-conflict"],
        None,
    );
    assert_eq!(rc_fc, 2, "compose --fail-on-conflict must exit 2");
    // #5: Human-readable conflict output shows ref names (`c1` / `c2`) instead of raw JSON
    let (rc_conf, out_conf, _) = run_cmd(p, vepo_bin(), &["conflicts", "c12"], None);
    assert_eq!(rc_conf, 0);
    assert!(
        out_conf.contains("c1 (") && out_conf.contains("c2 (") && !out_conf.contains("{\"kind\":"),
        "conflicts should show ref names & readable preview: {out_conf}"
    );
}

#[test]
fn review_3ce2b2f_release_blockers_and_wave_b_regressions() {
    let dir = TempDir::new().unwrap();
    let p = dir.path();

    assert_eq!(run_cmd(p, "git", &["init", "-q", "-b", "main"], None).0, 0);
    run_cmd(p, "git", &["config", "user.email", "t@t.dev"], None);
    run_cmd(p, "git", &["config", "user.name", "Test"], None);
    fs::create_dir_all(p.join("build")).unwrap();
    fs::write(p.join("build/check.txt"), "orig\n").unwrap();
    fs::write(p.join("tool.sh"), "#!/bin/sh\necho hi\n").unwrap();
    fs::write(p.join("one.txt"), "one\n").unwrap();
    fs::write(p.join("two.txt"), "two\n").unwrap();
    fs::write(p.join(".gitignore"), "build/\n").unwrap();
    run_cmd(
        p,
        "git",
        &[
            "add",
            "-f",
            "build/check.txt",
            "tool.sh",
            "one.txt",
            "two.txt",
            ".gitignore",
        ],
        None,
    );
    run_cmd(p, "git", &["commit", "-q", "-m", "base"], None);
    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);

    // RB-2: Slot checkpoint captures tracked edit under `build/` AND `chmod +x`
    let (rc_s, out_s, err_s) = run_cmd(p, vepo_bin(), &["slot", "create", "slot-rb2"], None);
    assert_eq!(rc_s, 0, "slot create failed: {err_s}");
    let slot_p = std::path::PathBuf::from(out_s.trim());
    fs::write(slot_p.join("build/check.txt"), "updated\n").unwrap();
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        fs::set_permissions(slot_p.join("tool.sh"), fs::Permissions::from_mode(0o755)).unwrap();
    }
    assert_eq!(
        run_cmd(p, vepo_bin(), &["slot", "remove", "slot-rb2"], None).0,
        0
    );
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["export", "slot-rb2", "--branch", "rb2-out"],
            None
        )
        .0,
        0
    );
    let (_, bchk, _) = run_cmd(p, "git", &["show", "rb2-out:build/check.txt"], None);
    assert_eq!(
        bchk, "updated\n",
        "tracked build/ edit must survive slot remove"
    );
    let (_, mode_out, _) = run_cmd(p, "git", &["ls-tree", "rb2-out", "tool.sh"], None);
    assert!(
        mode_out.starts_with("100755 "),
        "chmod +x must survive slot remove: {mode_out}"
    );

    // RB-3: Untracked host helper must NOT leak into cold verification slot
    fs::write(p.join("untracked_helper.txt"), "secret\n").unwrap();
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "rb3-d"], None).0, 0);
    let (rc_u, _, _) = run_cmd(
        p,
        vepo_bin(),
        &[
            "verify",
            "rb3-d",
            "--",
            "test",
            "-f",
            "untracked_helper.txt",
        ],
        None,
    );
    assert_ne!(
        rc_u, 0,
        "untracked host file must not leak into verification slot"
    );
    let _ = fs::remove_file(p.join("untracked_helper.txt"));

    // Wave B: Self-rename and missing-source rename rejected
    assert_ne!(
        run_cmd(p, vepo_bin(), &["mv", "rb3-d", "one.txt", "one.txt"], None).0,
        0
    );
    assert_ne!(
        run_cmd(
            p,
            vepo_bin(),
            &["mv", "rb3-d", "missing.txt", "two.txt"],
            None
        )
        .0,
        0
    );

    // Wave B: Export onto checked-out `main` refused without --force
    let (rc_co, _, err_co) = run_cmd(
        p,
        vepo_bin(),
        &["export", "slot-rb2", "--branch", "main"],
        None,
    );
    assert_ne!(rc_co, 0, "export onto checked-out branch must be refused");
    assert!(err_co.contains("checked-out branch"), "err: {err_co}");

    // Wave B: Binary `vepo merge-driver` preserves `ours` instead of truncating to 0 bytes
    let b_base = p.join("b_base.bin");
    let b_ours = p.join("b_ours.bin");
    let b_theirs = p.join("b_theirs.bin");
    fs::write(&b_base, b"\x00base\xff").unwrap();
    fs::write(&b_ours, b"\x00ours\xff").unwrap();
    fs::write(&b_theirs, b"\x00theirs\xff").unwrap();
    let (rc_bm, _, _) = run_cmd(
        p,
        vepo_bin(),
        &[
            "merge-driver",
            b_base.to_str().unwrap(),
            b_ours.to_str().unwrap(),
            b_theirs.to_str().unwrap(),
            "blob.bin",
        ],
        None,
    );
    assert_eq!(rc_bm, 1);
    assert_eq!(
        fs::read(&b_ours).unwrap(),
        b"\x00ours\xff",
        "binary merge-driver must not truncate ours"
    );
}

#[test]
fn incremental_skeleton_roll_forward_preserves_modes_symlinks_deletes_and_clean_git() {
    let dir = TempDir::new().unwrap();
    let p = dir.path();

    assert_eq!(run_cmd(p, "git", &["init", "-q"], None).0, 0);
    run_cmd(p, "git", &["config", "user.email", "t@t.dev"], None);
    run_cmd(p, "git", &["config", "user.name", "Test"], None);
    fs::create_dir_all(p.join("src/nested")).unwrap();
    fs::write(p.join("src/app.txt"), "v1\n").unwrap();
    fs::write(p.join("src/nested/old.txt"), "remove me\n").unwrap();
    fs::write(p.join("run.sh"), "#!/bin/sh\necho v1\n").unwrap();
    run_cmd(p, "git", &["add", "."], None);
    run_cmd(p, "git", &["commit", "-q", "-m", "C1"], None);

    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "d1"], None).0, 0);

    // Warm slot at C1
    let (rc1, out1, err1) = run_cmd(
        p,
        vepo_bin(),
        &["run", "--no-capture", "d1", "--", "cat", "src/app.txt"],
        None,
    );
    assert_eq!(rc1, 0, "C1 run failed: {err1}");
    assert_eq!(out1.trim(), "v1");

    // Advance HEAD to C2: edit file, delete nested file, chmod +x run.sh, add symlink
    fs::write(p.join("src/app.txt"), "v2\n").unwrap();
    fs::remove_file(p.join("src/nested/old.txt")).unwrap();
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        fs::set_permissions(p.join("run.sh"), fs::Permissions::from_mode(0o755)).unwrap();
        std::os::unix::fs::symlink("src/app.txt", p.join("app-link")).unwrap();
    }
    run_cmd(p, "git", &["add", "-A"], None);
    run_cmd(p, "git", &["commit", "-q", "-m", "C2"], None);

    assert_eq!(run_cmd(p, vepo_bin(), &["new", "d2"], None).0, 0);

    // Run at C2 — should incrementally roll forward the existing warm slot!
    let check_script = "cat src/app.txt && test ! -e src/nested/old.txt && test -x run.sh && test -L app-link && test -z \"$(git status --porcelain)\"";
    let (rc2, out2, err2) = run_cmd(
        p,
        vepo_bin(),
        &["run", "--no-capture", "d2", "--", "sh", "-c", check_script],
        None,
    );
    assert_eq!(rc2, 0, "C2 roll-forward failed: out={out2} err={err2}");
    assert_eq!(out2.trim(), "v2");

    // Check the host first, then force nesting on unsandboxed macOS hosts.
    // Under `vepo check` the test process may already be inside Seatbelt.
    let net_args = ["run", "--no-capture", "--net-isolate", "d2", "--"];
    #[cfg(target_os = "macos")]
    {
        let sandbox = "/usr/bin/sandbox-exec";
        let outer = "(version 1)(allow default)";
        for prefix in [&[][..], &[sandbox, "-p", outer][..]] {
            // Some kernels allow stacking a trivial profile but reject the
            // actual restrictions. Probe them independently in a scratch Slot.
            let dir = TempDir::new().unwrap();
            let profile =
                vepo_project::build_macos_seatbelt_profile(p, dir.path(), &[], true).unwrap();
            let mut probe = prefix.to_vec();
            probe.extend([sandbox, "-p", profile.as_str(), "/usr/bin/true"]);
            let (status, _, reason) = run_cmd(dir.path(), probe[0], &probe[1..], None);

            let marker = dir.path().join("ran");
            let mut args = prefix.to_vec();
            args.push(vepo_bin());
            args.extend(net_args);
            args.extend([
                "/bin/sh",
                "-c",
                r#"echo ran > "$1" && echo net-ok"#,
                "probe",
                marker.to_str().unwrap(),
            ]);
            let (rc, out, err) = run_cmd(p, args[0], &args[1..], None);
            if status == 0 {
                assert_eq!(rc, 0, "--net-isolate failed under {prefix:?}: {err}");
                assert_eq!(out.trim(), "net-ok");
                assert_eq!(fs::read_to_string(marker).unwrap(), "ran\n");
            } else {
                assert_eq!(status, 71, "unexpected Seatbelt probe failure: {reason}");
                assert!(
                    reason.contains("sandbox_apply: Operation not permitted"),
                    "{reason}"
                );
                assert_eq!(rc, 1, "{err}");
                assert!(err.contains("cannot enforce --readonly or --net-isolate: outer kernel sandbox blocked nested Seatbelt"), "{err}");
                assert!(out.is_empty(), "{out}");
                assert!(!marker.try_exists().unwrap(), "command ran despite refusal");
                break;
            }
        }
    }
    #[cfg(not(target_os = "macos"))]
    {
        let mut args = net_args.to_vec();
        args.extend(["echo", "net-ok"]);
        let (rc, out, err) = run_cmd(p, vepo_bin(), &args, None);
        assert_eq!(rc, 0, "--net-isolate failed: {err}");
        assert_eq!(out.trim(), "net-ok");
    }
}

#[test]
fn setup_all_codex_shim_claude_hooks_and_git_merge_driver_roundtrip() {
    let dir = TempDir::new().unwrap();
    let p = dir.path();
    let shim_dir = TempDir::new().unwrap();

    assert_eq!(run_cmd(p, "git", &["init", "-q"], None).0, 0);
    run_cmd(p, "git", &["config", "user.email", "t@t.dev"], None);
    run_cmd(p, "git", &["config", "user.name", "Test"], None);
    fs::write(p.join("app.py"), "def base():\n    return 0\n").unwrap();
    run_cmd(p, "git", &["add", "."], None);
    run_cmd(p, "git", &["commit", "-q", "-m", "init"], None);

    // 1. `vepo setup all --shim-dir <dir>` installs Codex hooks + shim, Claude hooks, and Git merge-driver
    let shim_str = shim_dir.path().to_str().unwrap();
    let (rc1, out1, err1) = run_cmd(
        p,
        vepo_bin(),
        &["setup", "all", "--shim-dir", shim_str],
        None,
    );
    assert_eq!(rc1, 0, "vepo setup all failed: {out1} {err1}");
    assert!(
        out1.contains("vepo setup codex --global"),
        "expected --global hook trust tip in setup output: {out1}"
    );
    assert!(p.join(".codex/hooks.json").is_file());
    assert!(p.join(".claude/settings.json").is_file());
    assert!(shim_dir.path().join("codex").is_file());
    let attrs = fs::read_to_string(p.join(".git/info/attributes")).unwrap();
    assert!(attrs.contains("*.py merge=vepo"), "attrs: {attrs}");
    let (rc_cfg, out_cfg, _) = run_cmd(p, "git", &["config", "--get", "merge.vepo.driver"], None);
    assert_eq!(rc_cfg, 0);
    assert!(out_cfg.contains("vepo merge-driver"));

    // 2. Idempotent second run does not duplicate hooks
    let (rc_idem, out_idem, _) = run_cmd(
        p,
        vepo_bin(),
        &["setup", "all", "--shim-dir", shim_str],
        None,
    );
    assert_eq!(rc_idem, 0);
    assert!(out_idem.contains("already configured"), "idem: {out_idem}");

    // 3. Running the transparent `codex` shim in an initialized repo with a stub real codex
    //    edits inside a vepo slot, captures into Delta `shim-task`, and leaves host working tree untouched!
    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);
    let stub = shim_dir.path().join("real-codex");
    fs::write(
        &stub,
        "#!/usr/bin/env bash\nset -euo pipefail\n# expect -C <slot>\nSLOT=\"$2\"\nprintf 'def base():\\n    return 0\\n\\ndef from_codex():\\n    return 7\\n' > \"$SLOT/app.py\"\n",
    )
    .unwrap();
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        fs::set_permissions(&stub, fs::Permissions::from_mode(0o755)).unwrap();
    }
    let out_shim = std::process::Command::new(shim_dir.path().join("codex"))
        .current_dir(p)
        .env("VEPO_BIN", vepo_bin())
        .env("VEPO_REAL_CODEX", &stub)
        .env("VEPO_TASK", "shim-task")
        .arg("implement from_codex")
        .output()
        .unwrap();
    assert!(
        out_shim.status.success(),
        "codex shim failed: {}",
        String::from_utf8_lossy(&out_shim.stderr)
    );
    let (rc_read, out_read, _) = run_cmd(p, vepo_bin(), &["read", "shim-task", "app.py"], None);
    assert_eq!(rc_read, 0);
    assert!(out_read.contains("def from_codex():"), "read: {out_read}");
    assert!(
        !fs::read_to_string(p.join("app.py"))
            .unwrap()
            .contains("from_codex"),
        "host app.py must stay clean"
    );

    // 4. Uninstall cleanly removes shim, hooks, and merge-driver
    let (rc_un, _, err_un) = run_cmd(
        p,
        vepo_bin(),
        &["setup", "all", "--shim-dir", shim_str, "--uninstall"],
        None,
    );
    assert_eq!(rc_un, 0, "uninstall failed: {err_un}");
    assert!(!shim_dir.path().join("codex").exists());
    let attrs_after = fs::read_to_string(p.join(".git/info/attributes")).unwrap();
    assert!(!attrs_after.contains("merge=vepo"));
}

#[test]
fn hydrate_cold_worktree_and_setup_gui_ide_targets() {
    let dir = TempDir::new().unwrap();
    let main_repo = dir.path().join("main-repo");
    let wt_dir = dir.path().join("cold-wt");
    let fake_home = dir.path().join("home");
    fs::create_dir_all(&main_repo).unwrap();
    fs::create_dir_all(&fake_home).unwrap();

    assert_eq!(run_cmd(&main_repo, "git", &["init", "-q"], None).0, 0);
    run_cmd(
        &main_repo,
        "git",
        &["config", "user.email", "t@t.dev"],
        None,
    );
    run_cmd(&main_repo, "git", &["config", "user.name", "Test"], None);
    fs::write(
        main_repo.join(".gitignore"),
        "node_modules/\n**/dist/\nlocal.ini\n",
    )
    .unwrap();
    fs::write(
        main_repo.join("vepo.toml"),
        "sync_files = [\"local.ini\"]\n",
    )
    .unwrap();
    fs::write(main_repo.join("index.ts"), "export const x = 1;\n").unwrap();
    run_cmd(&main_repo, "git", &["add", "."], None);
    run_cmd(&main_repo, "git", &["commit", "-q", "-m", "init"], None);

    // Warm host deps + dist + sync_file
    fs::create_dir_all(main_repo.join("node_modules/pkg")).unwrap();
    fs::write(
        main_repo.join("node_modules/pkg/index.js"),
        "module.exports=1;\n",
    )
    .unwrap();
    fs::create_dir_all(main_repo.join("sdk/dist")).unwrap();
    fs::write(main_repo.join("sdk/dist/out.js"), "compiled-sdk\n").unwrap();
    fs::write(main_repo.join("local.ini"), "secret=42\n").unwrap();

    // Create a cold linked Git worktree (no node_modules, no sdk/dist, no local.ini)
    assert_eq!(
        run_cmd(
            &main_repo,
            "git",
            &[
                "worktree",
                "add",
                "-q",
                "-b",
                "feat-wt",
                wt_dir.to_str().unwrap()
            ],
            None
        )
        .0,
        0
    );
    assert!(!wt_dir.join("node_modules").exists());
    assert!(!wt_dir.join("sdk/dist/out.js").exists());
    assert!(!wt_dir.join("local.ini").exists());

    // `vepo hydrate` auto-detects main_repo from --git-common-dir and hydrates all 3!
    let (rc_h, out_h, err_h) = run_cmd(&wt_dir, vepo_bin(), &["hydrate"], None);
    assert_eq!(rc_h, 0, "vepo hydrate failed: {out_h} {err_h}");
    assert!(wt_dir.join("node_modules/pkg/index.js").exists());
    assert_eq!(
        fs::read_to_string(wt_dir.join("sdk/dist/out.js")).unwrap(),
        "compiled-sdk\n"
    );
    assert_eq!(
        fs::read_to_string(wt_dir.join("local.ini")).unwrap(),
        "secret=42\n"
    );

    // Test all GUI/IDE setup targets with isolated HOME
    for target in [
        "codex-app",
        "t3code",
        "cursor",
        "windsurf",
        "zed",
        "vscode",
        "opencode",
        "gemini",
    ] {
        let out = std::process::Command::new(vepo_bin())
            .current_dir(&main_repo)
            .env("HOME", &fake_home)
            .args(["setup", target])
            .output()
            .unwrap();
        assert!(
            out.status.success(),
            "vepo setup {target} failed: {}",
            String::from_utf8_lossy(&out.stderr)
        );
    }

    assert!(main_repo
        .join(".codex/environments/environment.toml")
        .is_file());
    assert!(fake_home.join(".codex/config.toml").is_file());
    assert!(main_repo.join("t3.json").is_file());
    assert!(main_repo.join(".cursor/worktrees.json").is_file());
    assert!(main_repo.join(".cursor/mcp.json").is_file());
    assert!(main_repo.join(".windsurf/hooks.json").is_file());
    assert!(fake_home
        .join(".codeium/windsurf/mcp_config.json")
        .is_file());
    assert!(fake_home.join(".config/zed/settings.json").is_file());
    assert!(main_repo.join(".zed/tasks.json").is_file());
    assert!(main_repo.join(".vscode/mcp.json").is_file());
    assert!(main_repo.join(".git/hooks/post-checkout").is_file());
    assert!(main_repo.join("opencode.json").is_file());
    assert!(main_repo.join(".gemini/settings.json").is_file());

    // Verify uninstall works cleanly for all targets
    for target in [
        "codex-app",
        "t3code",
        "cursor",
        "windsurf",
        "zed",
        "vscode",
        "opencode",
        "gemini",
    ] {
        let out = std::process::Command::new(vepo_bin())
            .current_dir(&main_repo)
            .env("HOME", &fake_home)
            .args(["setup", target, "--uninstall"])
            .output()
            .unwrap();
        assert!(
            out.status.success(),
            "vepo setup {target} --uninstall failed: {}",
            String::from_utf8_lossy(&out.stderr)
        );
    }
}

#[test]
fn review_07_all_five_findings_regressions() {
    let dir = TempDir::new().unwrap();
    let p = dir.path();

    assert_eq!(run_cmd(p, "git", &["init", "-b", "main", "-q"], None).0, 0);
    run_cmd(p, "git", &["config", "user.email", "r07@vepo.local"], None);
    run_cmd(p, "git", &["config", "user.name", "Review07"], None);
    fs::write(p.join("a.txt"), "orig-a\n").unwrap();
    fs::write(p.join("b.txt"), "orig-b\n").unwrap();
    fs::write(p.join("animal.txt"), "cat\n").unwrap();
    // > 2.1 MiB text file with a unique marker at the end (Finding #3)
    let mut big = "x".repeat(2_200_000);
    big.push_str("\nUNIQUE_BIG_FILE_MARKER_R07\n");
    fs::write(p.join("big.txt"), &big).unwrap();
    // Cross the 200-file trigram indexing threshold (Finding #3)
    fs::create_dir_all(p.join("pad")).unwrap();
    for i in 0..210 {
        fs::write(p.join(format!("pad/f{i:03}.txt")), format!("pad {i}\n")).unwrap();
    }
    run_cmd(p, "git", &["add", "."], None);
    run_cmd(p, "git", &["commit", "-q", "-m", "C1"], None);
    let (_, c1, _) = run_cmd(p, "git", &["rev-parse", "HEAD"], None);
    let c1 = c1.trim().to_string();

    fs::write(p.join("c2.txt"), "second commit\n").unwrap();
    run_cmd(p, "git", &["add", "."], None);
    run_cmd(p, "git", &["commit", "-q", "-m", "C2"], None);

    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);

    // --- Finding #1: Disjoint direct edit + slot disk edit both survive `slot remove` ---
    let (rc_sc, out_sc, err_sc) = run_cmd(p, vepo_bin(), &["slot", "create", "race-d"], None);
    assert_eq!(rc_sc, 0, "slot create failed: {err_sc}");
    let slot_path = std::path::PathBuf::from(out_sc.trim());

    // Direct edit advances `race-d` on a.txt
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "race-d", "a.txt", "--stdin"],
            Some("direct-a\n")
        )
        .0,
        0
    );
    // Editor mutates b.txt on disk inside the live slot
    fs::write(slot_path.join("b.txt"), "disk-b\n").unwrap();

    // --- Finding #2: `vepo gc --dry-run` must NOT select the active leased slot ---
    let (rc_gc, out_gc, err_gc) = run_cmd(p, vepo_bin(), &["gc", "--dry-run"], None);
    assert_eq!(rc_gc, 0, "gc --dry-run failed: {err_gc}");
    assert!(
        !out_gc.contains(&slot_path.to_string_lossy().to_string()),
        "gc --dry-run selected active leased slot {}: {out_gc}",
        slot_path.display()
    );

    // --- Finding #5: `vepo status` works from inside the slot cwd ---
    let (rc_st, out_st, err_st) = run_cmd(&slot_path, vepo_bin(), &["status"], None);
    assert_eq!(
        rc_st, 0,
        "vepo status from inside slot cwd failed: out={out_st} err={err_st}"
    );
    assert!(
        out_st.contains("race-d"),
        "vepo status from slot cwd did not show race-d: {out_st}"
    );

    // --- Finding #5: Contradictory `--base` on existing slot must be rejected ---
    let (rc_bad_base, _, _) = run_cmd(
        p,
        vepo_bin(),
        &["slot", "create", "race-d", "--base", &c1],
        None,
    );
    assert_ne!(
        rc_bad_base, 0,
        "contradictory --base on existing slot must be rejected"
    );

    // Close slot — BOTH direct-a and disk-b MUST survive!
    let (rc_rm, _, err_rm) = run_cmd(p, vepo_bin(), &["slot", "remove", "race-d"], None);
    assert_eq!(rc_rm, 0, "slot remove failed: {err_rm}");
    let (_, ra, _) = run_cmd(p, vepo_bin(), &["read", "race-d", "a.txt"], None);
    let (_, rb, _) = run_cmd(p, vepo_bin(), &["read", "race-d", "b.txt"], None);
    assert_eq!(ra.trim(), "direct-a", "direct edit was lost!");
    assert_eq!(rb.trim(), "disk-b", "disk edit was lost on slot remove!");

    // --- Finding #5: `feat/test` and `feat_test` must not collide in `slot ls` ---
    let (rc_s1, out_s1, err_s1) = run_cmd(p, vepo_bin(), &["slot", "create", "feat/test"], None);
    assert_eq!(rc_s1, 0, "slot create feat/test failed: {err_s1}");
    let (rc_s2, out_s2, err_s2) = run_cmd(p, vepo_bin(), &["slot", "create", "feat_test"], None);
    assert_eq!(rc_s2, 0, "slot create feat_test failed: {err_s2}");
    assert_ne!(out_s1.trim(), out_s2.trim());
    let (rc_ls, out_ls, _) = run_cmd(p, vepo_bin(), &["slot", "ls", "--json"], None);
    assert_eq!(rc_ls, 0);
    assert!(
        out_ls.contains("\"feat/test\"") && out_ls.contains("\"feat_test\""),
        "slot ls dropped colliding ref name: {out_ls}"
    );
    let _ = run_cmd(p, vepo_bin(), &["slot", "remove", "feat/test"], None);
    let _ = run_cmd(p, vepo_bin(), &["slot", "remove", "feat_test"], None);

    // --- Finding #3: Indexed grep finds `[abc]at` AND >2 MiB file marker (broad & scoped) ---
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "g"], None).0, 0);
    // Warm the VTR3 index
    let _ = run_cmd(p, vepo_bin(), &["grep", "g", "WARM_INDEX_MISS_XYZ"], None);
    let (rc_g1, out_g1, err_g1) = run_cmd(p, vepo_bin(), &["grep", "g", "[abc]at"], None);
    assert_eq!(rc_g1, 0, "broad [abc]at missed: {err_g1}");
    assert!(out_g1.contains("animal.txt"), "out={out_g1}");
    let (rc_g2, out_g2, _) = run_cmd(p, vepo_bin(), &["grep", "g", "[abc]at", "animal.txt"], None);
    assert_eq!(rc_g2, 0);
    assert!(out_g2.contains("animal.txt"), "out={out_g2}");
    let (rc_g3, out_g3, err_g3) = run_cmd(
        p,
        vepo_bin(),
        &["grep", "g", "UNIQUE_BIG_FILE_MARKER_R07"],
        None,
    );
    assert_eq!(rc_g3, 0, "broad >2MiB grep missed: {err_g3}");
    assert!(out_g3.contains("big.txt"), "out={out_g3}");
    let (rc_g4, out_g4, _) = run_cmd(
        p,
        vepo_bin(),
        &["grep", "g", "UNIQUE_BIG_FILE_MARKER_R07", "big.txt"],
        None,
    );
    assert_eq!(rc_g4, 0);
    assert!(out_g4.contains("big.txt"), "out={out_g4}");

    // --- Finding #4: All-failing `vepo queue` exits non-zero ---
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "qfail"], None).0, 0);
    let (rc_qf, _, _) = run_cmd(p, vepo_bin(), &["queue", "qfail", "--", "false"], None);
    assert_ne!(rc_qf, 0, "all-failing queue must exit non-zero");
}

#[test]
fn codex_shim_hardening_allowlist_optin_drop_empty_and_parallel_sessions() {
    let dir = TempDir::new().unwrap();
    let p = dir.path();
    let shim_dir = TempDir::new().unwrap();

    assert_eq!(run_cmd(p, "git", &["init", "-b", "main", "-q"], None).0, 0);
    run_cmd(p, "git", &["config", "user.email", "t@t.dev"], None);
    run_cmd(p, "git", &["config", "user.name", "Test"], None);
    let orig_math = "export function add(a: number, b: number) {\n  return a + b;\n}\n\nexport function mul(a: number, b: number) {\n  return a * b;\n}\n";
    fs::write(p.join("math.ts"), orig_math).unwrap();
    run_cmd(p, "git", &["add", "."], None);
    run_cmd(p, "git", &["commit", "-q", "-m", "init"], None);

    // Install codex shim (repo is NOT `vepo init`ed yet)
    let shim_str = shim_dir.path().to_str().unwrap();
    let (rc_setup, out_setup, err_setup) = run_cmd(
        p,
        vepo_bin(),
        &["setup", "codex", "--shim-dir", shim_str],
        None,
    );
    assert_eq!(rc_setup, 0, "setup codex failed: {out_setup} {err_setup}");
    assert!(
        out_setup.contains("vepo setup codex --global"),
        "expected --global tip: {out_setup}"
    );
    let shim = shim_dir.path().join("codex");
    assert!(shim.is_file());

    // Stub `real-codex` that distinguishes pass-through vs `-C <slot>` wrapped invocations:
    // - If first arg is not `-C`: prints `PASSTHROUGH:<args>` and exits 0
    // - If `-C <slot> exec fail-zero-op`: touches nothing and exits 7
    // - If `-C <slot> exec auto-init`: writes `auto.txt` in slot
    // - If `-C <slot> exec edit-add`: edits `add()` in `$SLOT/math.ts`
    // - If `-C <slot> exec edit-mul`: edits `mul()` in `$SLOT/math.ts`
    let stub = shim_dir.path().join("real-codex");
    fs::write(
        &stub,
        r#"#!/usr/bin/env bash
set -euo pipefail
if [ "${1:-}" != "-C" ]; then
  echo "PASSTHROUGH:$*"
  exit 0
fi
SLOT="$2"
shift 2
while [ "${1:-}" = "-c" ] || [ "${1:-}" = "--config" ]; do
  shift 2
done
SUB="${1:-}"
ACTION="${2:-}"
if [ "$SUB" = "exec" ] && [ "$ACTION" = "fail-zero-op" ]; then
  exit 7
elif [ "$SUB" = "exec" ] && [ "$ACTION" = "auto-init" ]; then
  printf 'auto-init-ok\n' > "$SLOT/auto.txt"
elif [ "$SUB" = "exec" ] && [ "$ACTION" = "edit-add" ]; then
  sleep 0.15
  cat > "$SLOT/math.ts" <<'EOF'
export function add(a: number, b: number) {
  return a + b + 1;
}

export function mul(a: number, b: number) {
  return a * b;
}
EOF
elif [ "$SUB" = "exec" ] && [ "$ACTION" = "edit-mul" ]; then
  sleep 0.15
  cat > "$SLOT/math.ts" <<'EOF'
export function add(a: number, b: number) {
  return a + b;
}

export function mul(a: number, b: number) {
  return a * b * 2;
}
EOF
fi
"#,
    )
    .unwrap();
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        fs::set_permissions(&stub, fs::Permissions::from_mode(0o755)).unwrap();
    }

    let test_cache = std::env::temp_dir().join(format!("vepo-qa-cache-{}", std::process::id()));

    // 1. Uninitialized git repo: shim passes through without creating `.vepo/`
    assert!(!p.join(".vepo").exists());
    let out_uninit = Command::new(&shim)
        .current_dir(p)
        .env("VEPO_BIN", vepo_bin())
        .env("VEPO_REAL_CODEX", &stub)
        .env("VEPO_CACHE_DIR", &test_cache)
        .args(["exec", "auto-init"])
        .output()
        .unwrap();
    assert!(
        out_uninit.status.success(),
        "uninit passthrough failed: {}",
        String::from_utf8_lossy(&out_uninit.stderr)
    );
    let stdout_uninit = String::from_utf8_lossy(&out_uninit.stdout);
    assert!(
        stdout_uninit.contains("PASSTHROUGH:exec auto-init"),
        "expected passthrough in uninitialized repo, got: {stdout_uninit}"
    );
    assert!(
        !p.join(".vepo").exists(),
        "shim must NOT create .vepo/ in an uninitialized repo by default"
    );

    // 2. With `VEPO_AUTO_INIT=1`, shim DOES wrap and initialize `.vepo/`
    let out_auto = Command::new(&shim)
        .current_dir(p)
        .env("VEPO_BIN", vepo_bin())
        .env("VEPO_REAL_CODEX", &stub)
        .env("VEPO_CACHE_DIR", &test_cache)
        .env("VEPO_AUTO_INIT", "1")
        .env("VEPO_TASK", "auto-init-task")
        .args(["exec", "auto-init"])
        .output()
        .unwrap();
    assert!(
        out_auto.status.success(),
        "VEPO_AUTO_INIT=1 failed: {}",
        String::from_utf8_lossy(&out_auto.stderr)
    );
    assert!(p.join(".vepo").is_dir(), "expected .vepo/ to be created");
    let (rc_auto_read, out_auto_read, _) =
        run_cmd(p, vepo_bin(), &["read", "auto-init-task", "auto.txt"], None);
    assert_eq!(rc_auto_read, 0);
    assert_eq!(out_auto_read.trim(), "auto-init-ok");
    assert_eq!(
        run_cmd(p, vepo_bin(), &["drop", "auto-init-task"], None).0,
        0
    );

    // 3. Allowlist: utility & unknown single-word subcommands pass straight through without slots or deltas
    for args in [
        vec!["doctor"],
        vec!["features", "list"],
        vec!["resume"],
        vec!["unknown-future-subcmd"],
    ] {
        let out = Command::new(&shim)
            .current_dir(p)
            .env("VEPO_BIN", vepo_bin())
            .env("VEPO_REAL_CODEX", &stub)
            .env("VEPO_CACHE_DIR", &test_cache)
            .env("VEPO_TASK", "should-not-exist")
            .args(&args)
            .output()
            .unwrap();
        assert!(
            out.status.success(),
            "allowlist passthrough {:?} failed: {}",
            args,
            String::from_utf8_lossy(&out.stderr)
        );
        let stdout = String::from_utf8_lossy(&out.stdout);
        assert!(
            stdout.contains(&format!("PASSTHROUGH:{}", args.join(" "))),
            "expected passthrough for {:?}, got: {stdout}",
            args
        );
    }
    let (_, list_after_allow, _) = run_cmd(p, vepo_bin(), &["list"], None);
    assert!(
        !list_after_allow.contains("should-not-exist"),
        "passthrough subcommands must not create deltas: {list_after_allow}"
    );

    // 4. Failed / 0-op `codex exec`: propagates exact non-zero exit code (7), auto-drops 0-op delta,
    //    and writes friction log entry when `VEPO_SHIM_LOG` is set
    let shim_log = dir.path().join("shim.log");
    let out_fail = Command::new(&shim)
        .current_dir(p)
        .env("VEPO_BIN", vepo_bin())
        .env("VEPO_REAL_CODEX", &stub)
        .env("VEPO_CACHE_DIR", &test_cache)
        .env("VEPO_TASK", "fail-zero-task")
        .env("VEPO_SHIM_LOG", &shim_log)
        .args(["exec", "fail-zero-op"])
        .output()
        .unwrap();
    assert_eq!(
        out_fail.status.code(),
        Some(7),
        "failed codex exec must propagate exact exit code 7, stderr: {}",
        String::from_utf8_lossy(&out_fail.stderr)
    );
    let (_, list_after_fail, _) = run_cmd(p, vepo_bin(), &["list"], None);
    assert!(
        !list_after_fail.contains("fail-zero-task"),
        "0-op delta must be auto-dropped: {list_after_fail}"
    );
    let log_contents = fs::read_to_string(&shim_log).unwrap();
    assert!(
        log_contents.contains("task=fail-zero-task rc=7 rm_rc=0"),
        "unexpected VEPO_SHIM_LOG content: {log_contents}"
    );

    // 5. Two concurrent shimmed `codex exec` sessions editing different functions in `math.ts`
    //    -> both captured cleanly -> `vepo compose` (0 conflicts) -> `vepo land`!
    let child_a = Command::new(&shim)
        .current_dir(p)
        .env("VEPO_BIN", vepo_bin())
        .env("VEPO_REAL_CODEX", &stub)
        .env("VEPO_CACHE_DIR", &test_cache)
        .env("VEPO_TASK", "sess-a")
        .args(["exec", "edit-add"])
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .unwrap();
    let child_b = Command::new(&shim)
        .current_dir(p)
        .env("VEPO_BIN", vepo_bin())
        .env("VEPO_REAL_CODEX", &stub)
        .env("VEPO_CACHE_DIR", &test_cache)
        .env("VEPO_TASK", "sess-b")
        .args(["exec", "edit-mul"])
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .unwrap();

    let out_a = child_a.wait_with_output().unwrap();
    let out_b = child_b.wait_with_output().unwrap();
    assert!(
        out_a.status.success(),
        "concurrent sess-a failed: {}",
        String::from_utf8_lossy(&out_a.stderr)
    );
    assert!(
        out_b.status.success(),
        "concurrent sess-b failed: {}",
        String::from_utf8_lossy(&out_b.stderr)
    );

    // Host math.ts must still be untouched before landing
    assert_eq!(fs::read_to_string(p.join("math.ts")).unwrap(), orig_math);

    // No leaked active slots
    let (rc_ls, out_ls, _) = run_cmd(p, vepo_bin(), &["slot", "ls", "--json"], None);
    assert_eq!(rc_ls, 0);
    assert_eq!(out_ls.trim(), "[]", "leaked active slots: {out_ls}");

    // Compose both deltas -> 0 conflicts -> land!
    let (rc_comp, out_comp, err_comp) = run_cmd(
        p,
        vepo_bin(),
        &[
            "compose",
            "sess-a",
            "sess-b",
            "--as",
            "sess-merged",
            "--fail-on-conflict",
        ],
        None,
    );
    assert_eq!(rc_comp, 0, "compose failed: {out_comp} {err_comp}");
    assert!(
        out_comp.contains("0 conflicts"),
        "expected 0 conflicts: {out_comp}"
    );
    let (rc_land, out_land, err_land) = run_cmd(
        p,
        vepo_bin(),
        &["land", "sess-merged", "-m", "land parallel codex sessions"],
        None,
    );
    assert_eq!(rc_land, 0, "land failed: {out_land} {err_land}");

    let landed_math = fs::read_to_string(p.join("math.ts")).unwrap();
    assert!(
        landed_math.contains("return a + b + 1;") && landed_math.contains("return a * b * 2;"),
        "landed math.ts missing edits from parallel sessions:\n{landed_math}"
    );
}

#[test]
fn codex_seamlessness_default_base_auto_trust_and_gc_dual_sweep() {
    let dir = TempDir::new().unwrap();
    let repo_dir = dir.path().join("my-repo");
    fs::create_dir_all(&repo_dir).unwrap();
    let p = repo_dir.as_path();
    let canon_p = fs::canonicalize(p).unwrap();

    // Create a git repo with two commits: `base-branch` at c1, `HEAD` at c2.
    assert_eq!(run_cmd(p, "git", &["init", "-q", "-b", "main"], None).0, 0);
    assert_eq!(
        run_cmd(p, "git", &["config", "user.email", "qa@vepo.dev"], None).0,
        0
    );
    assert_eq!(run_cmd(p, "git", &["config", "user.name", "QA"], None).0, 0);
    fs::write(p.join("file.txt"), "v1\n").unwrap();
    assert_eq!(run_cmd(p, "git", &["add", "."], None).0, 0);
    assert_eq!(run_cmd(p, "git", &["commit", "-q", "-m", "c1"], None).0, 0);
    assert_eq!(run_cmd(p, "git", &["branch", "base-branch"], None).0, 0);
    let c1_oid = run_cmd(p, "git", &["rev-parse", "base-branch"], None)
        .1
        .trim()
        .to_string();

    fs::write(p.join("file.txt"), "v2\n").unwrap();
    fs::write(p.join("vepo.toml"), "default_base = \"base-branch\"\n").unwrap();
    assert_eq!(run_cmd(p, "git", &["add", "."], None).0, 0);
    assert_eq!(run_cmd(p, "git", &["commit", "-q", "-m", "c2"], None).0, 0);
    let c2_oid = run_cmd(p, "git", &["rev-parse", "HEAD"], None)
        .1
        .trim()
        .to_string();
    assert_ne!(c1_oid, c2_oid);

    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);

    // 1. `vepo new` and `vepo slot create` use `default_base` from vepo.toml when `--base` & `VEPO_BASE` are unset
    let (rc_new, out_new, err_new) = run_cmd(p, vepo_bin(), &["new", "from-default-base"], None);
    assert_eq!(rc_new, 0, "vepo new failed: {out_new} {err_new}");
    assert!(
        out_new.contains(&c1_oid[..12]),
        "expected vepo new to anchor at default_base {}, got: {out_new}",
        &c1_oid[..12]
    );

    let (rc_sc, out_sc, err_sc) = run_cmd(
        p,
        vepo_bin(),
        &["slot", "create", "slot-default-base", "--json"],
        None,
    );
    assert_eq!(rc_sc, 0, "vepo slot create failed: {out_sc} {err_sc}");
    let sc_json: serde_json::Value = serde_json::from_str(&out_sc).unwrap();
    assert_eq!(
        sc_json.get("base_oid").and_then(|v| v.as_str()),
        Some(c1_oid.as_str()),
        "expected slot create to anchor at default_base"
    );
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["slot", "remove", "--drop-empty", "slot-default-base"],
            None
        )
        .0,
        0
    );

    // Explicit `--base HEAD` overrides `default_base`
    let (rc_ovr, out_ovr, err_ovr) = run_cmd(
        p,
        vepo_bin(),
        &["new", "override-base", "--base", "HEAD"],
        None,
    );
    assert_eq!(rc_ovr, 0, "vepo new --base failed: {out_ovr} {err_ovr}");
    assert!(
        out_ovr.contains(&c2_oid[..12]),
        "expected explicit --base HEAD ({}), got: {out_ovr}",
        &c2_oid[..12]
    );

    // 2. Codex shim auto-trusts `$SLOT` in CODEX_HOME/config.toml & injects developer_instructions
    let fake_home = TempDir::new().unwrap();
    let codex_home = fake_home.path().join(".codex");
    fs::create_dir_all(&codex_home).unwrap();
    let codex_cfg = codex_home.join("config.toml");
    fs::write(
        &codex_cfg,
        format!(
            "[projects.\"{}\"]\ntrust_level = \"trusted\"\n",
            canon_p.display()
        ),
    )
    .unwrap();

    let shim_dir = TempDir::new().unwrap();
    let (rc_setup, _, err_setup) = run_cmd(
        p,
        vepo_bin(),
        &[
            "setup",
            "codex",
            "--shim-dir",
            shim_dir.path().to_str().unwrap(),
        ],
        None,
    );
    assert_eq!(rc_setup, 0, "setup codex failed: {err_setup}");
    let shim = shim_dir.path().join("codex");
    let args_log = fake_home.path().join("codex-args.log");
    let stub = shim_dir.path().join("real-codex");
    fs::write(
        &stub,
        format!(
            "#!/usr/bin/env bash\nset -euo pipefail\nprintf '%s\\n' \"$*\" >> '{}'\n",
            args_log.display()
        ),
    )
    .unwrap();
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        fs::set_permissions(&stub, fs::Permissions::from_mode(0o755)).unwrap();
    }

    let out_shim = Command::new(&shim)
        .current_dir(&canon_p)
        .env("HOME", fake_home.path())
        .env("CODEX_HOME", &codex_home)
        .env("VEPO_BIN", vepo_bin())
        .env("VEPO_REAL_CODEX", &stub)
        .args(["exec", "noop"])
        .output()
        .unwrap();
    assert!(
        out_shim.status.success(),
        "codex shim failed: {}",
        String::from_utf8_lossy(&out_shim.stderr)
    );
    let cfg_after = fs::read_to_string(&codex_cfg).unwrap();
    #[cfg(target_os = "macos")]
    let expected_pool_base = fake_home.path().join(".vepo").join("slots.noindex");
    #[cfg(not(target_os = "macos"))]
    let expected_pool_base = fake_home.path().join(".vepo");
    let expected_slot = format!(
        "[projects.\"{}/slot-0\"]",
        expected_pool_base
            .join(canon_p.file_name().unwrap())
            .display()
    );
    assert!(
        cfg_after.contains(&expected_slot),
        "expected slot to be auto-trusted in config.toml (`{expected_slot}`), got:\n{cfg_after}"
    );
    let logged_args = fs::read_to_string(&args_log).unwrap();
    assert!(
        logged_args.contains("developer_instructions="),
        "expected developer_instructions hint in codex args, got: {logged_args}"
    );

    // Re-running with explicit developer_instructions must NOT duplicate trust entry or inject a second hint
    let out_shim2 = Command::new(&shim)
        .current_dir(&canon_p)
        .env("HOME", fake_home.path())
        .env("CODEX_HOME", &codex_home)
        .env("VEPO_BIN", vepo_bin())
        .env("VEPO_REAL_CODEX", &stub)
        .args(["-c", "developer_instructions=\"custom\"", "exec", "noop"])
        .output()
        .unwrap();
    assert!(out_shim2.status.success());
    let cfg_after2 = fs::read_to_string(&codex_cfg).unwrap();
    assert_eq!(
        cfg_after2.matches(&expected_slot).count(),
        1,
        "slot trust section must be idempotent"
    );
    let logged_lines: Vec<String> = fs::read_to_string(&args_log)
        .unwrap()
        .lines()
        .map(str::to_string)
        .collect();
    assert_eq!(logged_lines.len(), 2);
    assert!(
        !logged_lines[1].contains("vepo_grep"),
        "shim must not inject developer_instructions when user passed one: {}",
        logged_lines[1]
    );

    // 3. `vepo gc --all` sweeps orphaned caches in BOTH `~/.vepo/` and legacy `~/.cache/vepo/skeletons/`
    let orphan_new = fake_home.path().join(".vepo/dead-repo");
    let orphan_legacy = fake_home
        .path()
        .join(".cache/vepo/skeletons/dead-repo-12345678");
    fs::create_dir_all(&orphan_new).unwrap();
    fs::create_dir_all(&orphan_legacy).unwrap();
    fs::write(
        orphan_new.join(".vepo-repo-root"),
        "/nonexistent/dead/repo-a",
    )
    .unwrap();
    fs::write(
        orphan_legacy.join(".vepo-repo-root"),
        "/nonexistent/dead/repo-b",
    )
    .unwrap();

    let gc_out = Command::new(vepo_bin())
        .current_dir(&canon_p)
        .env("HOME", fake_home.path())
        .args(["gc", "--all"])
        .output()
        .unwrap();
    assert!(
        gc_out.status.success(),
        "vepo gc --all failed: {}",
        String::from_utf8_lossy(&gc_out.stderr)
    );
    assert!(
        !orphan_new.exists(),
        "orphan in ~/.vepo/ should be swept by gc --all"
    );
    assert!(
        !orphan_legacy.exists(),
        "orphan in ~/.cache/vepo/skeletons/ should be swept by gc --all"
    );
}

#[test]
fn doc_04_setup_help_and_help_all_inventory_match_dispatch() {
    let dir = TempDir::new().unwrap();
    let p = dir.path();

    let (rc_help, out_help, err_help) = run_cmd(p, vepo_bin(), &["setup", "--help"], None);
    assert_eq!(rc_help, 0, "vepo setup --help failed: {err_help}");
    assert!(
        out_help.contains("`rg`") && out_help.contains("`codex` or `rg` shim"),
        "vepo setup --help should mention `rg` and `` `codex` or `rg` shim ``, got:\n{out_help}"
    );

    let (rc_bad, out_bad, err_bad) = run_cmd(p, vepo_bin(), &["setup", "nope"], None);
    assert_ne!(rc_bad, 0, "vepo setup nope must fail");
    let combined_bad = format!("{out_bad}\n{err_bad}");
    assert!(
        combined_bad.contains("rg"),
        "vepo setup nope error should mention `rg`, got:\n{combined_bad}"
    );

    let (rc_all, out_all, err_all) = run_cmd(p, vepo_bin(), &["help-all"], None);
    assert_eq!(rc_all, 0, "vepo help-all failed: {err_all}");
    for cmd_name in ["setup", "hydrate", "fskit"] {
        assert!(
            out_all.contains(cmd_name),
            "vepo help-all should list `{cmd_name}`, got:\n{out_all}"
        );
    }
}

#[test]
fn qa_queue_strict_partial_accept_and_clean_batch() {
    let dir = TempDir::new().unwrap();
    let p = dir.path();

    run_cmd(p, "git", &["init", "-b", "main"], None);
    run_cmd(p, "git", &["config", "user.email", "qa@vepo.local"], None);
    run_cmd(p, "git", &["config", "user.name", "QA"], None);
    fs::write(p.join("base.txt"), "base\n").unwrap();
    run_cmd(p, "git", &["add", "."], None);
    run_cmd(p, "git", &["commit", "-m", "initial"], None);

    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);

    // 1. Partial accept under `--strict --json` exits 3, does NOT advance HEAD, and sets `"partial": true`.
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "good"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "bad"], None).0, 0);
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "good", "good.txt", "--stdin"],
            Some("ok\n"),
        )
        .0,
        0
    );
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "bad", "bad.txt", "--stdin"],
            Some("broken\n"),
        )
        .0,
        0
    );

    let (rc_h0, head_before, _) = run_cmd(p, "git", &["rev-parse", "HEAD"], None);
    assert_eq!(rc_h0, 0);

    let (rc_strict, out_strict, err_strict) = run_cmd(
        p,
        vepo_bin(),
        &[
            "queue",
            "--strict",
            "--json",
            "good",
            "bad",
            "--",
            "sh",
            "-c",
            "! test -f bad.txt",
        ],
        None,
    );
    assert_eq!(
        rc_strict, 3,
        "expected exit code 3 on strict partial accept; stdout:\n{out_strict}\nstderr:\n{err_strict}"
    );
    assert!(
        err_strict.contains("[vepo queue] --strict: refusing partial accept"),
        "expected strict refusal message on stderr, got:\n{err_strict}"
    );
    let report: serde_json::Value = serde_json::from_str(out_strict.trim())
        .unwrap_or_else(|e| panic!("invalid queue --json output: {e}\n{out_strict}"));
    assert_eq!(report["partial"], serde_json::json!(true));
    assert_eq!(report["accepted"], serde_json::json!(["good"]));
    assert_eq!(report["solo_failed"], serde_json::json!(["bad"]));
    assert!(
        report["landed_oid"].is_null(),
        "strict partial accept must not land; report: {report}"
    );

    let (_, head_after_strict, _) = run_cmd(p, "git", &["rev-parse", "HEAD"], None);
    assert_eq!(
        head_after_strict.trim(),
        head_before.trim(),
        "HEAD must not advance when --strict refuses partial accept"
    );

    // 2. Clean batch under `--strict` exits 0 and reports both deltas.
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "good1"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "good2"], None).0, 0);
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "good1", "good1.txt", "--stdin"],
            Some("ok1\n"),
        )
        .0,
        0
    );
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "good2", "good2.txt", "--stdin"],
            Some("ok2\n"),
        )
        .0,
        0
    );

    let (rc_clean, out_clean, err_clean) = run_cmd(
        p,
        vepo_bin(),
        &[
            "queue",
            "--strict",
            "--json",
            "good1",
            "good2",
            "--",
            "sh",
            "-c",
            "! test -f bad.txt",
        ],
        None,
    );
    assert_eq!(
        rc_clean, 0,
        "expected exit code 0 on strict clean batch; stdout:\n{out_clean}\nstderr:\n{err_clean}"
    );

    let clean: serde_json::Value = serde_json::from_str(&out_clean).unwrap();
    assert_eq!(clean["accepted"], serde_json::json!(["good1", "good2"]));
    assert!(clean["landed_oid"].is_null());
    assert_eq!(
        run_cmd(p, "git", &["rev-parse", "HEAD"], None).1,
        head_before
    );
}
