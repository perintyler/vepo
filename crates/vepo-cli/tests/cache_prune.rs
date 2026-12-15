//! `vepo gc` cache pruning and Slot-pool safety, with a throwaway HOME.
#![cfg(unix)]

use std::fs;
use std::path::{Path, PathBuf};
use std::process::Command;
use std::time::{Duration, SystemTime};
use tempfile::TempDir;

fn vepo(home: &Path, cwd: &Path, args: &[&str]) -> (bool, String) {
    let out = Command::new(env!("CARGO_BIN_EXE_vepo"))
        .current_dir(cwd)
        .args(args)
        .env("HOME", home)
        .env_remove("VEPO_SKELETON_DIR")
        .env_remove("CARGO_TARGET_DIR")
        .env_remove("VEPO_CACHE_MAX_GB")
        .env_remove("VEPO_CACHE_MAX_AGE_DAYS")
        .env_remove("VEPO_CACHE_AUTO_PRUNE")
        .output()
        .expect("spawn vepo");
    (
        out.status.success(),
        format!(
            "{}{}",
            String::from_utf8_lossy(&out.stdout),
            String::from_utf8_lossy(&out.stderr)
        ),
    )
}

fn git(cwd: &Path, args: &[&str]) {
    let st = Command::new("git")
        .current_dir(cwd)
        .args(args)
        .env("GIT_CONFIG_GLOBAL", "/dev/null")
        .status()
        .unwrap();
    assert!(st.success());
}

struct Env {
    _td: TempDir,
    home: PathBuf,
    repo: PathBuf,
}

fn env() -> Env {
    let td = TempDir::new().unwrap();
    let home = td.path().join("home");
    let repo = td.path().join("repo");
    fs::create_dir_all(&home).unwrap();
    fs::create_dir_all(&repo).unwrap();
    git(&repo, &["init", "-q", "-b", "main"]);
    git(&repo, &["config", "user.email", "t@t"]);
    git(&repo, &["config", "user.name", "t"]);
    fs::write(repo.join("a.txt"), "a\n").unwrap();
    git(&repo, &["add", "."]);
    git(&repo, &["commit", "-q", "-m", "init"]);
    let (ok, o) = vepo(&home, &repo, &["init"]);
    assert!(ok, "{o}");
    Env {
        home,
        repo,
        _td: td,
    }
}

fn old_cache_entry(home: &Path, sub: &str, repo_hash: &str, name: &str, days: u64) -> PathBuf {
    let dir = home
        .join(".cache/vepo")
        .join(sub)
        .join(repo_hash)
        .join(name);
    fs::create_dir_all(dir.join("debug")).unwrap();
    fs::write(dir.join("debug/blob"), vec![1u8; 8192]).unwrap();
    let stamp = dir.parent().unwrap().join(format!(".{name}.last-used"));
    let t = SystemTime::now() - Duration::from_secs(days * 86400);
    fs::File::create(stamp).unwrap().set_modified(t).unwrap();
    // `last used` is the newer of the stamp and the entry's own mtimes.
    for p in [dir.join("debug/blob"), dir.join("debug"), dir.clone()] {
        fs::File::open(p).unwrap().set_modified(t).unwrap();
    }
    dir
}

#[test]
fn gc_prunes_old_cache_entries_by_policy_and_respects_dry_run() {
    let e = env();
    let old = old_cache_entry(&e.home, "cargo-target", "deadbeef", "slot-0", 30);
    let fresh = old_cache_entry(&e.home, "cargo-target", "deadbeef", "slot-1", 0);
    let two_days = old_cache_entry(&e.home, "cargo-target", "deadbeef", "slot-2", 2);
    let old_dep = old_cache_entry(&e.home, "dep-envs", "0123456789abcdef", "key", 30);

    let (ok, out) = vepo(&e.home, &e.repo, &["gc", "--all", "--dry-run"]);
    assert!(ok, "{out}");
    assert!(old.exists() && old_dep.exists(), "dry-run must not delete");
    assert!(out.contains("would remove cache entry"), "{out}");

    let (ok, out) = vepo(&e.home, &e.repo, &["gc", "--all", "--json"]);
    assert!(ok, "{out}");
    let v: serde_json::Value = serde_json::from_str(&out).unwrap();
    assert_eq!(v["cache"]["removed_entries"].as_array().unwrap().len(), 2);
    assert!(!old.exists() && !old_dep.exists());
    assert!(fresh.exists(), "recently used entry stays under the policy");
    assert!(two_days.exists());

    let (ok, out) = vepo(&e.home, &e.repo, &["gc", "--all-caches"]);
    assert!(ok, "{out}");
    assert!(!two_days.exists(), "--all-caches wipes idle entries");
    assert!(
        fresh.exists(),
        "a fresh entry of an unresolvable repo may belong to an unseen lease"
    );
}

#[test]
fn gc_never_deletes_unknown_dirs_in_slot_pool_or_cache_roots() {
    let e = env();
    let canon = fs::canonicalize(&e.repo).unwrap();
    // A pool shaped like vepo's own, plus things vepo did not create.
    let pool = e.home.join(".vepo").join("repo");
    fs::create_dir_all(pool.join("slot-0")).unwrap();
    fs::create_dir_all(pool.join("0123456789ab")).unwrap(); // legacy dir, vepo-owned
    fs::write(
        pool.join(".vepo-repo-root"),
        canon.to_string_lossy().as_bytes(),
    )
    .unwrap();
    let unknown = [
        pool.join("agent-recovery"),
        e.home.join(".vepo").join("agent-recovery"),
        e.home.join(".vepo").join(".recovery-abc123"),
        e.home.join(".cache/vepo/agent-recovery"),
        e.home.join(".cache/vepo/cargo-target/agent-recovery"),
        e.home.join(".cache/vepo/dep-envs/agent-recovery"),
    ];
    for d in &unknown {
        fs::create_dir_all(d).unwrap();
        fs::write(d.join("notes.txt"), "keep me").unwrap();
    }
    // An orphaned pool (source repo gone) that also holds an agent folder.
    let orphan = e.home.join(".vepo").join("gone");
    fs::create_dir_all(orphan.join("slot-0")).unwrap();
    fs::write(orphan.join(".vepo-repo-root"), "/nonexistent/path/gone").unwrap();
    fs::create_dir_all(orphan.join("agent-recovery")).unwrap();
    fs::write(orphan.join("agent-recovery/notes.txt"), "keep me").unwrap();

    for args in [
        vec!["gc"],
        vec!["gc", "--dry-run"],
        vec!["gc", "--all", "--dry-run"],
        vec!["gc", "--all"],
        vec!["gc", "--all", "--all-caches"],
        vec!["gc", "--all", "--prune-landed"],
    ] {
        let (ok, out) = vepo(&e.home, &e.repo, &args);
        assert!(ok, "{args:?}: {out}");
        for d in &unknown {
            assert!(
                d.join("notes.txt").is_file(),
                "{args:?} deleted {}",
                d.display()
            );
        }
        assert!(
            orphan.join("agent-recovery/notes.txt").is_file(),
            "{args:?}"
        );
    }
    assert!(
        !orphan.join("slot-0").exists(),
        "vepo-owned parts of an orphaned pool are still reclaimed"
    );
}

#[test]
fn auto_prune_runs_once_per_day_and_can_be_disabled() {
    let e = env();
    let first = old_cache_entry(&e.home, "cargo-target", "deadbeef", "slot-0", 30);
    let run = |extra_env: &[(&str, &str)]| {
        let mut c = Command::new(env!("CARGO_BIN_EXE_vepo"));
        c.current_dir(&e.repo)
            .args(["cache-prune", "--auto"])
            .env("HOME", &e.home)
            .env_remove("VEPO_SKELETON_DIR")
            .env_remove("VEPO_CACHE_AUTO_PRUNE");
        for (k, v) in extra_env {
            c.env(k, v);
        }
        assert!(c.status().unwrap().success());
    };
    run(&[("VEPO_CACHE_AUTO_PRUNE", "0")]);
    assert!(first.exists(), "disabled auto prune must not delete");
    run(&[]);
    assert!(!first.exists());
    let second = old_cache_entry(&e.home, "cargo-target", "deadbeef", "slot-1", 30);
    run(&[]);
    assert!(second.exists(), "second run within 24h is a no-op");
}

#[test]
fn gc_all_reports_when_another_prune_holds_the_lock() {
    use std::os::unix::io::AsRawFd;
    let e = env();
    let root = e.home.join(".cache/vepo");
    fs::create_dir_all(&root).unwrap();
    let lock = fs::File::create(root.join(".prune.lock")).unwrap();
    assert_eq!(unsafe { libc::flock(lock.as_raw_fd(), libc::LOCK_EX) }, 0);
    let old = old_cache_entry(&e.home, "cargo-target", "deadbeef", "slot-0", 30);
    let (ok, out) = vepo(&e.home, &e.repo, &["gc", "--all"]);
    assert!(ok, "{out}");
    assert!(out.contains("cache prune skipped"), "{out}");
    assert!(old.exists());
}

#[test]
fn dep_envs_are_pruned_under_vepo_dep_cache_dir() {
    let e = env();
    let custom = e.home.join("custom-deps");
    let dir = custom.join("0123456789abcdef/key");
    fs::create_dir_all(dir.join("node_modules")).unwrap();
    fs::write(dir.join("node_modules/x"), vec![1u8; 4096]).unwrap();
    let t = SystemTime::now() - Duration::from_secs(30 * 86400);
    for p in [
        dir.join("node_modules/x"),
        dir.join("node_modules"),
        dir.clone(),
    ] {
        fs::File::open(p).unwrap().set_modified(t).unwrap();
    }
    fs::File::create(custom.join("0123456789abcdef/.key.last-used"))
        .unwrap()
        .set_modified(t)
        .unwrap();
    let skel = e.home.join("elsewhere/skeletons");
    fs::create_dir_all(&skel).unwrap();
    let out = Command::new(env!("CARGO_BIN_EXE_vepo"))
        .current_dir(&e.repo)
        .args(["gc", "--all"])
        .env("HOME", &e.home)
        .env("VEPO_DEP_CACHE_DIR", &custom)
        .env("VEPO_SKELETON_DIR", &skel)
        .env_remove("CARGO_TARGET_DIR")
        .output()
        .unwrap();
    assert!(out.status.success());
    assert!(!dir.exists(), "dep-env under VEPO_DEP_CACHE_DIR is pruned");
}

#[cfg(target_os = "macos")]
#[test]
fn macos_slot_pool_lives_under_noindex_and_preserves_busy_legacy_pool() {
    use std::os::unix::io::AsRawFd;

    let e = env();
    let (ok, out) = vepo(&e.home, &e.repo, &["new", "d1"]);
    assert!(ok, "vepo new failed: {out}");

    // 1. Fresh Slot on macOS must live under a `.noindex` directory (`~/.vepo/slots.noindex`)
    // so Spotlight skips it without sudo.
    let (ok, out) = vepo(&e.home, &e.repo, &["slot", "create", "d1"]);
    assert!(ok, "vepo slot create failed: {out}");
    let slot_path = PathBuf::from(out.lines().last().unwrap().trim());
    assert!(
        slot_path.is_dir(),
        "reported slot path does not exist: {}",
        slot_path.display()
    );
    assert!(
        slot_path
            .ancestors()
            .any(|a| a.file_name().and_then(|n| n.to_str()) == Some("slots.noindex")),
        "macOS slot path must live under slots.noindex to prevent Spotlight indexing, got: {}",
        slot_path.display()
    );
    // Tools running inside the Slot (e.g. `git status`, `vepo status`) must work normally.
    let st = Command::new("git")
        .args(["status", "--porcelain"])
        .current_dir(&slot_path)
        .output()
        .unwrap();
    assert!(st.status.success());
    let (ok, st_out) = vepo(&e.home, &slot_path, &["status"]);
    assert!(ok, "vepo status inside .noindex slot failed: {st_out}");

    let (ok, rm_out) = vepo(&e.home, &e.repo, &["slot", "remove", "d1"]);
    assert!(ok, "vepo slot remove failed: {rm_out}");

    // 2. If a legacy `~/.vepo/<repo>` pool has an active lease lock, vepo must fall back to it
    // rather than moving a running pool out from under an active lease.
    let legacy_pool = e.home.join(".vepo").join("repo");
    fs::create_dir_all(legacy_pool.join("slot-0")).unwrap();
    let canon_repo = fs::canonicalize(&e.repo).unwrap();
    fs::write(
        legacy_pool.join(".vepo-repo-root"),
        canon_repo.to_string_lossy().as_bytes(),
    )
    .unwrap();
    let lock_file = fs::OpenOptions::new()
        .create(true)
        .read(true)
        .write(true)
        .truncate(false)
        .open(legacy_pool.join("slot-0.lock"))
        .unwrap();
    let rc = unsafe { libc::flock(lock_file.as_raw_fd(), libc::LOCK_EX | libc::LOCK_NB) };
    assert_eq!(rc, 0, "failed to acquire test flock on legacy slot-0.lock");

    let (ok, out2) = vepo(&e.home, &e.repo, &["new", "d2"]);
    assert!(ok, "vepo new d2 failed: {out2}");
    let (ok, out2) = vepo(&e.home, &e.repo, &["slot", "create", "d2"]);
    assert!(ok, "vepo slot create d2 failed: {out2}");
    let slot2_path = PathBuf::from(out2.lines().last().unwrap().trim());
    assert!(
        slot2_path.starts_with(&legacy_pool)
            || fs::canonicalize(&slot2_path)
                .unwrap_or_else(|_| slot2_path.clone())
                .starts_with(fs::canonicalize(&legacy_pool).unwrap_or(legacy_pool.clone())),
        "expected fallback to busy legacy pool {}, got: {}",
        legacy_pool.display(),
        slot2_path.display()
    );

    let (ok, rm2_out) = vepo(&e.home, &e.repo, &["slot", "remove", "d2"]);
    assert!(ok, "vepo slot remove d2 failed: {rm2_out}");
    drop(lock_file);
}
