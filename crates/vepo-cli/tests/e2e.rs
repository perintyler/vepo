use std::fs;
use std::io::Write;
use std::path::Path;
use std::process::{Command, Stdio};
use tempfile::TempDir;

fn vepo_bin() -> &'static str {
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
    let (rc_c, conf_json, _) = run_cmd(p, vepo_bin(), &["conflicts", "ab"], None);
    assert_eq!(rc_c, 0);
    let parsed: serde_json::Value = serde_json::from_str(&conf_json).unwrap();
    let cid = parsed[0]["id"].as_str().unwrap();

    let (rc_r, res_out, _) = run_cmd(p, vepo_bin(), &["resolve", "ab", cid, "--side", "1"], None);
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
    assert_eq!(lines[1]["result"]["tools"].as_array().unwrap().len(), 9);
    assert!(lines[2]["result"]["content"][0]["text"]
        .as_str()
        .unwrap()
        .contains("mcp-d"));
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

    // Bug #6: `--no-capture` (and `vepo verify`) kernel-locks the slot read-only on macOS
    // (blocking writes to source files) AND guarantees the next run sees a 100% clean slot!
    let (rc_dirty, _, _) = run_cmd(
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
    #[cfg(target_os = "macos")]
    assert_ne!(
        rc_dirty, 0,
        "macOS Seatbelt should block source writes during --no-capture / verify"
    );
    #[cfg(not(target_os = "macos"))]
    let _ = rc_dirty;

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
