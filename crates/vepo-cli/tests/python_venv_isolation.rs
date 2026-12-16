//! Regression tests for per-Slot Python virtual environment (`.venv`) isolation.
//!
//! Verifies that:
//! 1. `slot/.venv` is an isolated copy-on-write directory (never a symlink to
//!    `repo_root/.venv`), so writes/installs inside a Slot never mutate the host
//!    repo's `.venv`, while external and broken symlinks inside `.venv` are
//!    preserved safely.
//! 2. Editable `.pth` files, `direct_url.json`, and `bin/*` console script
//!    shebangs pointing to `repo_root` are rewritten to the Slot so
//!    `slot/.venv/bin/python -c "import mypkg"` imports the Slot's edited code
//!    even with `PYTHONPATH` unset.
//! 3. Host-activated `VIRTUAL_ENV` and `PATH` entries pointing to
//!    `repo_root/.venv` are redirected to the Slot's `.venv`.
//! 4. Concurrent sibling Slots each get independently rewritten `.venv` paths.
#![cfg(unix)]

use serde_json::Value;
use std::fs;
use std::os::unix::fs::PermissionsExt;
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};
use tempfile::TempDir;

struct Fixture {
    _tmp: TempDir,
    repo: PathBuf,
    home: PathBuf,
    skeleton_dir: PathBuf,
    index_dir: PathBuf,
    site_packages_rel: PathBuf,
    leased: Vec<String>,
}

impl Fixture {
    fn new() -> Self {
        let tmp = TempDir::new().unwrap();
        let root = tmp.path().canonicalize().unwrap();
        let repo = root.join("repo");
        let home = root.join("home");
        let skeleton_dir = root.join("skeletons");
        let index_dir = root.join("index");

        for dir in [&repo, &home, &skeleton_dir, &index_dir] {
            fs::create_dir_all(dir).unwrap();
        }

        // Put `mypkg` in `packages/` (outside `src/` and repo root) so `PYTHONPATH`
        // cannot mask an unrewritten `.pth` file.
        fs::create_dir_all(repo.join("packages/mypkg")).unwrap();
        fs::write(
            repo.join("packages/mypkg/__init__.py"),
            "VALUE = \"host\"\n",
        )
        .unwrap();
        fs::write(repo.join("README.md"), "# venv isolation test\n").unwrap();

        for args in [
            &["init", "-q", "-b", "main"][..],
            &["config", "user.email", "venv-test@vepo.test"],
            &["config", "user.name", "vepo"],
            &["add", "."],
            &["commit", "-q", "-m", "init"],
        ] {
            let out = Command::new("git")
                .args(args)
                .current_dir(&repo)
                .output()
                .unwrap();
            assert!(out.status.success(), "git {args:?} failed");
        }

        // Create a real Python venv (fast, offline, deterministic with --without-pip).
        let venv_dir = repo.join(".venv");
        let out = Command::new("python3")
            .args(["-m", "venv", "--without-pip"])
            .arg(&venv_dir)
            .output()
            .expect("python3 -m venv --without-pip must succeed");
        assert!(
            out.status.success(),
            "python3 -m venv failed:\nstdout: {}\nstderr: {}",
            String::from_utf8_lossy(&out.stdout),
            String::from_utf8_lossy(&out.stderr)
        );

        let site_packages_abs = find_site_packages(&venv_dir);
        let site_packages_rel = site_packages_abs.strip_prefix(&repo).unwrap().to_path_buf();

        // Seed host `.venv` with:
        // - a regular package file in site-packages
        // - an editable `.pth` pointing to `repo/packages`
        // - a `direct_url.json` pointing to `file://<repo>`
        // - a console script in `.venv/bin/mypkg-cli` with shebang pointing to `repo/.venv/bin/python`
        // - a broken symlink in `.venv/bin/broken-link`
        fs::write(
            site_packages_abs.join("host_pkg.py"),
            "VERSION = \"host-1\"\n",
        )
        .unwrap();
        fs::write(
            site_packages_abs.join("mypkg.pth"),
            format!("{}\n", repo.join("packages").display()),
        )
        .unwrap();
        let dist_info = site_packages_abs.join("mypkg-0.1.0.dist-info");
        fs::create_dir_all(&dist_info).unwrap();
        fs::write(
            dist_info.join("direct_url.json"),
            format!(
                "{{\"dir_info\": {{\"editable\": true}}, \"url\": \"file://{}\"}}\n",
                repo.display()
            ),
        )
        .unwrap();

        let cli_script = venv_dir.join("bin/mypkg-cli");
        fs::write(
            &cli_script,
            format!(
                "#!{}\nimport mypkg\nprint(mypkg.VALUE + \"|\" + mypkg.__file__)\n",
                venv_dir.join("bin/python").display()
            ),
        )
        .unwrap();
        fs::set_permissions(&cli_script, fs::Permissions::from_mode(0o755)).unwrap();

        std::os::unix::fs::symlink(
            "/nonexistent/vepo-broken-py",
            venv_dir.join("bin/broken-link"),
        )
        .unwrap();

        let fixture = Self {
            _tmp: tmp,
            repo,
            home,
            skeleton_dir,
            index_dir,
            site_packages_rel,
            leased: Vec::new(),
        };
        fixture.vepo_ok(&["init"]);
        fixture
    }

    fn command(&self, args: &[&str]) -> Command {
        let mut cmd = Command::new(env!("CARGO_BIN_EXE_vepo"));
        cmd.args(args)
            .current_dir(&self.repo)
            .env("HOME", &self.home)
            .env("VEPO_DATA_DIR", self.home.join("vepo-data"))
            .env("VEPO_SKELETON_DIR", &self.skeleton_dir)
            .env("VEPO_INDEX_DIR", &self.index_dir);
        for name in [
            "VEPO_BASE",
            "VEPO_TASK",
            "VEPO_DELTA",
            "VEPO_SLOT",
            "VEPO_SLOT_DIR",
            "VEPO_LEASE_SOCK",
            "VIRTUAL_ENV",
            "PYTHONPATH",
        ] {
            cmd.env_remove(name);
        }
        cmd
    }

    fn vepo(&self, args: &[&str]) -> (i32, String, String) {
        let out = self
            .command(args)
            .stdin(Stdio::null())
            .output()
            .unwrap_or_else(|e| panic!("vepo {args:?} failed to spawn: {e}"));
        (
            out.status.code().unwrap_or(-1),
            String::from_utf8_lossy(&out.stdout).to_string(),
            String::from_utf8_lossy(&out.stderr).to_string(),
        )
    }

    fn vepo_ok(&self, args: &[&str]) -> String {
        let (rc, out, err) = self.vepo(args);
        assert_eq!(
            rc, 0,
            "vepo {args:?} failed\nstdout:\n{out}\nstderr:\n{err}"
        );
        out
    }

    fn lease_start(&mut self, delta: &str) -> PathBuf {
        self.vepo_ok(&["new", delta]);
        self.vepo_ok(&["lease", "start", delta]);
        self.leased.push(delta.to_string());
        let status: Value = serde_json::from_str(&self.vepo_ok(&["status", "--json"])).unwrap();
        let slot = status["active_slots"]
            .as_array()
            .unwrap()
            .iter()
            .find(|s| s["delta"] == delta)
            .unwrap_or_else(|| panic!("no active slot for `{delta}`: {status}"));
        PathBuf::from(slot["path"].as_str().unwrap())
    }
}

impl Drop for Fixture {
    fn drop(&mut self) {
        for delta in std::mem::take(&mut self.leased) {
            let _ = self.vepo(&["lease", "end", &delta]);
        }
    }
}

fn find_site_packages(venv_dir: &Path) -> PathBuf {
    for lib_name in ["lib", "lib64"] {
        let lib_dir = venv_dir.join(lib_name);
        if let Ok(rd) = fs::read_dir(&lib_dir) {
            for entry in rd.flatten() {
                let candidate = entry.path().join("site-packages");
                if candidate.is_dir() {
                    return candidate;
                }
            }
        }
    }
    panic!("site-packages not found under {}", venv_dir.display());
}

#[test]
fn slot_venv_writes_never_mutate_host_venv() {
    let mut fx = Fixture::new();
    let slot_dir = fx.lease_start("venv-write-isolation");

    let slot_venv = slot_dir.join(".venv");
    let slot_venv_meta = fs::symlink_metadata(&slot_venv).expect("slot .venv must exist");
    assert!(
        slot_venv_meta.file_type().is_dir(),
        "slot .venv must be a real directory, not a symlink"
    );
    assert!(
        !slot_venv_meta.file_type().is_symlink(),
        "slot .venv must not be a symlink to host"
    );

    // External python3 symlink must be preserved as a symlink (not dereferenced/copied).
    let slot_py3 = slot_venv.join("bin/python3");
    if fs::symlink_metadata(fx.repo.join(".venv/bin/python3"))
        .unwrap()
        .file_type()
        .is_symlink()
    {
        assert!(
            fs::symlink_metadata(&slot_py3)
                .unwrap()
                .file_type()
                .is_symlink(),
            "external python3 symlink should remain a symlink"
        );
    }

    // Broken symlink inside host `.venv` must be preserved without error.
    let slot_broken = slot_venv.join("bin/broken-link");
    assert!(
        fs::symlink_metadata(&slot_broken)
            .unwrap()
            .file_type()
            .is_symlink(),
        "broken symlink should be preserved as a symlink"
    );
    assert_eq!(
        fs::read_link(&slot_broken).unwrap(),
        PathBuf::from("/nonexistent/vepo-broken-py")
    );

    // Mutate and add files inside the Slot's `.venv/site-packages`.
    let slot_sp = slot_dir.join(&fx.site_packages_rel);
    fs::write(slot_sp.join("host_pkg.py"), "VERSION = \"slot-mutated\"\n").unwrap();
    fs::write(slot_sp.join("slot_only_pkg.py"), "INSTALLED = True\n").unwrap();

    // Host `.venv` must remain completely untouched.
    let host_sp = fx.repo.join(&fx.site_packages_rel);
    assert_eq!(
        fs::read_to_string(host_sp.join("host_pkg.py")).unwrap(),
        "VERSION = \"host-1\"\n",
        "mutating a file in Slot .venv must NEVER mutate host .venv"
    );
    assert!(
        !host_sp.join("slot_only_pkg.py").exists(),
        "creating a file in Slot .venv must NEVER appear in host .venv"
    );
}

#[test]
fn editable_pth_and_console_script_import_slot_code_not_host() {
    let fx = Fixture::new();

    // Edit `packages/mypkg/__init__.py` inside a Delta.
    fx.vepo_ok(&["new", "edit-pkg"]);
    fx.vepo_ok(&[
        "run",
        "edit-pkg",
        "--",
        "sh",
        "-c",
        "printf 'VALUE = \"slot-edited\"\\n' > packages/mypkg/__init__.py",
    ]);

    let host_repo = fx.repo.display().to_string();

    // 1. Run `.venv/bin/python` with `PYTHONPATH` unset so ONLY `.pth` controls resolution.
    let out = fx.vepo_ok(&[
        "run",
        "edit-pkg",
        "--",
        "sh",
        "-c",
        "unset PYTHONPATH; .venv/bin/python -c 'import os, mypkg; print(os.getcwd() + \"|\" + mypkg.VALUE + \"|\" + mypkg.__file__)'",
    ]);
    let line = out.lines().last().unwrap_or("").trim();
    let parts: Vec<&str> = line.split('|').collect();
    assert_eq!(parts.len(), 3, "unexpected output: {out:?}");
    let (slot_cwd, val, file_path) = (parts[0], parts[1], parts[2]);
    assert_eq!(
        val, "slot-edited",
        "slot/.venv/bin/python must import Slot's edited package, not host's"
    );
    assert!(
        file_path.starts_with(slot_cwd),
        "imported mypkg.__file__ ({file_path}) must point into Slot cwd ({slot_cwd})"
    );
    if slot_cwd != host_repo {
        assert!(
            !file_path.starts_with(&host_repo),
            "imported mypkg.__file__ ({file_path}) must NOT point into host repo ({host_repo})"
        );
    }

    // 2. Run console script `.venv/bin/mypkg-cli` whose host shebang pointed to `repo/.venv/bin/python`.
    let cli_out = fx.vepo_ok(&[
        "run",
        "edit-pkg",
        "--",
        "sh",
        "-c",
        "unset PYTHONPATH; .venv/bin/mypkg-cli",
    ]);
    let cli_line = cli_out.lines().last().unwrap_or("").trim();
    let (cli_val, cli_file) = cli_line
        .split_once('|')
        .unwrap_or_else(|| panic!("unexpected cli output: {cli_out:?}"));
    assert_eq!(
        cli_val, "slot-edited",
        "slot/.venv/bin/mypkg-cli shebang must invoke Slot's python and import Slot's code"
    );
    assert!(
        cli_file.starts_with(slot_cwd),
        "cli imported mypkg.__file__ ({cli_file}) must point into Slot cwd ({slot_cwd})"
    );
    if slot_cwd != host_repo {
        assert!(
            !cli_file.starts_with(&host_repo),
            "cli imported mypkg.__file__ ({cli_file}) must NOT point into host repo ({host_repo})"
        );
    }

    // 3. Verify `direct_url.json` inside the Slot points to the Slot, while host files are untouched.
    let sp_rel = fx.site_packages_rel.display().to_string();
    let direct_url = fx.vepo_ok(&[
        "run",
        "edit-pkg",
        "--",
        "cat",
        &format!("{sp_rel}/mypkg-0.1.0.dist-info/direct_url.json"),
    ]);
    assert!(
        direct_url.contains(slot_cwd),
        "slot direct_url.json must point to Slot cwd ({slot_cwd}): {direct_url}"
    );
    if slot_cwd != host_repo {
        assert!(
            !direct_url.contains(&host_repo),
            "slot direct_url.json must not point to host repo: {direct_url}"
        );
    }

    let host_pth =
        fs::read_to_string(fx.repo.join(&fx.site_packages_rel).join("mypkg.pth")).unwrap();
    assert!(
        host_pth.contains(&host_repo),
        "host mypkg.pth must remain untouched"
    );
}

#[test]
fn host_activated_virtual_env_and_path_are_redirected_to_slot() {
    let fx = Fixture::new();

    fx.vepo_ok(&["new", "env-redirect"]);
    fx.vepo_ok(&[
        "run",
        "env-redirect",
        "--",
        "sh",
        "-c",
        "printf 'VALUE = \"from-slot\"\\n' > packages/mypkg/__init__.py",
    ]);

    let host_venv = fx.repo.join(".venv");
    let host_venv_bin = host_venv.join("bin");
    let inherited_path = std::env::var("PATH").unwrap_or_default();
    let activated_path = format!("{}:{}", host_venv_bin.display(), inherited_path);

    let out = fx
        .command(&[
            "run",
            "env-redirect",
            "--",
            "sh",
            "-c",
            "unset PYTHONPATH; python -c 'import os, sys, mypkg; print(os.getcwd() + \"|\" + os.environ.get(\"VIRTUAL_ENV\", \"\") + \"|\" + sys.prefix + \"|\" + mypkg.VALUE)'",
        ])
        .env("VIRTUAL_ENV", &host_venv)
        .env("PATH", &activated_path)
        .stdin(Stdio::null())
        .output()
        .unwrap();

    let stdout = String::from_utf8_lossy(&out.stdout);
    let stderr = String::from_utf8_lossy(&out.stderr);
    assert!(
        out.status.success(),
        "vepo run failed:\nstdout:\n{stdout}\nstderr:\n{stderr}"
    );
    let line = stdout.lines().last().unwrap_or("").trim();
    let parts: Vec<&str> = line.split('|').collect();
    assert_eq!(parts.len(), 4, "unexpected output: {stdout:?}");
    let (slot_cwd, venv_env, sys_prefix, val) = (parts[0], parts[1], parts[2], parts[3]);
    let expected_slot_venv = format!("{slot_cwd}/.venv");
    assert_eq!(
        venv_env, expected_slot_venv,
        "VIRTUAL_ENV must point to the Slot's .venv"
    );
    assert_eq!(
        sys_prefix, expected_slot_venv,
        "sys.prefix must point to the Slot's .venv"
    );
    if slot_cwd != fx.repo.display().to_string() {
        assert_ne!(
            venv_env,
            host_venv.display().to_string(),
            "VIRTUAL_ENV must be redirected away from host .venv"
        );
        assert_ne!(
            sys_prefix,
            host_venv.display().to_string(),
            "sys.prefix must be redirected away from host .venv"
        );
    }
    assert_eq!(val, "from-slot");
}

#[test]
fn sibling_slots_have_independent_rewritten_venvs() {
    let mut fx = Fixture::new();
    let slot_a = fx.lease_start("slot-a");
    let slot_b = fx.lease_start("slot-b");
    assert_ne!(slot_a, slot_b);

    fs::write(
        slot_a.join("packages/mypkg/__init__.py"),
        "VALUE = \"alpha\"\n",
    )
    .unwrap();
    fs::write(
        slot_b.join("packages/mypkg/__init__.py"),
        "VALUE = \"beta\"\n",
    )
    .unwrap();

    for (slot_dir, expected) in [(&slot_a, "alpha"), (&slot_b, "beta")] {
        let out = Command::new(slot_dir.join(".venv/bin/python"))
            .args(["-c", "import mypkg; print(mypkg.VALUE)"])
            .env_remove("PYTHONPATH")
            .output()
            .unwrap();
        assert!(
            out.status.success(),
            "python in {} failed: {}",
            slot_dir.display(),
            String::from_utf8_lossy(&out.stderr)
        );
        assert_eq!(
            String::from_utf8_lossy(&out.stdout).trim(),
            expected,
            "sibling slot {} must import its own edited package",
            slot_dir.display()
        );
    }

    // Host checkout remains untouched.
    assert_eq!(
        fs::read_to_string(fx.repo.join("packages/mypkg/__init__.py")).unwrap(),
        "VALUE = \"host\"\n"
    );
}

#[test]
fn nested_slot_dir_inside_repo_root_rewrites_once_cleanly() {
    let mut fx = Fixture::new();
    // Point VEPO_SKELETON_DIR inside `fx.repo` so `slot_dir` is nested under `repo_root`.
    fx.skeleton_dir = fx.repo.join(".vepo/nested-slots");
    fs::create_dir_all(&fx.skeleton_dir).unwrap();

    let slot_dir = fx.lease_start("nested-slot");
    fs::write(
        slot_dir.join("packages/mypkg/__init__.py"),
        "VALUE = \"nested-edited\"\n",
    )
    .unwrap();

    let out = Command::new(slot_dir.join(".venv/bin/python"))
        .args([
            "-c",
            "import mypkg; print(mypkg.VALUE + '|' + mypkg.__file__)",
        ])
        .env_remove("PYTHONPATH")
        .output()
        .unwrap();
    assert!(
        out.status.success(),
        "python in nested slot failed: {}",
        String::from_utf8_lossy(&out.stderr)
    );
    let stdout = String::from_utf8_lossy(&out.stdout);
    let line = stdout.lines().last().unwrap_or("").trim();
    let (val, file_path) = line
        .split_once('|')
        .unwrap_or_else(|| panic!("unexpected output: {stdout:?}"));
    assert_eq!(val, "nested-edited");
    let nested_marker = ".vepo/nested-slots/";
    assert!(
        file_path.contains(nested_marker),
        "expected nested slot path in {file_path}"
    );
    // Ensure `repo_root` was not double-replaced inside the nested slot path.
    assert_eq!(
        file_path.matches(nested_marker).count(),
        1,
        "path must not be double-replaced: {file_path}"
    );
}

#[test]
fn tracked_venv_directory_is_preserved_not_rewritten() {
    let mut fx = Fixture::new();
    let tracked_content = format!("#!/bin/sh\necho '{}'\n", fx.repo.display());
    fs::create_dir_all(fx.repo.join("venv/bin")).unwrap();
    fs::write(fx.repo.join("venv/bin/tool.sh"), &tracked_content).unwrap();

    for args in [
        &["add", "venv/bin/tool.sh"][..],
        &["commit", "-q", "-m", "track venv dir"],
    ] {
        let out = Command::new("git")
            .args(args)
            .current_dir(&fx.repo)
            .output()
            .unwrap();
        assert!(out.status.success(), "git {args:?} failed");
    }

    let slot_dir = fx.lease_start("tracked-venv");
    let slot_tool = slot_dir.join("venv/bin/tool.sh");
    assert_eq!(
        fs::read_to_string(&slot_tool).unwrap(),
        tracked_content,
        "tracked venv/ files must be preserved untouched and not path-rewritten"
    );

    let status_out = Command::new("git")
        .args(["status", "--porcelain", "--", "venv"])
        .current_dir(&slot_dir)
        .output()
        .unwrap();
    assert!(status_out.status.success());
    assert_eq!(
        String::from_utf8_lossy(&status_out.stdout).trim(),
        "",
        "tracked venv/ must leave git status clean in the Slot"
    );
}
