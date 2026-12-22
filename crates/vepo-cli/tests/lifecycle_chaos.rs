#![cfg(unix)]

use std::fs;
use std::io::{BufRead, BufReader, Write};
use std::os::unix::fs::symlink;
use std::os::unix::net::UnixStream;
use std::path::{Path, PathBuf};
use std::process::{Command, Output, Stdio};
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

fn run_cmd(cwd: &Path, bin: &Path, args: &[&str], envs: &[(&str, &str)]) -> Output {
    let mut cmd = Command::new(bin);
    cmd.args(args).current_dir(cwd).stdin(Stdio::null());
    for (k, v) in envs {
        cmd.env(k, v);
    }
    cmd.output()
        .unwrap_or_else(|e| panic!("failed to run {} {:?}: {e}", bin.display(), args))
}

fn run_ok_env(cwd: &Path, bin: &Path, args: &[&str], envs: &[(&str, &str)]) -> String {
    let out = run_cmd(cwd, bin, args, envs);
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

fn init_git_repo(repo: &Path) {
    let git = Path::new("git");
    run_ok(repo, git, &["init", "-q", "-b", "main"]);
    run_ok(repo, git, &["config", "user.email", "chaos@vepo.dev"]);
    run_ok(repo, git, &["config", "user.name", "Vepo Chaos"]);
    run_ok(repo, git, &["add", "."]);
    run_ok(repo, git, &["commit", "-q", "-m", "initial"]);
}

struct SlotGuard {
    repo_root: PathBuf,
    slot_name: String,
    active: bool,
}

impl SlotGuard {
    fn new(repo_root: PathBuf, slot_name: &str) -> Self {
        Self {
            repo_root,
            slot_name: slot_name.to_string(),
            active: true,
        }
    }

    /// Only after asserting the exact private bytes in disposable fixtures.
    fn finish_fixture(mut self, staged: bool) {
        let name = &self.slot_name;
        let record = vepo_project::lease_client::transition_path(&self.repo_root, name)
            .with_extension("json");
        let meta: serde_json::Value = serde_json::from_slice(&fs::read(&record).unwrap()).unwrap();
        let sock = vepo_project::lease_client::lease_sock_path(&self.repo_root, name);
        assert_eq!(meta["sock_path"], sock.to_str().unwrap());
        let pid = libc::pid_t::try_from(meta["pid"].as_u64().unwrap()).unwrap();
        assert!(pid > 0);
        let mut args = vec!["slot", "remove", name, "--no-capture"];
        if staged {
            let refusal = run_cmd(&self.repo_root, &vepo_bin(), &args, &[]);
            assert!(!refusal.status.success(), "{refusal:?}");
            assert!(sock.exists());
            args.push("--discard-staged");
        }
        run_ok(&self.repo_root, &vepo_bin(), &args);
        self.disarm();
        let deadline = Instant::now() + Duration::from_secs(5);
        // SAFETY: signal zero checks only this fixture's positive PID.
        while unsafe { libc::kill(pid, 0) } == 0 {
            assert!(
                Instant::now() < deadline,
                "fixture daemon {pid} survived release"
            );
            std::thread::sleep(Duration::from_millis(25));
        }
        assert!(!sock.exists() && !record.exists());
    }

    fn disarm(&mut self) {
        self.active = false;
    }
}

impl Drop for SlotGuard {
    fn drop(&mut self) {
        if self.active {
            let out = Command::new(vepo_bin())
                .args(["slot", "remove", &self.slot_name, "--no-capture", "--json"])
                .current_dir(&self.repo_root)
                .stdin(Stdio::null())
                .output();
            // `slot remove` moves the test's gitignored files to a recovery folder beside the
            // Slot pool (in `$HOME` for these tests); delete it so runs leave nothing behind.
            if let Some(dir) = out
                .ok()
                .and_then(|o| serde_json::from_slice::<serde_json::Value>(&o.stdout).ok())
                .and_then(|v| v["preserved_dir"].as_str().map(PathBuf::from))
            {
                if dir
                    .file_name()
                    .is_some_and(|n| n.to_string_lossy().starts_with(".recovery-"))
                {
                    let _ = fs::remove_dir_all(dir);
                }
            }
        }
    }
}

fn collect_files_recursive(dir: &Path, out: &mut Vec<PathBuf>) {
    if let Ok(entries) = fs::read_dir(dir) {
        for entry in entries.flatten() {
            let p = entry.path();
            if p.is_dir() {
                collect_files_recursive(&p, out);
            } else if p.is_file() {
                out.push(p);
            }
        }
    }
}

#[test]
fn chaos_fsevents_overflow_fallback_preserves_edits_and_rg_parity() {
    let tmp = TempDir::new().unwrap();
    let repo = tmp.path().join("repo");
    fs::create_dir_all(repo.join("src")).unwrap();

    fs::write(
        repo.join("src/keep.ts"),
        "export const keepValue = 'original_before_overflow';\n",
    )
    .unwrap();
    fs::write(
        repo.join("src/to_delete.ts"),
        "export const deletedMarker = 'overflow_marker_deleted';\n",
    )
    .unwrap();
    init_git_repo(&repo);

    let vepo = vepo_bin();
    run_ok(&repo, &vepo, &["init"]);
    run_ok_env(
        &repo,
        &vepo,
        &["slot", "create", "overflow-qa"],
        &[("VEPO_TEST_HOOKS", "1")],
    );
    let mut guard = SlotGuard::new(repo.clone(), "overflow-qa");

    let env_out = run_ok(&repo, &vepo, &["slot", "env", "overflow-qa"]);
    let slot_dir = PathBuf::from(parse_export(&env_out, "VEPO_SLOT_DIR"));
    let lease_sock = PathBuf::from(parse_export(&env_out, "VEPO_LEASE_SOCK"));
    assert!(
        slot_dir.is_dir(),
        "slot dir missing: {}",
        slot_dir.display()
    );
    assert!(
        lease_sock.exists(),
        "lease socket missing: {}",
        lease_sock.display()
    );

    // Modify an existing file, create a new file, and delete another file inside $SLOT.
    let modified_content = "export const keepValue = 'overflow_marker_modified';\n";
    let created_content = "export const createdValue = 'overflow_marker_created';\n";
    fs::write(slot_dir.join("src/keep.ts"), modified_content).unwrap();
    fs::write(slot_dir.join("src/created.ts"), created_content).unwrap();
    fs::remove_file(slot_dir.join("src/to_delete.ts")).unwrap();

    // Simulate an FSEvents overflow/drop via the VEPO_TEST_HOOKS=1 debug socket op.
    {
        let mut stream = UnixStream::connect(&lease_sock).unwrap_or_else(|e| {
            panic!(
                "failed to connect to lease socket {}: {e}",
                lease_sock.display()
            )
        });
        stream
            .set_read_timeout(Some(Duration::from_secs(5)))
            .unwrap();
        stream
            .write_all(b"{\"op\":\"debug_force_rescan\"}\n")
            .unwrap();
        stream.flush().unwrap();
        let mut resp_line = String::new();
        BufReader::new(stream).read_line(&mut resp_line).unwrap();
        let resp: serde_json::Value = serde_json::from_str(resp_line.trim())
            .unwrap_or_else(|e| panic!("invalid debug_force_rescan response `{resp_line}`: {e}"));
        assert_eq!(
            resp.get("ok").and_then(|v| v.as_bool()),
            Some(true),
            "debug_force_rescan should return ok: true, got: {resp}"
        );
    }

    // If real `rg` is installed, verify the `rg` symlink shim falls back cleanly and preserves parity.
    if let Some(real_rg) = find_real_rg() {
        let bin_dir = tmp.path().join("bin");
        fs::create_dir_all(&bin_dir).unwrap();
        let shim_rg = bin_dir.join("rg");
        symlink(&vepo, &shim_rg).unwrap();

        let log_path = tmp.path().join("rg_shim_overflow.jsonl");
        let orig_path = std::env::var("PATH").unwrap_or_default();
        let new_path = format!("{}:{orig_path}", bin_dir.display());

        let rg_out = Command::new(&shim_rg)
            .args(["-n", "overflow_marker"])
            .current_dir(&slot_dir)
            .stdin(Stdio::null())
            .env("PATH", &new_path)
            .env("VEPO_SLOT_DIR", &slot_dir)
            .env("VEPO_LEASE_SOCK", &lease_sock)
            .env("VEPO_REAL_RG", &real_rg)
            .env("VEPO_RG_SHIM_LOG", &log_path)
            .env_remove("VEPO_NO_RG_SHIM")
            .output()
            .expect("failed to execute rg shim");

        assert!(
            rg_out.status.success(),
            "rg shim failed after debug_force_rescan (rc={:?})\nstdout:\n{}\nstderr:\n{}",
            rg_out.status.code(),
            String::from_utf8_lossy(&rg_out.stdout),
            String::from_utf8_lossy(&rg_out.stderr),
        );
        let rg_stdout = String::from_utf8_lossy(&rg_out.stdout);
        assert!(
            rg_stdout.contains("overflow_marker_modified"),
            "rg shim should find modified file content, got:\n{rg_stdout}"
        );
        assert!(
            rg_stdout.contains("overflow_marker_created"),
            "rg shim should find newly created file content, got:\n{rg_stdout}"
        );
        assert!(
            !rg_stdout.contains("to_delete.ts") && !rg_stdout.contains("overflow_marker_deleted"),
            "rg shim must omit deleted file, got:\n{rg_stdout}"
        );

        let log_raw = fs::read_to_string(&log_path).unwrap_or_else(|e| {
            panic!(
                "failed to read VEPO_RG_SHIM_LOG {}: {e}",
                log_path.display()
            )
        });
        let entries: Vec<serde_json::Value> = log_raw
            .lines()
            .filter(|l| !l.trim().is_empty())
            .map(|l| serde_json::from_str(l).expect("valid jsonl log entry"))
            .collect();
        assert!(
            entries.iter().any(|rec| {
                rec.get("mode").and_then(|v| v.as_str()) == Some("fallback")
                    && rec.get("reason").and_then(|v| v.as_str()) == Some("lease_fallback")
            }),
            "expected VEPO_RG_SHIM_LOG to record mode=fallback, reason=lease_fallback; got:\n{log_raw}"
        );
    }

    // Remove the slot (capturing edits into the delta via git dirty scan fallback).
    run_ok(&repo, &vepo, &["slot", "remove", "overflow-qa"]);
    guard.disarm();

    // Verify 100% of modify, create, and delete operations were lifted into the delta.
    let read_keep = run_ok(&repo, &vepo, &["read", "overflow-qa", "src/keep.ts"]);
    assert_eq!(read_keep, modified_content);

    let read_created = run_ok(&repo, &vepo, &["read", "overflow-qa", "src/created.ts"]);
    assert_eq!(read_created, created_content);

    let read_deleted = run_cmd(
        &repo,
        &vepo,
        &["read", "overflow-qa", "src/to_delete.ts"],
        &[],
    );
    assert!(
        !read_deleted.status.success(),
        "deleted file src/to_delete.ts should not be readable in delta"
    );

    let diff_out = run_ok(&repo, &vepo, &["diff", "overflow-qa"]);
    assert!(
        diff_out.contains("src/keep.ts")
            && diff_out.contains("src/created.ts")
            && diff_out.contains("src/to_delete.ts"),
        "vepo diff should reflect modify + create + delete, got:\n{diff_out}"
    );

    // AP-04 / DATA-02: Opening a fresh clean peer delta after overflow-qa must reuse a clean slot
    // without leaking `src/created.ts` from the overflowed session.
    let peer_slot_dir = PathBuf::from(
        run_ok(
            &repo,
            &vepo,
            &["slot", "create", "clean-peer-after-overflow"],
        )
        .trim()
        .to_string(),
    );
    let mut peer_guard = SlotGuard::new(repo.clone(), "clean-peer-after-overflow");
    assert!(
        !peer_slot_dir.join("src/created.ts").exists(),
        "reused clean peer slot must not contain src/created.ts from overflow-qa"
    );
    run_ok(
        &repo,
        &vepo,
        &[
            "slot",
            "remove",
            "clean-peer-after-overflow",
            "--no-capture",
        ],
    );
    peer_guard.disarm();
}

#[test]
fn a04_capture_overlap_retains_slot_and_allows_retry() {
    let tmp = TempDir::new().unwrap();
    let repo = tmp.path().join("repo");
    fs::create_dir_all(repo.join("src")).unwrap();
    let original_content = "export const sharedValue = 'base_v1';\n";
    fs::write(repo.join("src/shared.ts"), original_content).unwrap();
    init_git_repo(&repo);

    let vepo = vepo_bin();
    run_ok(&repo, &vepo, &["init"]);
    let slot_dir = PathBuf::from(
        run_ok_env(
            &repo,
            &vepo,
            &["slot", "create", "overlap-qa"],
            &[("VEPO_LEASE_AUTOSAVE_SECS", "0")],
        )
        .trim()
        .to_string(),
    );
    let mut guard = SlotGuard::new(repo.clone(), "overlap-qa");

    let env_out = run_ok(&repo, &vepo, &["slot", "env", "overlap-qa"]);
    let lease_sock = PathBuf::from(parse_export(&env_out, "VEPO_LEASE_SOCK"));

    // Edit `src/shared.ts` inside the slot AND concurrently edit `src/shared.ts` in the same delta via `vepo edit`.
    let slot_local_content = "export const sharedValue = 'slot_local_v2';\n";
    fs::write(slot_dir.join("src/shared.ts"), slot_local_content).unwrap();
    run_ok(
        &repo,
        &vepo,
        &[
            "edit",
            "overlap-qa",
            "src/shared.ts",
            "--replace",
            "base_v1",
            "--with",
            "concurrent_direct_v2",
        ],
    );

    // `vepo slot remove` MUST fail on overlapping capture while keeping the slot + daemon alive and local edits intact.
    let remove_attempt = run_cmd(&repo, &vepo, &["slot", "remove", "overlap-qa"], &[]);
    assert!(
        !remove_attempt.status.success(),
        "vepo slot remove must fail on concurrent overlapping edit"
    );
    let remove_err = String::from_utf8_lossy(&remove_attempt.stderr);
    assert!(
        remove_err.contains("overlapping") && remove_err.contains("src/shared.ts"),
        "expected overlap error mentioning src/shared.ts, got:\n{remove_err}"
    );

    // Slot directory, local edits, and lease daemon must all remain intact and reachable.
    assert_eq!(
        fs::read_to_string(slot_dir.join("src/shared.ts")).unwrap(),
        slot_local_content,
        "local slot edit must remain intact after failed overlap capture"
    );
    {
        let mut stream = UnixStream::connect(&lease_sock)
            .expect("lease daemon must remain reachable after overlap failure");
        stream
            .set_read_timeout(Some(Duration::from_secs(5)))
            .unwrap();
        stream.write_all(b"{\"op\":\"ping\"}\n").unwrap();
        stream.flush().unwrap();
        let mut resp_line = String::new();
        BufReader::new(stream).read_line(&mut resp_line).unwrap();
        let resp: serde_json::Value = serde_json::from_str(resp_line.trim()).unwrap();
        assert_eq!(
            resp.get("ok").and_then(|v| v.as_bool()),
            Some(true),
            "lease daemon ping should succeed after overlap failure, got: {resp}"
        );
    }

    // Sync the lease daemon to the latest ref revision, write the resolved merged content, and retry `vepo slot remove`.
    {
        let mut stream = UnixStream::connect(&lease_sock)
            .expect("lease daemon must accept sync to resolve overlap");
        stream
            .set_read_timeout(Some(Duration::from_secs(5)))
            .unwrap();
        stream.write_all(b"{\"op\":\"sync\"}\n").unwrap();
        stream.flush().unwrap();
        let mut resp_line = String::new();
        BufReader::new(stream).read_line(&mut resp_line).unwrap();
        let resp: serde_json::Value = serde_json::from_str(resp_line.trim()).unwrap();
        assert_eq!(
            resp.get("ok").and_then(|v| v.as_bool()),
            Some(true),
            "lease daemon sync should succeed, got: {resp}"
        );
    }
    let resolved_content = "export const sharedValue = 'resolved_merged_v3';\n";
    fs::write(slot_dir.join("src/shared.ts"), resolved_content).unwrap();

    run_ok(&repo, &vepo, &["slot", "remove", "overlap-qa"]);
    guard.disarm();

    let delta_after = run_ok(&repo, &vepo, &["read", "overlap-qa", "src/shared.ts"]);
    assert_eq!(
        delta_after, resolved_content,
        "retried slot remove must capture the resolved edit into the delta"
    );

    // Confirm a fresh clean slot opens cleanly with original base content.
    let clean_slot_dir = PathBuf::from(
        run_ok(&repo, &vepo, &["slot", "create", "clean-after-overlap"])
            .trim()
            .to_string(),
    );
    let mut clean_guard = SlotGuard::new(repo.clone(), "clean-after-overlap");
    assert_eq!(
        fs::read_to_string(clean_slot_dir.join("src/shared.ts")).unwrap(),
        original_content,
        "fresh clean slot must have original base content after overlap retry"
    );
    run_ok(
        &repo,
        &vepo,
        &["slot", "remove", "clean-after-overlap", "--no-capture"],
    );
    clean_guard.disarm();
}

#[test]
fn background_lease_has_its_own_process_group() {
    let tmp = TempDir::new().unwrap();
    let repo = tmp.path();
    fs::write(repo.join("tracked.txt"), "saved\n").unwrap();
    init_git_repo(repo);
    let vepo = vepo_bin();
    let result: serde_json::Value = serde_json::from_str(&run_ok_env(
        repo,
        &vepo,
        &["slot", "create", "fixture", "--json"],
        &[("VEPO_LEASE_AUTOSAVE_SECS", "0")],
    ))
    .unwrap();
    let _guard = SlotGuard::new(repo.to_path_buf(), "fixture");
    let pid = libc::pid_t::try_from(result["pid"].as_u64().unwrap()).unwrap();
    assert!(pid > 0);
    // SAFETY: getpgid queries the process from this fixture's own lease receipt.
    assert_eq!(unsafe { libc::getpgid(pid) }, pid);
    let slot = Path::new(result["path"].as_str().unwrap());
    fs::write(slot.join("tracked.txt"), "pending\n").unwrap();
    let synced: serde_json::Value =
        serde_json::from_str(&run_ok(repo, &vepo, &["slot", "sync", "fixture", "--json"])).unwrap();
    let saved = synced["delta_id"].as_str().unwrap();
    assert_ne!(saved, result["delta_id"].as_str().unwrap());
    assert_eq!(
        run_ok(repo, &vepo, &["read", saved, "tracked.txt"]),
        "pending\n"
    );
}

#[test]
fn slot_create_and_list_distinguish_checkpoint_from_projection() {
    let tmp = TempDir::new().unwrap();
    let repo = tmp.path();
    fs::write(repo.join("tracked.txt"), "initial\n").unwrap();
    fs::write(repo.join("outside.txt"), "old outside\n").unwrap();
    init_git_repo(repo);
    let vepo = vepo_bin();
    run_ok(repo, &vepo, &["init"]);

    let create = || -> serde_json::Value {
        serde_json::from_str(&run_ok_env(
            repo,
            &vepo,
            &["slot", "create", "work", "--json"],
            &[("VEPO_LEASE_AUTOSAVE_SECS", "0")],
        ))
        .unwrap()
    };
    let list = || -> serde_json::Value {
        let listed: Vec<serde_json::Value> =
            serde_json::from_str(&run_ok(repo, &vepo, &["slot", "ls", "--json"])).unwrap();
        listed
            .into_iter()
            .find(|slot| slot["delta"] == "work")
            .unwrap()
    };

    let initial = create();
    let _guard = SlotGuard::new(repo.to_path_buf(), "work");
    assert_eq!(initial["projected_delta_id"], initial["delta_id"]);
    let slot = Path::new(initial["path"].as_str().unwrap());

    run_ok(
        repo,
        &vepo,
        &[
            "edit",
            "work",
            "outside.txt",
            "--replace",
            "old outside",
            "--with",
            "new outside",
        ],
    );
    fs::write(slot.join("tracked.txt"), "checkpointed\n").unwrap();
    run_ok(repo, &vepo, &["lease", "checkpoint", "work"]);
    let saved: serde_json::Value = serde_json::from_str(&run_ok(
        repo,
        &vepo,
        &["read", "work", "tracked.txt", "--json"],
    ))
    .unwrap();
    assert_eq!(saved["content"], "checkpointed\n");
    assert_ne!(saved["delta_id"], initial["delta_id"]);

    let reused = create();
    assert_eq!(reused["reused"], true);
    for report in [reused, list()] {
        assert_eq!(report["pid"], initial["pid"]);
        assert_eq!(report["delta_id"], saved["delta_id"]);
        assert!(report.get("projected_delta_id").unwrap().is_null());
    }
    assert_eq!(
        fs::read_to_string(slot.join("outside.txt")).unwrap(),
        "old outside\n"
    );

    run_ok(repo, &vepo, &["slot", "sync", "work"]);
    assert_eq!(
        fs::read_to_string(slot.join("outside.txt")).unwrap(),
        "new outside\n"
    );
    for report in [create(), list()] {
        assert_eq!(report["delta_id"], saved["delta_id"]);
        assert_eq!(report["projected_delta_id"], saved["delta_id"]);
    }

    // An unreadable pending transition must not advertise a projected revision
    // or allow a reuse request to silently proceed.
    let transition = vepo_project::lease_client::transition_path(repo, "work");
    fs::write(&transition, "incomplete transition").unwrap();
    assert!(list().get("projected_delta_id").unwrap().is_null());
    let reopen = run_cmd(repo, &vepo, &["slot", "create", "work", "--json"], &[]);
    assert!(!reopen.status.success());
    fs::remove_file(transition).unwrap();
    assert_eq!(list()["projected_delta_id"], saved["delta_id"]);
}

#[test]
fn chaos_sigkill_lease_daemon_recovers_cleanly() {
    let tmp = TempDir::new().unwrap();
    let repo = tmp.path().join("repo");
    fs::create_dir_all(repo.join("src")).unwrap();
    fs::write(
        repo.join("src/service.ts"),
        "export function sigkillProbe() { return 'alive_in_repo'; }\n",
    )
    .unwrap();
    init_git_repo(&repo);

    let vepo = vepo_bin();
    run_ok(&repo, &vepo, &["init"]);
    run_ok(&repo, &vepo, &["slot", "create", "kill-qa"]);
    let mut guard1 = SlotGuard::new(repo.clone(), "kill-qa");

    let env_out = run_ok(&repo, &vepo, &["slot", "env", "kill-qa"]);
    let slot_dir = PathBuf::from(parse_export(&env_out, "VEPO_SLOT_DIR"));
    let lease_sock = PathBuf::from(parse_export(&env_out, "VEPO_LEASE_SOCK"));

    let ls_json_raw = run_ok(&repo, &vepo, &["slot", "ls", "--json"]);
    let ls_items: Vec<serde_json::Value> =
        serde_json::from_str(&ls_json_raw).expect("valid JSON from `vepo slot ls --json`");
    let pid = ls_items
        .iter()
        .find(|item| item.get("delta").and_then(|v| v.as_str()) == Some("kill-qa"))
        .and_then(|item| item.get("pid").and_then(|v| v.as_u64()))
        .unwrap_or_else(|| {
            panic!("missing pid for kill-qa in `vepo slot ls --json`: {ls_json_raw}")
        });
    assert!(pid > 1, "unexpected lease daemon pid: {pid}");

    // Hard-kill the lease daemon with SIGKILL.
    let kill_rc = unsafe { libc::kill(pid as libc::pid_t, libc::SIGKILL) };
    assert_eq!(kill_rc, 0, "libc::kill({pid}, SIGKILL) failed");

    // Wait briefly for the OS to reap/terminate the killed daemon.
    let deadline = Instant::now() + Duration::from_secs(3);
    while Instant::now() < deadline {
        let alive = unsafe { libc::kill(pid as libc::pid_t, 0) } == 0;
        if !alive {
            break;
        }
        std::thread::sleep(Duration::from_millis(20));
    }
    guard1.disarm();

    // 1. `rg` shim must fail open to real `rg` cleanly without hanging or crashing.
    if let Some(real_rg) = find_real_rg() {
        let bin_dir = tmp.path().join("bin");
        fs::create_dir_all(&bin_dir).unwrap();
        let shim_rg = bin_dir.join("rg");
        symlink(&vepo, &shim_rg).unwrap();

        let log_path = tmp.path().join("rg_shim_sigkill.jsonl");
        let orig_path = std::env::var("PATH").unwrap_or_default();
        let new_path = format!("{}:{orig_path}", bin_dir.display());

        let rg_out = Command::new(&shim_rg)
            .args(["-n", "sigkillProbe"])
            .current_dir(&slot_dir)
            .stdin(Stdio::null())
            .env("PATH", &new_path)
            .env("VEPO_SLOT_DIR", &slot_dir)
            .env("VEPO_LEASE_SOCK", &lease_sock)
            .env("VEPO_REAL_RG", &real_rg)
            .env("VEPO_RG_SHIM_LOG", &log_path)
            .env_remove("VEPO_NO_RG_SHIM")
            .output()
            .expect("failed to execute rg shim after SIGKILL");

        assert!(
            rg_out.status.success(),
            "rg shim should fail open cleanly after SIGKILL (rc={:?})\nstdout:\n{}\nstderr:\n{}",
            rg_out.status.code(),
            String::from_utf8_lossy(&rg_out.stdout),
            String::from_utf8_lossy(&rg_out.stderr),
        );
        let rg_stdout = String::from_utf8_lossy(&rg_out.stdout);
        assert!(
            rg_stdout.contains("sigkillProbe"),
            "rg shim fail-open should return match from real rg, got:\n{rg_stdout}"
        );
    }

    // 2. `vepo slot ls` must not error and must not report the dead daemon as alive.
    let ls_text = run_ok(&repo, &vepo, &["slot", "ls"]);
    assert!(
        !ls_text.contains("kill-qa"),
        "dead daemon `kill-qa` should not be reported as active in `vepo slot ls`, got:\n{ls_text}"
    );
    let ls_json_after = run_ok(&repo, &vepo, &["slot", "ls", "--json"]);
    let ls_items_after: Vec<serde_json::Value> =
        serde_json::from_str(&ls_json_after).expect("valid JSON from `vepo slot ls --json`");
    assert!(
        !ls_items_after
            .iter()
            .any(|item| item.get("delta").and_then(|v| v.as_str()) == Some("kill-qa")),
        "dead daemon `kill-qa` should not appear in `vepo slot ls --json`, got:\n{ls_json_after}"
    );

    // 3. Creating a new slot `kill-qa-2` succeeds cleanly without flock deadlock or dirty contamination.
    let slot2_dir_str = run_ok(&repo, &vepo, &["slot", "create", "kill-qa-2"]);
    let _guard2 = SlotGuard::new(repo.clone(), "kill-qa-2");
    let slot2_dir = PathBuf::from(slot2_dir_str.trim());
    assert!(
        slot2_dir.is_dir(),
        "new slot dir should exist: {}",
        slot2_dir.display()
    );
    let git_status = run_ok(&slot2_dir, Path::new("git"), &["status", "--porcelain"]);
    assert!(
        git_status.trim().is_empty(),
        "new slot kill-qa-2 should be clean without dirty contamination, got:\n{git_status}"
    );
}

#[test]
fn explicit_sync_identifies_an_unreachable_slot_before_replacement() {
    for target in ["work", "team/work"] {
        assert_unreachable_slot_hint(target);
    }
}

fn assert_unreachable_slot_hint(target: &str) {
    let tmp = TempDir::new().unwrap();
    let repo = tmp.path();
    fs::write(repo.join("tracked.txt"), "saved\n").unwrap();
    init_git_repo(repo);
    let vepo = vepo_bin();
    let created: serde_json::Value = serde_json::from_str(&run_ok_env(
        repo,
        &vepo,
        &["slot", "create", target, "--json"],
        &[("VEPO_LEASE_AUTOSAVE_SECS", "0")],
    ))
    .unwrap();
    let slot = fs::canonicalize(created["path"].as_str().unwrap()).unwrap();
    let pid = libc::pid_t::try_from(created["pid"].as_u64().unwrap()).unwrap();
    fs::write(slot.join("tracked.txt"), "unsaved\n").unwrap();
    // This PID belongs to the private fixture lease returned by create.
    assert_eq!(unsafe { libc::kill(pid, libc::SIGKILL) }, 0);
    let socket = created["env"]["VEPO_LEASE_SOCK"].as_str().unwrap();
    let deadline = Instant::now() + Duration::from_secs(3);
    loop {
        match UnixStream::connect(socket) {
            Err(e)
                if matches!(
                    e.kind(),
                    std::io::ErrorKind::ConnectionRefused | std::io::ErrorKind::NotFound
                ) =>
            {
                break
            }
            Err(e) => panic!("checking stopped lease: {e}"),
            Ok(_) => {
                assert!(
                    Instant::now() < deadline,
                    "killed lease still accepts connections"
                );
                std::thread::sleep(Duration::from_millis(20));
            }
        }
    }

    let hint = run_cmd(repo, &vepo, &["slot", "sync", target], &[]);
    assert!(!hint.status.success());
    let stderr = String::from_utf8_lossy(&hint.stderr);
    assert!(stderr.contains(slot.to_str().unwrap()), "{stderr}");
    assert!(stderr.contains("before creating a replacement"), "{stderr}");
    assert_eq!(
        fs::read_to_string(slot.join("tracked.txt")).unwrap(),
        "unsaved\n"
    );
    assert_eq!(
        run_ok(repo, &vepo, &["read", target, "tracked.txt"]),
        "saved\n"
    );

    let marker_path = slot.join(vepo_project::lease_client::SLOT_META_FILE);
    let mut marker: serde_json::Value =
        serde_json::from_slice(&fs::read(&marker_path).unwrap()).unwrap();
    marker["delta"] = serde_json::json!("replacement");
    fs::write(&marker_path, serde_json::to_vec(&marker).unwrap()).unwrap();
    for target in [target, "unknown"] {
        let response = run_cmd(repo, &vepo, &["slot", "sync", target], &[]);
        assert!(!response.status.success());
        let stderr = String::from_utf8_lossy(&response.stderr);
        assert!(stderr.contains("no active slot found"), "{stderr}");
        assert!(!stderr.contains(slot.to_str().unwrap()), "{stderr}");
    }
}

#[test]
fn hooks_ignore_a_checkout_reassigned_to_another_lease() {
    for retired_name in ["retired", "owner"] {
        assert_reassigned_checkout_hooks(retired_name);
    }
}

fn assert_reassigned_checkout_hooks(retired_name: &str) {
    let tmp = TempDir::new().unwrap();
    let repo = tmp.path();
    fs::write(repo.join("tracked.txt"), "base\n").unwrap();
    init_git_repo(repo);
    let vepo = vepo_bin();
    let create = |name: &str| -> serde_json::Value {
        serde_json::from_str(&run_ok_env(
            repo,
            &vepo,
            &["slot", "create", name, "--json"],
            &[("VEPO_LEASE_AUTOSAVE_SECS", "0")],
        ))
        .unwrap()
    };
    let retired = create(retired_name);
    run_ok(repo, &vepo, &["slot", "remove", retired_name]);
    let owner = create("owner");
    let _guard = SlotGuard::new(repo.to_path_buf(), "owner");
    assert_eq!(retired["path"], owner["path"]);
    let same_socket = retired["env"]["VEPO_LEASE_SOCK"] == owner["env"]["VEPO_LEASE_SOCK"];
    assert_eq!(same_socket, retired_name == "owner");
    let retired_session = retired["env"]["VEPO_SLOT_SESSION"].as_str().unwrap();
    assert_ne!(
        retired_session,
        owner["env"]["VEPO_SLOT_SESSION"].as_str().unwrap()
    );
    let slot = Path::new(owner["path"].as_str().unwrap());
    let owner_head = || {
        let receipt: serde_json::Value = serde_json::from_str(&run_ok(
            repo,
            &vepo,
            &["op", "log", "--ref", "owner", "-l", "1", "--json"],
        ))
        .unwrap();
        receipt[0]["new_delta_id"].as_str().unwrap().to_owned()
    };
    let hook = |command: &str,
                binding_target: &str,
                bindings: Option<&serde_json::Value>|
     -> Output {
        let mut cmd = Command::new(&vepo);
        cmd.current_dir(slot)
            .args(["slot", command, "--from-hook"])
            .env_remove("VEPO_SLOT_DIR")
            .env_remove("VEPO_LEASE_SOCK")
            .env_remove("VEPO_SLOT_SESSION")
            .stdin(Stdio::piped())
            .stdout(Stdio::piped())
            .stderr(Stdio::piped());
        if let Some(bindings) = bindings {
            for (key, value) in bindings["env"].as_object().unwrap() {
                cmd.env(key, value.as_str().unwrap());
            }
        }
        let mut child = cmd.spawn().unwrap();
        let payload = if command == "remove" {
            serde_json::json!({"worktree_path": binding_target, "hook_event_name": "WorktreeRemove"})
        } else {
            serde_json::json!({"cwd": binding_target, "hook_event_name": "SessionEnd"})
        };
        serde_json::to_writer(child.stdin.take().unwrap(), &payload).unwrap();
        child.wait_with_output().unwrap()
    };

    let before = owner_head();
    let slot_target = slot.to_str().unwrap();
    let file = slot.join("tracked.txt");
    fs::write(&file, "pending owner edit\n").unwrap();
    let without_binding = |lease: &serde_json::Value, key: &str| {
        let mut partial = lease.clone();
        partial["env"].as_object_mut().unwrap().remove(key).unwrap();
        partial
    };
    let retired_without_socket = without_binding(&retired, "VEPO_LEASE_SOCK");
    let retired_without_slot = without_binding(&retired, "VEPO_SLOT_DIR");
    let mut retired_bindings = vec![&retired, &retired_without_socket];
    // The old socket identifies this checkout only when reopening the same Delta.
    if same_socket {
        retired_bindings.push(&retired_without_slot);
    }
    for bindings in retired_bindings {
        for binding_target in [slot_target, "owner"] {
            for command in ["sync", "remove"] {
                let ignored = hook(command, binding_target, Some(bindings));
                assert!(ignored.status.success(), "{ignored:?}");
                assert!(ignored.stdout.is_empty() && ignored.stderr.is_empty());
                assert_eq!(owner_head(), before);
                assert_eq!(fs::read_to_string(&file).unwrap(), "pending owner edit\n");
                assert_eq!(
                    run_ok(repo, &vepo, &["slot", "path", "owner"]).trim(),
                    slot_target
                );
            }
        }
    }

    // A request already addressed to the reused socket still needs an owner check.
    for command in ["sync_all", "end"] {
        let mut stream =
            UnixStream::connect(owner["env"]["VEPO_LEASE_SOCK"].as_str().unwrap()).unwrap();
        stream
            .set_read_timeout(Some(Duration::from_secs(5)))
            .unwrap();
        writeln!(
            stream,
            "{}",
            serde_json::json!({
                "op": command, "capture": true, "slot_session": retired_session
            })
        )
        .unwrap();
        let mut line = String::new();
        BufReader::new(stream).read_line(&mut line).unwrap();
        let reply: serde_json::Value = serde_json::from_str(&line).unwrap();
        assert_eq!(reply["ok"], false);
        assert_eq!(reply["error"], "lease owner changed since resolving Slot");
        assert_eq!(owner_head(), before);
        assert_eq!(fs::read_to_string(&file).unwrap(), "pending owner edit\n");
    }

    let alias = repo.join("owner-socket-alias");
    symlink(owner["env"]["VEPO_LEASE_SOCK"].as_str().unwrap(), &alias).unwrap();
    let mut aliased_owner = owner.clone();
    aliased_owner["env"]["VEPO_LEASE_SOCK"] = serde_json::json!(alias);

    let owner_without_socket = without_binding(&owner, "VEPO_LEASE_SOCK");
    let owner_without_slot = without_binding(&owner, "VEPO_SLOT_DIR");
    let mut previous = before;
    for (bindings, contents) in [
        (Some(&owner), "pending owner edit\n"),
        (Some(&aliased_owner), "same lease through an alias\n"),
        (
            Some(&owner_without_socket),
            "current lease identified by directory\n",
        ),
        (
            Some(&owner_without_slot),
            "current lease identified by socket\n",
        ),
        (None, "environment-free edit\n"),
    ] {
        fs::write(&file, contents).unwrap();
        let saved = hook("sync", slot_target, bindings);
        assert!(saved.status.success(), "{saved:?}");
        let after = owner_head();
        assert_ne!(after, previous);
        assert_eq!(
            run_ok(repo, &vepo, &["read", &after, "tracked.txt"]),
            contents
        );
        previous = after;
    }

    fs::write(&file, "release captures this edit\n").unwrap();
    let released = hook("remove", slot_target, None);
    assert!(released.status.success(), "{released:?}");
    let after = owner_head();
    assert_ne!(after, previous);
    assert_eq!(
        run_ok(repo, &vepo, &["read", &after, "tracked.txt"]),
        "release captures this edit\n"
    );
    assert!(!run_cmd(repo, &vepo, &["slot", "path", "owner"], &[])
        .status
        .success());
}

#[test]
fn chaos_host_git_advances_while_slot_warm() {
    let tmp = TempDir::new().unwrap();
    let repo = tmp.path().join("repo");
    fs::create_dir_all(repo.join("src")).unwrap();

    let a_v1 = "export const a = 'v1';\n";
    let b_v1 = "export const b = 'v1';\n";
    fs::write(repo.join("src/a.ts"), a_v1).unwrap();
    fs::write(repo.join("src/b.ts"), b_v1).unwrap();
    init_git_repo(&repo);

    let git = Path::new("git");
    let c1 = run_ok(&repo, git, &["rev-parse", "HEAD"])
        .trim()
        .to_string();

    let vepo = vepo_bin();
    run_ok(&repo, &vepo, &["init"]);
    let slot_dir_str = run_ok(&repo, &vepo, &["slot", "create", "behind-qa"]);
    let mut guard = SlotGuard::new(repo.clone(), "behind-qa");
    let slot_dir = PathBuf::from(slot_dir_str.trim());

    // Edit `src/a.ts` inside the warm slot.
    let a_slot_edit = "export const a = 'edited_in_slot';\n";
    fs::write(slot_dir.join("src/a.ts"), a_slot_edit).unwrap();

    // Advance the host repo to commit C2 modifying `src/b.ts` (simulating `git pull`).
    let b_v2 = "export const b = 'v2_from_host_pull';\n";
    fs::write(repo.join("src/b.ts"), b_v2).unwrap();
    run_ok(&repo, git, &["add", "src/b.ts"]);
    run_ok(&repo, git, &["commit", "-q", "-m", "advance host to C2"]);
    let c2 = run_ok(&repo, git, &["rev-parse", "HEAD"])
        .trim()
        .to_string();
    assert_ne!(c1, c2, "host HEAD should have advanced from C1 to C2");

    // Verify isolation inside the warm slot before removal:
    // - Vepo's lease metadata remains pinned to base_oid == C1.
    // - The slot's `.git/index` and working tree for `src/b.ts` remain at C1.
    // - On backends that detach slot `.git/HEAD` (e.g. Linux overlayfs), `git rev-parse HEAD` is C1.
    //   (Note: on macOS `mac_skeleton`, `.git/HEAD` mirrors host's symbolic `ref: refs/heads/main`
    //   through symlinked `.git/refs`, so `HEAD` follows the host branch while the slot's index,
    //   working tree, and delta `base_oid` stay anchored at C1.)
    let ls_json_raw = run_ok(&repo, &vepo, &["slot", "ls", "--json"]);
    let ls_items: Vec<serde_json::Value> =
        serde_json::from_str(&ls_json_raw).expect("valid JSON from `vepo slot ls --json`");
    let slot_base_oid = ls_items
        .iter()
        .find(|item| item.get("delta").and_then(|v| v.as_str()) == Some("behind-qa"))
        .and_then(|item| item.get("base_oid").and_then(|v| v.as_str()))
        .unwrap_or_else(|| panic!("missing base_oid for behind-qa in: {ls_json_raw}"));
    assert_eq!(
        slot_base_oid, c1,
        "warm slot lease base_oid must remain anchored at C1 while host advances"
    );

    let slot_head = run_ok(&slot_dir, git, &["rev-parse", "HEAD"])
        .trim()
        .to_string();
    assert_eq!(
        slot_head, c1,
        "warm slot HEAD must remain strictly anchored at C1 while host advances to C2"
    );

    let c1_b_blob = run_ok(&repo, git, &["rev-parse", &format!("{c1}:src/b.ts")])
        .trim()
        .to_string();
    let slot_b_blob = run_ok(&slot_dir, git, &["rev-parse", ":src/b.ts"])
        .trim()
        .to_string();
    assert_eq!(
        slot_b_blob, c1_b_blob,
        "warm slot .git/index for src/b.ts must remain anchored at C1"
    );
    assert_eq!(
        fs::read_to_string(slot_dir.join("src/b.ts")).unwrap(),
        b_v1,
        "warm slot src/b.ts must still have C1 content"
    );
    assert_eq!(
        fs::read_to_string(slot_dir.join("src/a.ts")).unwrap(),
        a_slot_edit,
        "warm slot src/a.ts must preserve the slot edit"
    );

    // Remove the slot (capturing the delta) and verify `vepo status` + `vepo rebase`.
    run_ok(&repo, &vepo, &["slot", "remove", "behind-qa"]);
    guard.disarm();

    let status_out = run_ok(&repo, &vepo, &["status"]);
    assert!(
        status_out.contains("behind-qa"),
        "vepo status should list behind-qa delta, got:\n{status_out}"
    );

    run_ok(&repo, &vepo, &["rebase", "behind-qa"]);

    // Verify rebased delta preserves both `src/a.ts` (from delta) and `src/b.ts` (from C2).
    let rebased_a = run_ok(&repo, &vepo, &["read", "behind-qa", "src/a.ts"]);
    assert_eq!(
        rebased_a, a_slot_edit,
        "rebased delta must preserve src/a.ts edit"
    );
    let rebased_b = run_ok(&repo, &vepo, &["read", "behind-qa", "src/b.ts"]);
    assert_eq!(
        rebased_b, b_v2,
        "rebased delta must reflect src/b.ts from C2"
    );
}

#[test]
fn chaos_corrupt_vtr7_and_vsym2_indices_rebuild_transparently() {
    let tmp = TempDir::new().unwrap();
    let repo = tmp.path().join("repo");
    fs::create_dir_all(repo.join("src")).unwrap();
    fs::write(
        repo.join("src/billing.ts"),
        "export function calculateTotal() { return 42; }\n",
    )
    .unwrap();
    // VTR7 `.tri` index builds automatically for full-repo greps with >= 200 tracked files.
    for i in 0..200 {
        fs::write(
            repo.join(format!("src/mod_{i:03}.ts")),
            format!("export const modVal{i} = {i};\n"),
        )
        .unwrap();
    }
    init_git_repo(&repo);

    let index_dir = tmp.path().join("index-cache");
    fs::create_dir_all(&index_dir).unwrap();
    let index_dir_str = index_dir.to_string_lossy().to_string();
    let env = [("VEPO_INDEX_DIR", index_dir_str.as_str())];

    let vepo = vepo_bin();
    run_ok_env(&repo, &vepo, &["init"], &env);

    // Warm VTR7 (.tri) and VSYM2 (.vsym2) indices.
    let grep_warm = run_ok_env(&repo, &vepo, &["grep", "HEAD", "calculateTotal"], &env);
    assert!(
        grep_warm.contains("src/billing.ts"),
        "warm vepo grep should match src/billing.ts, got:\n{grep_warm}"
    );
    let def_warm = run_ok_env(
        &repo,
        &vepo,
        &["grep", "HEAD", "calculateTotal", "--def"],
        &env,
    );
    assert!(
        def_warm.contains("src/billing.ts"),
        "warm vepo grep --def should match src/billing.ts, got:\n{def_warm}"
    );

    // The first `vepo grep` answers by scanning and builds the trigram index in a background
    // process; wait for it before corrupting the files.
    let tri_ready = |dir: &Path| {
        let mut files = Vec::new();
        collect_files_recursive(dir, &mut files);
        files.iter().any(|p| {
            matches!(p.extension().and_then(|e| e.to_str()), Some("tri" | "vtr7"))
                && fs::read(p).is_ok_and(|b| b.starts_with(b"VTR7"))
        })
    };
    let deadline = std::time::Instant::now() + std::time::Duration::from_secs(30);
    while !tri_ready(&index_dir) && std::time::Instant::now() < deadline {
        std::thread::sleep(std::time::Duration::from_millis(50));
    }

    // Locate all `.tri`/`.vtr7` and `.vsym2` files under VEPO_INDEX_DIR (and `.vepo/` if any).
    let mut index_files = Vec::new();
    collect_files_recursive(&index_dir, &mut index_files);
    collect_files_recursive(&repo.join(".vepo"), &mut index_files);

    let mut tri_paths = Vec::new();
    let mut vsym_paths = Vec::new();
    for path in index_files {
        let ext = path.extension().and_then(|e| e.to_str()).unwrap_or("");
        if ext == "tri" || ext == "vtr7" {
            fs::write(&path, b"CORRUPT_HEADER_BYTES").unwrap();
            tri_paths.push(path);
        } else if ext == "vsym2" {
            fs::write(&path, b"CORRUPT_HEADER_BYTES").unwrap();
            vsym_paths.push(path);
        }
    }
    assert!(
        !tri_paths.is_empty(),
        "expected at least one .tri/.vtr7 index file under {} to corrupt",
        index_dir.display()
    );
    assert!(
        !vsym_paths.is_empty(),
        "expected at least one .vsym2 index file under {} to corrupt",
        index_dir.display()
    );

    // Re-run both grep queries and assert transparent recovery/rebuild.
    let grep_after = run_ok_env(&repo, &vepo, &["grep", "HEAD", "calculateTotal"], &env);
    assert!(
        grep_after.contains("src/billing.ts"),
        "vepo grep must recover from corrupt VTR7 index and return src/billing.ts, got:\n{grep_after}"
    );
    let def_after = run_ok_env(
        &repo,
        &vepo,
        &["grep", "HEAD", "calculateTotal", "--def"],
        &env,
    );
    assert!(
        def_after.contains("src/billing.ts"),
        "vepo grep --def must recover from corrupt VSYM2 index and return src/billing.ts, got:\n{def_after}"
    );

    // Verify the corrupted VTR7 and VSYM2 files were transparently rebuilt on disk (the trigram
    // index is rebuilt by the background process the recovering grep started).
    let deadline = std::time::Instant::now() + std::time::Duration::from_secs(30);
    while tri_paths
        .iter()
        .any(|p| !fs::read(p).is_ok_and(|b| b.starts_with(b"VTR7")))
        && std::time::Instant::now() < deadline
    {
        std::thread::sleep(std::time::Duration::from_millis(50));
    }
    for path in &tri_paths {
        let bytes = fs::read(path).unwrap();
        assert!(
            bytes.starts_with(b"VTR7"),
            "expected {} to be rebuilt with VTR7 magic, got {} bytes",
            path.display(),
            bytes.len()
        );
    }
    for path in &vsym_paths {
        let bytes = fs::read(path).unwrap();
        assert!(
            bytes.starts_with(b"VSYM2"),
            "expected {} to be rebuilt with VSYM2 magic, got {} bytes",
            path.display(),
            bytes.len()
        );
    }
}

#[test]
fn soak_high_concurrency_parallel_deltas_gc_queue_and_doctor() {
    let tmp = TempDir::new().unwrap();
    let repo = tmp.path().join("repo");
    fs::create_dir_all(repo.join("src")).unwrap();
    let base_shared = (0..12)
        .map(|i| format!("export function f{i}() {{ return {i}; }}\n"))
        .collect::<String>();
    fs::write(repo.join("src/shared.ts"), &base_shared).unwrap();
    fs::write(
        repo.join("package.json"),
        "{\n  \"name\": \"soak\",\n  \"version\": \"1.0.0\",\n  \"scripts\": {\n    \"test\": \"true\"\n  }\n}\n",
    )
    .unwrap();
    init_git_repo(&repo);

    let vepo = vepo_bin();
    let home = tmp.path().join("home");
    fs::create_dir_all(&home).unwrap();
    let home_str = home.to_string_lossy().to_string();
    let base_env = [("HOME", home_str.as_str())];

    run_ok_env(&repo, &vepo, &["init"], &base_env);

    // Launch 24 concurrent agent runs (8 workers in parallel) + 3 concurrent `vepo gc` sweeps
    // mid-flight to verify zero SQLite lock failures, zero lost writes, and zero host mutations.
    const TOTAL_DELTAS: usize = 24;
    const WORKERS: usize = 8;

    let mut handles = Vec::new();
    for worker_id in 0..WORKERS {
        let repo_c = repo.clone();
        let vepo_c = vepo.clone();
        let home_c = home_str.clone();
        handles.push(std::thread::spawn(move || {
            let env = [("HOME", home_c.as_str())];
            for idx in (worker_id..TOTAL_DELTAS).step_by(WORKERS) {
                let name = format!("soak-{idx:02}");
                run_ok_env(&repo_c, &vepo_c, &["new", &name], &env);
                if idx < 12 {
                    // First 12 deltas each edit a distinct function in the SAME file `src/shared.ts`
                    let script = format!(
                        "sed -i.bak 's/return {idx};/return {};/' src/shared.ts && rm -f src/shared.ts.bak",
                        idx + 100
                    );
                    run_ok_env(
                        &repo_c,
                        &vepo_c,
                        &["run", &name, "--", "sh", "-c", &script],
                        &env,
                    );
                } else {
                    // Remaining 12 deltas each create a distinct new file
                    let script = format!("printf 'export const v{idx} = {idx};\\n' > src/w{idx}.ts");
                    run_ok_env(
                        &repo_c,
                        &vepo_c,
                        &["run", &name, "--", "sh", "-c", &script],
                        &env,
                    );
                }
            }
        }));
    }

    // Concurrent GC sweeper running mid-flight while workers are publishing deltas
    let gc_handle = {
        let repo_c = repo.clone();
        let vepo_c = vepo.clone();
        let home_c = home_str.clone();
        std::thread::spawn(move || {
            let env = [("HOME", home_c.as_str())];
            for _ in 0..3 {
                std::thread::sleep(Duration::from_millis(80));
                let _ = run_cmd(&repo_c, &vepo_c, &["gc"], &env);
            }
        })
    };

    for h in handles {
        h.join().expect("soak worker thread panicked");
    }
    gc_handle.join().expect("soak gc thread panicked");

    // 1. Host working tree must remain 100% untouched
    assert_eq!(
        fs::read_to_string(repo.join("src/shared.ts")).unwrap(),
        base_shared,
        "host src/shared.ts must remain completely untouched during concurrent soak"
    );
    assert!(
        !repo.join("src/w12.ts").exists(),
        "host working tree must not contain delta-only files"
    );

    // 2. Every single one of the 24 deltas must have captured its write with zero loss
    for idx in 0..TOTAL_DELTAS {
        let name = format!("soak-{idx:02}");
        if idx < 12 {
            let content = run_ok_env(&repo, &vepo, &["read", &name, "src/shared.ts"], &base_env);
            assert!(
                content.contains(&format!("return {};", idx + 100)),
                "delta {name} lost its edit to src/shared.ts"
            );
        } else {
            let path = format!("src/w{idx}.ts");
            let content = run_ok_env(&repo, &vepo, &["read", &name, &path], &base_env);
            assert!(
                content.contains(&format!("v{idx} = {idx}")),
                "delta {name} lost its new file {path}"
            );
        }
    }

    // 3. Compose all 24 deltas together in one shot (12 edits in one file + 12 new files) -> 0 conflicts!
    let names: Vec<String> = (0..TOTAL_DELTAS).map(|i| format!("soak-{i:02}")).collect();
    let mut compose_args: Vec<&str> = vec!["compose"];
    for n in &names {
        compose_args.push(n.as_str());
    }
    compose_args.extend(["--as", "soak-all", "--fail-on-conflict"]);
    run_ok_env(&repo, &vepo, &compose_args, &base_env);

    let merged_shared = run_ok_env(
        &repo,
        &vepo,
        &["read", "soak-all", "src/shared.ts"],
        &base_env,
    );
    for idx in 0..12 {
        assert!(
            merged_shared.contains(&format!("return {};", idx + 100)),
            "composed soak-all missing edit from soak-{idx:02}"
        );
    }

    // 4. `vepo doctor --json` must report a clean, healthy store with zero leaked slots
    let doc_out = run_ok_env(&repo, &vepo, &["doctor", "--json"], &base_env);
    let doc_json: serde_json::Value = serde_json::from_str(&doc_out)
        .unwrap_or_else(|e| panic!("invalid doctor json: {e}\n{doc_out}"));
    assert_eq!(
        doc_json["repo"]["initialized"].as_bool(),
        Some(true),
        "vepo doctor should report initialized repo after soak storm, got: {doc_json}"
    );
    assert_eq!(
        doc_json["backend"]["ready"].as_bool(),
        Some(true),
        "vepo doctor should report ready backend after soak storm, got: {doc_json}"
    );
    assert_eq!(
        doc_json["active_slots"].as_array().map(|a| a.len()),
        Some(0),
        "vepo doctor should report zero leaked active slots after soak storm, got: {doc_json}"
    );
}

#[test]
fn slot_reuse_restores_tracked_symlinks_and_exec_bits_matching_clean_checkout() {
    let tmp = TempDir::new().unwrap();
    let repo = tmp.path().join("repo");
    fs::create_dir_all(repo.join("src")).unwrap();
    fs::write(repo.join("src/index.js"), "module.exports = 1;\n").unwrap();
    fs::write(repo.join("exec.sh"), "#!/bin/sh\necho hi\n").unwrap();
    #[cfg(unix)]
    std::os::unix::fs::symlink("src/index.js", repo.join("link")).unwrap();
    init_git_repo(&repo);

    let vepo = vepo_bin();
    let home = tmp.path().join("home");
    fs::create_dir_all(&home).unwrap();
    let home_str = home.to_string_lossy().to_string();
    let env = [("HOME", home_str.as_str())];

    run_ok_env(&repo, &vepo, &["init"], &env);

    // 1. Open slot `one`, retarget tracked symlink `link`, chmod `exec.sh`, add `new.ts`, edit `src/index.js`.
    let slot_one = PathBuf::from(
        run_ok_env(&repo, &vepo, &["slot", "create", "one"], &env)
            .trim()
            .to_string(),
    );
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        assert_eq!(
            fs::read_link(slot_one.join("link")).unwrap(),
            PathBuf::from("src/index.js")
        );
        fs::write(slot_one.join("src/index.js"), "module.exports = 2;\n").unwrap();
        fs::write(slot_one.join("new.ts"), "export const x = 2;\n").unwrap();
        fs::set_permissions(slot_one.join("exec.sh"), fs::Permissions::from_mode(0o755)).unwrap();
        fs::remove_file(slot_one.join("link")).unwrap();
        std::os::unix::fs::symlink("new.ts", slot_one.join("link")).unwrap();
    }
    run_ok_env(&repo, &vepo, &["slot", "remove", "one"], &env);

    // 2. Open fresh slot `three` (which recycles `slot-0`) and assert exact match against clean base checkout.
    let slot_three = PathBuf::from(
        run_ok_env(&repo, &vepo, &["slot", "create", "three"], &env)
            .trim()
            .to_string(),
    );
    assert_eq!(slot_three, slot_one, "expected slot-0 to be recycled");
    assert_eq!(
        fs::read_to_string(slot_three.join("src/index.js")).unwrap(),
        "module.exports = 1;\n"
    );
    assert!(
        !slot_three.join("new.ts").exists(),
        "recycled slot must not retain previous delta's new file"
    );
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        let meta = fs::symlink_metadata(slot_three.join("link"))
            .expect("recycled slot must restore tracked relative symlink `link`");
        assert!(
            meta.file_type().is_symlink(),
            "recycled `link` must be a symlink"
        );
        assert_eq!(
            fs::read_link(slot_three.join("link")).unwrap(),
            PathBuf::from("src/index.js"),
            "recycled `link` must point back to original target `src/index.js`"
        );
        let exec_mode = fs::metadata(slot_three.join("exec.sh"))
            .unwrap()
            .permissions()
            .mode();
        assert_eq!(
            exec_mode & 0o111,
            0,
            "recycled `exec.sh` must restore non-executable mode from base"
        );
    }
    run_ok_env(&repo, &vepo, &["slot", "remove", "three"], &env);
}

#[test]
fn slot_sync_conflict_retry_then_remove_succeeds() {
    let tmp = TempDir::new().unwrap();
    let repo = tmp.path().join("repo");
    fs::create_dir_all(repo.join("src")).unwrap();

    let base_shared = "export const shared = 'base';\n";
    let base_other = "export const other = 'base';\n";
    fs::write(repo.join("src/shared.ts"), base_shared).unwrap();
    fs::write(repo.join("src/other.ts"), base_other).unwrap();
    init_git_repo(&repo);

    let vepo = vepo_bin();
    run_ok(&repo, &vepo, &["init"]);
    run_ok(&repo, &vepo, &["slot", "create", "s"]);
    let mut guard = SlotGuard::new(repo.clone(), "s");

    let env_out = run_ok(&repo, &vepo, &["slot", "env", "s"]);
    let slot_dir = PathBuf::from(parse_export(&env_out, "VEPO_SLOT_DIR"));
    assert!(
        slot_dir.is_dir(),
        "slot dir missing: {}",
        slot_dir.display()
    );

    // Edit src/shared.ts (conflicting) and src/other.ts (non-overlapping) inside slot `s`.
    let slot_shared = "export const shared = 'from-slot';\n";
    let slot_other = "export const other = 'from-slot';\n";
    fs::write(slot_dir.join("src/shared.ts"), slot_shared).unwrap();
    fs::write(slot_dir.join("src/other.ts"), slot_other).unwrap();

    // Concurrently edit src/shared.ts on delta `s` via `vepo edit`.
    let delta_shared = "export const shared = 'from-delta';\n";
    {
        let mut child = Command::new(&vepo)
            .args(["edit", "s", "src/shared.ts", "--stdin"])
            .current_dir(&repo)
            .stdin(Stdio::piped())
            .stdout(Stdio::piped())
            .stderr(Stdio::piped())
            .spawn()
            .expect("spawn vepo edit");
        child
            .stdin
            .as_mut()
            .unwrap()
            .write_all(delta_shared.as_bytes())
            .unwrap();
        let out = child.wait_with_output().unwrap();
        assert!(
            out.status.success(),
            "vepo edit failed: {}",
            String::from_utf8_lossy(&out.stderr)
        );
    }

    // 1. `vepo slot sync s` must fail with an overlap/conflict message while keeping slot `s` and local edits intact.
    let sync_fail = run_cmd(&repo, &vepo, &["slot", "sync", "s"], &[]);
    assert!(
        !sync_fail.status.success(),
        "expected `vepo slot sync s` to fail on overlapping edit, got success"
    );
    let sync_msg = format!(
        "{}\n{}",
        String::from_utf8_lossy(&sync_fail.stdout),
        String::from_utf8_lossy(&sync_fail.stderr)
    );
    assert!(
        sync_msg.contains("overlapping") && sync_msg.contains("src/shared.ts"),
        "expected overlap/conflict message mentioning src/shared.ts, got:\n{sync_msg}"
    );
    // Slot remains active and local edits are preserved untouched.
    let path_out = run_ok(&repo, &vepo, &["slot", "path", "s"]);
    assert_eq!(PathBuf::from(path_out.trim()), slot_dir);
    assert_eq!(
        fs::read_to_string(slot_dir.join("src/shared.ts")).unwrap(),
        slot_shared
    );
    assert_eq!(
        fs::read_to_string(slot_dir.join("src/other.ts")).unwrap(),
        slot_other
    );

    // 2. Resolve conflict: write the resolved content to delta `s` and clear the overlapping edit in the slot.
    let resolved_shared = "export const shared = 'resolved-both';\n";
    {
        let mut child = Command::new(&vepo)
            .args(["edit", "s", "src/shared.ts", "--stdin"])
            .current_dir(&repo)
            .stdin(Stdio::piped())
            .stdout(Stdio::piped())
            .stderr(Stdio::piped())
            .spawn()
            .expect("spawn vepo edit resolve");
        child
            .stdin
            .as_mut()
            .unwrap()
            .write_all(resolved_shared.as_bytes())
            .unwrap();
        let out = child.wait_with_output().unwrap();
        assert!(
            out.status.success(),
            "vepo edit resolve failed: {}",
            String::from_utf8_lossy(&out.stderr)
        );
    }
    fs::write(slot_dir.join("src/shared.ts"), base_shared).unwrap();

    // 3. Retry `vepo slot sync s` -> succeeds (rebasing non-overlapping src/other.ts onto resolved delta `s`).
    run_ok(&repo, &vepo, &["slot", "sync", "s"]);

    // 4. `vepo slot remove s` -> succeeds cleanly and delta `s` has the expected final content.
    run_ok(&repo, &vepo, &["slot", "remove", "s"]);
    guard.disarm();

    let final_shared = run_ok(&repo, &vepo, &["read", "s", "src/shared.ts"]);
    assert_eq!(final_shared, resolved_shared);
    let final_other = run_ok(&repo, &vepo, &["read", "s", "src/other.ts"]);
    assert_eq!(final_other, slot_other);
}

#[test]
fn slot_retarget_with_pending_writes_applies_new_target_to_disk() {
    let tmp = TempDir::new().unwrap();
    let repo = tmp.path().join("repo");
    fs::create_dir_all(&repo).unwrap();

    fs::write(repo.join("a.txt"), "alpha base\n").unwrap();
    fs::write(repo.join("b.txt"), "beta base\n").unwrap();
    fs::write(repo.join("c.txt"), "gamma base\n").unwrap();
    init_git_repo(&repo);

    let vepo = vepo_bin();
    run_ok(&repo, &vepo, &["init"]);
    run_ok(&repo, &vepo, &["new", "a"]);
    run_ok(
        &repo,
        &vepo,
        &[
            "edit",
            "a",
            "a.txt",
            "--replace",
            "alpha base",
            "--with",
            "alpha-A",
        ],
    );
    run_ok(&repo, &vepo, &["fork", "a", "b"]);
    run_ok(
        &repo,
        &vepo,
        &[
            "edit",
            "b",
            "b.txt",
            "--replace",
            "beta base",
            "--with",
            "beta-B",
        ],
    );
    run_ok(&repo, &vepo, &["new", "c"]);
    run_ok(
        &repo,
        &vepo,
        &[
            "edit",
            "c",
            "c.txt",
            "--replace",
            "gamma base",
            "--with",
            "gamma-C",
        ],
    );
    run_ok(&repo, &vepo, &["fork", "a", "w"]);

    let slot_dir = PathBuf::from(run_ok(&repo, &vepo, &["slot", "create", "w"]).trim());
    let mut guard = SlotGuard::new(repo.clone(), "w");

    // Write an untracked file in the live Slot, then retarget `w` to `b` via `fork --force`.
    fs::write(slot_dir.join("untracked-probe.txt"), "left behind\n").unwrap();
    std::thread::sleep(std::time::Duration::from_millis(200));
    run_ok(&repo, &vepo, &["fork", "b", "w", "--force"]);
    run_ok(&repo, &vepo, &["slot", "sync", "w"]);

    // Both the ref AND the Slot directory on disk must reflect `b`'s edit plus the lifted write.
    assert_eq!(run_ok(&repo, &vepo, &["read", "w", "b.txt"]), "beta-B\n");
    assert_eq!(
        run_ok(&repo, &vepo, &["read", "w", "untracked-probe.txt"]),
        "left behind\n"
    );
    assert_eq!(
        fs::read_to_string(slot_dir.join("b.txt")).unwrap(),
        "beta-B\n",
        "Slot directory on disk still has old Delta content after retarget + sync"
    );
    assert_eq!(
        fs::read_to_string(slot_dir.join("a.txt")).unwrap(),
        "alpha-A\n"
    );
    assert_eq!(
        fs::read_to_string(slot_dir.join("untracked-probe.txt")).unwrap(),
        "left behind\n"
    );

    // Also verify retargeting to a sibling Delta (`c`, which does not have `a`'s or `b`'s edits)
    // while another pending write exists restores `a.txt`/`b.txt` to base and applies `c.txt`.
    fs::write(slot_dir.join("probe2.txt"), "second write\n").unwrap();
    std::thread::sleep(std::time::Duration::from_millis(200));
    run_ok(&repo, &vepo, &["fork", "c", "w", "--force"]);
    run_ok(&repo, &vepo, &["slot", "sync", "w"]);

    assert_eq!(
        fs::read_to_string(slot_dir.join("c.txt")).unwrap(),
        "gamma-C\n"
    );
    assert_eq!(
        fs::read_to_string(slot_dir.join("a.txt")).unwrap(),
        "alpha base\n"
    );
    assert_eq!(
        fs::read_to_string(slot_dir.join("b.txt")).unwrap(),
        "beta base\n"
    );
    assert_eq!(
        fs::read_to_string(slot_dir.join("probe2.txt")).unwrap(),
        "second write\n"
    );
    assert!(
        !slot_dir.join("untracked-probe.txt").exists(),
        "untracked-probe.txt (absent from sibling c) must be deleted from disk after retarget + sync"
    );
    assert_eq!(
        run_ok(&repo, &vepo, &["read", "w", "probe2.txt"]),
        "second write\n"
    );

    run_ok(&repo, &vepo, &["slot", "remove", "w"]);
    guard.disarm();
}

#[test]
fn slot_retarget_multiple_checkpoints_before_sync_preserves_valid_dag() {
    let tmp = TempDir::new().unwrap();
    let repo = tmp.path().join("repo");
    fs::create_dir_all(&repo).unwrap();

    fs::write(repo.join("a.txt"), "alpha base\n").unwrap();
    fs::write(repo.join("b.txt"), "beta base\n").unwrap();
    init_git_repo(&repo);

    let vepo = vepo_bin();
    run_ok(&repo, &vepo, &["init"]);
    run_ok(&repo, &vepo, &["new", "a"]);
    run_ok(
        &repo,
        &vepo,
        &[
            "edit",
            "a",
            "a.txt",
            "--replace",
            "alpha base",
            "--with",
            "alpha-A",
        ],
    );
    run_ok(&repo, &vepo, &["fork", "a", "b"]);
    run_ok(
        &repo,
        &vepo,
        &[
            "edit",
            "b",
            "b.txt",
            "--replace",
            "beta base",
            "--with",
            "beta-B",
        ],
    );
    run_ok(&repo, &vepo, &["fork", "a", "w"]);

    let slot_dir = PathBuf::from(
        run_ok_env(
            &repo,
            &vepo,
            &["slot", "create", "w"],
            &[("VEPO_LEASE_AUTOSAVE_SECS", "0")],
        )
        .trim(),
    );
    let mut guard = SlotGuard::new(repo.clone(), "w");

    let env_out = run_ok(&repo, &vepo, &["slot", "env", "w"]);
    let lease_sock = PathBuf::from(parse_export(&env_out, "VEPO_LEASE_SOCK"));

    let send_lease_req = |payload: &str| -> serde_json::Value {
        let mut stream = UnixStream::connect(&lease_sock).expect("connect lease sock");
        stream
            .set_read_timeout(Some(Duration::from_secs(5)))
            .unwrap();
        stream.write_all(payload.as_bytes()).unwrap();
        stream.write_all(b"\n").unwrap();
        stream.flush().unwrap();
        let mut resp_line = String::new();
        BufReader::new(stream).read_line(&mut resp_line).unwrap();
        serde_json::from_str(resp_line.trim()).expect("valid json lease resp")
    };

    // Pending write in Slot, then retarget `w` -> `b` via `fork --force`.
    fs::write(slot_dir.join("first.txt"), "first write\n").unwrap();
    std::thread::sleep(Duration::from_millis(200));
    run_ok(&repo, &vepo, &["fork", "b", "w", "--force"]);

    // First checkpoint (without sync): hits ConcurrentUpdate and rebases onto `b`.
    let cp1 = send_lease_req(r#"{"op":"checkpoint","capture":true}"#);
    assert_eq!(cp1.get("ok").and_then(|v| v.as_bool()), Some(true), "{cp1}");
    let id1 = cp1
        .get("delta_id")
        .and_then(|v| v.as_str())
        .expect("cp1 delta_id")
        .to_string();

    // `ping` and 0-lifted `checkpoint` before sync must return the persisted `id1` (never a phantom ID).
    let ping_resp = send_lease_req(r#"{"op":"ping"}"#);
    assert_eq!(
        ping_resp.get("delta_id").and_then(|v| v.as_str()),
        Some(id1.as_str()),
        "ping must return persisted delta_id, got: {ping_resp}"
    );
    let cp_noop = send_lease_req(r#"{"op":"checkpoint","capture":false}"#);
    assert_eq!(
        cp_noop.get("delta_id").and_then(|v| v.as_str()),
        Some(id1.as_str()),
        "capture:false checkpoint must return persisted delta_id, got: {cp_noop}"
    );
    let cp_zero = send_lease_req(r#"{"op":"checkpoint","capture":true}"#);
    assert_eq!(
        cp_zero.get("delta_id").and_then(|v| v.as_str()),
        Some(id1.as_str()),
        "0-lifted checkpoint must return persisted delta_id, got: {cp_zero}"
    );

    // Second write and second checkpoint BEFORE `slot sync`.
    fs::write(slot_dir.join("second.txt"), "second write\n").unwrap();
    std::thread::sleep(Duration::from_millis(200));
    let cp2 = send_lease_req(r#"{"op":"checkpoint","capture":true}"#);
    assert_eq!(cp2.get("ok").and_then(|v| v.as_bool()), Some(true), "{cp2}");
    let id2 = cp2
        .get("delta_id")
        .and_then(|v| v.as_str())
        .expect("cp2 delta_id")
        .to_string();
    assert_ne!(id1, id2, "second checkpoint must advance delta_id");

    // Verify both Delta IDs AND all of their DAG parents exist in the SQLite store.
    let store = vepo_core::VepoStore::open(&repo).expect("open store");
    for id in [&id1, &id2] {
        let delta = store
            .get_delta(&vepo_core::HashId(id.clone()))
            .unwrap_or_else(|e| panic!("delta {id} missing from store: {e}"));
        assert!(
            !delta.parents.is_empty(),
            "rebased delta {id} should have parents"
        );
        for parent in &delta.parents {
            store.get_delta(parent).unwrap_or_else(|e| {
                panic!(
                    "delta {id} has dangling parent {} not in store: {e}",
                    parent.0
                )
            });
        }
    }

    // Now run `slot sync` and verify disk matches `b` + both lifted writes.
    run_ok(&repo, &vepo, &["slot", "sync", "w"]);
    assert_eq!(
        fs::read_to_string(slot_dir.join("b.txt")).unwrap(),
        "beta-B\n"
    );
    assert_eq!(
        fs::read_to_string(slot_dir.join("a.txt")).unwrap(),
        "alpha-A\n"
    );
    assert_eq!(
        fs::read_to_string(slot_dir.join("first.txt")).unwrap(),
        "first write\n"
    );
    assert_eq!(
        fs::read_to_string(slot_dir.join("second.txt")).unwrap(),
        "second write\n"
    );
    assert_eq!(
        run_ok(&repo, &vepo, &["read", "w", "first.txt"]),
        "first write\n"
    );
    assert_eq!(
        run_ok(&repo, &vepo, &["read", "w", "second.txt"]),
        "second write\n"
    );

    run_ok(&repo, &vepo, &["slot", "remove", "w"]);
    guard.disarm();
}

fn lease_debug_op(sock: &Path, op: &str) {
    let mut stream = UnixStream::connect(sock)
        .unwrap_or_else(|e| panic!("connect lease socket {}: {e}", sock.display()));
    stream
        .set_read_timeout(Some(Duration::from_secs(5)))
        .unwrap();
    stream
        .write_all(format!("{{\"op\":\"{op}\"}}\n").as_bytes())
        .unwrap();
    stream.flush().unwrap();
    let mut resp_line = String::new();
    BufReader::new(stream).read_line(&mut resp_line).unwrap();
    let resp: serde_json::Value = serde_json::from_str(resp_line.trim()).unwrap();
    assert_eq!(
        resp.get("ok").and_then(|v| v.as_bool()),
        Some(true),
        "{op} should succeed, got: {resp}"
    );
}

/// Sets up base files a/b/c, Delta `a` (edits a.txt), `b` forked from `a` (edits b.txt), and a
/// live Slot for `w` (forked from `a`) whose lease exposes test hooks and never autosaves.
fn retarget_fixture(tmp: &TempDir) -> (PathBuf, PathBuf, PathBuf, PathBuf) {
    retarget_with_env(tmp, &[])
}

fn retarget_with_env(
    tmp: &TempDir,
    extra: &[(&str, &str)],
) -> (PathBuf, PathBuf, PathBuf, PathBuf) {
    let repo = tmp.path().join("repo");
    fs::create_dir_all(&repo).unwrap();
    fs::write(repo.join("a.txt"), "alpha base\n").unwrap();
    fs::write(repo.join("b.txt"), "beta base\n").unwrap();
    fs::write(repo.join("c.txt"), "gamma base\n").unwrap();
    fs::write(repo.join(".gitignore"), "config/local.env\n").unwrap();
    init_git_repo(&repo);
    let vepo = vepo_bin();
    run_ok(&repo, &vepo, &["init"]);
    run_ok(&repo, &vepo, &["new", "a"]);
    run_ok(
        &repo,
        &vepo,
        &[
            "edit",
            "a",
            "a.txt",
            "--replace",
            "alpha base",
            "--with",
            "alpha-A",
        ],
    );
    run_ok(&repo, &vepo, &["fork", "a", "b"]);
    run_ok(
        &repo,
        &vepo,
        &[
            "edit",
            "b",
            "b.txt",
            "--replace",
            "beta base",
            "--with",
            "beta-B",
        ],
    );
    run_ok(&repo, &vepo, &["fork", "a", "w"]);
    run_ok_env(
        &repo,
        &vepo,
        &["slot", "create", "w"],
        &[
            &[("VEPO_TEST_HOOKS", "1"), ("VEPO_LEASE_AUTOSAVE_SECS", "0")][..],
            extra,
        ]
        .concat(),
    );
    let env_out = run_ok(&repo, &vepo, &["slot", "env", "w"]);
    let slot_dir = PathBuf::from(parse_export(&env_out, "VEPO_SLOT_DIR"));
    let lease_sock = PathBuf::from(parse_export(&env_out, "VEPO_LEASE_SOCK"));
    // Settle the lease (initial rescan, watcher registration) before the pending writes.
    run_ok(&repo, &vepo, &["slot", "sync", "w"]);
    (repo, vepo, slot_dir, lease_sock)
}

/// Retargeting a live Slot whose pending writes the watcher has not reported (a late event, or
/// a cookie barrier satisfied by a stale cookie) used to apply the new target and report
/// success while the ref silently lacked those writes. `slot sync` must lift them.
#[test]
fn slot_retarget_lifts_pending_writes_the_watcher_missed() {
    let tmp = TempDir::new().unwrap();
    let (repo, vepo, slot_dir, lease_sock) = retarget_fixture(&tmp);
    let mut guard = SlotGuard::new(repo.clone(), "w");

    fs::write(slot_dir.join("c.txt"), "gamma slot-local\n").unwrap();
    fs::write(slot_dir.join("probe.txt"), "untracked probe\n").unwrap();
    std::thread::sleep(Duration::from_millis(500));
    lease_debug_op(&lease_sock, "debug_forget_dirty");

    run_ok(&repo, &vepo, &["fork", "b", "w", "--force"]);
    run_ok(&repo, &vepo, &["slot", "sync", "w"]);

    for (path, want) in [
        ("a.txt", "alpha-A\n"),
        ("b.txt", "beta-B\n"),
        ("c.txt", "gamma slot-local\n"),
        ("probe.txt", "untracked probe\n"),
    ] {
        assert_eq!(
            fs::read_to_string(slot_dir.join(path)).unwrap(),
            want,
            "Slot directory {path}"
        );
        assert_eq!(
            run_ok(&repo, &vepo, &["read", "w", path]),
            want,
            "ref `w` {path} must agree with the Slot directory"
        );
    }

    run_ok(&repo, &vepo, &["slot", "remove", "w"]);
    guard.disarm();
}

/// A pending write the watcher missed, on a path the new target also changes, must be refused
/// explicitly and kept on disk, never overwritten by the target's content.
#[test]
fn slot_retarget_refuses_to_overwrite_unsaved_write_the_watcher_missed() {
    let tmp = TempDir::new().unwrap();
    let (repo, vepo, slot_dir, lease_sock) = retarget_fixture(&tmp);
    let _guard = SlotGuard::new(repo.clone(), "w");

    fs::write(slot_dir.join("b.txt"), "beta slot-local\n").unwrap();
    std::thread::sleep(Duration::from_millis(500));
    lease_debug_op(&lease_sock, "debug_forget_dirty");

    run_ok(&repo, &vepo, &["fork", "b", "w", "--force"]);
    let out = run_cmd(&repo, &vepo, &["slot", "sync", "w"], &[]);
    let stderr = String::from_utf8_lossy(&out.stderr);
    assert!(
        !out.status.success(),
        "sync must refuse instead of overwriting the unsaved b.txt write; stderr:\n{stderr}"
    );
    assert!(
        stderr.contains("b.txt") && stderr.contains("preserved"),
        "refusal must name b.txt and say the Slot edits are preserved, got:\n{stderr}"
    );
    assert_eq!(
        fs::read_to_string(slot_dir.join("b.txt")).unwrap(),
        "beta slot-local\n",
        "the unsaved Slot write must survive the refused sync"
    );
    assert_eq!(run_ok(&repo, &vepo, &["read", "w", "b.txt"]), "beta-B\n");
}

/// Store a child of `ref_name`'s Delta that also carries a file op on vepo's own
/// `.vepo-slot-intent-added` marker, as a watcher capture could before the lease ignored it.
/// Built field by field because `Delta::new` drops marker ops.
fn put_delta_with_marker_op(repo: &Path, ref_name: &str, marker: &str, extra: &[(&str, &str)]) {
    use vepo_core::{Delta, DeltaOp, OpKind, OpTier, Provenance, VepoStore};
    let store = VepoStore::open(repo).unwrap();
    let parent = store.resolve(ref_name).unwrap();
    let mut ops: Vec<DeltaOp> = parent.ops.clone();
    for (path, contents) in [(".vepo-slot-intent-added", marker)]
        .into_iter()
        .chain(extra.iter().copied())
    {
        ops.retain(|o| o.path != path);
        ops.push(DeltaOp {
            path: path.to_string(),
            tier: OpTier::Blob,
            key: "file:*".to_string(),
            op: OpKind::PutBlob {
                blob: store.cas().put(contents.as_bytes()).unwrap(),
                executable: false,
                base_hash: None,
            },
        });
    }
    let parents = vec![parent.id.clone()];
    let provenance = Provenance::new("pre-fix-capture", "marker op");
    let id = Delta::compute_id(&parents, &parent.base, &ops, &[], &provenance);
    let delta = Delta {
        id,
        parents,
        base: parent.base.clone(),
        ops,
        conflicts: Vec::new(),
        provenance,
    };
    store.put_delta_and_set_ref(&delta, ref_name).unwrap();
}

/// A Delta captured before the lease ignored `.vepo-slot-intent-added` holds that marker as a
/// file op. Mount must not project it, a later revision changing it must not trip the unsaved
/// write guard (the watcher never saves the marker, so the refusal could never be resolved),
/// and export must not commit it.
#[test]
fn slot_marker_op_in_stored_delta_is_never_user_content() {
    let tmp = TempDir::new().unwrap();
    let repo = tmp.path().join("repo");
    fs::create_dir_all(&repo).unwrap();
    fs::write(repo.join("a.txt"), "alpha base\n").unwrap();
    fs::write(repo.join("b.txt"), "beta base\n").unwrap();
    init_git_repo(&repo);
    let vepo = vepo_bin();
    run_ok(&repo, &vepo, &["init"]);
    run_ok(&repo, &vepo, &["new", "w"]);
    put_delta_with_marker_op(&repo, "w", "stale/one.txt\n", &[("a.txt", "alpha-W\n")]);

    let slot_dir = PathBuf::from(run_ok(&repo, &vepo, &["slot", "create", "w"]).trim());
    let mut guard = SlotGuard::new(repo.clone(), "w");
    assert_eq!(
        fs::read_to_string(slot_dir.join("a.txt")).unwrap(),
        "alpha-W\n"
    );
    let marker = slot_dir.join(".vepo-slot-intent-added");
    assert!(
        !fs::read_to_string(&marker)
            .unwrap_or_default()
            .contains("stale/"),
        "mount projected the Delta's marker op into the Slot"
    );

    // A later revision changes the marker op (and a real file) while the Slot is live.
    put_delta_with_marker_op(&repo, "w", "stale/two.txt\n", &[("b.txt", "beta-W\n")]);
    let out = run_cmd(&repo, &vepo, &["slot", "sync", "w"], &[]);
    assert!(
        out.status.success(),
        "sync must not refuse over vepo's own marker; stderr:\n{}",
        String::from_utf8_lossy(&out.stderr)
    );
    assert_eq!(
        fs::read_to_string(slot_dir.join("b.txt")).unwrap(),
        "beta-W\n"
    );
    assert!(
        !fs::read_to_string(&marker)
            .unwrap_or_default()
            .contains("stale/"),
        "sync wrote the Delta's marker op into the Slot"
    );
    let read = run_cmd(&repo, &vepo, &["read", "w", ".vepo-slot-intent-added"], &[]);
    assert!(
        !String::from_utf8_lossy(&read.stdout).contains("stale/"),
        "the marker op is still visible as Delta content"
    );

    run_ok(&repo, &vepo, &["slot", "remove", "w"]);
    guard.disarm();

    run_ok(&repo, &vepo, &["export", "w", "--branch", "vepo/w"]);
    let tree = Command::new("git")
        .arg("-C")
        .arg(&repo)
        .args(["ls-tree", "-r", "--name-only", "vepo/w"])
        .output()
        .unwrap();
    let tree = String::from_utf8_lossy(&tree.stdout);
    assert!(
        tree.lines().any(|l| l == "b.txt"),
        "export lost the real edit:\n{tree}"
    );
    assert!(
        !tree.contains(".vepo-slot-"),
        "export committed a Slot marker:\n{tree}"
    );
}

/// The refusal `do_sync` raises for a path it would overwrite while the Slot holds unsaved
/// content there (the overlap error of a checkpoint says "changed concurrently" instead).
const UNSAVED_REFUSAL: &str = "unsaved writes on path(s) the new revision also changes";
/// Advice for paths a checkpoint never saves (here: gitignored), where checkpointing is no fix.
const IGNORED_ADVICE: &str =
    "they are ignored, so a checkpoint cannot save them; move or delete them, or un-ignore them and reopen the Slot before syncing";

/// `b` gains a gitignored file; the Slot holds the user's own copy of that file. No checkpoint can
/// save an ignored file, so only the overwrite guard stands between it and `b`'s content.
fn retarget_onto_gitignored_path(tmp: &TempDir) -> (PathBuf, PathBuf, PathBuf) {
    let (repo, vepo, slot_dir, _sock) = retarget_fixture(tmp);
    let from_b = tmp.path().join("from-b.env");
    fs::write(&from_b, "FROM_B=1\n").unwrap();
    run_ok(
        &repo,
        &vepo,
        &[
            "edit",
            "b",
            "config/local.env",
            "--file",
            from_b.to_str().unwrap(),
        ],
    );
    fs::create_dir_all(slot_dir.join("config")).unwrap();
    fs::write(slot_dir.join("config/local.env"), "USER_SECRET=1\n").unwrap();
    run_ok(&repo, &vepo, &["fork", "b", "w", "--force"]);
    (repo, vepo, slot_dir)
}

#[test]
fn slot_sync_refuses_to_overwrite_user_copy_of_gitignored_path() {
    let tmp = TempDir::new().unwrap();
    let (repo, vepo, slot_dir) = retarget_onto_gitignored_path(&tmp);
    let _guard = SlotGuard::new(repo.clone(), "w");

    let out = run_cmd(&repo, &vepo, &["slot", "sync", "w"], &[]);
    let stderr = String::from_utf8_lossy(&out.stderr);
    assert!(
        !out.status.success(),
        "sync must exit non-zero instead of overwriting the ignored file; stderr:\n{stderr}"
    );
    assert!(
        stderr.contains(UNSAVED_REFUSAL) && stderr.contains("config/local.env"),
        "expected the unsaved-writes refusal naming config/local.env, got:\n{stderr}"
    );
    assert!(
        stderr.contains(IGNORED_ADVICE) && !stderr.contains("checkpoint or resolve"),
        "an ignored path needs the ignored-path advice, not checkpointing; got:\n{stderr}"
    );
    assert_eq!(
        fs::read(slot_dir.join("config/local.env")).unwrap(),
        b"USER_SECRET=1\n",
        "the user's file must be byte-identical after the refused sync"
    );
}

#[test]
fn vepo_run_refuses_to_overwrite_user_copy_of_gitignored_path() {
    let tmp = TempDir::new().unwrap();
    let (repo, vepo, slot_dir) = retarget_onto_gitignored_path(&tmp);
    let _guard = SlotGuard::new(repo.clone(), "w");

    let out = run_cmd(
        &repo,
        &vepo,
        &["run", "w", "--", "sh", "-c", "echo ran > ran.txt"],
        &[],
    );
    let stderr = String::from_utf8_lossy(&out.stderr);
    assert!(
        !out.status.success(),
        "run must exit non-zero instead of overwriting the ignored file; stderr:\n{stderr}"
    );
    assert!(
        stderr.contains(UNSAVED_REFUSAL) && stderr.contains("config/local.env"),
        "expected the unsaved-writes refusal naming config/local.env, got:\n{stderr}"
    );
    assert!(
        stderr.contains(IGNORED_ADVICE) && !stderr.contains("checkpoint or resolve"),
        "an ignored path needs the ignored-path advice, not checkpointing; got:\n{stderr}"
    );
    assert_eq!(
        fs::read(slot_dir.join("config/local.env")).unwrap(),
        b"USER_SECRET=1\n"
    );
    assert!(
        !slot_dir.join("ran.txt").exists(),
        "the command must not run after the refusal"
    );
}

/// `vepo run` in a live Slot used the bare `sync` op, which applied a retargeted ref without a
/// checkpoint and overwrote an unsaved edit to a path the new target changes.
#[test]
fn vepo_run_does_not_overwrite_unsaved_edit_after_retarget() {
    let tmp = TempDir::new().unwrap();
    let (repo, vepo, slot_dir, _sock) = retarget_fixture(&tmp);
    let _guard = SlotGuard::new(repo.clone(), "w");

    fs::write(slot_dir.join("b.txt"), "beta slot-local\n").unwrap();
    run_ok(&repo, &vepo, &["fork", "b", "w", "--force"]);
    let out = run_cmd(
        &repo,
        &vepo,
        &["run", "w", "--", "sh", "-c", "echo ran > ran.txt"],
        &[],
    );
    let stderr = String::from_utf8_lossy(&out.stderr);
    assert!(
        !out.status.success(),
        "run must refuse while b.txt holds an unsaved edit the new target also changes; stderr:\n{stderr}"
    );
    assert!(
        stderr.contains("b.txt") && stderr.contains("preserved"),
        "refusal must name b.txt and say the Slot edits are preserved, got:\n{stderr}"
    );
    assert_eq!(
        fs::read_to_string(slot_dir.join("b.txt")).unwrap(),
        "beta slot-local\n"
    );
    assert!(!slot_dir.join("ran.txt").exists());
}

#[test]
fn slot_preserves_tracked_files_under_node_modules() {
    let tmp = TempDir::new().unwrap();
    let repo = tmp.path().join("repo");
    fs::create_dir_all(repo.join("node_modules/root_vendored")).unwrap();
    fs::create_dir_all(repo.join("third_party/node_modules/vendored")).unwrap();
    fs::create_dir_all(repo.join("packages/app")).unwrap();

    fs::write(
        repo.join("package.json"),
        "{\"name\":\"tracked-nm\",\"version\":\"1.0.0\"}\n",
    )
    .unwrap();
    fs::write(
        repo.join("packages/app/package.json"),
        "{\"name\":\"@tracked-nm/app\",\"version\":\"1.0.0\"}\n",
    )
    .unwrap();
    fs::write(
        repo.join("node_modules/root_vendored/index.js"),
        "module.exports = 'root-tracked';\n",
    )
    .unwrap();
    fs::write(
        repo.join("third_party/node_modules/vendored/index.js"),
        "module.exports = 'nested-tracked';\n",
    )
    .unwrap();
    fs::write(repo.join(".gitignore"), "packages/app/node_modules/\n").unwrap();
    init_git_repo(&repo);

    // Add an untracked file under `third_party/` so WalkDir descends into `third_party/`
    // even on macOS APFS (matching Linux where whole-subtree cloning is not used),
    // and add a gitignored dependency directory under `packages/app/node_modules/`.
    fs::write(repo.join("third_party/untracked.tmp"), "scratch\n").unwrap();
    fs::create_dir_all(repo.join("packages/app/node_modules/installed_dep")).unwrap();
    fs::write(
        repo.join("packages/app/node_modules/installed_dep/index.js"),
        "module.exports = 'installed';\n",
    )
    .unwrap();

    let vepo = vepo_bin();
    run_ok(&repo, &vepo, &["init"]);
    run_ok(&repo, &vepo, &["new", "d-nm"]);

    let slot_dir = PathBuf::from(run_ok(&repo, &vepo, &["slot", "create", "d-nm"]).trim());
    let mut guard = SlotGuard::new(repo.clone(), "d-nm");

    let git_status = Command::new("git")
        .arg("-C")
        .arg(&slot_dir)
        .args(["status", "--short"])
        .output()
        .expect("git status in slot");
    assert!(git_status.status.success());
    let status_out = String::from_utf8_lossy(&git_status.stdout);
    assert!(
        status_out.trim().is_empty(),
        "expected clean `git status` in untouched Slot with tracked node_modules, got:\n{status_out}"
    );

    // Tracked directories under node_modules must be real directories, not symlinks to host.
    assert!(
        fs::symlink_metadata(slot_dir.join("node_modules/root_vendored"))
            .unwrap()
            .file_type()
            .is_dir(),
        "tracked node_modules/root_vendored must be a real directory, not a symlink"
    );
    assert!(
        fs::symlink_metadata(slot_dir.join("third_party/node_modules/vendored"))
            .unwrap()
            .file_type()
            .is_dir(),
        "tracked third_party/node_modules/vendored must be a real directory, not a symlink"
    );
    assert_eq!(
        fs::read_to_string(slot_dir.join("node_modules/root_vendored/index.js")).unwrap(),
        "module.exports = 'root-tracked';\n"
    );
    assert_eq!(
        fs::read_to_string(slot_dir.join("third_party/node_modules/vendored/index.js")).unwrap(),
        "module.exports = 'nested-tracked';\n"
    );

    // Untracked dependency node_modules must still be projected into the Slot.
    assert_eq!(
        fs::read_to_string(slot_dir.join("packages/app/node_modules/installed_dep/index.js"))
            .unwrap(),
        "module.exports = 'installed';\n"
    );

    run_ok(&repo, &vepo, &["slot", "remove", "d-nm"]);
    guard.disarm();
}

#[test]
fn slot_roll_forward_preserves_tracked_node_modules_when_package_json_changes() {
    let tmp = TempDir::new().unwrap();
    let repo = tmp.path().join("roll-forward-nm-repo");
    fs::create_dir_all(repo.join("third_party/node_modules/vendored")).unwrap();

    fs::write(
        repo.join("package.json"),
        "{\"name\":\"roll-forward-nm\",\"version\":\"1.0.0\"}\n",
    )
    .unwrap();
    fs::write(
        repo.join("third_party/package.json"),
        "{\"name\":\"third-party\",\"version\":\"1.0.0\"}\n",
    )
    .unwrap();
    fs::write(
        repo.join("third_party/node_modules/vendored/index.js"),
        "module.exports = 'vendored-v1';\n",
    )
    .unwrap();
    init_git_repo(&repo);

    let vepo = vepo_bin();
    run_ok(&repo, &vepo, &["init"]);
    run_ok(&repo, &vepo, &["new", "d1"]);

    // Warm the slot at commit 1, then release it so it stays in the warm pool.
    let slot_dir1 = PathBuf::from(run_ok(&repo, &vepo, &["slot", "create", "d1"]).trim());
    let mut guard1 = SlotGuard::new(repo.clone(), "d1");
    assert_eq!(
        fs::read_to_string(slot_dir1.join("third_party/node_modules/vendored/index.js")).unwrap(),
        "module.exports = 'vendored-v1';\n"
    );
    run_ok(&repo, &vepo, &["slot", "remove", "d1", "--no-capture"]);
    guard1.disarm();

    // Commit a change to `third_party/package.json` on HEAD.
    fs::write(
        repo.join("third_party/package.json"),
        "{\"name\":\"third-party\",\"version\":\"1.0.1\"}\n",
    )
    .unwrap();
    let add = Command::new("git")
        .arg("-C")
        .arg(&repo)
        .args(["add", "third_party/package.json"])
        .status()
        .expect("git add");
    assert!(add.success());
    let commit = Command::new("git")
        .arg("-C")
        .arg(&repo)
        .args(["commit", "-m", "bump third_party package.json"])
        .status()
        .expect("git commit");
    assert!(commit.success());

    // Open a new Slot at commit 2: reuses the warm slot via `roll_forward_slot`.
    run_ok(&repo, &vepo, &["new", "d2"]);
    let slot_dir2 = PathBuf::from(run_ok(&repo, &vepo, &["slot", "create", "d2"]).trim());
    let mut guard2 = SlotGuard::new(repo.clone(), "d2");
    assert_eq!(
        slot_dir2, slot_dir1,
        "expected warm slot reuse via roll_forward_slot"
    );

    assert_eq!(
        fs::read_to_string(slot_dir2.join("third_party/package.json")).unwrap(),
        "{\"name\":\"third-party\",\"version\":\"1.0.1\"}\n"
    );
    assert!(
        fs::symlink_metadata(slot_dir2.join("third_party/node_modules/vendored"))
            .expect("third_party/node_modules/vendored must survive roll_forward_slot")
            .file_type()
            .is_dir(),
        "tracked third_party/node_modules/vendored must remain a real directory"
    );
    assert_eq!(
        fs::read_to_string(slot_dir2.join("third_party/node_modules/vendored/index.js")).unwrap(),
        "module.exports = 'vendored-v1';\n"
    );

    let git_status = Command::new("git")
        .arg("-C")
        .arg(&slot_dir2)
        .args(["status", "--short"])
        .output()
        .expect("git status in slot");
    assert!(git_status.status.success());
    let status_out = String::from_utf8_lossy(&git_status.stdout);
    assert!(
        status_out.trim().is_empty(),
        "expected clean `git status` after roll_forward_slot with tracked node_modules, got:\n{status_out}"
    );

    run_ok(&repo, &vepo, &["slot", "remove", "d2"]);
    guard2.disarm();
}

/// A Delta that changes the root package manifest (the dependency-install path) must either be
/// refused explicitly or produce a Slot whose tracked files under nested `node_modules`
/// directories are byte-identical to Git: tracked content wins over dependency sharing.
#[test]
fn slot_with_changed_package_json_keeps_tracked_node_modules_or_refuses() {
    let tmp = TempDir::new().unwrap();
    let repo = tmp.path().join("pkg-changed-repo");
    let tracked: &[(&str, &str)] = &[
        ("src/main.js", "console.log('src');\n"),
        (
            "package.json",
            "{\"name\":\"root\",\"version\":\"1.0.0\",\"dependencies\":{\"leftpad\":\"1.0.0\"}}\n",
        ),
        (".gitignore", "/node_modules/\n"),
        (
            "third_party/node/node_modules/foo/index.js",
            "module.exports = 'foo-tracked';\n",
        ),
        (
            "third_party/node/node_modules/foo/package.json",
            "{\"name\":\"foo\",\"version\":\"1.0.0\"}\n",
        ),
        (
            "tools/node_modules/bar/index.js",
            "module.exports = 'bar-tracked';\n",
        ),
        (
            "deep/a/b/node_modules/z/z.js",
            "module.exports = 'deep-tracked';\n",
        ),
    ];
    for (path, body) in tracked {
        let p = repo.join(path);
        fs::create_dir_all(p.parent().unwrap()).unwrap();
        fs::write(p, body).unwrap();
    }
    init_git_repo(&repo);
    // Installed (untracked) dependencies on the host.
    fs::create_dir_all(repo.join("node_modules/leftpad")).unwrap();
    fs::write(
        repo.join("node_modules/leftpad/index.js"),
        "module.exports = 'leftpad-installed';\n",
    )
    .unwrap();

    let vepo = vepo_bin();
    run_ok(&repo, &vepo, &["init"]);
    run_ok(&repo, &vepo, &["new", "d3"]);
    run_ok(
        &repo,
        &vepo,
        &[
            "edit",
            "d3",
            "package.json",
            "--replace",
            "\"1.0.0\",\"dependencies\"",
            "--with",
            "\"1.0.1\",\"dependencies\"",
        ],
    );

    // No lockfile and no setup_cmd: vepo cannot install the changed dependencies, and must say so
    // rather than hand back a Slot.
    let refused = run_cmd(&repo, &vepo, &["slot", "create", "d3"], &[]);
    let _refused_guard = SlotGuard::new(repo.clone(), "d3");
    assert!(
        !refused.status.success(),
        "slot create must refuse when dependency inputs change with no way to install them"
    );
    assert!(
        String::from_utf8_lossy(&refused.stderr).contains("Dependency inputs changed"),
        "refusal must explain why, got:\n{}",
        String::from_utf8_lossy(&refused.stderr)
    );
    assert!(
        String::from_utf8_lossy(&refused.stdout).trim().is_empty(),
        "a refused slot create must not print a Slot path"
    );

    // With an install command the Slot is created; every tracked file must match Git exactly.
    fs::write(
        repo.join("vepo.toml"),
        "setup_cmd = \"mkdir -p node_modules/leftpad && echo installed > node_modules/leftpad/index.js\"\n",
    )
    .unwrap();
    let slot_dir = PathBuf::from(run_ok(&repo, &vepo, &["slot", "create", "d3"]).trim());
    let mut guard = SlotGuard::new(repo.clone(), "d3");
    for (path, body) in tracked {
        let p = slot_dir.join(path);
        let mut dir = p.parent();
        while let Some(d) = dir {
            if d == slot_dir {
                break;
            }
            assert!(
                !fs::symlink_metadata(d).unwrap().file_type().is_symlink(),
                "{} must be a real directory, not a symlink into shared dependencies",
                d.display()
            );
            dir = d.parent();
        }
        let want = if *path == "package.json" {
            body.replace("\"1.0.0\",\"dependencies\"", "\"1.0.1\",\"dependencies\"")
        } else {
            body.to_string()
        };
        assert_eq!(fs::read_to_string(&p).unwrap(), want, "tracked {path}");
    }
    assert!(slot_dir.join("node_modules/leftpad/index.js").is_file());
    let status = Command::new("git")
        .arg("-C")
        .arg(&slot_dir)
        .args(["status", "--porcelain"])
        .output()
        .expect("git status in slot");
    assert_eq!(
        String::from_utf8_lossy(&status.stdout).trim(),
        "M package.json",
        "only the Delta's manifest edit may show in the Slot's git status"
    );

    run_ok(&repo, &vepo, &["slot", "remove", "d3"]);
    guard.disarm();
}

#[test]
fn slot_create_waits_while_copy_makes_progress_and_times_out_on_stall() {
    let tmp = TempDir::new().unwrap();
    let repo = tmp.path().join("repo");
    fs::create_dir_all(&repo).unwrap();

    for i in 0..80 {
        fs::write(repo.join(format!("f{i:03}.txt")), format!("content-{i}\n")).unwrap();
    }
    init_git_repo(&repo);

    let vepo = vepo_bin();
    run_ok(&repo, &vepo, &["init"]);
    run_ok(&repo, &vepo, &["new", "slow-copy"]);
    run_ok(&repo, &vepo, &["new", "stalled"]);

    let assert_no_stale_progress_files = |context: &str| {
        let leases_dir = repo.join(".vepo/leases");
        if let Ok(rd) = fs::read_dir(&leases_dir) {
            let stale: Vec<PathBuf> = rd
                .flatten()
                .map(|e| e.path())
                .filter(|p| p.extension().and_then(|e| e.to_str()) == Some("progress"))
                .collect();
            assert!(
                stale.is_empty(),
                "expected no stale .progress files after {context}, found: {stale:?}"
            );
        }
    };

    // 1. The test drives the copy through `VEPO_TEST_COPY_GATE`: the daemon may only finish as
    // many files as the gate allows, and the test releases 2 files every 100ms. The copy cannot
    // finish before the last release (~4s), so it outlives the 3s stall timeout no matter how
    // fast the host is, yet each gap between progress markers stays far below the timeout no
    // matter how loaded the host is (a ~200ms marker cadence against a 3s budget).
    const STALL_TIMEOUT: Duration = Duration::from_millis(3000);
    const FILES: u64 = 80;
    let gate = tmp.path().join("copy-gate");
    let write_gate = {
        let gate = gate.clone();
        move |allowed: u64| {
            let staged = gate.with_extension("tmp");
            fs::write(&staged, allowed.to_string()).unwrap();
            fs::rename(&staged, &gate).unwrap();
        }
    };
    write_gate(0);
    let t_slow = Instant::now();
    let releaser = std::thread::spawn(move || {
        let mut allowed = 0;
        while allowed < FILES {
            std::thread::sleep(Duration::from_millis(100));
            allowed += 2;
            write_gate(allowed);
        }
        // Open the gate fully in case the copy includes files beyond the 80 fixtures.
        write_gate(u64::MAX);
        Instant::now()
    });
    let out = Command::new(&vepo)
        .args(["slot", "create", "slow-copy"])
        .current_dir(&repo)
        .env("VEPO_LAZY_SLOT", "0")
        .env("VEPO_TEST_HOOKS", "1")
        .env(
            "VEPO_LEASE_START_STALL_TIMEOUT_MS",
            STALL_TIMEOUT.as_millis().to_string(),
        )
        .env("VEPO_TEST_COPY_GATE", &gate)
        .env("RAYON_NUM_THREADS", "2")
        .output()
        .expect("spawn vepo slot create slow-copy");
    let t_done = Instant::now();
    let slow_elapsed = t_done - t_slow;
    let last_release = releaser.join().unwrap();
    assert!(
        out.status.success(),
        "expected slow-but-progressing slot create to succeed, stderr: {}",
        String::from_utf8_lossy(&out.stderr)
    );
    // Finishing before the last release means the copy never waited on the gate.
    assert!(
        t_done >= last_release,
        "slot create finished before the copy gate opened fully; did it skip the copy-files phase?"
    );
    assert!(
        slow_elapsed > STALL_TIMEOUT,
        "expected the gated copy to outlive the {STALL_TIMEOUT:?} stall timeout, took {slow_elapsed:?}"
    );
    assert_no_stale_progress_files("slow-copy success");
    let slot_dir = PathBuf::from(String::from_utf8_lossy(&out.stdout).trim());
    let mut guard = SlotGuard::new(repo.clone(), "slow-copy");
    assert_eq!(
        fs::read_to_string(slot_dir.join("f079.txt")).unwrap(),
        "content-79\n"
    );
    run_ok(&repo, &vepo, &["slot", "remove", "slow-copy"]);
    guard.disarm();

    // 2. A genuinely stalled daemon still times out cleanly and reports the last observed startup
    // phase. The stall (60s) is far longer than the bound below, so the create can only fail
    // through the 500ms stall timeout, and only succeeds if the timeout is broken.
    let t0 = Instant::now();
    let stalled_out = Command::new(&vepo)
        .args(["slot", "create", "stalled"])
        .current_dir(&repo)
        .env("VEPO_LAZY_SLOT", "0")
        .env("VEPO_TEST_HOOKS", "1")
        .env("VEPO_LEASE_START_STALL_TIMEOUT_MS", "500")
        .env("VEPO_TEST_STALL_STARTUP_MS", "60000")
        .output()
        .expect("spawn vepo slot create stalled");
    assert!(
        !stalled_out.status.success(),
        "expected stalled daemon to time out"
    );
    let stderr = String::from_utf8_lossy(&stalled_out.stderr);
    assert!(
        stderr.contains("timed out waiting for lease daemon") && stderr.contains("last phase:"),
        "expected timeout message with last phase, got: {stderr}"
    );
    // Tight enough to catch a regression where the 500ms stall check fires late, while still
    // leaving ample slack for process startup jitter on loaded CI runners (and far below the
    // 30s default timeout and 60s stall).
    let stalled_elapsed = t0.elapsed();
    assert!(
        stalled_elapsed < Duration::from_secs(5),
        "stalled daemon should have timed out near 500ms, took {stalled_elapsed:?}"
    );
    assert_no_stale_progress_files("stalled timeout");
}

#[test]
fn unmount_while_rescan_pending_does_not_rewrite_untouched_files() {
    use std::os::unix::fs::MetadataExt;

    let tmp = TempDir::new().unwrap();
    let repo = tmp.path().join("repo");
    fs::create_dir_all(repo.join("src")).unwrap();
    fs::write(
        repo.join("src/keep.ts"),
        "export const keepValue = 'original_keep';\n",
    )
    .unwrap();
    fs::write(
        repo.join("src/untouched.ts"),
        "export const untouchedValue = 'never_modified';\n",
    )
    .unwrap();
    init_git_repo(&repo);

    let vepo = vepo_bin();
    run_ok(&repo, &vepo, &["init"]);
    // Start lease with VEPO_TEST_HOOKS=1 so we can force `needs_rescan = true`.
    run_ok_env(
        &repo,
        &vepo,
        &["slot", "create", "rescan-unmount"],
        &[("VEPO_TEST_HOOKS", "1")],
    );
    let mut guard = SlotGuard::new(repo.clone(), "rescan-unmount");

    let env_out = run_ok(&repo, &vepo, &["slot", "env", "rescan-unmount"]);
    let slot_dir = PathBuf::from(parse_export(&env_out, "VEPO_SLOT_DIR"));
    let lease_sock = PathBuf::from(parse_export(&env_out, "VEPO_LEASE_SOCK"));

    let untouched_path = slot_dir.join("src/untouched.ts");
    let modified_path = slot_dir.join("src/keep.ts");
    let orig_keep = fs::read_to_string(&modified_path).unwrap();
    let held = fs::File::open(&untouched_path).unwrap();
    let untouched_ino_before = held.metadata().unwrap().ino();

    // Mutate one file, leave the other untouched, then force `needs_rescan = true`.
    fs::write(
        &modified_path,
        "export const keepValue = 'dirty_before_end';\n",
    )
    .unwrap();
    {
        let mut stream = UnixStream::connect(&lease_sock).unwrap();
        stream
            .set_read_timeout(Some(Duration::from_secs(5)))
            .unwrap();
        stream
            .write_all(b"{\"op\":\"debug_force_rescan\"}\n")
            .unwrap();
        stream.flush().unwrap();
        let mut resp_line = String::new();
        BufReader::new(stream).read_line(&mut resp_line).unwrap();
        let resp: serde_json::Value = serde_json::from_str(resp_line.trim()).unwrap();
        assert_eq!(resp.get("ok").and_then(|v| v.as_bool()), Some(true));
    }

    // End the lease with `capture: false` so `do_checkpoint` does not clear `needs_rescan`.
    // Without the unmount guard, `unmount()` receives `None` with an empty `pre_snapshot`,
    // treats every file as changed, and deletes/rewrites `untouched_path` (changing its inode).
    {
        let mut stream = UnixStream::connect(&lease_sock).unwrap();
        stream
            .set_read_timeout(Some(Duration::from_secs(10)))
            .unwrap();
        stream
            .write_all(b"{\"op\":\"end\",\"capture\":false}\n")
            .unwrap();
        stream.flush().unwrap();
        let mut resp_line = String::new();
        BufReader::new(stream).read_line(&mut resp_line).unwrap();
        let resp: serde_json::Value = serde_json::from_str(resp_line.trim()).unwrap();
        assert_eq!(
            resp.get("ok").and_then(|v| v.as_bool()),
            Some(true),
            "end with capture=false failed: {resp}"
        );
    }
    guard.disarm();

    // Retirement detaches the entire directory. The old open inode
    // remains untouched, and the next owner has a new identity.
    assert!(!slot_dir.exists());
    assert_eq!(held.metadata().unwrap().nlink(), 0);
    let next = PathBuf::from(run_ok(&repo, &vepo, &["slot", "create", "rescan-unmount"]).trim());
    let _again = SlotGuard::new(repo.clone(), "rescan-unmount");
    assert_ne!(
        untouched_ino_before,
        fs::metadata(next.join("src/untouched.ts")).unwrap().ino()
    );
    let modified_path = next.join("src/keep.ts");
    // Genuinely modified file must still be restored to base content.
    let keep_after = fs::read_to_string(&modified_path).unwrap();
    assert_eq!(
        keep_after, orig_keep,
        "modified file should be restored to base content on unmount"
    );
}

#[test]
fn touch_tracked_dir_in_slot_and_unmount_preserves_dir() {
    use std::os::unix::fs::PermissionsExt;

    let tmp = TempDir::new().unwrap();
    let repo = tmp.path().join("repo");
    fs::create_dir_all(repo.join("src/sub")).unwrap();
    fs::write(repo.join("src/lib.rs"), "pub fn alpha() -> u32 { 1 }\n").unwrap();
    fs::write(repo.join("src/sub/mod.rs"), "pub fn beta() -> u32 { 2 }\n").unwrap();
    init_git_repo(&repo);

    let vepo = vepo_bin();
    run_ok(&repo, &vepo, &["init"]);
    run_ok(&repo, &vepo, &["slot", "create", "dir-touch"]);
    let mut guard = SlotGuard::new(repo.clone(), "dir-touch");

    let env_out = run_ok(&repo, &vepo, &["slot", "env", "dir-touch"]);
    let slot_dir = PathBuf::from(parse_export(&env_out, "VEPO_SLOT_DIR"));

    // Give background Linux watcher registration a moment, then trigger directory
    // metadata events (`IN_ATTRIB | IN_ISDIR`) on tracked directories `src` and `src/sub`.
    std::thread::sleep(Duration::from_millis(100));
    let status = Command::new("touch")
        .arg(slot_dir.join("src"))
        .arg(slot_dir.join("src/sub"))
        .status()
        .unwrap();
    assert!(status.success());
    fs::set_permissions(slot_dir.join("src"), fs::Permissions::from_mode(0o755)).unwrap();

    // Unmount via `vepo slot remove`.
    run_ok(&repo, &vepo, &["slot", "remove", "dir-touch"]);
    guard.disarm();

    assert!(!slot_dir.exists());
    let slot_dir = PathBuf::from(run_ok(&repo, &vepo, &["slot", "create", "dir-touch"]).trim());
    let _again = SlotGuard::new(repo.clone(), "dir-touch");
    // A metadata-only notification must not delete source on reopen.
    assert_eq!(
        fs::read_to_string(slot_dir.join("src/lib.rs")).unwrap(),
        "pub fn alpha() -> u32 { 1 }\n"
    );
    assert_eq!(
        fs::read_to_string(slot_dir.join("src/sub/mod.rs")).unwrap(),
        "pub fn beta() -> u32 { 2 }\n"
    );
}

#[cfg(unix)]
#[test]
fn lease_pauses_autosave_on_dropped_ref_and_exits_when_socket_removed() {
    let tmp = tempfile::tempdir().unwrap();
    let repo = tmp.path().join("repo");
    let skel = tmp.path().join("skel");
    let events_dir = tmp.path().join("events");
    fs::create_dir_all(&repo).unwrap();
    fs::create_dir_all(&skel).unwrap();
    fs::create_dir_all(&events_dir).unwrap();

    let vepo = vepo_bin();
    let git = |dir: &Path, args: &[&str]| {
        let out = Command::new("git")
            .args(args)
            .current_dir(dir)
            .output()
            .unwrap();
        assert!(
            out.status.success(),
            "git {args:?} failed: {}",
            String::from_utf8_lossy(&out.stderr)
        );
    };
    git(&repo, &["init", "-q", "-b", "main"]);
    git(&repo, &["config", "user.email", "test@vepo.dev"]);
    git(&repo, &["config", "user.name", "Test"]);
    fs::write(repo.join("a.txt"), "base\n").unwrap();
    git(&repo, &["add", "."]);
    git(&repo, &["commit", "-q", "-m", "init"]);

    let run_env = |args: &[&str]| {
        let out = Command::new(&vepo)
            .args(args)
            .current_dir(&repo)
            .env("VEPO_SKELETON_DIR", &skel)
            .env("VEPO_EVENTS_DIR", &events_dir)
            .env("VEPO_LEASE_AUTOSAVE_SECS", "1")
            .env("VEPO_LAZY_SLOT", "0")
            .output()
            .unwrap();
        assert!(
            out.status.success(),
            "vepo {args:?} failed: {}",
            String::from_utf8_lossy(&out.stderr)
        );
        String::from_utf8_lossy(&out.stdout).trim().to_string()
    };

    run_env(&["init"]);
    run_env(&["new", "orphan-delta"]);
    let slot_dir = PathBuf::from(run_env(&["slot", "create", "orphan-delta"]));

    // Read lease pid & sock_path from `.vepo/leases/*.json`.
    let lease_json_path = fs::read_dir(repo.join(".vepo/leases"))
        .unwrap()
        .flatten()
        .map(|e| e.path())
        .find(|p| p.extension().and_then(|s| s.to_str()) == Some("json"))
        .expect("expected lease metadata json");
    let lease_meta: serde_json::Value =
        serde_json::from_str(&fs::read_to_string(&lease_json_path).unwrap()).unwrap();
    let pid = lease_meta["pid"].as_u64().unwrap() as libc::pid_t;
    let sock_path = PathBuf::from(lease_meta["sock_path"].as_str().unwrap());

    // Delete the Delta ref out from under the running lease, then dirty a file in the Slot.
    // `vepo drop` closes an open Slot before deleting its ref, so use the other way a ref can
    // vanish under a live Slot: `vepo land --delete`.
    fs::write(slot_dir.join("a.txt"), "landed\n").unwrap();
    run_env(&["slot", "sync", "orphan-delta"]);
    run_env(&["land", "orphan-delta", "--delete"]);
    fs::write(slot_dir.join("a.txt"), "edited-after-drop\n").unwrap();

    // Wait across ~3.5 autosave intervals (1s each); autosave should record the missing-ref
    // failure at most once instead of spamming on every 1s tick.
    std::thread::sleep(Duration::from_millis(3500));
    let mut not_found_saves = 0usize;
    if let Ok(entries) = fs::read_dir(&events_dir) {
        for entry in entries.flatten() {
            if let Ok(raw) = fs::read_to_string(entry.path()) {
                for line in raw.lines() {
                    if line.contains("\"kind\":\"save\"")
                        && line.contains("\"outcome\":\"not_found\"")
                    {
                        not_found_saves += 1;
                    }
                }
            }
        }
    }
    assert!(
        not_found_saves <= 1,
        "expected at most 1 not_found save event after ref dropped, got {not_found_saves}"
    );

    // Removing the listener socket must cause the orphaned daemon to self-exit within ~3s.
    fs::remove_file(&sock_path).unwrap();
    let deadline = Instant::now() + Duration::from_secs(5);
    let mut exited = false;
    while Instant::now() < deadline {
        if unsafe { libc::kill(pid, 0) } != 0 {
            exited = true;
            break;
        }
        std::thread::sleep(Duration::from_millis(100));
    }
    if !exited {
        unsafe { libc::kill(pid, libc::SIGKILL) };
    }
    assert!(
        exited,
        "lease daemon (pid {pid}) did not self-exit after its socket was removed"
    );
}

#[cfg(all(debug_assertions, any(target_os = "macos", target_os = "linux")))]
fn exercise_sync_recovery(local_edit: bool) {
    let tmp = TempDir::new().unwrap();
    let pool = tmp.path().join("pool");
    let location = ("VEPO_SKELETON_DIR", pool.to_str().unwrap());
    let (repo, vepo, slot, _) =
        retarget_with_env(&tmp, &[("VEPO_TEST_CRASH_SYNC_AFTER", "1"), location]);
    let _guard = SlotGuard::new(repo.clone(), "w");
    run_ok(
        &repo,
        &vepo,
        &[
            "edit",
            "b",
            "c.txt",
            "--replace",
            "gamma base",
            "--with",
            "gamma-C",
        ],
    );
    run_ok(&repo, &vepo, &["fork", "b", "w", "--force"]);
    let interrupted = run_cmd(&repo, &vepo, &["slot", "sync", "w"], &[]);
    assert!(
        !interrupted.status.success(),
        "expected lease crash: {interrupted:?}"
    );
    let expected = [("b.txt", "beta-B\n"), ("c.txt", "gamma-C\n")];
    let completed: Vec<_> = expected
        .iter()
        .filter(|(path, value)| fs::read_to_string(slot.join(path)).unwrap() == *value)
        .collect();
    assert_eq!(completed.len(), 1, "expected a partially applied update");
    let touched = slot.join(completed[0].0);
    if local_edit {
        fs::write(&touched, "private work\n").unwrap();
    }
    let restart = run_cmd(
        &repo,
        &vepo,
        &["slot", "create", "w"],
        &[("VEPO_LEASE_AUTOSAVE_SECS", "0"), location],
    );
    if local_edit {
        if restart.status.success() {
            assert!(!run_cmd(&repo, &vepo, &["slot", "sync", "w"], &[])
                .status
                .success());
        }
        assert_eq!(fs::read_to_string(touched).unwrap(), "private work\n");
    } else {
        assert!(restart.status.success(), "{restart:?}");
        run_ok(&repo, &vepo, &["slot", "sync", "w"]);
        run_ok(&repo, &vepo, &["slot", "sync", "w"]);
        for (path, value) in expected {
            assert_eq!(fs::read_to_string(slot.join(path)).unwrap(), value);
            assert_eq!(run_ok(&repo, &vepo, &["read", "w", path]), value);
        }
    }
}
#[cfg(all(debug_assertions, any(target_os = "macos", target_os = "linux")))]
#[test]
fn slot_transition_replays_partial_sync() {
    exercise_sync_recovery(false);
}
#[cfg(all(debug_assertions, any(target_os = "macos", target_os = "linux")))]
#[test]
fn slot_transition_refuses_post_crash_edit() {
    exercise_sync_recovery(true);
}

#[test]
fn slot_transition_refuses_index_only_edit() {
    let tmp = TempDir::new().unwrap();
    let (repo, vepo, slot, _) = retarget_fixture(&tmp);
    let guard = SlotGuard::new(repo.clone(), "w");
    let git = Path::new("git");
    let staged = tmp.path().join("index-only");
    fs::write(&staged, "staged work\n").unwrap();
    let blob = run_ok(&slot, git, &["hash-object", "-w", staged.to_str().unwrap()]);
    run_ok(
        &slot,
        git,
        &[
            "update-index",
            "--add",
            "--cacheinfo",
            &format!("100644,{},b.txt", blob.trim()),
        ],
    );
    run_ok(&repo, &vepo, &["fork", "b", "w", "--force"]);
    let sync = run_cmd(&repo, &vepo, &["slot", "sync", "w"], &[]);
    assert!(!sync.status.success(), "{sync:?}");
    assert_eq!(
        fs::read_to_string(slot.join("b.txt")).unwrap(),
        "beta base\n"
    );
    assert_eq!(run_ok(&slot, git, &["show", ":b.txt"]), "staged work\n");
    guard.finish_fixture(true);
}

fn assert_staged_overlap_refused(staged: &str, incoming: &str) {
    let tmp = TempDir::new().unwrap();
    let pool = tmp.path().join("pool");
    let (repo, vepo, slot, _) =
        retarget_with_env(&tmp, &[("VEPO_SKELETON_DIR", pool.to_str().unwrap())]);
    let guard = SlotGuard::new(repo.clone(), "w");
    let git = Path::new("git");

    // Only the index knows about the staged path. A working tree scan alone
    // cannot detect that incoming would turn a file into a directory or vice versa.
    let oid = run_ok(&slot, git, &["rev-parse", "HEAD:c.txt"]);
    run_ok(
        &slot,
        git,
        &[
            "update-index",
            "--add",
            "--cacheinfo",
            &format!("100644,{},{staged}", oid.trim()),
        ],
    );
    run_ok(&repo, &vepo, &["edit", "b", incoming, "--file", "a.txt"]);
    run_ok(&repo, &vepo, &["fork", "b", "w", "--force"]);
    let sync = run_cmd(&repo, &vepo, &["slot", "sync", "w"], &[]);
    assert!(!sync.status.success(), "{staged} vs {incoming}: {sync:?}");
    assert_eq!(
        run_ok(&slot, git, &["show", &format!(":{staged}")]),
        "gamma base\n"
    );
    assert!(!slot.join("tree").try_exists().unwrap());
    // b.txt sorts first. Refusal must precede even this unrelated update.
    assert_eq!(
        fs::read_to_string(slot.join("b.txt")).unwrap(),
        "beta base\n"
    );
    guard.finish_fixture(true);
}

#[test]
fn slot_transition_refuses_staged_ancestor() {
    assert_staged_overlap_refused("tree", "tree/leaf.txt");
}

#[test]
fn slot_transition_refuses_staged_descendant() {
    assert_staged_overlap_refused("tree/leaf.txt", "tree");
}

#[cfg(all(debug_assertions, any(target_os = "macos", target_os = "linux")))]
#[test]
fn slot_transition_recovery_refuses_new_staged_ancestor() {
    let tmp = TempDir::new().unwrap();
    let pool = tmp.path().join("pool");
    let location = ("VEPO_SKELETON_DIR", pool.to_str().unwrap());
    let (repo, vepo, slot, _) =
        retarget_with_env(&tmp, &[("VEPO_TEST_CRASH_SYNC_AFTER", "1"), location]);
    let _guard = SlotGuard::new(repo.clone(), "w");
    run_ok(
        &repo,
        &vepo,
        &["edit", "b", "tree/leaf.txt", "--file", "a.txt"],
    );
    run_ok(&repo, &vepo, &["fork", "b", "w", "--force"]);
    assert!(!run_cmd(&repo, &vepo, &["slot", "sync", "w"], &[])
        .status
        .success());
    assert_eq!(fs::read_to_string(slot.join("b.txt")).unwrap(), "beta-B\n");
    assert!(!slot.join("tree").exists());

    let git = Path::new("git");
    let oid = run_ok(&slot, git, &["rev-parse", "HEAD:c.txt"]);
    run_ok(
        &slot,
        git,
        &[
            "update-index",
            "--add",
            "--cacheinfo",
            &format!("100644,{},tree", oid.trim()),
        ],
    );
    let restart = run_cmd(&repo, &vepo, &["slot", "create", "w"], &[location]);
    assert!(!restart.status.success(), "{restart:?}");
    assert!(!slot.join("tree").exists());
    assert_eq!(run_ok(&slot, git, &["show", ":tree"]), "gamma base\n");

    // Once the conflict is gone, the same journal must still be resumable.
    run_ok(&slot, git, &["update-index", "--force-remove", "tree"]);
    run_ok_env(&repo, &vepo, &["slot", "create", "w"], &[location]);
    run_ok(&repo, &vepo, &["slot", "sync", "w"]);
    assert_eq!(
        fs::read_to_string(slot.join("tree/leaf.txt")).unwrap(),
        "alpha base\n"
    );
}

#[cfg(all(debug_assertions, any(target_os = "macos", target_os = "linux")))]
#[test]
fn slot_transition_recovery_requires_pinned_ref_and_idle_git() {
    let tmp = TempDir::new().unwrap();
    let pool = tmp.path().join("pool");
    let location = ("VEPO_SKELETON_DIR", pool.to_str().unwrap());
    let (repo, vepo, slot, _) =
        retarget_with_env(&tmp, &[("VEPO_TEST_CRASH_SYNC_AFTER", "1"), location]);
    let _guard = SlotGuard::new(repo.clone(), "w");
    run_ok(
        &repo,
        &vepo,
        &[
            "edit",
            "b",
            "c.txt",
            "--replace",
            "gamma base",
            "--with",
            "gamma-C",
        ],
    );
    let point_to = |name: &str| run_ok(&repo, &vepo, &["fork", name, "w", "--force"]);
    point_to("b");
    assert!(!run_cmd(&repo, &vepo, &["slot", "sync", "w"], &[])
        .status
        .success());
    let assert_pending = || {
        assert_eq!(fs::read_to_string(slot.join("b.txt")).unwrap(), "beta-B\n");
        assert_eq!(
            fs::read_to_string(slot.join("c.txt")).unwrap(),
            "gamma base\n"
        );
        assert!(fs::read_dir(repo.join(".vepo/leases"))
            .unwrap()
            .flatten()
            .any(|entry| entry
                .path()
                .extension()
                .is_some_and(|ext| ext == "transition")));
    };
    assert_pending();
    for args in [
        &["run", "w", "--", "touch", "wrong-slot"][..],
        &["run", "--no-capture", "w", "--", "true"],
        &["drop", "w"],
    ] {
        let out = run_cmd(&repo, &vepo, args, &[location]);
        assert!(!out.status.success(), "{out:?}");
        assert!(
            String::from_utf8_lossy(&out.stderr).contains("transition"),
            "{out:?}"
        );
    }
    let store = vepo_core::VepoStore::open(&repo).unwrap();
    let pinned = store.resolve("w").unwrap().id;
    point_to("a");
    store.delete_ref("b").unwrap();
    store.gc_prune_unreferenced(false).unwrap();
    assert!(store.get_delta(&pinned).is_ok());
    let restart = || run_cmd(&repo, &vepo, &["slot", "create", "w"], &[location]);
    assert!(!restart().status.success());
    assert_pending();
    assert_eq!(run_ok(&repo, &vepo, &["read", "w", "b.txt"]), "beta base\n");

    store.delete_ref("w").unwrap();
    assert!(!restart().status.success());
    assert!(store.get_ref_id("w").unwrap().is_none());
    store.set_ref("w", &pinned).unwrap();
    let git_dir = run_ok(
        &slot,
        Path::new("git"),
        &["rev-parse", "--absolute-git-dir"],
    );
    let lock = Path::new(git_dir.trim()).join("index.lock");
    fs::write(&lock, b"busy").unwrap();
    assert!(!restart().status.success());
    assert_pending();
    assert_eq!(fs::read(&lock).unwrap(), b"busy");
    fs::remove_file(lock).unwrap();
    let reopened = restart();
    assert!(reopened.status.success(), "{reopened:?}");
    run_ok(&repo, &vepo, &["slot", "sync", "w"]);
    assert_eq!(fs::read_to_string(slot.join("c.txt")).unwrap(), "gamma-C\n");
}

#[test]
fn slot_transition_refuses_local_parent_before_publishing_checkpoint() {
    let tmp = TempDir::new().unwrap();
    let (repo, vepo, slot, _) = retarget_fixture(&tmp);
    let guard = SlotGuard::new(repo.clone(), "w");
    run_ok(&repo, &vepo, &["edit", "b", "tree/leaf", "--file", "a.txt"]);
    fs::write(slot.join("tree"), b"mine").unwrap();
    run_ok(&repo, &vepo, &["fork", "b", "w", "--force"]);
    let store = vepo_core::VepoStore::open(&repo).unwrap();
    let before = store.resolve("w").unwrap().id;
    assert!(!run_cmd(&repo, &vepo, &["slot", "sync", "w"], &[])
        .status
        .success());
    assert_eq!(store.resolve("w").unwrap().id, before);
    assert_eq!(fs::read(slot.join("tree")).unwrap(), b"mine");
    guard.finish_fixture(false);
}

#[cfg(all(debug_assertions, any(target_os = "macos", target_os = "linux")))]
#[test]
fn slot_transition_recovers_ignored_local_work_before_reuse() {
    let tmp = TempDir::new().unwrap();
    let pool = tmp.path().join("pool");
    let location = ("VEPO_SKELETON_DIR", pool.to_str().unwrap());
    let (repo, vepo, slot, _) =
        retarget_with_env(&tmp, &[("VEPO_TEST_CRASH_SYNC_AFTER", "1"), location]);
    let mut guard = SlotGuard::new(repo.clone(), "w");
    fs::create_dir_all(slot.join("config")).unwrap();
    fs::write(slot.join("config/local.env"), b"private").unwrap();
    run_ok(&repo, &vepo, &["fork", "b", "w", "--force"]);
    assert!(!run_cmd(&repo, &vepo, &["slot", "sync", "w"], &[])
        .status
        .success());
    run_ok_env(&repo, &vepo, &["slot", "create", "w"], &[location]);
    run_ok_env(&repo, &vepo, &["slot", "remove", "w"], &[location]);
    guard.disarm();
    assert!(!slot.join("config/local.env").exists());
    assert!(fs::read_dir(&pool).unwrap().flatten().any(|e| e
        .file_name()
        .to_string_lossy()
        .starts_with(".recovery-")
        && fs::read(e.path().join("config/local.env")).is_ok_and(|bytes| bytes == b"private")));
}

#[cfg(unix)]
#[test]
fn slot_transition_restores_base_symlink_without_phantom_checkpoint() {
    let tmp = TempDir::new().unwrap();
    let repo = tmp.path().join("repo");
    fs::create_dir_all(&repo).unwrap();
    std::os::unix::fs::symlink("missing", repo.join("link")).unwrap();
    init_git_repo(&repo);
    let vepo = vepo_bin();
    run_ok(&repo, &vepo, &["init"]);
    run_ok(&repo, &vepo, &["new", "original"]);
    run_ok(&repo, &vepo, &["fork", "original", "w"]);
    let slot = PathBuf::from(
        run_ok_env(
            &repo,
            &vepo,
            &["slot", "create", "w"],
            &[("VEPO_LEASE_AUTOSAVE_SECS", "0")],
        )
        .trim(),
    );
    let _guard = SlotGuard::new(repo.clone(), "w");
    fs::remove_file(slot.join("link")).unwrap();
    run_ok(&repo, &vepo, &["slot", "sync", "w"]);
    run_ok(&repo, &vepo, &["fork", "original", "w", "--force"]);
    for _ in 0..3 {
        run_ok(&repo, &vepo, &["slot", "sync", "w"]);
    }
    assert_eq!(
        fs::read_link(slot.join("link")).unwrap(),
        Path::new("missing")
    );
    let store = vepo_core::VepoStore::open(&repo).unwrap();
    assert!(store.resolve("w").unwrap().ops.is_empty());
    run_ok(&repo, &vepo, &["mv", "original", "link", "renamed"]);
    run_ok(
        &repo,
        &vepo,
        &["export", "original", "--branch", "renamed-link"],
    );
    let entry = run_ok(
        &repo,
        Path::new("git"),
        &["ls-tree", "renamed-link", "renamed"],
    );
    assert!(entry.starts_with("120000 "), "{entry}");
    assert_eq!(
        run_ok(&repo, Path::new("git"), &["show", "renamed-link:renamed"]),
        "missing"
    );
}
