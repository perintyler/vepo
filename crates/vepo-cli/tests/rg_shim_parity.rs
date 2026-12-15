#![cfg(unix)]

use std::fs;
use std::os::unix::fs::symlink;
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};
use std::time::{Duration, Instant};
use tempfile::TempDir;

mod common;

fn vepo_bin() -> PathBuf {
    let _ = common::ensure_isolated_data_dir();
    PathBuf::from(env!("CARGO_BIN_EXE_vepo"))
}

/// Locate a real `rg` binary on the host (skipping any symlink pointing to `vepo`).
fn find_real_rg() -> Option<PathBuf> {
    if let Ok(explicit) = std::env::var("VEPO_REAL_RG") {
        let p = PathBuf::from(explicit.trim());
        if p.is_file() {
            return Some(p);
        }
    }
    if let Ok(path_var) = std::env::var("PATH") {
        for dir in std::env::split_paths(&path_var) {
            let cand = dir.join("rg");
            if cand.is_file() {
                let canon = fs::canonicalize(&cand).unwrap_or_else(|_| cand.clone());
                if canon.file_name().and_then(|n| n.to_str()) != Some("vepo") {
                    return Some(cand);
                }
            }
        }
    }
    for fallback in ["/opt/homebrew/bin/rg", "/usr/local/bin/rg", "/usr/bin/rg"] {
        let p = PathBuf::from(fallback);
        if p.is_file() {
            return Some(p);
        }
    }
    None
}

fn run_ok_env(cwd: &Path, bin: &Path, args: &[&str], envs: &[(&str, &str)]) -> String {
    let mut cmd = Command::new(bin);
    cmd.args(args).current_dir(cwd).stdin(Stdio::null());
    for (k, v) in envs {
        cmd.env(k, v);
    }
    let out = cmd
        .output()
        .unwrap_or_else(|e| panic!("failed to run {} {:?}: {e}", bin.display(), args));
    assert!(
        out.status.success(),
        "{} {:?} failed (rc={:?})\nstdout:\n{}\nstderr:\n{}",
        bin.display(),
        args,
        out.status.code(),
        String::from_utf8_lossy(&out.stdout),
        String::from_utf8_lossy(&out.stderr),
    );
    String::from_utf8_lossy(&out.stdout).to_string()
}

fn run_ok(cwd: &Path, bin: &Path, args: &[&str]) -> String {
    run_ok_env(cwd, bin, args, &[])
}

fn read_delta_ref_id(repo: &Path, vepo: &Path, slot_name: &str) -> String {
    let out = run_ok(repo, vepo, &["list"]);
    for line in out.lines() {
        let mut parts = line.split_whitespace();
        if parts.next() == Some(slot_name) {
            if let Some(id) = parts.next() {
                return id.to_string();
            }
        }
    }
    panic!("delta `{slot_name}` not found in `vepo list` output:\n{out}");
}

fn parse_export(env_output: &str, key: &str) -> String {
    let prefix = format!("export {key}=\"");
    for line in env_output.lines() {
        if let Some(rest) = line.strip_prefix(&prefix) {
            if let Some(val) = rest.strip_suffix('"') {
                return val.to_string();
            }
        }
    }
    panic!("missing `{key}` in `vepo slot env` output:\n{env_output}");
}

struct SlotGuard {
    repo_root: PathBuf,
    slot_name: String,
}

impl Drop for SlotGuard {
    fn drop(&mut self) {
        let _ = Command::new(vepo_bin())
            .args(["slot", "remove", &self.slot_name, "--no-capture"])
            .current_dir(&self.repo_root)
            .stdin(Stdio::null())
            .output();
    }
}

struct RgHarness {
    shim_rg: PathBuf,
    bin_dir: PathBuf,
    slot_dir: PathBuf,
    lease_sock: PathBuf,
    real_rg: PathBuf,
}

impl RgHarness {
    fn run(
        &self,
        cwd: &Path,
        real_rg_override: &str,
        bypass_shim: bool,
        args: &[&str],
    ) -> (i32, Vec<u8>, String) {
        let orig_path = std::env::var("PATH").unwrap_or_default();
        let new_path = format!("{}:{orig_path}", self.bin_dir.display());
        let mut cmd = Command::new(&self.shim_rg);
        cmd.args(args)
            .current_dir(cwd)
            .stdin(Stdio::null())
            .env("PATH", new_path)
            .env("VEPO_SLOT_DIR", &self.slot_dir)
            .env("VEPO_LEASE_SOCK", &self.lease_sock)
            .env("VEPO_REAL_RG", real_rg_override);
        if bypass_shim {
            cmd.env("VEPO_NO_RG_SHIM", "1");
        } else {
            cmd.env_remove("VEPO_NO_RG_SHIM");
        }
        let out = cmd
            .output()
            .unwrap_or_else(|e| panic!("failed to run rg shim {:?}: {e}", args));
        (
            out.status.code().unwrap_or(-1),
            out.stdout,
            String::from_utf8_lossy(&out.stderr).to_string(),
        )
    }

    /// Compare the `rg` shim (forced onto the lease fast path by pointing `VEPO_REAL_RG` to a
    /// nonexistent binary so any accidental fallback fails with exit 127) byte-for-byte against
    /// real `rg` (`VEPO_NO_RG_SHIM=1` + `--sort=path` for deterministic multi-file ordering).
    fn assert_fast_path_parity(&self, cwd: &Path, args: &[&str]) {
        let (shim_rc, shim_out, shim_err) =
            self.run(cwd, "/nonexistent/vepo-rg-must-use-fast-path", false, args);

        let mut real_args = Vec::with_capacity(args.len() + 1);
        real_args.push("--sort=path");
        real_args.extend_from_slice(args);
        let (real_rc, real_out, real_err) =
            self.run(cwd, &self.real_rg.display().to_string(), true, &real_args);

        assert_eq!(
            shim_rc, real_rc,
            "exit code mismatch for `rg {:?}`\nshim stderr: {shim_err}\nreal stderr: {real_err}\nshim stdout:\n{}\nreal stdout:\n{}",
            args,
            String::from_utf8_lossy(&shim_out),
            String::from_utf8_lossy(&real_out),
        );
        assert_eq!(
            shim_out,
            real_out,
            "stdout mismatch for `rg {:?}`\n--- SHIM ---\n{}\n--- REAL ---\n{}",
            args,
            String::from_utf8_lossy(&shim_out),
            String::from_utf8_lossy(&real_out),
        );
    }

    /// Compare fallback cases (where `VEPO_REAL_RG` is set to the real binary) byte-for-byte.
    fn assert_fallback_parity(&self, cwd: &Path, args: &[&str]) {
        let real_rg_str = self.real_rg.display().to_string();
        let mut sorted_args = Vec::with_capacity(args.len() + 1);
        sorted_args.push("--sort=path");
        sorted_args.extend_from_slice(args);

        let (shim_rc, shim_out, shim_err) = self.run(cwd, &real_rg_str, false, &sorted_args);
        let (real_rc, real_out, real_err) = self.run(cwd, &real_rg_str, true, &sorted_args);

        assert_eq!(
            shim_rc, real_rc,
            "fallback exit code mismatch for `rg {:?}`\nshim stderr: {shim_err}\nreal stderr: {real_err}",
            args
        );
        assert_eq!(
            shim_out,
            real_out,
            "fallback stdout mismatch for `rg {:?}`\n--- SHIM ---\n{}\n--- REAL ---\n{}",
            args,
            String::from_utf8_lossy(&shim_out),
            String::from_utf8_lossy(&real_out),
        );
    }
}

#[test]
fn rg_shim_byte_for_byte_parity_including_live_dirty_overlay_and_fallbacks() {
    let Some(real_rg) = find_real_rg() else {
        if std::env::var("CI").is_ok() {
            panic!("rg_shim_parity requires real `rg` on PATH (or VEPO_REAL_RG) when CI is set");
        }
        eprintln!("skipping rg_shim_parity: real `rg` not installed on host");
        return;
    };

    let tmp = TempDir::new().unwrap();
    let repo = tmp.path().join("repo");
    fs::create_dir_all(repo.join("src/nested")).unwrap();
    fs::create_dir_all(repo.join("docs")).unwrap();
    fs::create_dir_all(repo.join("node_modules/pkg")).unwrap();

    // `.gitignore` ignores `*.log` and `node_modules/`
    fs::write(repo.join(".gitignore"), "*.log\nnode_modules/\n").unwrap();

    fs::write(
        repo.join("src/alpha.rs"),
        "fn header() {}\n\
         fn alpha_first() { let x = \"token\"; }\n\
         fn middle() {}\n\
         fn spacer() {}\n\
         fn alpha_second() { let y = \"tokenizer\"; }\n\
         fn footer() {}\n",
    )
    .unwrap();

    fs::write(
        repo.join("src/nested/mixed.rs"),
        "// Alpha mixed-case header\n\
         pub fn call_it() { let v = \"foo.bar[0]\"; }\n\
         pub fn multi() {\n\
             // multi_start\n\
             // multi_end\n\
         }\n",
    )
    .unwrap();

    fs::write(
        repo.join("src/to_delete.rs"),
        "pub fn alpha_delete_me() {}\npub fn beta_delete_me() {}\n",
    )
    .unwrap();

    fs::write(
        repo.join("docs/guide.md"),
        "# Guide\nThis mentions beta and ALPHA and token.\nAlso foo.bar[0] literally.\n",
    )
    .unwrap();

    fs::write(repo.join("root_lib.rs"), "pub fn alpha_root() {}\n").unwrap();

    // Ignored files on disk (untracked by git)
    fs::write(repo.join("debug.log"), "alpha beta token foo.bar[0]\n").unwrap();
    fs::write(
        repo.join("node_modules/pkg/index.js"),
        "export const pkg_symbol = 'alpha inside node_modules';\n",
    )
    .unwrap();

    // Initialize git repo and commit tracked files
    let git = Path::new("git");
    run_ok(&repo, git, &["init", "-q", "-b", "main"]);
    run_ok(&repo, git, &["config", "user.email", "test@vepo.dev"]);
    run_ok(&repo, git, &["config", "user.name", "Vepo Test"]);
    run_ok(&repo, git, &["add", "."]);
    run_ok(&repo, git, &["commit", "-q", "-m", "initial"]);

    // `vepo init` + `vepo slot create` (with autosave disabled so we can verify `rg` never publishes a Delta)
    let vepo = vepo_bin();
    run_ok(&repo, &vepo, &["init"]);
    let slot_name = "rg-parity-slot";
    let slot_dir_str = run_ok_env(
        &repo,
        &vepo,
        &["slot", "create", slot_name],
        &[("VEPO_LEASE_AUTOSAVE_SECS", "0")],
    );
    let _guard = SlotGuard {
        repo_root: repo.clone(),
        slot_name: slot_name.to_string(),
    };
    let slot_dir = PathBuf::from(slot_dir_str.trim());
    assert!(
        slot_dir.is_dir(),
        "slot dir does not exist: {}",
        slot_dir.display()
    );

    let env_out = run_ok(&repo, &vepo, &["slot", "env", slot_name]);
    let lease_sock = PathBuf::from(parse_export(&env_out, "VEPO_LEASE_SOCK"));
    assert!(
        lease_sock.exists(),
        "lease socket missing: {}",
        lease_sock.display()
    );

    // Ensure `node_modules/pkg/index.js` also exists inside the slot for the fallback test.
    fs::create_dir_all(slot_dir.join("node_modules/pkg")).unwrap();
    fs::write(
        slot_dir.join("node_modules/pkg/index.js"),
        "export const pkg_symbol = 'alpha inside node_modules';\n",
    )
    .unwrap();

    // Create `<tmp>/bin/rg -> <vepo_bin>`
    let bin_dir = tmp.path().join("bin");
    fs::create_dir_all(&bin_dir).unwrap();
    let shim_rg = bin_dir.join("rg");
    symlink(&vepo, &shim_rg).unwrap();

    let harness = RgHarness {
        shim_rg,
        bin_dir,
        slot_dir: slot_dir.clone(),
        lease_sock,
        real_rg,
    };

    // On Linux the lease registers its inotify watches in the background after `slot create`
    // returns, and `rg` correctly falls back to real `rg` until registration finishes and the
    // pending rescan is settled. Wait (bounded) for the fast path to come up; every case below
    // still forces the fast path, so a lease that never serves it fails here.
    let deadline = Instant::now() + Duration::from_secs(10);
    loop {
        let (rc, _, err) = harness.run(
            &slot_dir,
            "/nonexistent/vepo-rg-must-use-fast-path",
            false,
            &["-n", "alpha"],
        );
        if rc != 127 {
            break;
        }
        assert!(
            Instant::now() < deadline,
            "lease never served the rg fast path after slot create: {err}"
        );
        std::thread::sleep(Duration::from_millis(25));
    }

    // 1. Clean-slot fast-path byte-for-byte parity across all common agent flags
    let clean_cases: &[&[&str]] = &[
        &["-n", "alpha"],
        &["-i", "alpha"],
        &["-il", "alpha"],
        &["-F", "foo.bar[0]"],
        &["-w", "token"],
        &["-c", "alpha"],
        &["-m", "1", "-n", "alpha"],
        &["-C", "1", "-n", "alpha"],
        &["--files"],
        &["-g", "*.rs", "-n", "alpha"],
        &["-n", "alpha", "src"],
        &["-n", "alpha|beta"],
        &["-n", "nonexistent_symbol_xyz"], // exit code 1 parity
    ];

    for args in clean_cases {
        harness.assert_fast_path_parity(&slot_dir, args);
    }

    // 2. Live uncheckpointed dirty overlay: edit + create + delete + gitignored + binary
    //    (NO `vepo lease checkpoint`!)
    let ref_id_before_dirty_rg = read_delta_ref_id(&repo, &vepo, slot_name);
    fs::write(
        slot_dir.join("src/alpha.rs"),
        "fn header() {}\n\
         fn alpha_edited_live() { let x = \"token\"; }\n\
         fn middle() {}\n\
         fn spacer() {}\n\
         fn no_more_second() { let y = \"tokenizer\"; }\n\
         fn footer() {}\n",
    )
    .unwrap();
    fs::write(
        slot_dir.join("src/live_created.rs"),
        "pub fn alpha_brand_new() {}\npub fn beta_brand_new() { let z = \"foo.bar[0]\"; }\n",
    )
    .unwrap();
    fs::remove_file(slot_dir.join("src/to_delete.rs")).unwrap();
    // Untracked `.gitignore`d file and binary file must NOT show up in results
    fs::write(
        slot_dir.join("live_ignored.log"),
        "alpha beta token foo.bar[0]\n",
    )
    .unwrap();
    fs::write(
        slot_dir.join("src/binary_blob.bin"),
        b"\x00\x01\x02alpha_binary_match\n",
    )
    .unwrap();

    // Wait briefly for FSEvents to deliver the dirty events to the lease daemon's journal.
    let deadline = Instant::now() + Duration::from_secs(3);
    loop {
        let (rc, out, _) = harness.run(
            &slot_dir,
            "/nonexistent/vepo-rg-must-use-fast-path",
            false,
            &["-n", "alpha_brand_new"],
        );
        let text = String::from_utf8_lossy(&out);
        let (del_rc, _, _) = harness.run(
            &slot_dir,
            "/nonexistent/vepo-rg-must-use-fast-path",
            false,
            &["-n", "alpha_delete_me"],
        );
        if rc == 0 && text.contains("src/live_created.rs:1:") && del_rc == 1 {
            break;
        }
        assert!(
            Instant::now() < deadline,
            "timed out waiting for FSEvents live dirty overlay (rc={rc}, del_rc={del_rc}, out={text})"
        );
        std::thread::sleep(Duration::from_millis(25));
    }

    // Re-run all queries against the live uncheckpointed dirty slot (still forcing fast path!)
    let dirty_cases: &[&[&str]] = &[
        &["-n", "alpha"],
        &["-i", "alpha"],
        &["-il", "alpha"],
        &["-F", "foo.bar[0]"],
        &["-w", "token"],
        &["-c", "alpha"],
        &["-m", "1", "-n", "alpha"],
        &["-C", "1", "-n", "alpha"],
        &["--files"],
        &["-g", "*.rs", "-n", "alpha"],
        &["-n", "alpha", "src"],
        &["-n", "alpha|beta"],
        &["-n", "alpha_delete_me"], // deleted file -> exit code 1
        &["-n", "alpha_edited_live"],
        &["-n", "alpha_brand_new"],
        &["-n", "alpha_binary_match"], // binary file -> exit code 1
    ];

    for args in dirty_cases {
        harness.assert_fast_path_parity(&slot_dir, args);
    }

    // 3. Fallback cases: `-U` multiline and explicit `node_modules` search
    harness.assert_fallback_parity(&slot_dir, &["-U", "-n", "multi_start\\n.*multi_end"]);
    harness.assert_fallback_parity(&slot_dir, &["-n", "pkg_symbol", "node_modules"]);

    // Verify `rg` searches over pending dirty edits did NOT publish a new durable Delta revision.
    let ref_id_after_dirty_rg = read_delta_ref_id(&repo, &vepo, slot_name);
    assert_eq!(
        ref_id_before_dirty_rg, ref_id_after_dirty_rg,
        "dirty rg searches must not publish a Delta when VEPO_LEASE_AUTOSAVE_SECS=0"
    );

    eprintln!(
        "rg_shim_parity: PASS (accelerated clean={} + dirty={}, fallback=2, ref_id_unchanged={})",
        clean_cases.len(),
        dirty_cases.len(),
        ref_id_after_dirty_rg
    );
}
