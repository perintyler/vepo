use std::fs;
use std::io::Write;
use std::path::Path;
use std::process::{Command, Stdio};
use tempfile::TempDir;

/// Reap a fixture child even on panic. Give servers SIGTERM first so they can
/// clean up their own process groups.
struct ChildGuard(std::process::Child, bool);

impl ChildGuard {
    fn expect_success(&mut self) {
        let deadline = std::time::Instant::now() + std::time::Duration::from_secs(15);
        loop {
            if let Some(status) = self.0.try_wait().unwrap() {
                self.1 = true;
                assert!(status.success(), "child failed with {status}");
                return;
            }
            assert!(std::time::Instant::now() < deadline, "child did not exit");
            std::thread::sleep(std::time::Duration::from_millis(20));
        }
    }

    fn stop(&mut self) {
        if self.1 {
            return;
        }
        self.1 = true;
        unsafe { libc::kill(self.0.id() as i32, libc::SIGTERM) };
        let deadline = std::time::Instant::now() + std::time::Duration::from_secs(10);
        while std::time::Instant::now() < deadline {
            if matches!(self.0.try_wait(), Ok(Some(_))) {
                return;
            }
            std::thread::sleep(std::time::Duration::from_millis(20));
        }
        let _ = self.0.kill();
        let _ = self.0.wait();
    }
}

impl Drop for ChildGuard {
    fn drop(&mut self) {
        self.stop();
    }
}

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

fn setup_repo() -> TempDir {
    let dir = TempDir::new().unwrap();
    let p = dir.path();
    run_cmd(p, "git", &["init", "-b", "main"], None);
    run_cmd(p, "git", &["config", "user.email", "vepo@test.local"], None);
    run_cmd(p, "git", &["config", "user.name", "vepo"], None);
    fs::create_dir_all(p.join("src")).unwrap();
    fs::write(
        p.join("src/lib.ts"),
        "export function calc(a: number, b: number): number {\n  return a + b;\n}\n",
    )
    .unwrap();
    fs::write(p.join("src/obsolete.ts"), "export const old = 1;\n").unwrap();
    run_cmd(p, "git", &["add", "."], None);
    run_cmd(p, "git", &["commit", "-m", "init"], None);
    dir
}

#[test]
fn cli_conflict_resolve_and_zero_checkout_rm_export() {
    let dir = setup_repo();
    let p = dir.path();

    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "a"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "b"], None).0, 0);

    // Competing edits to the SAME function body -> true conflict!
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "a", "src/lib.ts", "--stdin"],
            Some("export function calc(a: number, b: number): number {\n  return a * b;\n}\n"),
        )
        .0,
        0
    );
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "b", "src/lib.ts", "--stdin"],
            Some("export function calc(a: number, b: number): number {\n  return a - b;\n}\n"),
        )
        .0,
        0
    );
    // Also mark src/obsolete.ts deleted in `b`!
    assert_eq!(
        run_cmd(p, vepo_bin(), &["rm", "b", "src/obsolete.ts"], None).0,
        0
    );

    // Compose produces 1 structured conflict
    let (rc, out, _) = run_cmd(p, vepo_bin(), &["compose", "a", "b", "--as", "ab"], None);
    assert_eq!(rc, 0);
    assert!(out.contains("1 conflicts"));

    // Export refuses while conflict is unresolved
    assert_ne!(
        run_cmd(
            p,
            vepo_bin(),
            &["export", "ab", "--branch", "vepo/ab"],
            None
        )
        .0,
        0
    );

    // Inspect conflict JSON and resolve choosing side 1 (`a - b`)
    let (rc_c, conf_json, _) = run_cmd(p, vepo_bin(), &["conflicts", "ab", "--json"], None);
    assert_eq!(rc_c, 0);
    let parsed: serde_json::Value = serde_json::from_str(&conf_json).unwrap();
    let cid = parsed[0]["id"].as_str().unwrap();
    let side_idx = parsed[0]["sides"]
        .as_array()
        .unwrap()
        .iter()
        .position(|s| s.to_string().contains("return a - b;"))
        .expect("expected side containing `return a - b;`")
        .to_string();

    let (rc_r, res_out, _) = run_cmd(
        p,
        vepo_bin(),
        &["resolve", "ab", cid, "--side", &side_idx],
        None,
    );
    assert_eq!(rc_r, 0);
    assert!(res_out.contains("0 remaining conflicts"));

    // Now export succeeds cleanly!
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["export", "ab", "--branch", "vepo/ab"],
            None
        )
        .0,
        0
    );

    // Verify exported branch has side 1 (`a - b`) AND `src/obsolete.ts` is deleted,
    // while host working tree still has `a + b` AND `src/obsolete.ts`!
    let (_, exported_lib, _) = run_cmd(p, "git", &["show", "vepo/ab:src/lib.ts"], None);
    assert!(exported_lib.contains("return a - b;"));
    let (rc_del, _, _) = run_cmd(p, "git", &["show", "vepo/ab:src/obsolete.ts"], None);
    assert_ne!(
        rc_del, 0,
        "obsolete.ts should be deleted on exported branch"
    );
    assert!(
        p.join("src/obsolete.ts").exists(),
        "host file must stay untouched"
    );

    // Host git status is 100% clean
    let (_, st, _) = run_cmd(p, "git", &["status", "--porcelain"], None);
    assert!(st.trim().is_empty());
}

#[test]
fn cli_mcp_stdio_roundtrip() {
    let dir = setup_repo();
    let p = dir.path();

    let reqs = format!(
        "{}\n{}\n{}\n",
        r#"{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}"#,
        r#"{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}"#,
        r#"{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"vepo_delta_create","arguments":{"name":"mcp-d"}}}"#
    );
    let (rc, out, err) = run_cmd(p, vepo_bin(), &["mcp"], Some(&reqs));
    assert_eq!(rc, 0, "stderr: {err}");
    let lines: Vec<serde_json::Value> = out
        .lines()
        .map(|l| serde_json::from_str(l).unwrap())
        .collect();
    assert_eq!(lines.len(), 3);
    // Not in a Slot: `initialize` carries no Slot guidance (unchanged from before it existed).
    assert!(
        lines[0]["result"].get("instructions").is_none(),
        "{}",
        lines[0]
    );
    let tools = lines[1]["result"]["tools"].as_array().unwrap();
    assert_eq!(tools.len(), 18);
    assert!(lines[1]["result"].get("nextCursor").is_none());
    for name in ["vepo_draft", "vepo_syntax", "vepo_delta", "vepo_team"] {
        assert!(tools.iter().any(|tool| tool["name"] == name));
    }
    assert!(lines[2]["result"]["content"][0]["text"]
        .as_str()
        .unwrap()
        .contains("mcp-d"));
}

#[test]
fn cli_mcp_initialize_carries_slot_guidance_only_in_a_slot() {
    let dir = setup_repo();
    let init = "{\"jsonrpc\":\"2.0\",\"id\":1,\"method\":\"initialize\",\"params\":{}}\n";
    let instructions = |cwd: &Path, env: &[(&str, &str)]| -> Option<String> {
        let mut cmd = Command::new(vepo_bin());
        cmd.current_dir(cwd)
            .arg("mcp")
            .env_remove("VEPO_SLOT_DIR")
            .env_remove("VEPO_DELTA")
            .stdin(Stdio::piped())
            .stdout(Stdio::piped())
            .stderr(Stdio::piped());
        for (k, v) in env {
            cmd.env(k, v);
        }
        let mut child = cmd.spawn().unwrap();
        child
            .stdin
            .take()
            .unwrap()
            .write_all(init.as_bytes())
            .unwrap();
        let out = child.wait_with_output().unwrap();
        let v: serde_json::Value =
            serde_json::from_str(String::from_utf8_lossy(&out.stdout).lines().next().unwrap())
                .unwrap();
        v["result"]["instructions"].as_str().map(str::to_string)
    };
    // Via env.
    let g = instructions(
        dir.path(),
        &[("VEPO_SLOT_DIR", "/slots/slot-3"), ("VEPO_DELTA", "feat-y")],
    )
    .expect("guidance in a Slot");
    assert!(g.contains("vepo Slot (/slots/slot-3, Delta feat-y)"), "{g}");
    assert!(g.contains("vepo export feat-y --push --pr"));
    // Via `.vepo-slot-meta` discovery from a subdirectory (zero-env flow).
    let slot = TempDir::new().unwrap();
    let sub = slot.path().join("src");
    fs::create_dir_all(&sub).unwrap();
    let sock = slot.path().join("vepo-l-e2e-guidance.sock");
    #[cfg(unix)]
    let _sock_listener = std::os::unix::net::UnixListener::bind(&sock).unwrap();
    #[cfg(not(unix))]
    fs::write(&sock, "").unwrap();
    fs::write(
        slot.path().join(".vepo-slot-meta"),
        serde_json::json!({
            "delta": "meta-d", "sock_path": sock,
            "slot_dir": slot.path(), "repo_root": dir.path(),
        })
        .to_string(),
    )
    .unwrap();
    let g = instructions(&sub, &[]).expect("guidance via meta");
    assert!(g.contains("Delta meta-d)") && !g.contains("<delta>"), "{g}");
}

#[test]
fn adversarial_bug1_path_traversal_and_like_wildcards_blocked() {
    let dir = setup_repo();
    let p = dir.path();
    let outside = TempDir::new().unwrap();
    let victim = outside.path().join("victim.txt");
    fs::write(&victim, "DO NOT TOUCH").unwrap();

    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "evil"], None).0, 0);

    // Bug #1: absolute path, ../ traversal, and .git/ must all be rejected!
    assert_ne!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "evil", victim.to_str().unwrap(), "--stdin"],
            Some("pwned")
        )
        .0,
        0
    );
    assert_ne!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "evil", "../escape.txt", "--stdin"],
            Some("pwned")
        )
        .0,
        0
    );
    assert_ne!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "evil", ".git/config", "--stdin"],
            Some("pwned")
        )
        .0,
        0
    );
    assert_eq!(fs::read_to_string(&victim).unwrap(), "DO NOT TOUCH");

    // SQL LIKE wildcard `%` must NOT resolve a delta!
    assert_ne!(
        run_cmd(p, vepo_bin(), &["read", "%", "src/lib.ts"], None).0,
        0
    );
}

#[test]
fn adversarial_bug5_exec_bit_and_bug6_nocapture_slot_cleanup() {
    let dir = setup_repo();
    let p = dir.path();

    // Commit an executable Python script (mode 100755)
    let script = p.join("src/tool.py");
    fs::write(
        &script,
        "#!/usr/bin/env python3\ndef one():\n    return 1\n",
    )
    .unwrap();
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        fs::set_permissions(&script, fs::Permissions::from_mode(0o755)).unwrap();
    }
    run_cmd(p, "git", &["add", "src/tool.py"], None);
    run_cmd(p, "git", &["commit", "-m", "add exec script"], None);

    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "d"], None).0, 0);

    // Tier-1 edit to executable Python script
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "d", "src/tool.py", "--stdin"],
            Some("#!/usr/bin/env python3\ndef one():\n    return 1\n\ndef two():\n    return 2\n"),
        )
        .0,
        0
    );

    // Export and verify mode is STILL 100755!
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["export", "d", "--branch", "vepo/exec"],
            None
        )
        .0,
        0
    );
    let (_, tree_line, _) = run_cmd(
        p,
        "git",
        &["ls-tree", "vepo/exec", "--", "src/tool.py"],
        None,
    );
    assert!(
        tree_line.starts_with("100755 "),
        "Bug #5 regression: expected 100755, got: {tree_line}"
    );

    // Bug #6: `--no-capture` allows ephemeral writes inside the slot (needed by pnpm/tsc/cargo),
    // does NOT lift them into the Delta, AND guarantees the next run sees a 100% clean slot!
    let (rc_dirty, _, err_dirty) = run_cmd(
        p,
        vepo_bin(),
        &[
            "run",
            "d",
            "--no-capture",
            "--",
            "sh",
            "-c",
            "echo dirty > src/contaminated.txt",
        ],
        None,
    );
    assert_eq!(
        rc_dirty, 0,
        "--no-capture should allow ephemeral slot writes: {err_dirty}"
    );
    assert_ne!(
        run_cmd(p, vepo_bin(), &["read", "d", "src/contaminated.txt"], None).0,
        0,
        "--no-capture must not lift ephemeral writes into the delta"
    );

    let (rc_clean, _, err_clean) = run_cmd(
        p,
        vepo_bin(),
        &[
            "run",
            "d",
            "--no-capture",
            "--",
            "sh",
            "-c",
            "test ! -e src/contaminated.txt",
        ],
        None,
    );
    assert_eq!(
        rc_clean, 0,
        "Bug #6 regression: warm skeleton slot stayed dirty after --no-capture! stderr={err_clean}"
    );
}

#[test]
fn ux_commands_status_drop_land_and_targeted_replace() {
    let tmp = setup_repo();
    let p = tmp.path();

    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "feat"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "throwaway"], None).0, 0);

    // 1. Targeted --replace / --with: unique match succeeds
    let (rc, out, err) = run_cmd(
        p,
        vepo_bin(),
        &[
            "edit",
            "feat",
            "src/lib.ts",
            "--replace",
            "return a + b;",
            "--with",
            "return a + b + 1;",
        ],
        None,
    );
    assert_eq!(rc, 0, "targeted replace failed: {out} {err}");
    let (_, content, _) = run_cmd(p, vepo_bin(), &["read", "feat", "src/lib.ts"], None);
    assert!(content.contains("return a + b + 1;"));

    // 2. --replace errors on 0 matches
    let (rc0, _, _) = run_cmd(
        p,
        vepo_bin(),
        &[
            "edit",
            "feat",
            "src/lib.ts",
            "--replace",
            "NON_EXISTENT_NEEDLE",
            "--with",
            "x",
        ],
        None,
    );
    assert_ne!(rc0, 0, "expected error when --replace matches 0 times");

    // 3. --replace errors on >1 matches without --all, succeeds with --all
    let (rc_multi, _, _) = run_cmd(
        p,
        vepo_bin(),
        &[
            "edit",
            "feat",
            "src/lib.ts",
            "--replace",
            "number",
            "--with",
            "bigint",
        ],
        None,
    );
    assert_ne!(
        rc_multi, 0,
        "expected error when --replace matches >1 times without --all"
    );

    let (rc_all, out_all, err_all) = run_cmd(
        p,
        vepo_bin(),
        &[
            "edit",
            "feat",
            "src/lib.ts",
            "--replace",
            "number",
            "--with",
            "bigint",
            "--all",
        ],
        None,
    );
    assert_eq!(rc_all, 0, "--all should succeed: {out_all} {err_all}");
    let (_, content_all, _) = run_cmd(p, vepo_bin(), &["read", "feat", "src/lib.ts"], None);
    assert!(!content_all.contains("number") && content_all.contains("bigint"));

    // 4. `vepo status` shows repo branch, HEAD, and both deltas
    let (rc_st, out_st, err_st) = run_cmd(p, vepo_bin(), &["status"], None);
    assert_eq!(rc_st, 0, "status failed: {err_st}");
    assert!(out_st.contains("feat"), "status missing feat: {out_st}");
    assert!(
        out_st.contains("throwaway"),
        "status missing throwaway: {out_st}"
    );
    assert!(
        !out_st.contains("behind HEAD"),
        "should not be behind HEAD yet: {out_st}"
    );

    // 5. `vepo drop` deletes `throwaway`
    let (rc_dr, _, err_dr) = run_cmd(p, vepo_bin(), &["drop", "throwaway"], None);
    assert_eq!(rc_dr, 0, "drop failed: {err_dr}");
    let (_, list_out, _) = run_cmd(p, vepo_bin(), &["list"], None);
    assert!(
        !list_out.contains("throwaway"),
        "throwaway should be dropped: {list_out}"
    );
    assert_ne!(
        run_cmd(p, vepo_bin(), &["drop", "throwaway"], None).0,
        0,
        "dropping missing ref should fail"
    );

    // 6. `vepo land --delete` fast-forwards current branch, updates working tree, and drops ref
    let (rc_land, out_land, err_land) = run_cmd(
        p,
        vepo_bin(),
        &["land", "feat", "-m", "Update calc()", "--delete"],
        None,
    );
    assert_eq!(rc_land, 0, "land failed: {out_land} {err_land}");
    let disk_lib = fs::read_to_string(p.join("src/lib.ts")).unwrap();
    assert!(
        disk_lib.contains("return a + b + 1;") && disk_lib.contains("bigint"),
        "working tree not updated after land: {disk_lib}"
    );
    let (_, list_after, _) = run_cmd(p, vepo_bin(), &["list"], None);
    assert!(
        !list_after.contains("feat"),
        "feat ref should be deleted after --delete"
    );

    // 7. Create a new delta, advance HEAD via git commit, verify `vepo status` shows `[behind HEAD]`
    //    and `vepo land` refuses until rebased.
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "stale"], None).0, 0);
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &[
                "edit",
                "stale",
                "src/lib.ts",
                "--replace",
                "return a + b + 1;",
                "--with",
                "return a + b + 2;",
            ],
            None,
        )
        .0,
        0
    );
    fs::write(p.join("README.md"), "# updated\n").unwrap();
    assert_eq!(run_cmd(p, "git", &["add", "README.md"], None).0, 0);
    assert_eq!(
        run_cmd(p, "git", &["commit", "-m", "advance main"], None).0,
        0
    );

    let (_, st_behind, _) = run_cmd(p, vepo_bin(), &["status"], None);
    assert!(
        st_behind.contains("behind HEAD"),
        "expected behind HEAD indicator: {st_behind}"
    );
    let (rc_stale_land, _, _) = run_cmd(p, vepo_bin(), &["land", "stale"], None);
    assert_ne!(
        rc_stale_land, 0,
        "land should refuse when delta is behind HEAD"
    );
}

#[test]
fn services_cow_file_and_ephemeral_cmd_isolation() {
    let tmp = setup_repo();
    let p = tmp.path();

    // Seed a local DB file and configure [services.*] in vepo.toml
    fs::create_dir_all(p.join("data")).unwrap();
    fs::write(p.join("data/dev.db"), "SEED_DB_V1").unwrap();
    fs::write(
        p.join("echo_srv.py"),
        "import socket, sys\ns = socket.socket()\ns.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)\ns.bind(('127.0.0.1', int(sys.argv[1])))\ns.listen(5)\nwhile True:\n    c, _ = s.accept()\n    c.sendall(b'PONG')\n    c.close()\n",
    )
    .unwrap();
    fs::write(
        p.join("vepo.toml"),
        r#"[services.sqlite]
mode = "cow-file"
path = "data/dev.db"
env_var = "TEST_DB_PATH"

[services.echo_tcp]
mode = "ephemeral-cmd"
cmd = "python3 echo_srv.py {port}"
base_port = 19431
ready_timeout_ms = 3000
env_var = "TEST_SVC_PORT"
env_template = "{port}"
"#,
    )
    .unwrap();
    assert_eq!(run_cmd(p, "git", &["add", "."], None).0, 0);
    assert_eq!(
        run_cmd(p, "git", &["commit", "-m", "add services"], None).0,
        0
    );

    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "svc"], None).0, 0);

    // Mutate the CoW DB copy AND connect to the ephemeral TCP service inside `vepo run`
    let script = r#"
set -e
test -f "$TEST_DB_PATH"
echo "MUTATED_IN_SLOT" > "$TEST_DB_PATH"
python3 -c "import os, socket; s=socket.create_connection(('127.0.0.1', int(os.environ['TEST_SVC_PORT'])), 2); data=s.recv(16); assert data == b'PONG', data; s.close()"
printf "%s" "$TEST_DB_PATH"
"#;
    let (rc, out, err) = run_cmd(
        p,
        vepo_bin(),
        &["run", "svc", "--", "sh", "-c", script],
        None,
    );
    assert_eq!(rc, 0, "services run failed: stdout={out} stderr={err}");

    // Host DB must be untouched AND the ephemeral CoW copy must be cleaned up on drop!
    assert_eq!(
        fs::read_to_string(p.join("data/dev.db")).unwrap(),
        "SEED_DB_V1"
    );
    let temp_db_path = out.trim();
    assert!(
        !Path::new(temp_db_path).exists(),
        "ephemeral CoW DB copy was not cleaned up: {temp_db_path}"
    );
}

#[test]
fn plugin_projector_roundtrip_and_path_traversal_guard() {
    let tmp = setup_repo();
    let p = tmp.path();

    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "plug"], None).0, 0);

    // 1. Valid plugin that modifies src/lib.ts and returns it as a write -> auto-lifted into Delta!
    let good_plugin = p.join("good_plugin.py");
    fs::write(
        &good_plugin,
        r#"import base64, json, sys
req = json.loads(sys.stdin.read())
new_src = "export function calc(a: number, b: number): number {\n  return a + b + 42;\n}\n"
resp = {
    "exit_code": 0,
    "stdout": f"plugin-ran:{req['program']}",
    "stderr": "",
    "writes": [{"path": "src/lib.ts", "content_b64": base64.b64encode(new_src.encode()).decode(), "executable": False}],
    "deletes": [],
}
sys.stdout.write(json.dumps(resp))
"#,
    )
    .unwrap();

    let backend_arg = format!("plugin:python3 {}", good_plugin.display());
    let (rc, out, err) = run_cmd(
        p,
        vepo_bin(),
        &["run", "plug", "--backend", &backend_arg, "--", "echo", "hi"],
        None,
    );
    assert_eq!(rc, 0, "plugin run failed: stdout={out} stderr={err}");
    assert!(out.contains("plugin-ran:echo"), "unexpected stdout: {out}");

    let (_, read_out, _) = run_cmd(p, vepo_bin(), &["read", "plug", "src/lib.ts"], None);
    assert!(
        read_out.contains("return a + b + 42;"),
        "plugin write was not lifted into delta: {read_out}"
    );

    // 2. Malicious plugin returning `../../etc/evil` must be rejected by validate_rel_path!
    let bad_plugin = p.join("bad_plugin.py");
    fs::write(
        &bad_plugin,
        r#"import base64, json, sys
_ = sys.stdin.read()
resp = {
    "exit_code": 0,
    "stdout": "",
    "stderr": "",
    "writes": [{"path": "../../etc/evil", "content_b64": base64.b64encode(b"pwned").decode(), "executable": False}],
    "deletes": [],
}
sys.stdout.write(json.dumps(resp))
"#,
    )
    .unwrap();
    let bad_arg = format!("plugin:python3 {}", bad_plugin.display());
    let (rc_bad, _, _) = run_cmd(
        p,
        vepo_bin(),
        &["run", "plug", "--backend", &bad_arg, "--", "echo", "hi"],
        None,
    );
    assert_ne!(
        rc_bad, 0,
        "malicious plugin path traversal must be rejected"
    );
}

#[test]
fn control_plane_status_json_watch_ndjson_and_top() {
    let tmp = setup_repo();
    let p = tmp.path();

    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "alpha"], None).0, 0);

    // 1. `vepo status --json`
    let (rc_st, out_st, err_st) = run_cmd(p, vepo_bin(), &["status", "--json"], None);
    assert_eq!(rc_st, 0, "status --json failed: {err_st}");
    let parsed: serde_json::Value = serde_json::from_str(&out_st).expect("valid JSON");
    assert_eq!(parsed["branch"], "main");
    assert_eq!(parsed["deltas"][0]["name"], "alpha");
    assert_eq!(parsed["deltas"][0]["behind_head"], false);

    // 2. `vepo top --once`
    let (rc_top, out_top, err_top) = run_cmd(p, vepo_bin(), &["top", "--once"], None);
    assert_eq!(rc_top, 0, "top --once failed: {err_top}");
    assert!(out_top.contains("vepo top") && out_top.contains("alpha"));

    // 3. `vepo watch --json` receives `snapshot` + `delta.created`
    let mut watcher = Command::new(vepo_bin())
        .current_dir(p)
        .args([
            "watch",
            "--json",
            "--interval-ms",
            "40",
            "--max-events",
            "2",
        ])
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .unwrap();

    let mut reader = std::io::BufReader::new(watcher.stdout.take().unwrap());
    let mut line0 = String::new();
    std::io::BufRead::read_line(&mut reader, &mut line0).unwrap();
    let ev0: serde_json::Value = serde_json::from_str(line0.trim()).unwrap();
    assert_eq!(ev0["event"], "snapshot");

    assert_eq!(run_cmd(p, vepo_bin(), &["new", "beta"], None).0, 0);

    let mut line1 = String::new();
    std::io::BufRead::read_line(&mut reader, &mut line1).unwrap();
    let ev1: serde_json::Value = serde_json::from_str(line1.trim()).unwrap();
    assert_eq!(ev1["event"], "delta.created");
    assert_eq!(ev1["data"]["name"], "beta");

    let status = watcher.wait().unwrap();
    assert!(status.success(), "watch failed with status {status}");
}

#[test]
fn new_with_explicit_base_ref_and_multi_base_isolation() {
    let tmp = setup_repo();
    let p = tmp.path();

    let (_, c1_out, _) = run_cmd(p, "git", &["rev-parse", "HEAD"], None);
    let c1 = c1_out.trim().to_string();

    // Checkout a separate planning branch `planning` with different code + extra file
    assert_eq!(
        run_cmd(p, "git", &["checkout", "-b", "planning"], None).0,
        0
    );
    fs::write(
        p.join("src/lib.ts"),
        "export function calc(a: number, b: number): number {\n  return a * b;\n}\n",
    )
    .unwrap();
    fs::write(p.join("src/plan.ts"), "export const plan = true;\n").unwrap();
    assert_eq!(run_cmd(p, "git", &["add", "."], None).0, 0);
    assert_eq!(
        run_cmd(p, "git", &["commit", "-m", "planning branch"], None).0,
        0
    );

    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);

    // Anchor `worker-main` at `main` (C1) while repo checkout remains on `planning` (C2)!
    let (rc1, out1, err1) = run_cmd(
        p,
        vepo_bin(),
        &["new", "worker-main", "--base", "main"],
        None,
    );
    assert_eq!(rc1, 0, "vepo new --base main failed: {out1} {err1}");
    assert!(out1.contains(&c1[..12]), "expected C1 in output: {out1}");

    // Anchor `worker-plan` at current HEAD (planning)
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "worker-plan"], None).0, 0);

    // Invalid --base ref must fail cleanly
    assert_ne!(
        run_cmd(
            p,
            vepo_bin(),
            &["new", "bad", "--base", "no-such-ref-xyz"],
            None
        )
        .0,
        0
    );

    // Direct mode reads from C1, NOT from HEAD/planning
    let (_, read_main, _) = run_cmd(p, vepo_bin(), &["read", "worker-main", "src/lib.ts"], None);
    assert!(
        read_main.contains("return a + b;"),
        "expected C1 content in worker-main: {read_main}"
    );
    let (rc_plan_absent, _, _) =
        run_cmd(p, vepo_bin(), &["read", "worker-main", "src/plan.ts"], None);
    assert_ne!(
        rc_plan_absent, 0,
        "src/plan.ts should not exist in worker-main anchored at C1"
    );

    // Virtual checkout (`vepo run`) for `worker-main` must hydrate C1 faithfully!
    let check_c1 = format!(
        "grep -q 'return a + b;' src/lib.ts && test ! -e src/plan.ts && test \"$(git rev-parse HEAD)\" = '{c1}'"
    );
    let (rc_run1, out_run1, err_run1) = run_cmd(
        p,
        vepo_bin(),
        &["run", "worker-main", "--", "sh", "-c", &check_c1],
        None,
    );
    assert_eq!(
        rc_run1, 0,
        "worker-main virtual checkout did not reflect C1: stdout={out_run1} stderr={err_run1}"
    );

    // Virtual checkout for `worker-plan` sees planning branch simultaneously
    let (rc_run2, out_run2, err_run2) = run_cmd(
        p,
        vepo_bin(),
        &[
            "run",
            "worker-plan",
            "--",
            "sh",
            "-c",
            "grep -q 'return a \\* b;' src/lib.ts && test -f src/plan.ts",
        ],
        None,
    );
    assert_eq!(
        rc_run2, 0,
        "worker-plan virtual checkout did not reflect planning branch: stdout={out_run2} stderr={err_run2}"
    );
}

#[cfg(unix)]
#[test]
fn live_mount_stop_with_pending_events_saves_the_last_edit() {
    use std::time::{Duration, Instant};
    let tmp = setup_repo();
    let repo = tmp.path();
    let mounts = repo.join(".vepo/mounts");
    let wait_for = |path: &Path| {
        let deadline = Instant::now() + Duration::from_secs(10);
        while !path.exists() {
            assert!(Instant::now() < deadline, "waiting for {}", path.display());
            std::thread::sleep(Duration::from_millis(20));
        }
    };
    assert_eq!(run_cmd(repo, vepo_bin(), &["init"], None).0, 0);
    assert_eq!(run_cmd(repo, vepo_bin(), &["new", "work"], None).0, 0);
    let child = Command::new(vepo_bin())
        .current_dir(repo)
        .args(["mount", "work", "--poll-ms", "40"])
        .spawn()
        .unwrap();
    let mut mount = ChildGuard(child, false);
    wait_for(&mounts.join("work.pid"));
    // Hold only this fixture's child until both the write and stop request
    // are visible. No watcher callback can publish the edit in between.
    let pid = mount.0.id() as libc::pid_t;
    let mut status = 0;
    unsafe {
        assert_eq!(libc::kill(pid, libc::SIGSTOP), 0);
        assert_eq!(libc::waitpid(pid, &mut status, libc::WUNTRACED), pid);
        assert!(libc::WIFSTOPPED(status));
    }
    let path = mounts.join("work/src/lib.ts");
    let mtime = path.metadata().unwrap().modified().unwrap();
    let original = fs::read_to_string(&path).unwrap();
    let text = original.replace("a + b", "a - b");
    assert_ne!(text, original);
    fs::write(&path, &text).unwrap();
    fs::File::open(&path).unwrap().set_modified(mtime).unwrap();
    let stop = Command::new(vepo_bin())
        .current_dir(repo)
        .args(["unmount", "work"])
        .spawn()
        .unwrap();
    let mut unmount = ChildGuard(stop, false);
    wait_for(&mounts.join("work.stop"));
    assert_eq!(unsafe { libc::kill(pid, libc::SIGCONT) }, 0);
    unmount.expect_success();
    mount.expect_success();
    let (rc, saved, err) = run_cmd(repo, vepo_bin(), &["read", "work", "src/lib.ts"], None);
    assert_eq!(rc, 0, "{err}");
    assert_eq!(saved, text);
}

#[test]
fn bidirectional_live_mount_and_unmount() {
    let tmp = setup_repo();
    let p = tmp.path();

    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "feat"], None).0, 0);

    let mut mount_child = Command::new(vepo_bin())
        .current_dir(p)
        .args(["mount", "feat", "--poll-ms", "40"])
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .unwrap();

    let mount_link = p.join(".vepo/mounts/feat");
    let deadline = std::time::Instant::now() + std::time::Duration::from_secs(5);
    while !mount_link.join("src/lib.ts").is_file() && std::time::Instant::now() < deadline {
        std::thread::sleep(std::time::Duration::from_millis(25));
    }
    assert!(
        mount_link.join("src/lib.ts").is_file(),
        "mounted src/lib.ts did not appear"
    );

    // 1. Disk -> Delta (simulate human Cmd+S in VS Code)
    #[cfg(unix)]
    {
        use std::os::unix::fs::{symlink, PermissionsExt};
        fs::set_permissions(
            mount_link.join("src/obsolete.ts"),
            fs::Permissions::from_mode(0o755),
        )
        .unwrap();
        symlink("obsolete.ts", mount_link.join("src/alias")).unwrap();
    }
    fs::write(
        mount_link.join("src/lib.ts"),
        "export function calc(a: number, b: number): number {\n  return a + b + 99;\n}\n",
    )
    .unwrap();
    // Also write an ignored build artifact to verify Split-Plane skips lifting it
    fs::write(mount_link.join("ignored.pyc"), b"junk").unwrap();

    let lift_deadline = std::time::Instant::now() + std::time::Duration::from_secs(12);
    let mut lifted_ok = false;
    while std::time::Instant::now() < lift_deadline {
        let (_, content, _) = run_cmd(p, vepo_bin(), &["read", "feat", "src/lib.ts"], None);
        if content.contains("return a + b + 99;") {
            lifted_ok = true;
            break;
        }
        std::thread::sleep(std::time::Duration::from_millis(40));
    }
    assert!(
        lifted_ok,
        "human save in live mount was not auto-lifted into delta"
    );
    assert_ne!(
        run_cmd(p, vepo_bin(), &["read", "feat", "ignored.pyc"], None).0,
        0,
        "ignored .pyc artifact must not be lifted into delta"
    );

    // 2. Delta -> Disk (simulate concurrent agent `vepo edit`)
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "feat", "src/agent_added.ts", "--stdin"],
            Some("export const fromAgent = 7;\n"),
        )
        .0,
        0
    );
    let sync_deadline = std::time::Instant::now() + std::time::Duration::from_secs(12);
    let mut synced_ok = false;
    while std::time::Instant::now() < sync_deadline {
        if let Ok(text) = fs::read_to_string(mount_link.join("src/agent_added.ts")) {
            if text.contains("fromAgent = 7") {
                synced_ok = true;
                break;
            }
        }
        std::thread::sleep(std::time::Duration::from_millis(40));
    }
    assert!(
        synced_ok,
        "agent edit was not live-synced into mounted directory"
    );

    // 3. Clean unmount via `vepo unmount feat`
    let (rc_unm, out_unm, err_unm) = run_cmd(p, vepo_bin(), &["unmount", "feat"], None);
    assert_eq!(rc_unm, 0, "unmount failed: {out_unm} {err_unm}");

    let status = mount_child.wait().unwrap();
    assert!(status.success(), "mount process did not exit cleanly");
    assert!(
        !mount_link.exists(),
        "mount symlink should be removed after unmount"
    );
    #[cfg(unix)]
    {
        let (rc, _, err) = run_cmd(p, vepo_bin(), &["export", "feat", "-b", "saved"], None);
        assert_eq!(rc, 0, "{err}");
        let mode = |path| run_cmd(p, "git", &["ls-tree", "saved", path], None).1;
        assert!(mode("src/obsolete.ts").starts_with("100755 "));
        assert!(mode("src/alias").starts_with("120000 "));
        assert_eq!(
            run_cmd(p, "git", &["show", "saved:src/alias"], None).1,
            "obsolete.ts"
        );
    }
}

#[test]
fn mount_daemon_and_in_place_switch() {
    check_mount_switch(false, None);
}

#[test]
fn slot_head_mount_switch_across_bases() {
    check_mount_switch(true, None);
}

#[cfg(debug_assertions)]
#[test]
fn mount_switch_retries_save_changed_between_observation_and_capture() {
    let barrier = TempDir::new().unwrap();
    fs::write(barrier.path().join("mount.release"), "").unwrap();
    check_mount_switch(false, Some(barrier.path()));
}

fn check_mount_switch(change_base: bool, barrier: Option<&Path>) {
    let tmp = setup_repo();
    let p = tmp.path();

    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "alpha"], None).0, 0);
    if change_base {
        fs::write(p.join("src/extra.ts"), "extra").unwrap();
        assert_eq!(run_cmd(p, "git", &["add", "src/extra.ts"], None).0, 0);
        assert_eq!(
            run_cmd(p, "git", &["commit", "-qm", "second base"], None).0,
            0
        );
    }
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "beta"], None).0, 0);
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "alpha", "src/which.ts", "--stdin"],
            Some("export const which = 'alpha';\n"),
        )
        .0,
        0
    );
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "beta", "src/which.ts", "--stdin"],
            Some("export const which = 'beta';\n"),
        )
        .0,
        0
    );

    #[cfg(unix)]
    {
        let script = "chmod +x src/obsolete.ts && ln -s obsolete.ts src/alias";
        let (rc, _, err) = run_cmd(
            p,
            vepo_bin(),
            &["run", "beta", "--", "sh", "-c", script],
            None,
        );
        assert_eq!(rc, 0, "{err}");
    }
    // Launch mount in background (`--daemon`) and confirm it returns once ready.
    let mut daemon = Command::new(vepo_bin());
    common::clear_slot_environment(&mut daemon);
    if let Some(dir) = barrier {
        daemon.env("VEPO_TEST_PUBLISH_BARRIER", dir);
    }
    let out = daemon
        .current_dir(p)
        .args(["mount", "alpha", "--daemon", "--poll-ms", "40"])
        .output()
        .unwrap();
    assert!(out.status.success(), "mount --daemon failed: {out:?}");
    let diagnostics = || {
        let log = fs::read_to_string(p.join(".vepo/mounts/alpha.log"));
        let recovery = fs::read_to_string(p.join(".vepo/mounts/alpha.recovery"));
        format!("daemon log {log:?}, recovery {recovery:?}")
    };
    let mount_link = p.join(".vepo/mounts/alpha");
    assert!(
        fs::read_to_string(mount_link.join("src/which.ts"))
            .unwrap_or_default()
            .contains("'alpha'"),
        "expected alpha content in daemon mount"
    );

    // Switch the live mount in-place from `alpha` -> `beta` without reopening the path.
    let (rc_sw, out_sw, err_sw) =
        run_cmd(p, vepo_bin(), &["mount", "alpha", "--switch", "beta"], None);
    assert_eq!(rc_sw, 0, "mount --switch failed: {out_sw} {err_sw}");

    let sw_deadline = std::time::Instant::now() + std::time::Duration::from_secs(8);
    let mut switched_ok = false;
    while std::time::Instant::now() < sw_deadline {
        if let Ok(text) = fs::read_to_string(mount_link.join("src/which.ts")) {
            if text.contains("'beta'") {
                switched_ok = true;
                break;
            }
        }
        std::thread::sleep(std::time::Duration::from_millis(30));
    }
    assert!(switched_ok, "mount did not switch in-place to beta");

    if change_base {
        assert_eq!(
            run_cmd(&mount_link, "git", &["rev-parse", "HEAD"], None).1,
            run_cmd(p, "git", &["rev-parse", "HEAD"], None).1
        );
        assert_eq!(
            fs::read_to_string(mount_link.join("src/extra.ts")).unwrap(),
            "extra"
        );
    }
    // Verify human edits after switch lift into `beta` (not `alpha`).
    let path = mount_link.join("src/which.ts");
    if let Some(dir) = barrier {
        // Hold the daemon after it observed a truncated file, then finish the save.
        fs::write(dir.join("mount-observed.armed"), "").unwrap();
        fs::write(&path, "").unwrap();
        let reached = dir.join("mount-observed.reached");
        let deadline = std::time::Instant::now() + std::time::Duration::from_secs(8);
        while !reached.exists() && std::time::Instant::now() < deadline {
            std::thread::sleep(std::time::Duration::from_millis(20));
        }
        assert!(
            reached.exists(),
            "observation barrier missed: {}",
            diagnostics()
        );
    }
    let saved = "export const which = 'beta-edited';\n";
    fs::write(&path, saved).unwrap();
    if let Some(dir) = barrier {
        fs::write(dir.join("mount-observed.release"), "").unwrap();
    }
    let lift_deadline = std::time::Instant::now() + std::time::Duration::from_secs(8);
    loop {
        let (rc, content, err) = run_cmd(p, vepo_bin(), &["read", "beta", "src/which.ts"], None);
        if rc == 0 && content == saved {
            break;
        }
        assert!(
            std::time::Instant::now() < lift_deadline,
            "save after switch was not lifted into beta: read exited {rc}, stdout {content:?}, stderr {err:?}, {}",
            diagnostics()
        );
        std::thread::sleep(std::time::Duration::from_millis(40));
    }
    let (_, alpha_after, _) = run_cmd(p, vepo_bin(), &["read", "alpha", "src/which.ts"], None);
    assert!(
        alpha_after.contains("'alpha'"),
        "alpha should remain untouched after switching mount to beta"
    );

    #[cfg(unix)]
    let typed = (
        fs::metadata(mount_link.join("src/obsolete.ts")),
        fs::read_link(mount_link.join("src/alias")),
    );
    let (rc_unm, out_unm, err_unm) = run_cmd(p, vepo_bin(), &["unmount", "alpha"], None);
    assert_eq!(rc_unm, 0, "unmount failed: {out_unm} {err_unm}");
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        assert_ne!(typed.0.unwrap().permissions().mode() & 0o111, 0);
        assert_eq!(typed.1.unwrap(), Path::new("obsolete.ts"));
    }
}

#[test]
fn field_notes_regressions_dist_secret_out_of_tree_pnpm_bin_and_cli_ux() {
    let tmp = setup_repo();
    let p = tmp.path();

    // .gitignore with `dist/` followed by a `!` negation rule matching `*secret*`
    // (reproduces the ADR 0004 leak of `sdk/dist/bags/bag-http-secret.d.ts`!)
    fs::write(p.join(".gitignore"), "dist/\n!*secret*\n").unwrap();
    fs::create_dir_all(p.join("node_modules/.bin")).unwrap();
    fs::write(p.join("node_modules/.bin/yaml"), "#!/bin/sh\necho ok\n").unwrap();
    assert_eq!(run_cmd(p, "git", &["add", ".gitignore"], None).0, 0);
    assert_eq!(
        run_cmd(p, "git", &["commit", "-m", "add gitignore"], None).0,
        0
    );

    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "fn"], None).0, 0);

    // 1. Inside `vepo run`:
    //    - `node_modules/.bin/yaml` is writable (no Seatbelt EPERM!)
    //    - `pnpm_config_verify_deps_before_run=false` is auto-injected
    //    - `sdk/dist/bags/bag-http-secret.d.ts` is ignored as an artifact (NOT leaked into delta!)
    let script = r##"
set -e
test "$pnpm_config_verify_deps_before_run" = "false"
echo "# rewritten shim" >> node_modules/.bin/yaml
mkdir -p sdk/dist/bags
echo "export declare const s: string;" > sdk/dist/bags/bag-http-secret.d.ts
"##;
    let (rc, out, err) = run_cmd(
        p,
        vepo_bin(),
        &["run", "fn", "--", "sh", "-c", script],
        None,
    );
    assert_eq!(rc, 0, "vepo run failed: stdout={out} stderr={err}");

    // Out-of-tree skeleton: `<repo>/.vepo/skeletons` must NOT exist!
    assert!(
        !p.join(".vepo/skeletons").exists(),
        "skeletons must be stored out-of-tree to avoid host vitest double-discovery"
    );

    // `sdk/dist/bags/bag-http-secret.d.ts` must NOT be lifted into `fn`
    assert_ne!(
        run_cmd(
            p,
            vepo_bin(),
            &["read", "fn", "sdk/dist/bags/bag-http-secret.d.ts"],
            None
        )
        .0,
        0,
        "dist/*secret* file leaked into delta!"
    );

    // 2. CLI UX: `vepo read --lines`, `vepo grep [paths...]`, `vepo diff --stat`, `vepo rewind <d> 1`
    let (rc_lines, out_lines, _) = run_cmd(
        p,
        vepo_bin(),
        &["read", "fn", "src/lib.ts", "--lines", "2:2"],
        None,
    );
    assert_eq!(rc_lines, 0);
    assert_eq!(out_lines.trim(), "return a + b;");

    let (rc_grep, out_grep, _) =
        run_cmd(p, vepo_bin(), &["grep", "fn", "export", "src/lib.ts"], None);
    assert_eq!(rc_grep, 0);
    assert!(out_grep.contains("src/lib.ts") && !out_grep.contains("src/obsolete.ts"));

    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &[
                "edit",
                "fn",
                "src/lib.ts",
                "--replace",
                "return a + b;",
                "--with",
                "return a + b + 5;"
            ],
            None,
        )
        .0,
        0
    );
    let (rc_stat, out_stat, _) = run_cmd(p, vepo_bin(), &["diff", "fn", "--stat"], None);
    assert_eq!(rc_stat, 0);
    assert!(out_stat.contains("src/lib.ts") && out_stat.contains("1 file(s) changed"));

    // Positional `vepo rewind fn 1`
    let (rc_rew, _, err_rew) = run_cmd(p, vepo_bin(), &["rewind", "fn", "1"], None);
    assert_eq!(rc_rew, 0, "positional rewind failed: {err_rew}");
    let (_, after_rew, _) = run_cmd(p, vepo_bin(), &["read", "fn", "src/lib.ts"], None);
    assert!(after_rew.contains("return a + b;"));
}

#[test]
fn analysis_phase1_git_merge_parity_rebase_guard_add_decl_anchor_and_mv_edit() {
    let tmp = setup_repo();
    let p = tmp.path();

    // Seed lib.rs (with #[cfg(test)] mod tests) and app.py (with LIMIT and if __name__)
    fs::write(
        p.join("lib.rs"),
        "pub struct A {\n    pub x: i32,\n}\n\n#[cfg(test)]\nmod tests {\n    #[test]\n    fn test_one() {\n        assert_eq!(1, 1);\n    }\n}\n",
    )
    .unwrap();
    fs::write(
        p.join("app.py"),
        "LIMIT = 10\n\ndef one():\n    return 1\n\nif __name__ == \"__main__\":\n    print(one())\n",
    )
    .unwrap();
    assert_eq!(run_cmd(p, "git", &["add", "."], None).0, 0);
    assert_eq!(
        run_cmd(p, "git", &["commit", "-m", "seed rs and py"], None).0,
        0
    );

    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);

    // --- 1A: lib.rs — Agent A adds `#[derive(Clone)] pub struct Extra`, Agent B adds a test in `mod tests` ---
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "rs-a"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "rs-b"], None).0, 0);
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &[
                "edit",
                "rs-a",
                "lib.rs",
                "--replace",
                "pub struct A {\n    pub x: i32,\n}",
                "--with",
                "pub struct A {\n    pub x: i32,\n}\n\n#[derive(Clone)]\npub struct Extra {\n    pub z: i32,\n}",
            ],
            None,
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
                "rs-b",
                "lib.rs",
                "--replace",
                "    #[test]\n    fn test_one() {\n        assert_eq!(1, 1);\n    }",
                "--with",
                "    #[test]\n    fn test_one() {\n        assert_eq!(1, 1);\n    }\n\n    #[test]\n    fn test_two() {\n        assert_eq!(2, 2);\n    }",
            ],
            None,
        )
        .0,
        0
    );
    let (rc_rs, out_rs, err_rs) = run_cmd(
        p,
        vepo_bin(),
        &["compose", "rs-a", "rs-b", "--as", "rs-merged"],
        None,
    );
    assert_eq!(rc_rs, 0, "rs compose failed: {out_rs} {err_rs}");
    assert!(
        out_rs.contains("0 conflicts"),
        "expected 0 conflicts for lib.rs: {out_rs}"
    );
    let (_, rs_proj, _) = run_cmd(p, vepo_bin(), &["read", "rs-merged", "lib.rs"], None);
    assert!(
        rs_proj.contains("#[derive(Clone)]")
            && rs_proj.contains("pub struct Extra")
            && rs_proj.contains("fn test_two()"),
        "lib.rs merged output missing edits:\n{rs_proj}"
    );
    // 1C: Extra must stay BEFORE `#[cfg(test)] mod tests`, not jump to EOF!
    assert!(
        rs_proj.find("pub struct Extra").unwrap() < rs_proj.find("mod tests").unwrap(),
        "1C regression: Extra jumped past mod tests:\n{rs_proj}"
    );

    // --- 1A + 1C: app.py — Agent A changes `LIMIT = 20`, Agent B adds `def two()` right after `def one()` ---
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "py-a"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "py-b"], None).0, 0);
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &[
                "edit",
                "py-a",
                "app.py",
                "--replace",
                "LIMIT = 10",
                "--with",
                "LIMIT = 20"
            ],
            None,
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
                "py-b",
                "app.py",
                "--replace",
                "def one():\n    return 1",
                "--with",
                "def one():\n    return 1\n\ndef two():\n    return 2",
            ],
            None,
        )
        .0,
        0
    );
    let (rc_py, out_py, err_py) = run_cmd(
        p,
        vepo_bin(),
        &["compose", "py-a", "py-b", "--as", "py-merged"],
        None,
    );
    assert_eq!(rc_py, 0, "py compose failed: {out_py} {err_py}");
    assert!(
        out_py.contains("0 conflicts"),
        "expected 0 conflicts for app.py: {out_py}"
    );
    let (_, py_proj, _) = run_cmd(p, vepo_bin(), &["read", "py-merged", "app.py"], None);
    assert!(
        py_proj.contains("LIMIT = 20") && py_proj.contains("def two():"),
        "app.py merged output missing edits:\n{py_proj}"
    );
    assert!(
        py_proj.find("def two():").unwrap() < py_proj.find("if __name__").unwrap(),
        "1C regression: def two() jumped past if __name__:\n{py_proj}"
    );

    // --- 1D: `vepo mv` followed by `vepo edit` preserves RenameFile ---
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "mv-ed"], None).0, 0);
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["mv", "mv-ed", "src/lib.ts", "src/core.ts"],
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
                "mv-ed",
                "src/core.ts",
                "--replace",
                "return a + b;",
                "--with",
                "return a + b + 7;"
            ],
            None,
        )
        .0,
        0
    );
    let (_, diff_mv, _) = run_cmd(p, vepo_bin(), &["diff", "mv-ed", "--ops-only"], None);
    assert!(
        diff_mv.contains("file:rename"),
        "1D regression: RenameFile dropped after edit:\n{diff_mv}"
    );
    let (_, core_content, _) = run_cmd(p, vepo_bin(), &["read", "mv-ed", "src/core.ts"], None);
    assert!(core_content.contains("return a + b + 7;"));

    // --- 1B: `vepo rebase` MUST NOT silently drop upstream changes on Tier-3 PutBlob ---
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "t3"], None).0, 0);
    // Syntax error forces Tier-3 PutBlob
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "t3", "lib.rs", "--stdin"],
            Some("pub struct A {\n    pub x: i32,\n// broken brace\n"),
        )
        .0,
        0
    );
    // Upstream adds `pub y: i32` to `struct A`
    fs::write(
        p.join("lib.rs"),
        "pub struct A {\n    pub x: i32,\n    pub y: i32,\n}\n\n#[cfg(test)]\nmod tests {\n    #[test]\n    fn test_one() {\n        assert_eq!(1, 1);\n    }\n}\n",
    )
    .unwrap();
    assert_eq!(run_cmd(p, "git", &["add", "lib.rs"], None).0, 0);
    assert_eq!(
        run_cmd(p, "git", &["commit", "-m", "upstream adds y"], None).0,
        0
    );

    let (rc_reb, out_reb, _) = run_cmd(p, vepo_bin(), &["rebase", "t3", "--onto", "HEAD"], None);
    assert_eq!(rc_reb, 0);
    assert!(
        out_reb.contains("1 conflicts"),
        "1B regression: rebase silently dropped upstream field y on Tier-3 PutBlob! out={out_reb}"
    );
}

#[test]
fn phase2_warm_mtime_preservation_and_vepo_gc() {
    let tmp = setup_repo();
    let p = tmp.path();

    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "warm"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "other"], None).0, 0);
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &[
                "edit",
                "warm",
                "src/lib.ts",
                "--replace",
                "return a + b;",
                "--with",
                "return a + b + 42;",
            ],
            None,
        )
        .0,
        0
    );

    // Run 1 & Run 2 on the same delta: `src/lib.ts` mtime MUST stay identical (no rebuild trigger!)
    let mtime_cmd = "python3 -c \"import os; print(os.stat('src/lib.ts').st_mtime_ns)\"";
    let (rc1, m1, err1) = run_cmd(
        p,
        vepo_bin(),
        &["run", "warm", "--", "sh", "-c", mtime_cmd],
        None,
    );
    assert_eq!(rc1, 0, "run 1 failed: {err1}");
    std::thread::sleep(std::time::Duration::from_millis(25));
    let (rc2, m2, err2) = run_cmd(
        p,
        vepo_bin(),
        &["run", "warm", "--", "sh", "-c", mtime_cmd],
        None,
    );
    assert_eq!(rc2, 0, "run 2 failed: {err2}");
    assert_eq!(
        m1.trim(),
        m2.trim(),
        "Phase 2 regression: file mtime changed between consecutive runs on the same delta!"
    );

    // Switching to `other` on the same slot MUST cleanly restore `src/lib.ts` to base (no leakage!)
    let (rc3, out3, err3) = run_cmd(
        p,
        vepo_bin(),
        &["run", "other", "--", "cat", "src/lib.ts"],
        None,
    );
    assert_eq!(rc3, 0, "run other failed: {err3}");
    assert!(
        out3.contains("return a + b;") && !out3.contains("+ 42"),
        "cross-delta leak into `other`: {out3}"
    );

    // `vepo gc` cleans orphaned artifact dirs cleanly
    let orphan = p.join(".vepo/artifacts/deadbeef0000");
    fs::create_dir_all(&orphan).unwrap();
    fs::write(orphan.join("junk.js"), b"x").unwrap();
    let (rc_gc, out_gc, err_gc) = run_cmd(p, vepo_bin(), &["gc"], None);
    assert_eq!(rc_gc, 0, "vepo gc failed: {err_gc}");
    assert!(
        out_gc.contains("1 orphaned artifact"),
        "unexpected gc output: {out_gc}"
    );
    assert!(
        !orphan.exists(),
        "orphaned artifact dir should be removed by gc"
    );
}

#[test]
fn pr_append_compact_json_dist_sync_and_tsbuildinfo_invalidation() {
    let tmp = setup_repo();
    let p = tmp.path();

    let compact_json = "{\n  \"allow\": [\"read\", \"grep\"],\n  \"deny\": [\"rm\", \"sudo\"]\n}\n";
    fs::write(p.join("authority.json"), compact_json).unwrap();
    assert_eq!(run_cmd(p, "git", &["add", "authority.json"], None).0, 0);
    assert_eq!(
        run_cmd(p, "git", &["commit", "-m", "add compact json"], None).0,
        0
    );

    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "pr"], None).0, 0);

    // 1. Compact JSON edit preserves untouched single-line arrays byte-for-byte!
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &[
                "edit",
                "pr",
                "authority.json",
                "--replace",
                "\"allow\": [\"read\", \"grep\"]",
                "--with",
                "\"allow\": [\"read\", \"grep\", \"edit\"]",
            ],
            None,
        )
        .0,
        0
    );
    let (_, edited_json, _) = run_cmd(p, vepo_bin(), &["read", "pr", "authority.json"], None);
    assert_eq!(
        edited_json,
        "{\n  \"allow\": [\"read\", \"grep\", \"edit\"],\n  \"deny\": [\"rm\", \"sudo\"]\n}\n",
        "compact JSON was reformatted!"
    );

    // 2. `vepo export --append` creates a fast-forward follow-up commit on an existing PR branch!
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["export", "pr", "--branch", "work/pr-1", "-m", "commit 1"],
            None,
        )
        .0,
        0
    );
    let (_, c1_out, _) = run_cmd(p, "git", &["rev-parse", "work/pr-1"], None);
    let c1 = c1_out.trim().to_string();

    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &[
                "edit",
                "pr",
                "src/lib.ts",
                "--replace",
                "return a + b;",
                "--with",
                "return a + b + 3;",
            ],
            None,
        )
        .0,
        0
    );
    assert_ne!(
        run_cmd(
            p,
            vepo_bin(),
            &["export", "pr", "--branch", "work/pr-1", "-m", "commit 2"],
            None,
        )
        .0,
        0
    );
    let (rc_app, out_app, err_app) = run_cmd(
        p,
        vepo_bin(),
        &[
            "export",
            "pr",
            "--branch",
            "work/pr-1",
            "--append",
            "-m",
            "review fix",
        ],
        None,
    );
    assert_eq!(rc_app, 0, "export --append failed: {out_app} {err_app}");
    let (_, parent_out, _) = run_cmd(p, "git", &["rev-parse", "work/pr-1^"], None);
    assert_eq!(
        parent_out.trim(),
        c1,
        "export --append must set existing branch tip as parent!"
    );

    // 3. Warm slot syncs host `dist/` built AFTER initial skeleton warm-up!
    assert_eq!(
        run_cmd(p, vepo_bin(), &["run", "pr", "--", "/usr/bin/true"], None).0,
        0
    );
    fs::create_dir_all(p.join("sdk/dist")).unwrap();
    fs::write(p.join("sdk/dist/index.js"), "export const built = 1;\n").unwrap();
    let (rc_dist, _, err_dist) = run_cmd(
        p,
        vepo_bin(),
        &["run", "pr", "--", "test", "-f", "sdk/dist/index.js"],
        None,
    );
    assert_eq!(
        rc_dist, 0,
        "host sdk/dist/ was not synced into warm slot: {err_dist}"
    );
}

#[test]
fn review_2007_all_seven_correctness_regressions() {
    let tmp = setup_repo();
    let p = tmp.path();

    // Seed fixtures for JSON, dirty-host, and append tests
    fs::write(
        p.join("cfg.json"),
        "{\n  \"group\": {\n    \"flag\": false,\n    \"other\": 1\n  },\n  \"count\": 1\n}\n",
    )
    .unwrap();
    fs::write(p.join("dirty.txt"), "COMMITTED_BASE\n").unwrap();
    fs::write(p.join(".gitignore"), "dist/\n").unwrap();
    run_cmd(p, "git", &["add", "-A"], None);
    run_cmd(
        p,
        "git",
        &["commit", "-m", "add review regression fixtures"],
        None,
    );
    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);

    // --- Bug #1: Conflicted ref verify refusal + conflict preservation across unrelated edits ---
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "c1"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "c2"], None).0, 0);
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &[
                "edit",
                "c1",
                "src/lib.ts",
                "--replace",
                "return a + b;",
                "--with",
                "return a + b + 1;"
            ],
            None,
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
                "src/lib.ts",
                "--replace",
                "return a + b;",
                "--with",
                "return a + b + 2;"
            ],
            None,
        )
        .0,
        0
    );
    let (rc_cmp, out_cmp, _) = run_cmd(
        p,
        vepo_bin(),
        &["compose", "c1", "c2", "--as", "conflicted"],
        None,
    );
    assert_eq!(rc_cmp, 0);
    assert!(
        out_cmp.contains("1 conflicts"),
        "expected 1 conflict: {out_cmp}"
    );

    // `vepo verify` on a single conflicted ref MUST refuse with exit code 2
    let (rc_ver, _, err_ver) = run_cmd(
        p,
        vepo_bin(),
        &["verify", "conflicted", "--", "/usr/bin/true"],
        None,
    );
    assert_eq!(
        rc_ver, 2,
        "vepo verify must reject conflicted ref with exit 2: {err_ver}"
    );

    // An unrelated edit on `conflicted` MUST preserve existing conflicts!
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "conflicted", "unrelated.txt", "--stdin"],
            Some("hello\n")
        )
        .0,
        0
    );
    let (rc_ver2, _, _) = run_cmd(
        p,
        vepo_bin(),
        &["verify", "conflicted", "--", "/usr/bin/true"],
        None,
    );
    assert_eq!(
        rc_ver2, 2,
        "unrelated edit must NOT drop existing conflicts!"
    );
    let (rc_exp_bad, _, _) = run_cmd(
        p,
        vepo_bin(),
        &[
            "export",
            "conflicted",
            "--branch",
            "should-fail",
            "-m",
            "fail",
        ],
        None,
    );
    assert_ne!(
        rc_exp_bad, 0,
        "export must still refuse conflicted delta after unrelated edit"
    );

    // --- Bug #2: Stacked parent + child compose fast-forwards without false conflict ---
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "stack-parent"], None).0, 0);
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "stack-parent", "stack.txt", "--stdin"],
            Some("v1\n")
        )
        .0,
        0
    );
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["fork", "stack-parent", "stack-child"],
            None
        )
        .0,
        0
    );
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "stack-child", "stack.txt", "--stdin"],
            Some("v2\n")
        )
        .0,
        0
    );
    let (rc_st, out_st, err_st) = run_cmd(
        p,
        vepo_bin(),
        &[
            "compose",
            "stack-parent",
            "stack-child",
            "--as",
            "stack-merged",
        ],
        None,
    );
    assert_eq!(rc_st, 0, "stacked compose failed: {err_st}");
    assert!(
        out_st.contains("0 conflicts"),
        "stacked compose must fast-forward cleanly: {out_st}"
    );
    let (_, stack_val, _) = run_cmd(p, vepo_bin(), &["read", "stack-merged", "stack.txt"], None);
    assert_eq!(stack_val, "v2\n");

    // --- Bug #3a: JSON DeleteKey(/group) vs SetKey(/group/flag) overlapping pointer conflict ---
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "j-del"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "j-set"], None).0, 0);
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "j-del", "cfg.json", "--stdin"],
            Some("{\n  \"count\": 1\n}\n")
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
                "j-set",
                "cfg.json",
                "--replace",
                "\"flag\": false",
                "--with",
                "\"flag\": true"
            ],
            None,
        )
        .0,
        0
    );
    let (rc_j, out_j, _) = run_cmd(
        p,
        vepo_bin(),
        &["compose", "j-del", "j-set", "--as", "j-merged"],
        None,
    );
    assert_eq!(rc_j, 0);
    assert!(
        out_j.contains("1 conflicts"),
        "DeleteKey(/group) vs SetKey(/group/flag) must conflict: {out_j}"
    );

    // --- Bug #3b: JSON same-key rebase drift (1->2 vs upstream 1->3) must conflict ---
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "j-reb"], None).0, 0);
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &[
                "edit",
                "j-reb",
                "cfg.json",
                "--replace",
                "\"count\": 1",
                "--with",
                "\"count\": 2"
            ],
            None,
        )
        .0,
        0
    );
    let orig_head = run_cmd(p, "git", &["rev-parse", "HEAD"], None)
        .1
        .trim()
        .to_string();
    fs::write(
        p.join("cfg.json"),
        "{\n  \"group\": {\n    \"flag\": false,\n    \"other\": 1\n  },\n  \"count\": 3\n}\n",
    )
    .unwrap();
    run_cmd(p, "git", &["add", "cfg.json"], None);
    run_cmd(p, "git", &["commit", "-m", "upstream count=3"], None);
    let (rc_reb, out_reb, err_reb) =
        run_cmd(p, vepo_bin(), &["rebase", "j-reb", "--onto", "HEAD"], None);
    assert_eq!(rc_reb, 0, "rebase failed: {err_reb}");
    assert!(
        out_reb.contains("1 conflicts"),
        "JSON rebase drift 1->2 onto 1->3 must conflict: {out_reb}"
    );
    // Reset HEAD back to orig_head for remaining checks
    run_cmd(p, "git", &["reset", "--hard", &orig_head], None);

    // --- Bug #4: Dirty host tracked file must NOT leak into mac-skeleton slot ---
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "clean-slot"], None).0, 0);
    fs::write(p.join("dirty.txt"), "HOST_DIRTY_UNCOMMITTED\n").unwrap();
    let (rc_d1, out_d1, err_d1) = run_cmd(
        p,
        vepo_bin(),
        &["run", "clean-slot", "--", "cat", "dirty.txt"],
        None,
    );
    assert_eq!(rc_d1, 0, "run 1 failed: {err_d1}");
    assert_eq!(
        out_d1, "COMMITTED_BASE\n",
        "dirty host tracked file leaked into slot!"
    );
    // Restore dirty.txt on host
    run_cmd(p, "git", &["checkout", "--", "dirty.txt"], None);

    // --- Bug #5: Repeated dist/out artifact persistence across 4 runs + delete does not resurrect ---
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "art-delta"], None).0, 0);
    let (rc_a1, _, err_a1) = run_cmd(
        p,
        vepo_bin(),
        &[
            "run",
            "art-delta",
            "--",
            "sh",
            "-c",
            "mkdir -p dist && printf v1 > dist/out.js",
        ],
        None,
    );
    assert_eq!(rc_a1, 0, "art run 1 failed: {err_a1}");
    for run_num in 2..=4 {
        let (rc_a, out_a, err_a) = run_cmd(
            p,
            vepo_bin(),
            &["run", "art-delta", "--", "cat", "dist/out.js"],
            None,
        );
        assert_eq!(
            rc_a, 0,
            "art run {run_num} failed (artifact disappeared!): {err_a}"
        );
        assert_eq!(out_a, "v1", "art run {run_num} wrong content");
    }
    // Deleting dist/out.js must not resurrect on the next run
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["run", "art-delta", "--", "rm", "dist/out.js"],
            None
        )
        .0,
        0
    );
    let (rc_gone, _, _) = run_cmd(
        p,
        vepo_bin(),
        &["run", "art-delta", "--", "test", "-f", "dist/out.js"],
        None,
    );
    assert_ne!(
        rc_gone, 0,
        "deleted dist/out.js resurrected from artifact cache!"
    );

    // --- Bug #6: Concurrent `{{slot}}` .env rendering gets distinct slot IDs ---
    fs::write(p.join("vepo.toml"), "[env]\nSLOT_PORT = \"50{{slot}}\"\n").unwrap();
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "env-a"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "env-b"], None).0, 0);
    let p_a = p.to_path_buf();
    let p_b = p.to_path_buf();
    let t_a = std::thread::spawn(move || {
        run_cmd(
            &p_a,
            vepo_bin(),
            &[
                "run",
                "--no-capture",
                "env-a",
                "--",
                "sh",
                "-c",
                "sleep 0.3 && cat .env",
            ],
            None,
        )
    });
    let t_b = std::thread::spawn(move || {
        run_cmd(
            &p_b,
            vepo_bin(),
            &[
                "run",
                "--no-capture",
                "env-b",
                "--",
                "sh",
                "-c",
                "sleep 0.3 && cat .env",
            ],
            None,
        )
    });
    let (rc_ea, out_ea, err_ea) = t_a.join().unwrap();
    let (rc_eb, out_eb, err_eb) = t_b.join().unwrap();
    assert_eq!(rc_ea, 0, "env-a failed: {err_ea}");
    assert_eq!(rc_eb, 0, "env-b failed: {err_eb}");
    assert_ne!(
        out_ea.trim(),
        out_eb.trim(),
        "concurrent runs rendered identical {{slot}} in .env: `{out_ea}` vs `{out_eb}`"
    );

    // --- Bug #7: `export --append` with independent Delta B preserves Delta A's file ---
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "app-a"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "app-b"], None).0, 0);
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "app-a", "only_a.txt", "--stdin"],
            Some("from-a\n")
        )
        .0,
        0
    );
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "app-b", "only_b.txt", "--stdin"],
            Some("from-b\n")
        )
        .0,
        0
    );
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["export", "app-a", "--branch", "pr-indep", "-m", "commit A"],
            None
        )
        .0,
        0
    );
    let (rc_ab, _, err_ab) = run_cmd(
        p,
        vepo_bin(),
        &[
            "export", "app-b", "--branch", "pr-indep", "--append", "-m", "commit B",
        ],
        None,
    );
    assert_eq!(rc_ab, 0, "export --append failed: {err_ab}");
    let (rc_sa, out_sa, _) = run_cmd(p, "git", &["show", "pr-indep:only_a.txt"], None);
    let (rc_sb, out_sb, _) = run_cmd(p, "git", &["show", "pr-indep:only_b.txt"], None);
    assert_eq!(
        rc_sa, 0,
        "export --append dropped Delta A's file only_a.txt!"
    );
    assert_eq!(
        rc_sb, 0,
        "export --append missing Delta B's file only_b.txt!"
    );
    assert_eq!(out_sa, "from-a\n");
    assert_eq!(out_sb, "from-b\n");

    // --- CLI UX: `vepo read -n 1:1` and `vepo diff <d> [path]` ---
    let (rc_rn, out_rn, err_rn) = run_cmd(
        p,
        vepo_bin(),
        &["read", "app-a", "only_a.txt", "-n", "1:1"],
        None,
    );
    assert_eq!(rc_rn, 0, "vepo read -n failed: {err_rn}");
    assert!(
        out_rn.contains("from-a"),
        "unexpected read -n output: {out_rn}"
    );

    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "app-a", "other_a.txt", "--stdin"],
            Some("other\n")
        )
        .0,
        0
    );
    let (rc_df, out_df, err_df) = run_cmd(
        p,
        vepo_bin(),
        &["diff", "app-a", "only_a.txt", "--stat"],
        None,
    );
    assert_eq!(rc_df, 0, "vepo diff <path> failed: {err_df}");
    assert!(
        out_df.contains("only_a.txt") && !out_df.contains("other_a.txt"),
        "diff path filter failed: {out_df}"
    );
}

#[test]
fn assessment_2018_linked_worktree_ref_guard_manifest_sync_and_gc() {
    let tmp = setup_repo();
    let p = tmp.path();
    let base_v1 = run_cmd(p, "git", &["rev-parse", "HEAD"], None)
        .1
        .trim()
        .to_string();

    // Advance main to v2
    fs::write(p.join("src/v2.ts"), "export const v = 2;\n").unwrap();
    run_cmd(p, "git", &["add", "src/v2.ts"], None);
    run_cmd(p, "git", &["commit", "-m", "v2"], None);
    let head_v2 = run_cmd(p, "git", &["rev-parse", "HEAD"], None)
        .1
        .trim()
        .to_string();
    assert_ne!(base_v1, head_v2);

    // 1. Linked worktree `.git` pointer file: a delta pinned to older `base_v1` inside a
    //    linked worktree MUST report `base_v1` (NOT `head_v2`) from `git rev-parse HEAD`!
    let wt_dir = TempDir::new().unwrap();
    let wt_path = wt_dir.path().join("linked-wt");
    let (rc_wt, _, err_wt) = run_cmd(
        p,
        "git",
        &[
            "worktree",
            "add",
            "-b",
            "wt-branch",
            wt_path.to_str().unwrap(),
            "HEAD",
        ],
        None,
    );
    assert_eq!(rc_wt, 0, "git worktree add failed: {err_wt}");
    assert!(
        wt_path.join(".git").is_file(),
        "expected linked worktree .git pointer file"
    );

    assert_eq!(run_cmd(&wt_path, vepo_bin(), &["init"], None).0, 0);
    assert_eq!(
        run_cmd(
            &wt_path,
            vepo_bin(),
            &["new", "pinned-old", "--base", &base_v1],
            None,
        )
        .0,
        0
    );
    let (rc_gh, out_gh, err_gh) = run_cmd(
        &wt_path,
        vepo_bin(),
        &[
            "run",
            "--no-capture",
            "pinned-old",
            "--",
            "git",
            "rev-parse",
            "HEAD",
        ],
        None,
    );
    assert_eq!(
        rc_gh, 0,
        "git rev-parse HEAD inside linked-wt slot failed: {err_gh}"
    );
    assert_eq!(
        out_gh.trim(),
        base_v1,
        "linked worktree slot reported wrong HEAD (leaked host worktree HEAD {head_v2})!"
    );

    // 2. `vepo new` and `vepo fork` refuse occupied ref names without `--force`
    let (rc_dup_new, _, _) = run_cmd(&wt_path, vepo_bin(), &["new", "pinned-old"], None);
    assert_ne!(
        rc_dup_new, 0,
        "vepo new must refuse occupied ref without --force"
    );
    assert_eq!(
        run_cmd(
            &wt_path,
            vepo_bin(),
            &["new", "pinned-old", "--force"],
            None,
        )
        .0,
        0
    );
    assert_eq!(run_cmd(&wt_path, vepo_bin(), &["new", "other"], None).0, 0);
    let (rc_dup_fork, _, _) = run_cmd(&wt_path, vepo_bin(), &["fork", "pinned-old", "other"], None);
    assert_ne!(
        rc_dup_fork, 0,
        "vepo fork must refuse occupied ref without --force"
    );
    assert_eq!(
        run_cmd(
            &wt_path,
            vepo_bin(),
            &["fork", "pinned-old", "other", "--force"],
            None,
        )
        .0,
        0
    );

    // 3. `COMPOSE_PROJECT_NAME`, `VEPO_DELTA_ID`, `VEPO_BASE_OID`, and `--manifest` JSON
    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "mf"], None).0, 0);
    let manifest_out = p.join(".vepo/test-manifest.json");
    let (rc_mf, out_mf, err_mf) = run_cmd(
        p,
        vepo_bin(),
        &[
            "run",
            "--no-capture",
            "--manifest",
            manifest_out.to_str().unwrap(),
            "mf",
            "--",
            "sh",
            "-c",
            "printf '%s|%s|%s' \"$COMPOSE_PROJECT_NAME\" \"$VEPO_BASE_OID\" \"$VEPO_MANIFEST\"",
        ],
        None,
    );
    assert_eq!(rc_mf, 0, "manifest run failed: {err_mf}");
    let parts: Vec<&str> = out_mf.split('|').collect();
    assert_eq!(parts.len(), 3);
    assert!(parts[0].starts_with("vepo-") && parts[0].contains("-slot-"));
    assert_eq!(parts[1], head_v2);
    assert_eq!(parts[2], manifest_out.to_str().unwrap());
    let mf_json: serde_json::Value =
        serde_json::from_str(&fs::read_to_string(&manifest_out).unwrap()).unwrap();
    assert_eq!(mf_json["delta_name"], "mf");
    assert_eq!(mf_json["base_oid"], head_v2);
    assert_eq!(mf_json["compose_project"], parts[0]);

    // 4. Warm-slot `sync_files` refreshes host local config changes without capturing them
    fs::write(p.join("vepo.toml"), "sync_files = [\"local.ini\"]\n").unwrap();
    fs::write(p.join("local.ini"), "mode=alpha\n").unwrap();
    let (rc_s1, out_s1, err_s1) = run_cmd(
        p,
        vepo_bin(),
        &["run", "mf", "--", "cat", "local.ini"],
        None,
    );
    assert_eq!(rc_s1, 0, "sync run 1 failed: {err_s1}");
    assert_eq!(out_s1, "mode=alpha\n");
    fs::write(p.join("local.ini"), "mode=beta\n").unwrap();
    let (rc_s2, out_s2, err_s2) = run_cmd(
        p,
        vepo_bin(),
        &["run", "mf", "--", "cat", "local.ini"],
        None,
    );
    assert_eq!(rc_s2, 0, "sync run 2 failed: {err_s2}");
    assert_eq!(
        out_s2, "mode=beta\n",
        "warm slot did not refresh sync_files local.ini!"
    );

    // 5. `vepo gc --dry-run` reports without deleting, then `vepo gc` deletes
    let orphan_art = p.join(".vepo/artifacts/deadbeef0000");
    fs::create_dir_all(&orphan_art).unwrap();
    fs::write(orphan_art.join("x"), "1").unwrap();
    let (rc_gd, out_gd, err_gd) = run_cmd(p, vepo_bin(), &["gc", "--dry-run"], None);
    assert_eq!(rc_gd, 0, "gc --dry-run failed: {err_gd}");
    assert!(
        out_gd.contains("GC dry-run: would remove"),
        "unexpected dry-run output: {out_gd}"
    );
    assert!(
        orphan_art.exists(),
        "gc --dry-run deleted orphan artifact dir!"
    );
    let (rc_gc, _, err_gc) = run_cmd(p, vepo_bin(), &["gc"], None);
    assert_eq!(rc_gc, 0, "gc failed: {err_gc}");
    assert!(
        !orphan_art.exists(),
        "gc failed to remove orphan artifact dir!"
    );
}

#[test]
fn cli_guarded_fork_is_atomic_and_children_advance_independently() {
    let dir = setup_repo();
    let p = dir.path();
    let ok = |args: &[&str], input: Option<&str>| {
        let (rc, out, err) = run_cmd(p, vepo_bin(), args, input);
        assert_eq!(rc, 0, "{args:?}: {err}");
        out
    };
    ok(&["init"], None);
    ok(&["new", "parent"], None);
    let store = vepo_core::VepoStore::open_readonly(p).unwrap();
    let stale = store.resolve("parent").unwrap().id.0;
    ok(&["fork", "parent", "occupied"], None);
    ok(&["edit", "parent", "flag.txt", "--stdin"], Some("shared\n"));
    let head = store.resolve("parent").unwrap().id.0;
    assert_ne!(head, stale);

    // A bad later destination must leave even the first destination unpublished.
    let before = store.list_refs().unwrap();
    let reject = |args: &[&str]| {
        let (rc, _, err) = run_cmd(p, vepo_bin(), args, None);
        assert!(rc > 0, "expected failure for {args:?}: {err}");
        assert_eq!(store.list_refs().unwrap(), before, "{args:?}");
    };
    reject(&["fork", "parent", "first", "occupied"]);
    reject(&["fork", "parent", "first", "first"]);
    reject(&["fork", "parent", "first", "../invalid"]);
    reject(&[
        "fork",
        "parent",
        "first",
        "second",
        "--expected-delta-id",
        &stale,
    ]);
    reject(&["fork", "parent", "first", "second", "--force"]);
    reject(&[
        "fork",
        "parent",
        "occupied",
        "--force",
        "--expected-delta-id",
        &head,
    ]);

    let out = ok(
        &[
            "fork",
            "parent",
            "zeta",
            "alpha",
            "--expected-delta-id",
            &head,
            "--json",
        ],
        None,
    );
    assert_eq!(
        serde_json::from_str::<serde_json::Value>(&out).unwrap(),
        serde_json::json!({"from": "parent", "delta_id": head, "names": ["zeta", "alpha"]})
    );
    for (name, content) in [("zeta", "one\n"), ("alpha", "two\n")] {
        assert_eq!(store.resolve(name).unwrap().id.0, head);
        ok(
            &[
                "edit",
                name,
                "flag.txt",
                "--stdin",
                "--expected-delta-id",
                &head,
            ],
            Some(content),
        );
    }
    for (name, content) in [
        ("parent", "shared\n"),
        ("zeta", "one\n"),
        ("alpha", "two\n"),
    ] {
        assert_eq!(ok(&["read", name, "flag.txt"], None), content);
    }
}

#[test]
fn phase1_lca_sibling_revert_symmetry_and_selective_op_log_undo() {
    let tmp = setup_repo();
    let p = tmp.path();

    fs::write(p.join("flag.txt"), "off\n").unwrap();
    fs::write(
        p.join("cfg.json"),
        "{\n  \"enabled\": false,\n  \"name\": \"base\"\n}\n",
    )
    .unwrap();
    run_cmd(p, "git", &["add", "-A"], None);
    run_cmd(p, "git", &["commit", "-m", "add flag and cfg"], None);
    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);

    // Parent changes flag off->on (Tier 2/3) and cfg.json enabled false->true (Tier 1)
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "parent"], None).0, 0);
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "parent", "flag.txt", "--stdin"],
            Some("on\n")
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
                "parent",
                "cfg.json",
                "--replace",
                "\"enabled\": false",
                "--with",
                "\"enabled\": true"
            ],
            None,
        )
        .0,
        0
    );

    // Alice and Bob fork parent: Alice reverts BOTH changes back to base; Bob adds unrelated.txt
    assert_eq!(
        run_cmd(p, vepo_bin(), &["fork", "parent", "alice"], None).0,
        0
    );
    assert_eq!(
        run_cmd(p, vepo_bin(), &["fork", "parent", "bob"], None).0,
        0
    );
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "alice", "flag.txt", "--stdin"],
            Some("off\n")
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
                "alice",
                "cfg.json",
                "--replace",
                "\"enabled\": true",
                "--with",
                "\"enabled\": false"
            ],
            None,
        )
        .0,
        0
    );
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "bob", "unrelated.txt", "--stdin"],
            Some("bob-file\n")
        )
        .0,
        0
    );

    // Composing in EITHER order MUST report 0 conflicts and preserve Alice's reverts + Bob's file!
    let (rc_ab, out_ab, err_ab) = run_cmd(
        p,
        vepo_bin(),
        &["compose", "alice", "bob", "--as", "ab"],
        None,
    );
    assert_eq!(rc_ab, 0, "compose alice bob failed: {err_ab}");
    assert!(
        out_ab.contains("0 conflicts"),
        "expected 0 conflicts for alice+bob: {out_ab}"
    );

    let (rc_ba, out_ba, err_ba) = run_cmd(
        p,
        vepo_bin(),
        &["compose", "bob", "alice", "--as", "ba"],
        None,
    );
    assert_eq!(rc_ba, 0, "compose bob alice failed: {err_ba}");
    assert!(
        out_ba.contains("0 conflicts"),
        "expected 0 conflicts for bob+alice: {out_ba}"
    );

    for target in ["ab", "ba"] {
        let (_, flag_v, _) = run_cmd(p, vepo_bin(), &["read", target, "flag.txt"], None);
        let (_, cfg_v, _) = run_cmd(p, vepo_bin(), &["read", target, "cfg.json"], None);
        let (_, unrel_v, _) = run_cmd(p, vepo_bin(), &["read", target, "unrelated.txt"], None);
        assert_eq!(flag_v, "off\n", "{target} resurrected parent's flag=on!");
        assert!(
            cfg_v.contains("\"enabled\": false"),
            "{target} resurrected parent's cfg.json enabled=true: {cfg_v}"
        );
        assert_eq!(unrel_v, "bob-file\n", "{target} lost bob's unrelated.txt!");
    }

    // 3-sibling fan-out: Dave also forks parent and adds dave.txt
    assert_eq!(
        run_cmd(p, vepo_bin(), &["fork", "parent", "dave"], None).0,
        0
    );
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "dave", "dave.txt", "--stdin"],
            Some("dave-file\n")
        )
        .0,
        0
    );
    let (rc_3, out_3, _) = run_cmd(
        p,
        vepo_bin(),
        &["compose", "bob", "dave", "alice", "--as", "tri"],
        None,
    );
    assert_eq!(rc_3, 0);
    assert!(
        out_3.contains("0 conflicts"),
        "3-sibling compose failed: {out_3}"
    );
    assert_eq!(
        run_cmd(p, vepo_bin(), &["read", "tri", "flag.txt"], None).1,
        "off\n"
    );
    assert_eq!(
        run_cmd(p, vepo_bin(), &["read", "tri", "unrelated.txt"], None).1,
        "bob-file\n"
    );
    assert_eq!(
        run_cmd(p, vepo_bin(), &["read", "tri", "dave.txt"], None).1,
        "dave-file\n"
    );

    // Divergent revert vs modify: Charlie forks parent and changes flag.txt to debug
    assert_eq!(
        run_cmd(p, vepo_bin(), &["fork", "parent", "charlie"], None).0,
        0
    );
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "charlie", "flag.txt", "--stdin"],
            Some("debug\n")
        )
        .0,
        0
    );
    let (rc_ac, out_ac, _) = run_cmd(
        p,
        vepo_bin(),
        &["compose", "alice", "charlie", "--as", "ac"],
        None,
    );
    let (rc_ca, out_ca, _) = run_cmd(
        p,
        vepo_bin(),
        &["compose", "charlie", "alice", "--as", "ca"],
        None,
    );
    assert_eq!(rc_ac, 0);
    assert_eq!(rc_ca, 0);
    assert!(
        out_ac.contains("1 conflicts"),
        "alice+charlie must conflict: {out_ac}"
    );
    assert!(
        out_ca.contains("1 conflicts"),
        "charlie+alice must conflict: {out_ca}"
    );

    // --- `vepo op log` and selective `vepo undo` ---
    assert_eq!(run_cmd(p, vepo_bin(), &["drop", "bob"], None).0, 0);
    // Another agent makes later edits on `dave`
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "dave", "dave2.txt", "--stdin"],
            Some("later\n")
        )
        .0,
        0
    );
    let (rc_log, out_log, err_log) = run_cmd(
        p,
        vepo_bin(),
        &["op", "log", "--ref", "bob", "--json"],
        None,
    );
    assert_eq!(rc_log, 0, "op log failed: {err_log}");
    let entries: Vec<serde_json::Value> = serde_json::from_str(&out_log).unwrap();
    assert_eq!(entries[0]["action"], "delete");
    assert_eq!(entries[0]["ref_name"], "bob");

    // Selective undo restores `bob` without disturbing `dave`'s later work!
    let (rc_u, _, err_u) = run_cmd(p, vepo_bin(), &["undo", "--ref", "bob"], None);
    assert_eq!(rc_u, 0, "undo --ref bob failed: {err_u}");
    assert_eq!(
        run_cmd(p, vepo_bin(), &["read", "bob", "unrelated.txt"], None).1,
        "bob-file\n"
    );
    assert_eq!(
        run_cmd(p, vepo_bin(), &["read", "dave", "dave2.txt"], None).1,
        "later\n"
    );

    // CAS guard on stale op_id: advance `bob` further, then undoing an older op_id without --force MUST fail
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "bob", "bob2.txt", "--stdin"],
            Some("v2\n")
        )
        .0,
        0
    );
    let old_op_id = entries[1]["id"].as_i64().unwrap().to_string();
    let (rc_stale, _, _) = run_cmd(p, vepo_bin(), &["undo", &old_op_id], None);
    assert_ne!(
        rc_stale, 0,
        "undoing a stale op_id without --force must fail CAS check"
    );
}

#[test]
fn field_report_json_key_order_grep_truncation_ls_and_ro_head_without_init() {
    let tmp = setup_repo();
    let p = tmp.path();

    // Sorted JSON manifest (like workspace-entries.json)
    fs::write(
        p.join("workspace-entries.json"),
        "{\n  \"alpha\": 1,\n  \"zeta\": 2\n}\n",
    )
    .unwrap();
    run_cmd(p, "git", &["add", "workspace-entries.json"], None);
    run_cmd(p, "git", &["commit", "-m", "add sorted json"], None);

    // 1. Read-only HEAD target works BEFORE `vepo init` for read, grep, symbols, and ls!
    let (rc_r, out_r, err_r) = run_cmd(
        p,
        vepo_bin(),
        &["read", "HEAD", "workspace-entries.json"],
        None,
    );
    assert_eq!(rc_r, 0, "vepo read HEAD without init failed: {err_r}");
    assert!(out_r.contains("\"alpha\": 1"));

    let (rc_ls, out_ls, err_ls) = run_cmd(p, vepo_bin(), &["ls", "HEAD", "src"], None);
    assert_eq!(rc_ls, 0, "vepo ls HEAD src without init failed: {err_ls}");
    assert!(out_ls.contains("src/lib.ts") && !out_ls.contains("workspace-entries.json"));

    let (rc_g, _, err_g) = run_cmd(
        p,
        vepo_bin(),
        &["grep", "HEAD", "export", "--max", "1"],
        None,
    );
    assert_eq!(rc_g, 0, "vepo grep HEAD failed: {err_g}");
    assert!(
        err_g.contains("[vepo grep] truncated at 1 matches"),
        "expected truncation footer on stderr, got: {err_g}"
    );

    // 2. JSON middle-key insertion preserves alphabetical order (does NOT append to end!)
    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "sorted"], None).0, 0);
    let edited_json = "{\n  \"alpha\": 1,\n  \"middle\": 3,\n  \"zeta\": 2\n}\n";
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "sorted", "workspace-entries.json", "--stdin"],
            Some(edited_json),
        )
        .0,
        0
    );
    let (_, read_back, _) = run_cmd(
        p,
        vepo_bin(),
        &["read", "sorted", "workspace-entries.json"],
        None,
    );
    assert_eq!(
        read_back, edited_json,
        "JSON middle-key insertion broke alphabetical order:\n{read_back}"
    );

    // 3. `vepo run --no-capture HEAD` works directly on a Git branch/rev
    let (rc_run, out_run, err_run) = run_cmd(
        p,
        vepo_bin(),
        &[
            "run",
            "--no-capture",
            "HEAD",
            "--",
            "cat",
            "workspace-entries.json",
        ],
        None,
    );
    assert_eq!(rc_run, 0, "vepo run --no-capture HEAD failed: {err_run}");
    assert!(out_run.contains("\"alpha\": 1"));
}

#[test]
fn phase2_leased_execution_checkpoint_clean_next_lease_and_gc_all() {
    let tmp = setup_repo();
    let p = tmp.path();

    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "feat"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "clean-peer"], None).0, 0);

    // 1. Start a leased execution session for `feat`
    let (rc_ls, out_ls, err_ls) = run_cmd(p, vepo_bin(), &["lease", "start", "feat"], None);
    assert_eq!(rc_ls, 0, "lease start failed: {err_ls}");
    assert!(
        out_ls.contains("Leased `feat`"),
        "unexpected lease start output: {out_ls}"
    );

    let (rc_list, out_list, _) = run_cmd(p, vepo_bin(), &["lease", "ls"], None);
    assert_eq!(rc_list, 0);
    assert!(
        out_list.contains("feat"),
        "lease ls missing feat: {out_list}"
    );

    // 2. Run a format -> test -> typecheck style sequence inside the leased slot
    // Step A: command writes a source file + an ignored temp file, captured via FSEvents!
    let (rc_fmt, _, err_fmt) = run_cmd(
        p,
        vepo_bin(),
        &[
            "run",
            "feat",
            "--",
            "sh",
            "-c",
            "printf 'export const formatted = 1;\n' > src/formatted.ts && printf 'scratch' > scratch.tmp",
        ],
        None,
    );
    assert_eq!(rc_fmt, 0, "leased run 1 failed: {err_fmt}");
    assert!(
        err_fmt.contains("lease=slot-"),
        "expected lease fast-path: {err_fmt}"
    );

    // Verify `src/formatted.ts` was lifted into `feat`!
    let (rc_read, out_read, err_read) =
        run_cmd(p, vepo_bin(), &["read", "feat", "src/formatted.ts"], None);
    assert_eq!(rc_read, 0, "lifted file not found in delta: {err_read}");
    assert_eq!(out_read, "export const formatted = 1;\n");

    // Step B: external `vepo edit` syncs incrementally into the leased slot on the next `vepo run`!
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "feat", "src/from_agent.ts", "--stdin"],
            Some("export const fromAgent = true;\n"),
        )
        .0,
        0
    );
    let (rc_chk, out_chk, err_chk) = run_cmd(
        p,
        vepo_bin(),
        &[
            "run",
            "--no-capture",
            "feat",
            "--",
            "cat",
            "src/from_agent.ts",
        ],
        None,
    );
    assert_eq!(rc_chk, 0, "leased sync check failed: {err_chk}");
    assert_eq!(out_chk, "export const fromAgent = true;\n");

    // Step C: End the lease — must cleanly release and restore the slot!
    let (rc_end, _, err_end) = run_cmd(p, vepo_bin(), &["lease", "end", "feat"], None);
    assert_eq!(rc_end, 0, "lease end failed: {err_end}");

    // 3. Verify next lease on `clean-peer` starts 100% clean (neither `src/formatted.ts` nor `scratch.tmp` leaks!)
    assert_eq!(
        run_cmd(p, vepo_bin(), &["lease", "start", "clean-peer"], None).0,
        0
    );
    let (rc_clean1, _, _) = run_cmd(
        p,
        vepo_bin(),
        &[
            "run",
            "--no-capture",
            "clean-peer",
            "--",
            "test",
            "-e",
            "src/formatted.ts",
        ],
        None,
    );
    let (rc_clean2, _, _) = run_cmd(
        p,
        vepo_bin(),
        &[
            "run",
            "--no-capture",
            "clean-peer",
            "--",
            "test",
            "-e",
            "scratch.tmp",
        ],
        None,
    );
    assert_ne!(rc_clean1, 0, "next lease saw leftover src/formatted.ts!");
    assert_ne!(rc_clean2, 0, "next lease saw leftover scratch.tmp!");
    assert_eq!(
        run_cmd(p, vepo_bin(), &["lease", "end", "clean-peer"], None).0,
        0
    );

    // 4. `vepo gc --all --dry-run` works cleanly
    let (rc_gc, out_gc, err_gc) = run_cmd(p, vepo_bin(), &["gc", "--all", "--dry-run"], None);
    assert_eq!(rc_gc, 0, "gc --all --dry-run failed: {err_gc}");
    assert!(
        out_gc.contains("GC dry-run: would remove"),
        "unexpected gc --all output: {out_gc}"
    );
}

#[test]
fn dogfood_batch_edit_and_land_with_unrelated_untracked_file() {
    let tmp = setup_repo();
    let p = tmp.path();

    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "b"], None).0, 0);

    // 1. Atomic multi-file `--batch -` edit (1 revision for 2 files + chained replace on same file!)
    let batch_json = r#"[
        {"path": "src/lib.ts", "replace": "return a + b;", "with": "return a + b + 10;"},
        {"path": "src/lib.ts", "replace": "+ 10;", "with": "+ 42;"},
        {"path": "src/new_batch.ts", "content": "export const batched = true;\n"}
    ]"#;
    let (rc_b, out_b, err_b) = run_cmd(
        p,
        vepo_bin(),
        &["edit", "b", "--batch", "-", "-m", "atomic batch"],
        Some(batch_json),
    );
    assert_eq!(rc_b, 0, "vepo edit --batch failed: {err_b}");
    assert!(
        out_b.contains("3 batch edit(s)"),
        "unexpected batch output: {out_b}"
    );
    assert!(run_cmd(p, vepo_bin(), &["read", "b", "src/lib.ts"], None)
        .1
        .contains("+ 42;"));
    assert_eq!(
        run_cmd(p, vepo_bin(), &["read", "b", "src/new_batch.ts"], None).1,
        "export const batched = true;\n"
    );

    // 2. Unrelated untracked file does NOT block `vepo land --delete`!
    fs::write(p.join("unrelated_scratch.py"), "# scratch\n").unwrap();
    let (rc_land, _, err_land) = run_cmd(
        p,
        vepo_bin(),
        &["land", "b", "--delete", "-m", "land batch"],
        None,
    );
    assert_eq!(
        rc_land, 0,
        "vepo land should allow unrelated untracked file: {err_land}"
    );
    assert!(p.join("unrelated_scratch.py").exists());
    assert!(fs::read_to_string(p.join("src/lib.ts"))
        .unwrap()
        .contains("+ 42;"));

    // 3. Rust repos automatically receive a persistent per-slot `CARGO_TARGET_DIR`
    fs::write(
        p.join("Cargo.toml"),
        "[package]\nname = \"demo\"\nversion = \"0.1.0\"\n",
    )
    .unwrap();
    let out_c = Command::new(vepo_bin())
        .current_dir(p)
        .env_remove("CARGO_TARGET_DIR")
        .args([
            "run",
            "--no-capture",
            "HEAD",
            "--",
            "sh",
            "-c",
            "printf '%s' \"$CARGO_TARGET_DIR\"",
        ])
        .output()
        .unwrap();
    assert!(
        out_c.status.success(),
        "cargo env check failed: {}",
        String::from_utf8_lossy(&out_c.stderr)
    );
    let out_cargo = String::from_utf8_lossy(&out_c.stdout);
    assert!(
        out_cargo.contains("cargo-target") && out_cargo.contains("slot-"),
        "expected per-slot CARGO_TARGET_DIR, got: {out_cargo}"
    );
}

#[test]
fn phase3a_streaming_apply_try_and_cross_slot_dep_identity_acceptance() {
    let tmp = setup_repo();
    let p = tmp.path();

    // Seed offline vendor packages v1 and v2 + host node_modules at v1 + HTTP server
    fs::create_dir_all(p.join("vendor/v1")).unwrap();
    fs::create_dir_all(p.join("vendor/v2")).unwrap();
    fs::create_dir_all(p.join("node_modules/demo-pkg")).unwrap();
    fs::write(
        p.join("vendor/v1/index.js"),
        "module.exports = { version: '1.0.0' };\n",
    )
    .unwrap();
    fs::write(
        p.join("vendor/v2/index.js"),
        "module.exports = { version: '2.0.0' };\n",
    )
    .unwrap();
    fs::write(
        p.join("node_modules/demo-pkg/index.js"),
        "module.exports = { version: '1.0.0' };\n",
    )
    .unwrap();
    fs::write(
        p.join("package.json"),
        "{\n  \"name\": \"dep-demo\",\n  \"dependencies\": {\n    \"demo-pkg\": \"1.0.0\"\n  }\n}\n",
    )
    .unwrap();
    fs::write(
        p.join("server.js"),
        "const http = require('http');\nconst pkg = require('demo-pkg');\nconst port = Number(process.env.PORT || 3000);\nhttp.createServer((req, res) => { res.end(pkg.version); }).listen(port, '127.0.0.1');\n",
    )
    .unwrap();
    fs::write(p.join(".gitignore"), "node_modules/\n").unwrap();
    fs::write(
        p.join("vepo.toml"),
        "setup_cmd = \"node -e \\\"const fs=require('fs');const v=JSON.parse(fs.readFileSync('package.json','utf8')).dependencies['demo-pkg'].startsWith('2')?'v2':'v1';fs.mkdirSync('node_modules/demo-pkg',{recursive:true});fs.copyFileSync('vendor/'+v+'/index.js','node_modules/demo-pkg/index.js');\\\"\"\npreview_cmd = \"echo PREVIEW_OK\"\n",
    )
    .unwrap();
    run_cmd(p, "git", &["add", "-A"], None);
    run_cmd(
        p,
        "git",
        &["commit", "-m", "add dep identity fixture"],
        None,
    );
    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);

    // 1. `vepo apply` drops unstaged changes into current checkout, and refuses dirty collision
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "ap"], None).0, 0);
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "ap", "applied.txt", "--stdin"],
            Some("hello-apply\n")
        )
        .0,
        0
    );
    let (rc_ap, _, err_ap) = run_cmd(p, vepo_bin(), &["apply", "ap"], None);
    assert_eq!(rc_ap, 0, "vepo apply failed: {err_ap}");
    assert_eq!(
        fs::read_to_string(p.join("applied.txt")).unwrap(),
        "hello-apply\n"
    );
    fs::remove_file(p.join("applied.txt")).unwrap();

    // 2. Zero-arg `vepo try` uses `preview_cmd` from vepo.toml and prints next steps
    let (rc_try, out_try, err_try) = run_cmd(p, vepo_bin(), &["try", "ap"], None);
    assert_eq!(rc_try, 0, "vepo try failed: {err_try}");
    assert!(
        out_try.contains("PREVIEW_OK"),
        "try output missing PREVIEW_OK: {out_try}"
    );
    assert!(
        err_try.contains("[vepo try] Next steps:"),
        "missing next steps: {err_try}"
    );

    // 3. Cross-slot dependency identity acceptance test (only if `node` is available)
    if Command::new("node")
        .arg("--version")
        .output()
        .map(|o| o.status.success())
        .unwrap_or(false)
    {
        assert_eq!(run_cmd(p, vepo_bin(), &["new", "feat"], None).0, 0);
        assert_eq!(run_cmd(p, vepo_bin(), &["new", "sibling"], None).0, 0);
        assert_eq!(
            run_cmd(
                p,
                vepo_bin(),
                &[
                    "edit",
                    "feat",
                    "package.json",
                    "--replace",
                    "\"1.0.0\"",
                    "--with",
                    "\"2.0.0\""
                ],
                None,
            )
            .0,
            0
        );

        let fetch_http = |port: u16| -> Option<String> {
            use std::io::{Read, Write};
            use std::net::TcpStream;
            let mut s = TcpStream::connect(("127.0.0.1", port)).ok()?;
            s.set_read_timeout(Some(std::time::Duration::from_secs(2)))
                .ok()?;
            s.write_all(b"GET / HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n")
                .ok()?;
            let mut buf = String::new();
            s.read_to_string(&mut buf).ok()?;
            buf.split("\r\n\r\n").nth(1).map(|b| b.trim().to_string())
        };
        let wait_http = |port: u16, expected: &str| -> String {
            for _ in 0..80 {
                if let Some(body) = fetch_http(port) {
                    if body == expected {
                        return body;
                    }
                }
                std::thread::sleep(std::time::Duration::from_millis(50));
            }
            fetch_http(port).unwrap_or_else(|| "<no response>".into())
        };

        let free_port = || -> u16 {
            std::net::TcpListener::bind("127.0.0.1:0")
                .unwrap()
                .local_addr()
                .unwrap()
                .port()
        };
        let port_a = free_port();
        let port_b = free_port();

        // Round 1: `feat` gets slot-0 (v2), `sibling` gets slot-1 (v1)
        let mut srv_feat = ChildGuard(
            Command::new(vepo_bin())
                .current_dir(p)
                .args([
                    "serve",
                    "feat",
                    "--port",
                    &port_a.to_string(),
                    "--poll-ms",
                    "50",
                    "--",
                    "node",
                    "server.js",
                ])
                .stdout(Stdio::null())
                .stderr(Stdio::null())
                .spawn()
                .unwrap(),
            false,
        );
        assert_eq!(wait_http(port_a, "2.0.0"), "2.0.0", "feat should load v2");

        let mut srv_sib = ChildGuard(
            Command::new(vepo_bin())
                .current_dir(p)
                .args([
                    "serve",
                    "sibling",
                    "--port",
                    &port_b.to_string(),
                    "--poll-ms",
                    "50",
                    "--",
                    "node",
                    "server.js",
                ])
                .stdout(Stdio::null())
                .stderr(Stdio::null())
                .spawn()
                .unwrap(),
            false,
        );
        assert_eq!(
            wait_http(port_b, "1.0.0"),
            "1.0.0",
            "sibling should load v1"
        );

        // Stop both so we can swap slots!
        srv_feat.stop();
        srv_sib.stop();

        // Round 2: Start `sibling` FIRST (lands in slot-0 where feat ran v2!) and `feat` SECOND (slot-1)!
        let port_a2 = free_port();
        let port_b2 = free_port();
        let mut srv_sib2 = ChildGuard(
            Command::new(vepo_bin())
                .current_dir(p)
                .args([
                    "serve",
                    "sibling",
                    "--port",
                    &port_b2.to_string(),
                    "--poll-ms",
                    "50",
                    "--",
                    "node",
                    "server.js",
                ])
                .stdout(Stdio::null())
                .stderr(Stdio::null())
                .spawn()
                .unwrap(),
            false,
        );
        assert_eq!(
            wait_http(port_b2, "1.0.0"),
            "1.0.0",
            "sibling in slot-0 was contaminated by feat's v2!"
        );

        let mut srv_feat2 = ChildGuard(
            Command::new(vepo_bin())
                .current_dir(p)
                .args([
                    "serve",
                    "feat",
                    "--port",
                    &port_a2.to_string(),
                    "--poll-ms",
                    "50",
                    "--",
                    "node",
                    "server.js",
                ])
                .stdout(Stdio::null())
                .stderr(Stdio::null())
                .spawn()
                .unwrap(),
            false,
        );
        assert_eq!(
            wait_http(port_a2, "2.0.0"),
            "2.0.0",
            "feat in slot-1 failed to load v2 from keyed dep cache!"
        );

        // Round 3: Rewind `feat` back to v1 while preview is LIVE -> serve must reload deps and return 1.0.0!
        assert_eq!(run_cmd(p, vepo_bin(), &["rewind", "feat", "1"], None).0, 0);
        assert_eq!(
            wait_http(port_a2, "1.0.0"),
            "1.0.0",
            "live serve did not reload deps to v1 after rewind!"
        );

        srv_sib2.stop();
        srv_feat2.stop();

        // Host must still have v1 untouched
        assert!(
            fs::read_to_string(p.join("node_modules/demo-pkg/index.js"))
                .unwrap()
                .contains("1.0.0"),
            "host node_modules was mutated!"
        );
    }
}

#[test]
fn phase3b_mcp_read_digest_cas_verify_resolve_and_posix_grep_exit() {
    let tmp = setup_repo();
    let p = tmp.path();

    // 1. POSIX grep exit codes: 0 on match, 1 on 0 matches
    assert_eq!(run_cmd(p, vepo_bin(), &["grep", "HEAD", "calc"], None).0, 0);
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["grep", "HEAD", "DEFINITELY_NOT_FOUND_XYZ"],
            None
        )
        .0,
        1,
        "vepo grep must exit 1 on 0 matches (POSIX grep standard)"
    );

    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "shared"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "other"], None).0, 0);

    // 2. Drive full MCP read -> stale-digest rejection -> re-read -> edit -> compose -> conflict -> verify -> resolve -> verify
    let mut mcp = Command::new(vepo_bin())
        .current_dir(p)
        .arg("mcp")
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .unwrap();
    let mut stdin = mcp.stdin.take().unwrap();
    let mut reader = std::io::BufReader::new(mcp.stdout.take().unwrap());

    let mut call = |id: u64, tool: &str, args: serde_json::Value| -> (bool, serde_json::Value) {
        let req = serde_json::json!({
            "jsonrpc": "2.0",
            "id": id,
            "method": "tools/call",
            "params": { "name": tool, "arguments": args }
        });
        writeln!(stdin, "{}", req).unwrap();
        stdin.flush().unwrap();
        let mut line = String::new();
        std::io::BufRead::read_line(&mut reader, &mut line).unwrap();
        let resp: serde_json::Value = serde_json::from_str(line.trim()).unwrap();
        let is_err = resp["result"]["isError"].as_bool().unwrap_or(false);
        let text = resp["result"]["content"][0]["text"]
            .as_str()
            .unwrap_or("{}");
        let parsed =
            serde_json::from_str(text).unwrap_or_else(|_| serde_json::json!({ "text": text }));
        (is_err, parsed)
    };

    // Agent A reads src/lib.ts and gets its BLAKE3 digest
    let (err1, r1) = call(
        1,
        "vepo_read",
        serde_json::json!({ "delta": "shared", "path": "src/lib.ts" }),
    );
    assert!(!err1);
    let digest_a = r1["digest"].as_str().unwrap().to_string();
    assert_eq!(digest_a.len(), 64);

    // Agent B concurrently edits src/lib.ts on `shared`
    let (err2, _) = call(
        2,
        "vepo_edit",
        serde_json::json!({
            "delta": "shared",
            "path": "src/lib.ts",
            "replace": "return a + b;",
            "with": "return a + b + 1;"
        }),
    );
    assert!(!err2);

    // Agent A submits a stale edit with old `expected_digest` -> MUST fail with STALE_READ!
    let (err3, r3) = call(
        3,
        "vepo_edit",
        serde_json::json!({
            "delta": "shared",
            "path": "src/lib.ts",
            "content": "stale overwrite\n",
            "expected_digest": digest_a
        }),
    );
    assert!(err3, "stale expected_digest edit must be rejected: {r3}");
    assert!(
        r3.to_string().contains("STALE_READ"),
        "expected STALE_READ error: {r3}"
    );

    // Agent A re-reads, gets fresh digest, and succeeds
    let (_, r4) = call(
        4,
        "vepo_read",
        serde_json::json!({ "delta": "shared", "path": "src/lib.ts" }),
    );
    let fresh_digest = r4["digest"].as_str().unwrap().to_string();
    let (err5, _) = call(
        5,
        "vepo_edit",
        serde_json::json!({
            "delta": "shared",
            "path": "src/lib.ts",
            "replace": "return a + b + 1;",
            "with": "return a + b + 2;",
            "expected_digest": fresh_digest
        }),
    );
    assert!(!err5);

    // Create conflicting edit on `other`, compose, verify fails fast, resolve, then verify passes!
    let (err6, _) = call(
        6,
        "vepo_edit",
        serde_json::json!({
            "delta": "other",
            "path": "src/lib.ts",
            "replace": "return a + b;",
            "with": "return a * b;"
        }),
    );
    assert!(!err6);

    let (err7, r7) = call(
        7,
        "vepo_compose",
        serde_json::json!({
            "deltas": ["shared", "other"],
            "as_ref": "merged"
        }),
    );
    assert!(!err7);
    assert_eq!(r7["clean"], false);
    let cid = r7["conflicts"][0]["id"].as_str().unwrap().to_string();

    let (err8, r8) = call(
        8,
        "vepo_verify",
        serde_json::json!({
            "deltas": ["merged"],
            "command": ["/usr/bin/true"]
        }),
    );
    assert!(!err8);
    assert_eq!(r8["verified"], false);
    assert_eq!(r8["reason"], "conflicts");

    let (err9, r9) = call(
        9,
        "vepo_resolve",
        serde_json::json!({
            "delta": "merged",
            "conflict_id": cid,
            "side": 0
        }),
    );
    assert!(!err9);
    assert_eq!(r9["remaining_conflicts"], 0);

    let (err10, r10) = call(
        10,
        "vepo_verify",
        serde_json::json!({
            "deltas": ["merged"],
            "command": ["/usr/bin/true"]
        }),
    );
    assert!(!err10);
    assert_eq!(r10["verified"], true);
    assert_eq!(r10["publication_eligible"], false);

    let (err11, r11) = call(11, "vepo_diff", serde_json::json!({ "delta": "merged" }));
    assert!(!err11);
    assert_eq!(r11["conflicts_count"], 0);

    let (err12, r12) = call(12, "vepo_status", serde_json::json!({}));
    assert!(!err12);
    assert!(r12["deltas"].as_array().unwrap().len() >= 3);

    // Atomic `vepo_batch_edit` with stale-digest rejection + multi-file commit
    let (err13, r13) = call(
        13,
        "vepo_batch_edit",
        serde_json::json!({
            "delta": "shared",
            "edits": [
                { "path": "src/lib.ts", "content": "bad
        ", "expected_digest": digest_a }
            ]
        }),
    );
    assert!(err13 && r13.to_string().contains("STALE_READ"));

    let (err14, r14) = call(
        14,
        "vepo_batch_edit",
        serde_json::json!({
            "delta": "shared",
            "edits": [
                { "path": "src/batch_a.ts", "content": "export const a = 1;
        " },
                { "path": "src/batch_b.ts", "content": "export const b = 2;
        " }
            ],
            "message": "mcp atomic batch"
        }),
    );
    assert!(!err14, "vepo_batch_edit failed: {r14}");
    assert_eq!(r14["edits_applied"], 2);
    assert!(r14["digests"]["src/batch_a.ts"].as_str().is_some());
    assert!(r14["digests"]["src/batch_b.ts"].as_str().is_some());

    drop(stdin);
    let _ = mcp.wait();
}

#[test]
fn phase4_per_specifier_imports_conflict_radar_and_flagship_land_queue() {
    let tmp = setup_repo();
    let p = tmp.path();

    fs::write(
        p.join("src/imp.ts"),
        "import { a } from './mod';\n\nexport function run() {\n  return a;\n}\n",
    )
    .unwrap();
    fs::write(p.join("flag.txt"), "off\n").unwrap();
    run_cmd(p, "git", &["add", "-A"], None);
    run_cmd(p, "git", &["commit", "-m", "add phase4 fixtures"], None);
    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);

    // 1. Per-specifier JS/TS imports: parallel named + type + aliased imports commute with 0 conflicts!
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "imp-a"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "imp-b"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "imp-c"], None).0, 0);

    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &[
                "edit",
                "imp-a",
                "src/imp.ts",
                "--replace",
                "import { a } from './mod';",
                "--with",
                "import { a, b, type Foo } from './mod';",
            ],
            None,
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
                "imp-b",
                "src/imp.ts",
                "--replace",
                "import { a } from './mod';",
                "--with",
                "import { a, c as aliasC } from './mod';",
            ],
            None,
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
                "imp-c",
                "src/imp.ts",
                "--replace",
                "import { a } from './mod';",
                "--with",
                "import { a } from './mod';\nimport { d as aliasC } from './other';",
            ],
            None,
        )
        .0,
        0
    );

    let (rc_ab, out_ab, err_ab) = run_cmd(
        p,
        vepo_bin(),
        &["compose", "imp-a", "imp-b", "--as", "imp-ok"],
        None,
    );
    assert_eq!(rc_ab, 0, "per-specifier compose failed: {err_ab}");
    assert!(
        out_ab.contains("0 conflicts"),
        "expected 0 conflicts: {out_ab}"
    );
    let (_, merged_imp, _) = run_cmd(p, vepo_bin(), &["read", "imp-ok", "src/imp.ts"], None);
    assert!(
        merged_imp.contains("b")
            && merged_imp.contains("type Foo")
            && merged_imp.contains("c as aliasC"),
        "merged per-specifier import missing specifiers:\n{merged_imp}"
    );

    // Competing local name `aliasC` across imp-b and imp-c MUST conflict!
    let (rc_bc, out_bc, _) = run_cmd(
        p,
        vepo_bin(),
        &["compose", "imp-b", "imp-c", "--as", "imp-bad"],
        None,
    );
    assert_eq!(rc_bc, 0);
    assert!(
        out_bc.contains("1 conflicts"),
        "competing local name must conflict: {out_bc}"
    );

    // 2. Live conflict radar in `vepo status --json` detects `imp-b` <-> `imp-c`!
    let (rc_st, out_st, err_st) = run_cmd(p, vepo_bin(), &["status", "--json"], None);
    assert_eq!(rc_st, 0, "status --json failed: {err_st}");
    let st_json: serde_json::Value = serde_json::from_str(&out_st).unwrap();
    let radar = st_json["radar"].as_array().unwrap();
    assert!(
        radar.iter().any(|w| {
            let pair = w["deltas"].as_array().unwrap();
            (pair[0] == "imp-b" && pair[1] == "imp-c") || (pair[0] == "imp-c" && pair[1] == "imp-b")
        }),
        "conflict radar missed imp-b <-> imp-c: {radar:?}"
    );

    // 3. Flagship Milestone: two agents fork shared work, Alice reverts flag, Bob adds file,
    //    the third agent passes solo but fails when combined with Alice. The diagnostic
    //    queue should identify Alice and Bob as compatible without publishing.
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "shared-parent"], None).0, 0);
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "shared-parent", "flag.txt", "--stdin"],
            Some("on\n")
        )
        .0,
        0
    );
    assert_eq!(
        run_cmd(p, vepo_bin(), &["fork", "shared-parent", "q-alice"], None).0,
        0
    );
    assert_eq!(
        run_cmd(p, vepo_bin(), &["fork", "shared-parent", "q-bob"], None).0,
        0
    );
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "q-alice", "flag.txt", "--stdin"],
            Some("off\n")
        )
        .0,
        0
    );
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "q-alice", "alice.txt", "--stdin"],
            Some("ok\n")
        )
        .0,
        0
    );
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "q-bob", "bob.txt", "--stdin"],
            Some("ok\n")
        )
        .0,
        0
    );
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "q-incompat"], None).0, 0);
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "q-incompat", "incompat.txt", "--stdin"],
            Some("boom\n")
        )
        .0,
        0
    );

    // Verifier passes any solo delta, fails iff BOTH alice.txt and incompat.txt exist together!
    let verify_cmd = "if [ -f alice.txt ] && [ -f incompat.txt ]; then exit 1; fi; true";
    let (rc_q, out_q, err_q) = run_cmd(
        p,
        vepo_bin(),
        &[
            "queue",
            "q-alice",
            "q-bob",
            "q-incompat",
            "--verify",
            verify_cmd,
            "--json",
        ],
        None,
    );
    assert_eq!(rc_q, 0, "vepo queue failed: {err_q}");
    let q_json: serde_json::Value = serde_json::from_str(&out_q).unwrap();
    assert_eq!(q_json["accepted"], serde_json::json!(["q-alice", "q-bob"]));
    assert_eq!(q_json["solo_failed"], serde_json::json!([]));
    assert_eq!(q_json["incompatible"].as_array().unwrap().len(), 1);
    assert_eq!(q_json["incompatible"][0]["delta"], "q-incompat");
    assert!(q_json["landed_oid"].is_null());
    assert!(!p.join("alice.txt").exists());
    assert!(!p.join("bob.txt").exists());

    // Independently exercise composition and ordinary land on the selected pair.
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["compose", "q-alice", "q-bob", "--as", "selected"],
            None
        )
        .0,
        0
    );
    assert_eq!(run_cmd(p, vepo_bin(), &["land", "selected"], None).0, 0);
    assert_eq!(fs::read_to_string(p.join("flag.txt")).unwrap(), "off\n");
    assert!(p.join("alice.txt").is_file());
    assert!(p.join("bob.txt").is_file());
    assert!(!p.join("incompat.txt").exists());
}

#[test]
fn phase6_gitlink_submodule_read_python_isolated_import_and_wt_shim() {
    let tmp = setup_repo();
    let p = tmp.path();

    // 1. Git submodule (mode-160000 gitlink) read parity!
    let sub_origin = TempDir::new().unwrap();
    let sp = sub_origin.path();
    run_cmd(sp, "git", &["init", "-b", "main"], None);
    run_cmd(sp, "git", &["config", "user.email", "sub@test.local"], None);
    run_cmd(sp, "git", &["config", "user.name", "sub"], None);
    fs::write(sp.join("hello.txt"), "PINNED_SUBMODULE_V1\n").unwrap();
    run_cmd(sp, "git", &["add", "."], None);
    run_cmd(sp, "git", &["commit", "-m", "sub v1"], None);

    let (rc_sub, _, err_sub) = run_cmd(
        p,
        "git",
        &[
            "-c",
            "protocol.file.allow=always",
            "submodule",
            "add",
            sp.to_str().unwrap(),
            "submod",
        ],
        None,
    );
    assert_eq!(rc_sub, 0, "git submodule add failed: {err_sub}");
    run_cmd(p, "git", &["commit", "-m", "add submodule"], None);

    let (rc_sr, out_sr, err_sr) =
        run_cmd(p, vepo_bin(), &["read", "HEAD", "submod/hello.txt"], None);
    assert_eq!(rc_sr, 0, "vepo read HEAD submod/hello.txt failed: {err_sr}");
    assert_eq!(out_sr, "PINNED_SUBMODULE_V1\n");

    // 2. Python slot-isolated source import (PYTHONPATH prepends slot_dir over host!)
    fs::write(p.join("pyproject.toml"), "[project]\nname = \"mypkg\"\n").unwrap();
    fs::create_dir_all(p.join("mypkg")).unwrap();
    fs::write(p.join("mypkg/__init__.py"), "WHO = 'host'\n").unwrap();
    run_cmd(p, "git", &["add", "pyproject.toml", "mypkg"], None);
    run_cmd(p, "git", &["commit", "-m", "add python pkg"], None);
    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);

    if Command::new("python3")
        .arg("--version")
        .output()
        .map(|o| o.status.success())
        .unwrap_or(false)
    {
        assert_eq!(run_cmd(p, vepo_bin(), &["new", "py-a"], None).0, 0);
        assert_eq!(run_cmd(p, vepo_bin(), &["new", "py-b"], None).0, 0);
        assert_eq!(
            run_cmd(
                p,
                vepo_bin(),
                &["edit", "py-a", "mypkg/__init__.py", "--stdin"],
                Some("WHO = 'from-a'\n")
            )
            .0,
            0
        );
        assert_eq!(
            run_cmd(
                p,
                vepo_bin(),
                &["edit", "py-b", "mypkg/__init__.py", "--stdin"],
                Some("WHO = 'from-b'\n")
            )
            .0,
            0
        );
        let (rc_pa, out_pa, err_pa) = run_cmd(
            p,
            vepo_bin(),
            &[
                "run",
                "--no-capture",
                "py-a",
                "--",
                "python3",
                "-c",
                "import mypkg; print(mypkg.WHO)",
            ],
            None,
        );
        let (rc_pb, out_pb, err_pb) = run_cmd(
            p,
            vepo_bin(),
            &[
                "run",
                "--no-capture",
                "py-b",
                "--",
                "python3",
                "-c",
                "import mypkg; print(mypkg.WHO)",
            ],
            None,
        );
        assert_eq!(rc_pa, 0, "py-a run failed: {err_pa}");
        assert_eq!(rc_pb, 0, "py-b run failed: {err_pb}");
        assert_eq!(out_pa.trim(), "from-a");
        assert_eq!(out_pb.trim(), "from-b");
    }

    // 3. Worktrunk shim (`scripts/vepo-wt`)
    let wt_script = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("../../scripts/vepo-wt");
    if wt_script.is_file() {
        let out_sw = Command::new("bash")
            .current_dir(p)
            .env("VEPO_BIN", vepo_bin())
            .args([wt_script.to_str().unwrap(), "switch", "-c", "wt-feat"])
            .output()
            .unwrap();
        assert!(
            out_sw.status.success(),
            "vepo-wt switch failed: {}",
            String::from_utf8_lossy(&out_sw.stderr)
        );
        let out_ls = Command::new("bash")
            .current_dir(p)
            .env("VEPO_BIN", vepo_bin())
            .args([wt_script.to_str().unwrap(), "list"])
            .output()
            .unwrap();
        assert!(out_ls.status.success());
        assert!(String::from_utf8_lossy(&out_ls.stdout).contains("wt-feat"));
        let out_rm = Command::new("bash")
            .current_dir(p)
            .env("VEPO_BIN", vepo_bin())
            .args([wt_script.to_str().unwrap(), "remove", "wt-feat"])
            .output()
            .unwrap();
        assert!(out_rm.status.success());
    }
}

#[test]
fn e2e_git_ls_files_sees_new_delta_files_and_multi_drop() {
    let dir = TempDir::new().unwrap();
    let p = dir.path();

    run_cmd(p, "git", &["init"], None);
    run_cmd(p, "git", &["config", "user.name", "Test"], None);
    run_cmd(p, "git", &["config", "user.email", "test@test.dev"], None);
    fs::write(p.join("base.txt"), "hello\n").unwrap();
    run_cmd(p, "git", &["add", "."], None);
    run_cmd(p, "git", &["commit", "-m", "initial"], None);

    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "delta-a"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "delta-b"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "delta-c"], None).0, 0);

    // Add a brand-new file in `delta-a` that does NOT exist in `HEAD`.
    let (rc_edit, _, err_edit) = run_cmd(
        p,
        vepo_bin(),
        &["edit", "delta-a", "src/brand_new.txt", "--stdin"],
        Some("new content\n"),
    );
    assert_eq!(rc_edit, 0, "edit failed: {err_edit}");

    // `git ls-files` inside `vepo run delta-a` must include `src/brand_new.txt`.
    let (rc_a, out_a, err_a) = run_cmd(
        p,
        vepo_bin(),
        &["run", "--no-capture", "delta-a", "--", "git", "ls-files"],
        None,
    );
    assert_eq!(rc_a, 0, "delta-a git ls-files failed: {err_a}");
    let files_a: Vec<&str> = out_a.lines().collect();
    assert!(
        files_a.contains(&"base.txt") && files_a.contains(&"src/brand_new.txt"),
        "expected git ls-files in delta-a to list base.txt and src/brand_new.txt, got: {files_a:?}"
    );

    // Subsequent run of `delta-b` on the same warm slot must NOT leak `src/brand_new.txt`.
    let (rc_b, out_b, err_b) = run_cmd(
        p,
        vepo_bin(),
        &["run", "--no-capture", "delta-b", "--", "git", "ls-files"],
        None,
    );
    assert_eq!(rc_b, 0, "delta-b git ls-files failed: {err_b}");
    let files_b: Vec<&str> = out_b.lines().collect();
    assert!(
        files_b.contains(&"base.txt") && !files_b.contains(&"src/brand_new.txt"),
        "expected git ls-files in delta-b NOT to leak src/brand_new.txt, got: {files_b:?}"
    );

    // Multi-target `vepo drop delta-a delta-b delta-c` drops all three in one command.
    let (rc_drop, out_drop, err_drop) = run_cmd(
        p,
        vepo_bin(),
        &["drop", "delta-a", "delta-b", "delta-c"],
        None,
    );
    assert_eq!(rc_drop, 0, "multi-drop failed: {err_drop}");
    assert!(out_drop.contains("Dropped delta ref `delta-a`."));
    assert!(out_drop.contains("Dropped delta ref `delta-b`."));
    assert!(out_drop.contains("Dropped delta ref `delta-c`."));

    let (rc_ls, out_ls, _) = run_cmd(p, vepo_bin(), &["list"], None);
    assert_eq!(rc_ls, 0);
    assert!(!out_ls.contains("delta-a"));
    assert!(!out_ls.contains("delta-b"));
    assert!(!out_ls.contains("delta-c"));

    // Multi-target drop with a mix of valid + missing refs still drops valid refs and errors on missing.
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "keep-me"], None).0, 0);
    let (rc_partial, out_partial, err_partial) = run_cmd(
        p,
        vepo_bin(),
        &["drop", "nope-1", "keep-me", "nope-2"],
        None,
    );
    assert_ne!(rc_partial, 0, "expected error for missing refs");
    assert!(out_partial.contains("Dropped delta ref `keep-me`."));
    assert!(
        err_partial.contains("nope-1") && err_partial.contains("nope-2"),
        "expected missing refs in error, got: {err_partial}"
    );
}

#[test]
fn gc_prunes_intermediate_ancestor_artifact_dirs_preserving_ref_tip() {
    let dir = setup_repo();
    let p = dir.path();

    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "feat"], None).0, 0);

    // Run 1: lifts a source file AND produces cacheable build artifacts (`dist/`).
    let (rc1, _, err1) = run_cmd(
        p,
        vepo_bin(),
        &[
            "run",
            "feat",
            "--",
            "sh",
            "-c",
            "printf 'export const v = 1;\\n' > src/v.ts && mkdir -p dist && printf 'bundle-v1' > dist/app.js && printf 'static-chunk' > dist/vendor.js",
        ],
        None,
    );
    assert_eq!(rc1, 0, "run 1 failed: {err1}");

    // Run 2: advances `feat` to a child delta, updating `dist/app.js` while carrying forward `dist/vendor.js`.
    let (rc2, _, err2) = run_cmd(
        p,
        vepo_bin(),
        &[
            "run",
            "feat",
            "--",
            "sh",
            "-c",
            "printf 'export const v = 2;\\n' > src/v.ts && printf 'bundle-v2' > dist/app.js",
        ],
        None,
    );
    assert_eq!(rc2, 0, "run 2 failed: {err2}");

    // Run 3: advances `feat` again, leaving 2 intermediate ancestor artifact dirs behind.
    let (rc3, _, err3) = run_cmd(
        p,
        vepo_bin(),
        &[
            "run",
            "feat",
            "--",
            "sh",
            "-c",
            "printf 'export const v = 3;\\n' > src/v.ts && printf 'bundle-v3' > dist/app.js",
        ],
        None,
    );
    assert_eq!(rc3, 0, "run 3 failed: {err3}");

    let art_root = p.join(".vepo/artifacts");
    let dirs_before: Vec<std::path::PathBuf> = fs::read_dir(&art_root)
        .expect("artifacts dir should exist")
        .flatten()
        .map(|e| e.path())
        .filter(|path| path.is_dir())
        .collect();
    assert_eq!(
        dirs_before.len(),
        3,
        "expected 3 artifact dirs (2 intermediate ancestors + 1 active tip), found: {dirs_before:?}"
    );

    // Dry-run reports the 2 non-tip ancestor artifact dirs without deleting them.
    let (rc_dry, out_dry, err_dry) = run_cmd(p, vepo_bin(), &["gc", "--dry-run"], None);
    assert_eq!(rc_dry, 0, "vepo gc --dry-run failed: {err_dry}");
    assert!(
        out_dry.contains("2 orphaned artifact"),
        "expected dry-run to report 2 orphaned artifact dirs, got: {out_dry}"
    );
    let dirs_after_dry = fs::read_dir(&art_root)
        .unwrap()
        .flatten()
        .filter(|e| e.path().is_dir())
        .count();
    assert_eq!(dirs_after_dry, 3, "dry-run must not delete artifact dirs");

    // Real `vepo gc` prunes both intermediate ancestor artifact dirs and preserves the active ref tip.
    let (rc_gc, out_gc, err_gc) = run_cmd(p, vepo_bin(), &["gc"], None);
    assert_eq!(rc_gc, 0, "vepo gc failed: {err_gc}");
    assert!(
        out_gc.contains("2 orphaned artifact"),
        "expected gc to remove 2 orphaned artifact dirs, got: {out_gc}"
    );

    let dirs_after: Vec<std::path::PathBuf> = fs::read_dir(&art_root)
        .unwrap()
        .flatten()
        .map(|e| e.path())
        .filter(|path| path.is_dir())
        .collect();
    assert_eq!(
        dirs_after.len(),
        1,
        "expected only the active ref tip artifact dir to remain, found: {dirs_after:?}"
    );

    let tip_art_dir = &dirs_after[0];
    assert_eq!(
        fs::read_to_string(tip_art_dir.join("dist/app.js")).unwrap(),
        "bundle-v3",
        "tip artifact dir must preserve latest dist/app.js"
    );
    assert_eq!(
        fs::read_to_string(tip_art_dir.join("dist/vendor.js")).unwrap(),
        "static-chunk",
        "tip artifact dir must preserve carried-over dist/vendor.js (cloned from parent)"
    );
}

#[test]
fn land_in_process_commit_guards_local_changes_and_preserves_disjoint_ones() {
    let tmp = setup_repo();
    let p = tmp.path();
    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);
    let head0 = run_cmd(p, "git", &["rev-parse", "HEAD"], None)
        .1
        .trim()
        .to_string();

    // A Delta that modifies one file, adds one, deletes one, and adds an executable.
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "l"], None).0, 0);
    let batch = r#"[
        {"path": "src/lib.ts", "replace": "return a + b;", "with": "return a + b + 1;"},
        {"path": "src/added.ts", "content": "export const added = 1;\n"}
    ]"#;
    assert_eq!(
        run_cmd(p, vepo_bin(), &["edit", "l", "--batch", "-"], Some(batch)).0,
        0
    );
    assert_eq!(
        run_cmd(p, vepo_bin(), &["rm", "l", "src/obsolete.ts"], None).0,
        0
    );

    // 1. A dirty tracked file that the Delta touches blocks landing, and nothing moves.
    fs::write(p.join("src/lib.ts"), "// local edit\n").unwrap();
    let (rc, _, err) = run_cmd(p, vepo_bin(), &["land", "l"], None);
    assert_ne!(rc, 0, "land must refuse to overwrite a dirty touched file");
    assert!(err.contains("local changes"), "unexpected error: {err}");
    assert_eq!(
        run_cmd(p, "git", &["rev-parse", "HEAD"], None).1.trim(),
        head0
    );
    assert_eq!(
        fs::read_to_string(p.join("src/lib.ts")).unwrap(),
        "// local edit\n"
    );
    run_cmd(p, "git", &["checkout", "--", "src/lib.ts"], None);

    // 2. An untracked file at a path the Delta adds blocks landing.
    fs::write(p.join("src/added.ts"), "untracked\n").unwrap();
    let (rc, _, err) = run_cmd(p, vepo_bin(), &["land", "l"], None);
    assert_ne!(
        rc, 0,
        "land must refuse to overwrite an untracked file: {err}"
    );
    assert_eq!(
        fs::read_to_string(p.join("src/added.ts")).unwrap(),
        "untracked\n"
    );
    fs::remove_file(p.join("src/added.ts")).unwrap();

    // 3. Disjoint local changes survive a successful land, and the commit is exact.
    fs::write(p.join("README.md"), "untracked readme\n").unwrap();
    let (rc, out, err) = run_cmd(p, vepo_bin(), &["land", "l", "--delete"], None);
    assert_eq!(rc, 0, "land failed: {err}");
    assert!(out.contains("Landed"), "{out}");
    assert_eq!(
        fs::read_to_string(p.join("README.md")).unwrap(),
        "untracked readme\n"
    );
    assert!(fs::read_to_string(p.join("src/lib.ts"))
        .unwrap()
        .contains("return a + b + 1;"));
    assert!(!p.join("src/obsolete.ts").exists());
    let parent = run_cmd(p, "git", &["rev-parse", "HEAD~1"], None).1;
    assert_eq!(parent.trim(), head0);
    let changed = run_cmd(p, "git", &["diff", "--name-status", "HEAD~1", "HEAD"], None).1;
    assert!(changed.contains("M\tsrc/lib.ts"), "{changed}");
    assert!(changed.contains("A\tsrc/added.ts"), "{changed}");
    assert!(changed.contains("D\tsrc/obsolete.ts"), "{changed}");
    let status = run_cmd(p, "git", &["status", "--porcelain"], None).1;
    assert!(
        status.lines().all(|l| l.starts_with("??")),
        "index/worktree must match HEAD after land: {status}"
    );
    let fsck = run_cmd(p, "git", &["fsck", "--no-progress"], None);
    assert_eq!(fsck.0, 0, "fsck: {}", fsck.2);
}

#[test]
fn compose_matches_git_merge_file_where_git_merges_cleanly() {
    let tmp = setup_repo();
    let p = tmp.path();
    let base = "describe('suite', () => {\n  it('one', () => {\n    expect(1).toBe(1);\n  });\n\n  it('two', () => {\n    expect(2).toBe(2);\n  });\n\n  it('three', () => {\n    expect(3).toBe(3);\n  });\n});\n";
    let ours = base.replace("it('one'", "it('first'");
    let theirs = base
        .replace(
            "expect(3).toBe(3);",
            "expect(3).toBe(3);\n    expect(4).toBe(4);",
        )
        .replace("expect(2).toBe(2);", "expect(2).not.toBe(3);");
    fs::write(p.join("src/suite.spec.ts"), base).unwrap();
    run_cmd(p, "git", &["add", "."], None);
    run_cmd(p, "git", &["commit", "-qm", "suite"], None);
    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);
    for (name, text) in [("a", &ours), ("b", &theirs)] {
        assert_eq!(run_cmd(p, vepo_bin(), &["new", name], None).0, 0);
        let f = p.join(format!("{name}.tmp"));
        fs::write(&f, text).unwrap();
        let (rc, _, err) = run_cmd(
            p,
            vepo_bin(),
            &[
                "edit",
                name,
                "src/suite.spec.ts",
                "--file",
                f.to_str().unwrap(),
            ],
            None,
        );
        assert_eq!(rc, 0, "{err}");
    }
    let (rc, out, err) = run_cmd(p, vepo_bin(), &["compose", "a", "b", "--as", "ab"], None);
    assert_eq!(rc, 0, "{err}");
    assert!(out.contains("0 conflicts"), "{out}");
    let merged = run_cmd(p, vepo_bin(), &["read", "ab", "src/suite.spec.ts"], None).1;

    let dir = TempDir::new().unwrap();
    let (b, l, r) = (
        dir.path().join("b"),
        dir.path().join("l"),
        dir.path().join("r"),
    );
    fs::write(&b, base).unwrap();
    fs::write(&l, &ours).unwrap();
    fs::write(&r, &theirs).unwrap();
    let git = std::process::Command::new("git")
        .args(["merge-file", "-p"])
        .arg(&l)
        .arg(&b)
        .arg(&r)
        .output()
        .unwrap();
    assert!(git.status.success());
    assert_eq!(merged, String::from_utf8(git.stdout).unwrap());
}

#[test]
fn repo_discovery_ignores_slot_pool_in_home() {
    let home = TempDir::new().unwrap();
    // A Slot pool at `~/.vepo` (even one that picked up a stray store file) must not make `$HOME`
    // look like a vepo repository for repositories underneath it.
    let pool = home.path().join(".vepo");
    fs::create_dir_all(pool.join("some-repo/slot-0")).unwrap();
    fs::write(pool.join("vepo.db"), b"").unwrap();
    let repo = home.path().join("work/project");
    fs::create_dir_all(repo.join("src")).unwrap();
    fs::write(repo.join("src/a.ts"), "export const a = 1;\n").unwrap();
    for args in [
        vec!["init", "-q", "-b", "main"],
        vec!["add", "."],
        vec![
            "-c",
            "user.name=t",
            "-c",
            "user.email=t@t",
            "commit",
            "-qm",
            "init",
        ],
    ] {
        let st = std::process::Command::new("git")
            .args(&args)
            .current_dir(&repo)
            .status()
            .unwrap();
        assert!(st.success());
    }
    let vepo = |args: &[&str]| {
        std::process::Command::new(vepo_bin())
            .args(args)
            .current_dir(repo.join("src"))
            .env("HOME", home.path())
            .env_remove("VEPO_SKELETON_DIR")
            .output()
            .unwrap()
    };
    let init = vepo(&["init"]);
    assert!(
        init.status.success(),
        "{}",
        String::from_utf8_lossy(&init.stderr)
    );
    assert!(
        repo.join(".vepo/vepo.db").is_file(),
        "store must be created in the repo"
    );
    let new = vepo(&["new", "x"]);
    assert!(
        new.status.success(),
        "{}",
        String::from_utf8_lossy(&new.stderr)
    );
}

#[test]
fn slot_create_survives_repo_recreated_at_same_path() {
    let outer = TempDir::new().unwrap();
    let pool = TempDir::new().unwrap();
    let repo = outer.path().join("project");
    let make_repo = || {
        let _ = fs::remove_dir_all(&repo);
        fs::create_dir_all(repo.join("src")).unwrap();
        fs::write(repo.join("src/a.ts"), "export const a = 1;\n").unwrap();
        run_cmd(&repo, "git", &["init", "-q", "-b", "main"], None);
        run_cmd(&repo, "git", &["add", "."], None);
        run_cmd(
            &repo,
            "git",
            &[
                "-c",
                "user.name=t",
                "-c",
                "user.email=t@t",
                "commit",
                "-qm",
                "init",
            ],
            None,
        );
    };
    let vepo = |args: &[&str]| {
        std::process::Command::new(vepo_bin())
            .args(args)
            .current_dir(&repo)
            .env("VEPO_SKELETON_DIR", pool.path())
            .output()
            .unwrap()
    };
    make_repo();
    assert!(vepo(&["init"]).status.success());
    assert!(vepo(&["slot", "create", "a"]).status.success());

    // Delete and re-create the repository at the same path while the first lease is alive.
    make_repo();
    assert!(vepo(&["init"]).status.success());
    let again = vepo(&["slot", "create", "a"]);
    assert!(
        again.status.success(),
        "slot create after re-creating the repo failed: {}",
        String::from_utf8_lossy(&again.stderr)
    );
    let removed = vepo(&["slot", "remove", "a"]);
    assert!(
        removed.status.success(),
        "{}",
        String::from_utf8_lossy(&removed.stderr)
    );
}

#[test]
fn grep_rejects_newline_patterns_instead_of_reporting_no_matches() {
    // `vepo grep` is line-oriented (like ripgrep without `--multiline`): a pattern that can
    // only match across a line break is an error, never a silent "0 matches" (exit 1).
    let tmp = setup_repo();
    let p = tmp.path();
    for pat in ["number \\{\\n  return", "number \\{\n  return"] {
        let (rc, out, err) = run_cmd(p, vepo_bin(), &["grep", "HEAD", pat], None);
        assert_eq!(
            rc, 2,
            "newline pattern {pat:?} must exit 2 (error), not 1 (no matches)\nstdout:\n{out}\nstderr:\n{err}"
        );
        assert!(
            err.contains("is not allowed in a regex"),
            "newline pattern {pat:?}: missing error message\nstderr:\n{err}"
        );
    }
    // Invalid patterns are errors too (exit 2), as in grep and ripgrep.
    assert_eq!(
        run_cmd(p, vepo_bin(), &["grep", "HEAD", "calc("], None).0,
        2
    );
    // A class that merely contains `\n` still works, line by line.
    let (rc, out, _) = run_cmd(p, vepo_bin(), &["grep", "HEAD", r"[^\s]+ a \+ b;$"], None);
    assert_eq!(rc, 0);
    assert!(out.contains("src/lib.ts:2:"), "{out}");
}

#[test]
fn grep_reads_pinned_files_despite_dirty_host() {
    let tmp = setup_repo();
    let p = tmp.path();
    for i in 0..40 {
        fs::write(
            p.join(format!("src/f{i:02}.ts")),
            format!("export const v{i} = {i};\n"),
        )
        .unwrap();
    }
    fs::write(p.join("src/hit.ts"), "export const needle = 1;\n").unwrap();
    run_cmd(p, "git", &["add", "."], None);
    run_cmd(p, "git", &["commit", "-qm", "files"], None);
    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "g"], None).0, 0);

    let (rc, out, _) = run_cmd(p, vepo_bin(), &["grep", "g", "needle", "-m", "1000"], None);
    assert_eq!(rc, 0);
    assert!(out.contains("src/hit.ts"), "{out}");

    // Uncommitted host edits must not leak into a Delta's view of the base.
    fs::write(p.join("src/hit.ts"), "export const other = 1;\n").unwrap();
    fs::write(
        p.join("src/f07.ts"),
        "export const needle2 = 7; // needle\n",
    )
    .unwrap();
    let (rc, out, _) = run_cmd(p, vepo_bin(), &["grep", "g", "needle", "-m", "1000"], None);
    assert_eq!(rc, 0);
    assert!(
        out.contains("src/hit.ts"),
        "base content must be searched: {out}"
    );
    assert!(
        !out.contains("src/f07.ts"),
        "dirty host file must not be read: {out}"
    );
}

/// Commands no longer checkpoint the SQLite WAL on exit (see ARCHITECTURE.md, "Store durability").
/// Committed transactions must survive in the WAL across processes, including a process killed
/// with SIGKILL while it holds the store open, and `vepo gc` must fold the WAL back.
#[cfg(unix)]
#[test]
fn store_wal_survives_process_kill_and_gc_checkpoints_it() {
    let tmp = setup_repo();
    let p = tmp.path();
    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "d"], None).0, 0);
    for i in 0..20 {
        let next = format!("return a + b + {};", i + 1);
        let prev = if i == 0 {
            "return a + b;".to_string()
        } else {
            format!("return a + b + {i};")
        };
        let (rc, _, err) = run_cmd(
            p,
            vepo_bin(),
            &[
                "edit",
                "d",
                "src/lib.ts",
                "--replace",
                &prev,
                "--with",
                &next,
            ],
            None,
        );
        assert_eq!(rc, 0, "{err}");
    }
    let wal = p.join(".vepo/vepo.db-wal");
    assert!(
        fs::metadata(&wal).map(|m| m.len() > 0).unwrap_or(false),
        "WAL should persist between commands"
    );

    // Kill a process that holds the store open mid-command; nothing committed may be lost.
    let mut child = std::process::Command::new(vepo_bin())
        .args(["run", "d", "--no-capture", "--", "sleep", "30"])
        .current_dir(p)
        .stdout(std::process::Stdio::null())
        .stderr(std::process::Stdio::null())
        .spawn()
        .unwrap();
    std::thread::sleep(std::time::Duration::from_millis(1500));
    unsafe {
        libc::kill(child.id() as i32, libc::SIGKILL);
    }
    let _ = child.wait();

    let (rc, out, err) = run_cmd(p, vepo_bin(), &["read", "d", "src/lib.ts"], None);
    assert_eq!(rc, 0, "{err}");
    assert!(out.contains("return a + b + 20;"), "{out}");

    let (rc, _, err) = run_cmd(p, vepo_bin(), &["gc"], None);
    assert_eq!(rc, 0, "{err}");
    let wal_len = fs::metadata(&wal).map(|m| m.len()).unwrap_or(0);
    assert_eq!(wal_len, 0, "vepo gc should checkpoint and truncate the WAL");
    let (_, out, _) = run_cmd(p, vepo_bin(), &["read", "d", "src/lib.ts"], None);
    assert!(out.contains("return a + b + 20;"), "{out}");
}

#[test]
fn python_lock_changes_refuse_host_virtualenv() {
    let repo = setup_repo();
    let p = repo.path();
    fs::create_dir(p.join(".venv")).unwrap();
    fs::write(p.join(".venv/version"), "host").unwrap();
    for lock in ["uv.lock", "poetry.lock"] {
        fs::write(p.join(lock), "A").unwrap();
        assert_eq!(run_cmd(p, "git", &["add", lock], None).0, 0);
    }
    assert_eq!(
        run_cmd(p, "git", &["commit", "-qm", "python inputs"], None).0,
        0
    );
    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);
    for (name, lock) in [("uv", "uv.lock"), ("poetry", "poetry.lock")] {
        assert_eq!(run_cmd(p, vepo_bin(), &["new", name], None).0, 0);
        assert_eq!(
            run_cmd(p, vepo_bin(), &["edit", name, lock, "--stdin"], Some("B")).0,
            0
        );
        let (rc, _, err) = run_cmd(
            p,
            vepo_bin(),
            &["run", name, "--", "cat", ".venv/version"],
            None,
        );
        assert_ne!(rc, 0);
        assert!(err.contains("Python environment"), "{err}");
        assert_eq!(fs::read_to_string(p.join(".venv/version")).unwrap(), "host");
    }
}

/// A Delta whose lockfile differs from the host's must get its own dependencies in a Slot and in
/// `vepo run`, never the host's installed packages. `setup_cmd` stands in for the package manager.
#[test]
fn diverged_lockfile_gets_its_own_dependencies_in_slots_and_runs() {
    for lock in [
        "pnpm-lock.yaml",
        "package-lock.json",
        "yarn.lock",
        "bun.lock",
        "bun.lockb",
    ] {
        check_diverged_lockfile(false, lock);
    }
}

#[test]
fn lazy_slot_keeps_diverged_lockfile_install() {
    check_diverged_lockfile(true, "pnpm-lock.yaml");
}

fn check_diverged_lockfile(lazy: bool, lock: &str) {
    let tmp = setup_repo();
    let p = tmp.path();
    fs::write(
        p.join("package.json"),
        "{\n  \"name\": \"t\",\n  \"devDependencies\": { \"dep-a\": \"1.0.0\" }\n}\n",
    )
    .unwrap();
    fs::write(p.join(lock), "lockfileVersion: '9.0'\n# dep-a 1.0.0\n").unwrap();
    fs::write(p.join(".gitignore"), "node_modules/\n").unwrap();
    // Fake installer: install exactly what the lockfile lists.
    fs::write(
        p.join("vepo.toml"),
        format!("setup_cmd = \"rm -rf node_modules && mkdir -p node_modules && if grep -q dep-a {lock}; then mkdir node_modules/dep-a; fi\"\n"),
    )
    .unwrap();
    run_cmd(p, "git", &["add", "."], None);
    run_cmd(p, "git", &["commit", "-qm", "deps"], None);
    // Host has dep-a installed, matching its lockfile.
    fs::create_dir_all(p.join("node_modules/dep-a")).unwrap();
    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);

    // Line B drops dep-a.
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "b"], None).0, 0);
    let lock_b = p.join("lock_b.yaml");
    fs::write(&lock_b, "lockfileVersion: '9.0'\n").unwrap();
    let (rc, _, err) = run_cmd(
        p,
        vepo_bin(),
        &["edit", "b", lock, "--file", lock_b.to_str().unwrap()],
        None,
    );
    assert_eq!(rc, 0, "{lock}: {err}");

    let pool = TempDir::new().unwrap();
    let out = std::process::Command::new(vepo_bin())
        .args(["slot", "create", "b"])
        .env("VEPO_LAZY_SLOT", if lazy { "1" } else { "0" })
        .current_dir(p)
        .env("VEPO_SKELETON_DIR", pool.path())
        .output()
        .unwrap();
    assert!(
        out.status.success(),
        "{}",
        String::from_utf8_lossy(&out.stderr)
    );
    let slot = std::path::PathBuf::from(String::from_utf8_lossy(&out.stdout).trim().to_string());
    assert!(
        !slot.join("node_modules/dep-a").exists(),
        "Slot for a Delta without dep-a must not contain the host's dep-a"
    );
    let _ = std::process::Command::new(vepo_bin())
        .args(["slot", "remove", "b"])
        .current_dir(p)
        .env("VEPO_SKELETON_DIR", pool.path())
        .output();

    let (rc, _, err) = run_cmd(
        p,
        vepo_bin(),
        &[
            "run",
            "b",
            "--no-capture",
            "--",
            "sh",
            "-c",
            "test ! -e node_modules/dep-a",
        ],
        None,
    );
    assert_eq!(rc, 0, "vepo run for line B saw the host's dep-a: {err}");
    // A reused Slot must not keep B's private packages on the original base.
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "original"], None).0, 0);
    let (rc, _, err) = run_cmd(
        p,
        vepo_bin(),
        &[
            "run",
            "original",
            "--no-capture",
            "--",
            "test",
            "-d",
            "node_modules/dep-a",
        ],
        None,
    );
    assert_eq!(rc, 0, "{lock}: {err}");
    assert!(p.join("node_modules/dep-a").exists());
}

#[cfg(unix)]
#[test]
fn private_lease_save_policy() {
    lease_save_policy(false);
}

#[cfg(any(target_os = "linux", target_os = "macos"))]
#[test]
#[ignore = "needs enabled VepoFS extension or /dev/fuse and fusermount3"]
fn virtual_lease_save_policy() {
    lease_save_policy(true);
}

#[cfg(unix)]
fn lease_save_policy(lazy: bool) {
    let tmp = setup_repo();
    let repo = tmp.path();
    let pool = TempDir::new().unwrap();
    let v = |args: &[&str]| {
        let output = Command::new(vepo_bin())
            .current_dir(repo)
            .env("VEPO_LAZY_SLOT", if lazy { "1" } else { "0" })
            .env("VEPO_LEASE_AUTOSAVE_SECS", "0")
            .env("VEPO_SKELETON_DIR", pool.path())
            .args(args)
            .output()
            .unwrap();
        assert!(
            output.status.success(),
            "{args:?}: {}",
            String::from_utf8_lossy(&output.stderr)
        );
        String::from_utf8(output.stdout).unwrap().trim().to_owned()
    };
    let status = || serde_json::from_str::<serde_json::Value>(&v(&["status", "--json"])).unwrap();
    fs::create_dir_all(repo.join("target")).unwrap();
    fs::write(repo.join("target/tracked"), "base").unwrap();
    assert_eq!(
        run_cmd(repo, "git", &["add", "-f", "target/tracked"], None).0,
        0
    );
    assert_eq!(
        run_cmd(repo, "git", &["commit", "-qm", "track fixture"], None).0,
        0
    );
    v(&["init"]);
    v(&["new", "policy"]);
    let slot = std::path::PathBuf::from(v(&["slot", "create", "policy"]));
    let used_virtual = slot.join(".git").is_file();
    let recovery_root = slot.parent().unwrap().parent().unwrap();
    fs::write(slot.join("src/delta.ts"), "first").unwrap();
    v(&["lease", "checkpoint", "policy"]);

    // The new rule matches itself, two local files, two base files and a
    // previously checkpointed addition. Only the latter three are source.
    fs::write(slot.join("src/.gitignore"), "*\n").unwrap();
    fs::write(slot.join("src/local.txt"), "keep local").unwrap();
    fs::write(slot.join("src/promoted.txt"), "save later").unwrap();
    fs::write(slot.join("src/lib.ts"), "modified").unwrap();
    fs::write(slot.join("src/delta.ts"), "second").unwrap();
    fs::remove_file(slot.join("src/obsolete.ts")).unwrap();
    fs::write(slot.join("target/tracked"), "changed").unwrap();
    let before = status();
    v(&["lease", "checkpoint", "policy"]);
    let after = status();
    // A rule alone can make a previously excluded file saveable.
    fs::write(slot.join("src/.gitignore"), "*\n!promoted.txt\n").unwrap();
    let promoted = status();
    v(&["lease", "checkpoint", "policy"]);
    let saved = status();
    v(&["slot", "remove", "policy"]);
    let reopened = std::path::PathBuf::from(v(&["slot", "create", "policy"]));
    let modified = fs::read_to_string(reopened.join("src/lib.ts"));
    let delta = fs::read_to_string(reopened.join("src/delta.ts"));
    let included = fs::read_to_string(reopened.join("src/promoted.txt"));
    let tracked = fs::read_to_string(reopened.join("target/tracked"));
    let absent = ["src/local.txt", "src/.gitignore", "src/obsolete.ts"]
        .iter()
        .all(|p| !reopened.join(p).exists());
    v(&["slot", "remove", "policy"]);

    assert_eq!(used_virtual, lazy, "unexpected Slot backend");
    assert_eq!(
        before["active_slots"][0]["unsaved_paths"],
        serde_json::json!([
            "src/delta.ts",
            "src/lib.ts",
            "src/obsolete.ts",
            "target/tracked"
        ]),
        "{before}"
    );
    assert_eq!(
        after["active_slots"][0]["unsaved_paths"],
        serde_json::json!([]),
        "{after}"
    );
    assert_eq!(
        promoted["active_slots"][0]["unsaved_paths"],
        serde_json::json!(["src/promoted.txt"]),
        "{promoted}"
    );
    assert_eq!(
        saved["active_slots"][0]["unsaved_paths"],
        serde_json::json!([]),
        "{saved}"
    );
    assert_eq!(included.unwrap(), "save later");
    assert_eq!(tracked.unwrap(), "changed");
    assert_eq!(modified.unwrap(), "modified");
    assert_eq!(delta.unwrap(), "second");
    assert!(absent);
    let recovery = fs::read_dir(recovery_root)
        .unwrap()
        .flatten()
        .find(|item| {
            item.file_name()
                .to_string_lossy()
                .starts_with(".recovery-policy-")
        })
        .expect("ignored local files must be recoverable")
        .path();
    assert_eq!(
        fs::read(recovery.join("src/local.txt")).unwrap(),
        b"keep local"
    );
    assert!(recovery.join("src/.gitignore").is_file());
}

#[cfg(any(target_os = "macos", target_os = "linux"))]
#[test]
#[ignore = "needs enabled VepoFS extension or /dev/fuse and fusermount3"]
fn lazy_slot_pins_untouched_trees_and_checkpoints_writes() {
    use std::os::unix::fs::{symlink, PermissionsExt};
    let tmp = setup_repo();
    let repo = tmp.path();
    let pool = TempDir::new().unwrap();
    let v = |args: &[&str]| {
        let output = Command::new(vepo_bin())
            .current_dir(repo)
            .env("VEPO_LAZY_SLOT", "1")
            .env("VEPO_SKELETON_DIR", pool.path())
            .args(args)
            .output()
            .unwrap();
        assert!(
            output.status.success(),
            "{args:?}: {}",
            String::from_utf8_lossy(&output.stderr)
        );
        String::from_utf8(output.stdout).unwrap().trim().to_owned()
    };
    fs::create_dir_all(repo.join("outside/deep")).unwrap();
    fs::create_dir_all(repo.join("target")).unwrap();
    fs::write(repo.join("target/tracked.txt"), "initial").unwrap();
    assert_eq!(
        run_cmd(repo, "git", &["add", "-f", "target/tracked.txt"], None).0,
        0
    );
    let file = repo.join("outside/deep/tool");
    fs::write(&file, "#!/bin/sh\necho pinned\n").unwrap();
    fs::set_permissions(&file, fs::Permissions::from_mode(0o755)).unwrap();
    symlink("deep/tool", repo.join("outside/link")).unwrap();
    assert_eq!(run_cmd(repo, "git", &["add", "."], None).0, 0);
    assert_eq!(
        run_cmd(repo, "git", &["commit", "-qm", "outside"], None).0,
        0
    );
    let head = run_cmd(repo, "git", &["rev-parse", "HEAD"], None).1;
    v(&["init"]);
    v(&["new", "lazy"]);
    v(&["rm", "lazy", "src/obsolete.ts"]);
    assert_eq!(
        run_cmd(
            repo,
            vepo_bin(),
            &["edit", "lazy", "src/lib.ts", "--stdin"],
            Some("export const edited = true;\n")
        )
        .0,
        0
    );
    fs::write(&file, "advanced host").unwrap();
    assert_eq!(
        run_cmd(repo, "git", &["commit", "-qam", "later"], None).0,
        0
    );
    fs::write(repo.join("outside/extra"), "untracked").unwrap();
    let slot = std::path::PathBuf::from(v(&["slot", "create", "lazy"]));
    assert!(slot.join(".git").is_file(), "expected lazy gitfile");
    let private_git = fs::read_dir(repo.join(".vepo"))
        .unwrap()
        .flatten()
        .find(|e| e.file_name().to_string_lossy().starts_with("vepo-git-"))
        .unwrap()
        .path();
    assert!(!private_git.join("index").exists());
    assert_eq!(run_cmd(&slot, "git", &["rev-parse", "HEAD"], None).1, head);
    assert!(private_git.join("index").is_file());
    assert_eq!(
        run_cmd(&slot, "git", &["ls-files", "outside/deep/tool"], None).1,
        "outside/deep/tool\n"
    );
    assert!(!slot.join("src/obsolete.ts").exists());
    assert_eq!(
        fs::read_to_string(slot.join("src/lib.ts")).unwrap(),
        "export const edited = true;\n"
    );
    fs::write(&file, "dirty host").unwrap();
    assert!(!slot.join("outside/extra").exists());
    assert_eq!(fs::read_dir(slot.join("outside")).unwrap().count(), 2);
    assert_eq!(
        fs::read_link(slot.join("outside/link")).unwrap(),
        Path::new("deep/tool")
    );
    assert_eq!(run_cmd(&slot, "./outside/link", &[], None).1, "pinned\n");
    fs::write(slot.join("target/tracked.txt"), "changed").unwrap();
    fs::write(slot.join("target/generated"), "ignore me").unwrap();
    fs::write(slot.join("outside/new"), "local\n").unwrap();
    v(&["lease", "checkpoint", "lazy"]);
    assert_eq!(v(&["read", "lazy", "outside/new"]), "local");
    fs::rename(slot.join("outside/new"), slot.join("outside/deep/tool")).unwrap();
    v(&["lease", "checkpoint", "lazy"]);
    assert_eq!(v(&["read", "lazy", "outside/deep/tool"]), "local");
    assert_eq!(fs::read_to_string(file).unwrap(), "dirty host");
    fs::remove_file(slot.join("outside/deep/tool")).unwrap();
    v(&["lease", "checkpoint", "lazy"]);
    v(&["slot", "remove", "lazy"]);
    assert!(!slot.exists());
    let reopened = std::path::PathBuf::from(v(&["slot", "create", "lazy"]));
    assert!(!reopened.join("outside/deep/tool").exists());
    assert!(!reopened.join("outside/new").exists());
    assert_eq!(
        fs::read(reopened.join("target/tracked.txt")).unwrap(),
        b"changed"
    );
    assert!(!reopened.join("target/generated").exists());
    v(&["slot", "remove", "lazy"]);
}

/// A tool that moves Git HEAD inside a Slot (checkout, pull, reset) must not have the other
/// commit's content saved as edits to the Delta; commits made inside the Slot still count.
#[test]
fn slot_head_moved_off_base_is_not_saved_as_edits() {
    let dir = setup_repo();
    let p = dir.path();
    // A second commit elsewhere that touches a different file.
    run_cmd(p, "git", &["switch", "-qc", "other"], None);
    fs::write(p.join("src/other.ts"), "export const other = 2;\n").unwrap();
    run_cmd(p, "git", &["add", "."], None);
    run_cmd(p, "git", &["commit", "-qm", "other"], None);
    let other = run_cmd(p, "git", &["rev-parse", "HEAD"], None)
        .1
        .trim()
        .to_string();
    run_cmd(p, "git", &["switch", "-q", "main"], None);

    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "line"], None).0, 0);

    // 1. Checking out another commit inside `vepo run` is refused, and nothing is recorded.
    let script = format!("git checkout -q --detach {other} && echo '// edited' >> src/lib.ts");
    let (rc, _out, err) = run_cmd(
        p,
        vepo_bin(),
        &["run", "line", "--", "sh", "-c", &script],
        None,
    );
    assert_ne!(rc, 0, "run that moved HEAD should fail");
    assert!(
        err.contains("moved from the Delta's base"),
        "unexpected error: {err}"
    );
    let (_, diff, _) = run_cmd(p, vepo_bin(), &["diff", "line"], None);
    assert!(
        !diff.contains("other.ts"),
        "other commit leaked into the Delta: {diff}"
    );
    assert!(
        !diff.contains("// edited"),
        "edit after the checkout was saved: {diff}"
    );

    // 2. The next run reuses the Slot with HEAD back at the base: it succeeds, saves its edit,
    //    and sees none of the other commit's files. (Commits inside `vepo run` are blocked by
    //    its sandbox; the slot_head unit tests cover commits made in a lease Slot.)
    let script = "test ! -e src/other.ts && printf 'export const added = 3;\\n' >> src/lib.ts";
    let (rc, _out, err) = run_cmd(
        p,
        vepo_bin(),
        &["run", "line", "--", "sh", "-c", script],
        None,
    );
    assert_eq!(rc, 0, "run after a refused HEAD move failed: {err}");
    let (_, diff, _) = run_cmd(p, vepo_bin(), &["diff", "line"], None);
    assert!(diff.contains("added"), "edit missing: {diff}");
    assert!(
        !diff.contains("other.ts"),
        "other commit leaked into the Delta: {diff}"
    );
}

#[cfg(unix)]
#[test]
fn slot_head_editor_exit_preserves_rejected_work() {
    use std::os::unix::fs::PermissionsExt;
    let dir = setup_repo();
    let p = dir.path();
    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "work"], None).0, 0);
    let editor = p.join("test-editor");
    fs::write(
        &editor,
        r#"#!/bin/sh
set -e
cd "$1"
git switch --orphan empty
echo precious > untracked.txt
"#,
    )
    .unwrap();
    fs::set_permissions(&editor, fs::Permissions::from_mode(0o755)).unwrap();
    let (rc, _, err) = run_cmd(
        p,
        vepo_bin(),
        &["open", "work", "--editor", editor.to_str().unwrap()],
        None,
    );
    assert_ne!(rc, 0);
    let saved = Path::new(
        err.split("Unsaved files preserved at ")
            .nth(1)
            .unwrap_or_else(|| panic!("{err}"))
            .lines()
            .next()
            .unwrap(),
    );
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["run", "work", "--", "test", "-f", "src/lib.ts"],
            None
        )
        .0,
        0
    );
    assert_eq!(
        fs::read_to_string(saved.join("untracked.txt")).unwrap(),
        "precious\n"
    );
    assert!(!run_cmd(p, vepo_bin(), &["diff", "work"], None)
        .1
        .contains("untracked.txt"));
    fs::remove_dir_all(saved).unwrap();
    fs::remove_dir(saved.parent().unwrap()).unwrap();
}

#[test]
fn slot_head_mount_holds_both_sync_directions() {
    let dir = setup_repo();
    let p = dir.path();
    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "work"], None).0, 0);
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["mount", "work", "--daemon", "--poll-ms", "25"],
            None
        )
        .0,
        0
    );
    let slot = p.join(".vepo/mounts/work");
    let slot_git = vepo_project::slot_git_dir(&slot).expect("slot gitdir");
    fs::write(slot_git.join("index.lock"), "").unwrap();
    fs::write(slot.join("src/lib.ts"), "precious\n").unwrap();
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "work", "src/lib.ts", "--stdin"],
            Some("remote\n")
        )
        .0,
        0
    );
    std::thread::sleep(std::time::Duration::from_millis(350));
    let disk = fs::read_to_string(slot.join("src/lib.ts")).unwrap();
    let (rc, _, err) = run_cmd(p, vepo_bin(), &["unmount", "work"], None);
    assert_eq!(disk, "precious\n");
    assert_ne!(rc, 0);
    let saved = Path::new(
        err.split("Unsaved files preserved at ")
            .nth(1)
            .unwrap_or_else(|| panic!("{err}"))
            .lines()
            .next()
            .unwrap(),
    );
    assert_eq!(
        fs::read_to_string(saved.join("src/lib.ts")).unwrap(),
        "precious\n"
    );
    assert!(
        run_cmd(p, vepo_bin(), &["read", "work", "src/lib.ts"], None)
            .1
            .contains("remote")
    );
    fs::remove_dir_all(saved).unwrap();
    fs::remove_dir(saved.parent().unwrap()).unwrap();
}

#[test]
fn slot_head_lease_retries_after_checkout_and_accepts_local_commit() {
    let dir = setup_repo();
    let p = dir.path();
    let base = run_cmd(p, "git", &["rev-parse", "HEAD"], None).1;
    fs::write(p.join("src/foreign.ts"), "foreign\n").unwrap();
    assert_eq!(run_cmd(p, "git", &["add", "."], None).0, 0);
    assert_eq!(run_cmd(p, "git", &["commit", "-qm", "other"], None).0, 0);
    let other = run_cmd(p, "git", &["rev-parse", "HEAD"], None).1;
    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);
    assert_eq!(
        run_cmd(p, vepo_bin(), &["new", "work", "--base", base.trim()], None).0,
        0
    );
    let (rc, out, err) = run_cmd(p, vepo_bin(), &["slot", "create", "work"], None);
    assert_eq!(rc, 0, "{err}");
    let slot = Path::new(out.trim());
    let switch = |oid: &str| {
        let (rc, _, err) = run_cmd(slot, "git", &["switch", "--detach", oid.trim()], None);
        assert_eq!(rc, 0, "{err}");
    };
    switch(&other);
    fs::write(slot.join("src/precious.ts"), "local\n").unwrap();
    let checkpoint = || run_cmd(p, vepo_bin(), &["lease", "checkpoint", "work"], None);
    assert_ne!(checkpoint().0, 0);
    assert!(!run_cmd(p, vepo_bin(), &["diff", "work"], None)
        .1
        .contains("foreign"));
    switch(&base);
    assert_eq!(run_cmd(slot, "git", &["add", "src/precious.ts"], None).0, 0);
    assert_eq!(run_cmd(slot, "git", &["commit", "-qm", "mine"], None).0, 0);
    let (rc, _, err) = checkpoint();
    assert_eq!(rc, 0, "{err}");
    assert_eq!(
        run_cmd(p, vepo_bin(), &["read", "work", "src/precious.ts"], None).1,
        "local\n"
    );
    assert_eq!(
        run_cmd(p, vepo_bin(), &["slot", "remove", "work"], None).0,
        0
    );
}

#[test]
fn lease_refuses_to_run_after_dependency_change() {
    let dir = setup_repo();
    let p = dir.path();
    fs::write(p.join("package.json"), "{}").unwrap();
    fs::write(p.join("bun.lock"), "A").unwrap();
    assert_eq!(run_cmd(p, "git", &["add", "."], None).0, 0);
    assert_eq!(run_cmd(p, "git", &["commit", "-qm", "deps"], None).0, 0);
    for args in [&["init"][..], &["new", "a"], &["lease", "start", "a"]] {
        assert_eq!(run_cmd(p, vepo_bin(), args, None).0, 0);
    }
    let dispatch = || run_cmd(p, vepo_bin(), &["run", "a", "--", "true"], None);
    assert_eq!(dispatch().0, 0);
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "a", "bun.lock", "--stdin"],
            Some("B")
        )
        .0,
        0
    );
    let attempts = [dispatch(), dispatch()];
    let _ = run_cmd(p, vepo_bin(), &["lease", "end", "a", "--no-capture"], None);
    for (rc, _, err) in attempts {
        assert_ne!(rc, 0);
        assert!(err.contains("Dependency inputs changed"), "{err}");
    }
}

#[cfg(target_os = "linux")]
#[test]
fn linux_readonly_protects_overlay_directory_and_lease_runs() {
    let dir = setup_repo();
    let p = dir.path();
    let v = |args: &[&str]| run_cmd(p, vepo_bin(), args, None);
    assert_eq!(v(&["init"]).0, 0);
    assert_eq!(v(&["new", "work"]).0, 0);
    let script = r#"
        set -e
        test -r src/lib.ts
        if sh -c 'echo changed > src/lib.ts'; then exit 41; fi
        if touch src/new.ts; then exit 42; fi
        if rm src/obsolete.ts; then exit 43; fi
        if mv src/lib.ts moved; then exit 44; fi
        echo ok > scratch
        echo checked
    "#;
    for backend in ["linux-overlay", "mac-skeleton", "auto"] {
        if backend == "auto" {
            assert_eq!(v(&["lease", "start", "work"]).0, 0);
        }
        let (rc, out, err) = v(&[
            "run",
            "work",
            "--backend",
            backend,
            "--readonly",
            "src/",
            "--no-capture",
            "--",
            "sh",
            "-c",
            script,
        ]);
        if backend == "auto" {
            let _ = v(&["lease", "end", "work", "--no-capture"]);
            // A `--no-capture` run never executes in the leased Slot; it takes the
            // directory path in its own Slot, where the same rules apply.
            assert!(!err.contains("lease=slot-"), "{err}");
        }
        assert_eq!(rc, 0, "{backend} {out} {err}");
        assert!(out.contains("checked"));
        assert!(!p.join("scratch").exists());
    }
    // A captured run is dispatched to the live lease. It uses its own Delta because
    // the allowed `scratch` write is saved.
    assert_eq!(v(&["new", "leased"]).0, 0);
    assert_eq!(v(&["lease", "start", "leased"]).0, 0);
    let (rc, out, err) = v(&[
        "run",
        "leased",
        "--readonly",
        "src/",
        "--",
        "sh",
        "-c",
        script,
    ]);
    let _ = v(&["lease", "end", "leased", "--no-capture"]);
    assert!(err.contains("lease=slot-"), "{err}");
    assert_eq!(rc, 0, "leased {out} {err}");
    assert!(out.contains("checked"));
    assert!(!p.join("scratch").exists());
    let base_lib = fs::read_to_string(p.join("src/lib.ts")).unwrap();
    assert_eq!(v(&["read", "leased", "src/lib.ts"]).1, base_lib);
    assert_eq!(v(&["read", "leased", "src/obsolete.ts"]).0, 0);
    assert_ne!(v(&["read", "leased", "src/new.ts"]).0, 0);
    let (rc, out, _) = v(&["run", "work", "--readonly", "absent", "--", "echo", "ran"]);
    assert_ne!(rc, 0);
    assert!(!out.contains("ran"));
}

#[test]
fn v1_interface_switch_verify_logs_and_land_require_verified() {
    let dir = setup_repo();
    let p = dir.path();
    let v = |args: &[&str]| run_cmd(p, vepo_bin(), args, None);
    assert_eq!(v(&["init"]).0, 0);

    // 1. User Primary Workspace via `vepo switch --create`
    let (rc, out, err) = v(&["switch", "fix-v1", "--create", "--json"]);
    assert_eq!(rc, 0, "switch failed: {out} {err}");
    let sw: serde_json::Value = serde_json::from_str(&out).unwrap();
    let ws_path = std::path::PathBuf::from(sw["path"].as_str().unwrap());
    assert!(ws_path.is_dir());
    assert!(ws_path.join(".vepo-slot-meta").is_file());

    // `vepo workspace path` and `vepo workspace list --json`
    let (rc, wp, _) = v(&["workspace", "path"]);
    assert_eq!(rc, 0);
    assert_eq!(std::path::PathBuf::from(wp.trim()), ws_path);
    let (rc, wl, _) = v(&["workspace", "list", "--json"]);
    assert_eq!(rc, 0);
    assert!(wl.contains("user-primary"));

    // 2. Edit in Delta, verify --json records VerdictRecord + persisted log_id
    let (rc, _, err) = v(&[
        "edit",
        "fix-v1",
        "src/lib.ts",
        "--replace",
        "return a + b;",
        "--with",
        "return a + b + 0;",
    ]);
    assert_eq!(rc, 0, "edit failed: {err}");

    // Without a fresh command a diagnostic cannot authorize publication.
    let (rc, _, err) = v(&["land", "fix-v1", "--require-verified"]);
    assert_eq!(rc, 6);
    assert!(err.contains("VERIFIED_LAND_UNAVAILABLE"));

    // Run `vepo verify fix-v1 --json -- true` and retrieve persisted log via `vepo logs`
    let (rc, vout, verr) = v(&["verify", "fix-v1", "--json", "--", "true"]);
    assert_eq!(rc, 0, "verify failed: {vout} {verr}");
    let vrec: serde_json::Value = serde_json::from_str(&vout).unwrap();
    let log_id = vrec["log_id"].as_str().unwrap();
    let (rc, lout, _) = v(&["logs", log_id, "--json"]);
    assert_eq!(rc, 0);
    assert!(lout.contains(log_id));

    // A passing diagnostic cannot establish what actually ran.
    let (rc, lout, lerr) = v(&["land", "fix-v1", "--require-verified", "--json"]);
    assert_eq!(rc, 6, "unexpected verified publication: {lout} {lerr}");
    assert!(lerr.contains("VERIFIED_LAND_UNAVAILABLE"));
    // Exercise the explicit HEAD guard separately from diagnostic verification.
    let (_, head, _) = run_cmd(p, "git", &["rev-parse", "HEAD"], None);
    let (rc, lout, lerr) = v(&["land", "fix-v1", "--expected-head", head.trim(), "--json"]);
    assert_eq!(rc, 0, "pinned land failed: {lout} {lerr}");
    let landed: serde_json::Value = serde_json::from_str(&lout).unwrap();
    assert!(landed["commit_oid"].as_str().is_some());
}

#[test]
fn python_same_second_slot_reuse_never_loads_stale_bytecode() {
    // Prefer `/usr/bin/python3` on macOS when available because Apple's system Python sets
    // `sys.pycache_prefix = ~/Library/Caches/com.apple.python`, which lives outside the Slot.
    let py_bin = if cfg!(target_os = "macos") && std::path::Path::new("/usr/bin/python3").is_file()
    {
        "/usr/bin/python3"
    } else {
        "python3"
    };
    if !Command::new(py_bin)
        .arg("--version")
        .output()
        .map(|o| o.status.success())
        .unwrap_or(false)
    {
        return;
    }

    let tmp = setup_repo();
    let p = tmp.path();
    fs::write(p.join("pyproject.toml"), "[project]\nname = \"mypkg\"\n").unwrap();
    fs::create_dir_all(p.join("mypkg")).unwrap();
    fs::write(p.join("mypkg/__init__.py"), "WHO = 'host'\n").unwrap();
    run_cmd(p, "git", &["add", "pyproject.toml", "mypkg"], None);
    run_cmd(p, "git", &["commit", "-m", "add python pkg"], None);
    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "py-a"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "py-b"], None).0, 0);
    // Equal-length replacements so Python's 1-second timestamp+size `.pyc` header
    // collides whenever a shared bytecode cache (e.g. macOS ~/Library/Caches/com.apple.python)
    // is reused across `py-a` and `py-b` within the same wall-clock second.
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "py-a", "mypkg/__init__.py", "--stdin"],
            Some("WHO = 'from-a'\n")
        )
        .0,
        0
    );
    assert_eq!(
        run_cmd(
            p,
            vepo_bin(),
            &["edit", "py-b", "mypkg/__init__.py", "--stdin"],
            Some("WHO = 'from-b'\n")
        )
        .0,
        0
    );

    let run_py = |delta: &str, custom_prefix: Option<&std::path::Path>| -> (i32, String, String) {
        let mut cmd = Command::new(vepo_bin());
        cmd.current_dir(p)
            .env_remove("PYTHONDONTWRITEBYTECODE")
            .env_remove("PYTHONPYCACHEPREFIX");
        if let Some(pref) = custom_prefix {
            cmd.env("PYTHONPYCACHEPREFIX", pref);
        }
        let out = cmd
            .args([
                "run",
                "--no-capture",
                delta,
                "--",
                py_bin,
                "-c",
                "import mypkg, os, sys; print(mypkg.WHO); print(os.environ.get('PYTHONDONTWRITEBYTECODE', '')); print(os.environ.get('PYTHONPYCACHEPREFIX', '')); print(sys.pycache_prefix or '')",
            ])
            .output()
            .unwrap();
        (
            out.status.code().unwrap_or(-1),
            String::from_utf8_lossy(&out.stdout).to_string(),
            String::from_utf8_lossy(&out.stderr).to_string(),
        )
    };

    // Warm slot-0 first so subsequent back-to-back runs execute in <50ms (same integer second).
    let (rc_warm, out_warm, err_warm) = run_py("py-a", None);
    assert_eq!(rc_warm, 0, "warmup failed: {err_warm}");
    assert_eq!(out_warm.lines().next().unwrap_or(""), "from-a");

    for round in 0..3 {
        // Align near the start of a wall-clock second so A and B share `int(mtime)`.
        let subsec_ms = std::time::SystemTime::now()
            .duration_since(std::time::UNIX_EPOCH)
            .unwrap()
            .subsec_millis();
        if subsec_ms > 350 {
            std::thread::sleep(std::time::Duration::from_millis((1020 - subsec_ms) as u64));
        }

        let (rc_a, out_a, err_a) = run_py("py-a", None);
        let (rc_b, out_b, err_b) = run_py("py-b", None);
        assert_eq!(rc_a, 0, "round {round} py-a failed: {err_a}");
        assert_eq!(rc_b, 0, "round {round} py-b failed: {err_b}");
        let mut lines_a = out_a.lines();
        let mut lines_b = out_b.lines();
        assert_eq!(
            lines_a.next().unwrap_or(""),
            "from-a",
            "round {round} py-a stale import"
        );
        assert_eq!(
            lines_b.next().unwrap_or(""),
            "from-b",
            "round {round} py-b stale import"
        );
        let dont_write_a = lines_a.next().unwrap_or("");
        let dont_write_b = lines_b.next().unwrap_or("");
        assert_eq!(
            dont_write_a, "1",
            "round {round}: expected PYTHONDONTWRITEBYTECODE=1 by default for py-a"
        );
        assert_eq!(
            dont_write_b, "1",
            "round {round}: expected PYTHONDONTWRITEBYTECODE=1 by default for py-b"
        );
        let env_pref_a = lines_a.next().unwrap_or("");
        let env_pref_b = lines_b.next().unwrap_or("");
        assert!(
            env_pref_a.is_empty() && env_pref_b.is_empty(),
            "round {round}: PYTHONPYCACHEPREFIX env must not be injected by default (a={env_pref_a:?}, b={env_pref_b:?})"
        );
    }

    // Explicit caller-set `PYTHONPYCACHEPREFIX` must be preserved.
    let custom_dir = TempDir::new().unwrap();
    let (rc_c, out_c, err_c) = run_py("py-b", Some(custom_dir.path()));
    assert_eq!(rc_c, 0, "custom PYTHONPYCACHEPREFIX run failed: {err_c}");
    let mut lines_c = out_c.lines();
    assert_eq!(lines_c.next().unwrap_or(""), "from-b");
    assert_eq!(
        lines_c.next().unwrap_or(""),
        "",
        "PYTHONDONTWRITEBYTECODE must not be forced when PYTHONPYCACHEPREFIX is explicitly set"
    );
    assert_eq!(
        lines_c.next().unwrap_or(""),
        custom_dir.path().to_string_lossy(),
        "caller-set PYTHONPYCACHEPREFIX env must be preserved"
    );
    assert_eq!(
        lines_c.next().unwrap_or(""),
        custom_dir.path().to_string_lossy(),
        "caller-set sys.pycache_prefix must be preserved"
    );
}

#[test]
fn help_all_lists_every_subcommand_and_guards_explain_themselves() {
    let tmp = setup_repo();
    let p = tmp.path();
    assert_eq!(run_cmd(p, vepo_bin(), &["init"], None).0, 0);
    assert_eq!(run_cmd(p, vepo_bin(), &["new", "feat"], None).0, 0);

    // `help-all` is read from the command tree: commands the hand-written list had
    // dropped are present, hidden power-user commands too, internal entry points not.
    let (rc, all, err) = run_cmd(p, vepo_bin(), &["help-all"], None);
    assert_eq!(rc, 0, "{err}");
    for name in [
        "init",
        "draft",
        "splice",
        "syntax",
        "check",
        "experiment",
        "review",
        "compare",
        "team",
        "switch",
        "workspace",
        "stats",
        "logs",
        "redo",
        "assumptions",
        "unrecord",
        "lease",
        "help-all",
    ] {
        assert!(
            all.lines()
                .any(|l| l.split_whitespace().next() == Some(name)),
            "help-all should list `{name}`:\n{all}"
        );
    }
    assert!(!all.contains("__build-index"), "{all}");

    // A `[verify.default]` policy without a command is a configuration error, not a panic.
    fs::write(
        p.join("vepo.toml"),
        "[verify.default]\nmode = \"standard\"\n",
    )
    .unwrap();
    let (rc, out, err) = run_cmd(p, vepo_bin(), &["verify", "feat"], None);
    assert_ne!(rc, 0, "{out}");
    assert!(err.contains("POLICY_REQUIRED"), "{err}");
    assert!(!err.contains("panicked"), "{err}");
    fs::remove_file(p.join("vepo.toml")).unwrap();

    // A failed `land` guard keeps exit code 4 and now says which guard failed.
    let wrong = "0".repeat(40);
    let (rc, out, err) = run_cmd(
        p,
        vepo_bin(),
        &["land", "feat", "--expected-head", &wrong],
        None,
    );
    assert_eq!(rc, 4, "{out} {err}");
    assert!(err.contains("expected") && err.contains(&wrong), "{err}");
    let (rc, out, err) = run_cmd(
        p,
        vepo_bin(),
        &["land", "feat", "--expected-branch", "not-this-branch"],
        None,
    );
    assert_eq!(rc, 4, "{out} {err}");
    assert!(err.contains("refs/heads/not-this-branch"), "{err}");

    // `vepo logs` never reads outside `.vepo/logs`.
    fs::create_dir_all(p.join(".vepo").join("logs")).unwrap();
    fs::write(p.join(".vepo").join("outside.combined"), "secret").unwrap();
    let (rc, out, err) = run_cmd(p, vepo_bin(), &["logs", "../outside"], None);
    assert_ne!(rc, 0, "{out}");
    assert!(
        !out.contains("secret") && err.contains("not found"),
        "{out} {err}"
    );
}
