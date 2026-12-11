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
