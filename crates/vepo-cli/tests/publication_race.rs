#![cfg(unix)]
//! Saves made through `vepo open` and `vepo mount` racing `vepo gc`.
//!
//! The tests stop the publisher between lifting a save and publishing its Delta with
//! `VEPO_TEST_PUBLISH_BARRIER` (honoured by debug builds only), run `vepo gc` there, and then
//! check that every file of the published Delta still reads back.

use std::fs;
use std::os::unix::fs::PermissionsExt;
use std::path::{Path, PathBuf};
use std::process::{Child, Command, Output, Stdio};
use std::time::{Duration, Instant};
use tempfile::TempDir;

struct Fixture {
    _tmp: TempDir,
    repo: PathBuf,
    home: PathBuf,
    skeletons: PathBuf,
    indexes: PathBuf,
    /// Barrier files for `VEPO_TEST_PUBLISH_BARRIER`, and the editor script.
    ctl: PathBuf,
}

impl Fixture {
    fn new() -> Self {
        let tmp = TempDir::new().unwrap();
        let root = fs::canonicalize(tmp.path()).unwrap();
        let fx = Self {
            repo: root.join("repo"),
            home: root.join("home"),
            skeletons: root.join("skeletons"),
            indexes: root.join("indexes"),
            ctl: root.join("ctl"),
            _tmp: tmp,
        };
        for dir in [&fx.home, &fx.skeletons, &fx.indexes, &fx.ctl] {
            fs::create_dir_all(dir).unwrap();
        }
        fs::create_dir_all(fx.repo.join("src")).unwrap();
        fs::write(
            fx.repo.join("src/lib.ts"),
            "export function calc(a: number, b: number): number {\n  return a + b;\n}\n",
        )
        .unwrap();
        for args in [
            &["init", "-q", "-b", "main"][..],
            &["config", "user.email", "vepo@test.local"],
            &["config", "user.name", "vepo"],
            &["add", "."],
            &["commit", "-q", "-m", "init"],
        ] {
            let out = Command::new("git")
                .current_dir(&fx.repo)
                .args(args)
                .output()
                .unwrap();
            assert!(out.status.success(), "git {args:?} failed");
        }
        fx.ok(&["init"]);
        fx.ok(&["new", "work"]);
        fx
    }

    fn vepo(&self) -> Command {
        let mut cmd = Command::new(env!("CARGO_BIN_EXE_vepo"));
        cmd.current_dir(&self.repo)
            .env("HOME", &self.home)
            .env("VEPO_SKELETON_DIR", &self.skeletons)
            .env("VEPO_INDEX_DIR", &self.indexes)
            .env_remove("VEPO_TEST_PUBLISH_BARRIER")
            .env_remove("VEPO_BASE")
            .env_remove("VEPO_TASK")
            .env_remove("VEPO_DELTA")
            .env_remove("VEPO_SLOT")
            .stdin(Stdio::null());
        cmd
    }

    fn run(&self, args: &[&str]) -> Output {
        self.vepo().args(args).output().unwrap()
    }

    fn ok(&self, args: &[&str]) -> String {
        let out = self.run(args);
        assert!(
            out.status.success(),
            "vepo {args:?} failed (rc={:?})\nstdout:\n{}\nstderr:\n{}",
            out.status.code(),
            String::from_utf8_lossy(&out.stdout),
            String::from_utf8_lossy(&out.stderr),
        );
        String::from_utf8_lossy(&out.stdout).to_string()
    }

    /// `vepo read work <path>`: the file's text, or the error output.
    fn read(&self, path: &str) -> Result<String, String> {
        let out = self.run(&["read", "work", path]);
        if out.status.success() {
            Ok(String::from_utf8_lossy(&out.stdout).to_string())
        } else {
            Err(String::from_utf8_lossy(&out.stderr).to_string())
        }
    }

    fn editor_script(&self, body: &str) -> PathBuf {
        let path = self.ctl.join("editor.sh");
        fs::write(&path, format!("#!/bin/sh\nset -e\n{body}")).unwrap();
        fs::set_permissions(&path, fs::Permissions::from_mode(0o755)).unwrap();
        path
    }

    /// Start `vepo open work` with `editor`; stderr goes to the returned file.
    fn spawn_open(&self, editor: &Path, barrier: bool) -> (Child, PathBuf) {
        let log = self.ctl.join("open.stderr");
        let mut cmd = self.vepo();
        cmd.args(["open", "work", "--poll-ms", "40", "--editor"])
            .arg(editor)
            .stdout(Stdio::null())
            .stderr(Stdio::from(fs::File::create(&log).unwrap()));
        if barrier {
            cmd.env("VEPO_TEST_PUBLISH_BARRIER", &self.ctl);
        }
        (cmd.spawn().unwrap(), log)
    }

    /// Run `vepo gc` while a publisher waits at barrier `site`, then let the publisher go on.
    /// Returns whether gc finished while the publisher was still between lift and publish.
    fn gc_at_barrier(&self, site: &str) -> bool {
        assert!(
            wait_until(Duration::from_secs(60), || self
                .ctl
                .join(format!("{site}.reached"))
                .exists()),
            "publisher never reached the `{site}` barrier"
        );
        let mut gc = self
            .vepo()
            .arg("gc")
            .stdout(Stdio::piped())
            .stderr(Stdio::piped())
            .spawn()
            .unwrap();
        let finished_early =
            wait_until(Duration::from_secs(3), || gc.try_wait().unwrap().is_some());
        fs::write(self.ctl.join(format!("{site}.release")), b"").unwrap();
        let out = gc.wait_with_output().unwrap();
        assert!(
            out.status.success(),
            "vepo gc failed: {}",
            String::from_utf8_lossy(&out.stderr)
        );
        finished_early
    }
}

fn wait_until(timeout: Duration, mut cond: impl FnMut() -> bool) -> bool {
    let deadline = Instant::now() + timeout;
    loop {
        if cond() {
            return true;
        }
        if Instant::now() >= deadline {
            return false;
        }
        std::thread::sleep(Duration::from_millis(20));
    }
}

fn wait_exit(child: &mut Child, timeout: Duration) -> Option<i32> {
    if !wait_until(timeout, || child.try_wait().unwrap().is_some()) {
        let _ = child.kill();
    }
    child.wait().unwrap().code()
}

const FRESH: &str = "a brand new file whose bytes exist only in the blob store\n";

#[test]
fn open_save_survives_gc_between_lift_and_publish() {
    let fx = Fixture::new();
    let editor = fx.editor_script(&format!("cat > \"$1/src/fresh.txt\" <<'EOF'\n{FRESH}EOF\n"));
    let (mut open, log) = fx.spawn_open(&editor, true);

    let gc_finished_early = fx.gc_at_barrier("open");
    let rc = wait_exit(&mut open, Duration::from_secs(60));
    let stderr = fs::read_to_string(&log).unwrap_or_default();
    assert_eq!(rc, Some(0), "vepo open failed: {stderr}");

    assert_eq!(
        fx.read("src/fresh.txt"),
        Ok(FRESH.to_string()),
        "the save `vepo open` published does not read back after a concurrent `vepo gc`"
    );
    assert!(
        fx.read("src/lib.ts").is_ok(),
        "an unchanged file of the published Delta does not read back"
    );
    assert!(
        !gc_finished_early,
        "`vepo gc` ran to completion while `vepo open` was between lift and publish"
    );
}

#[test]
fn mount_save_survives_gc_between_lift_and_publish() {
    let fx = Fixture::new();
    let mut mount = fx
        .vepo()
        .args(["mount", "work", "--poll-ms", "40"])
        .env("VEPO_TEST_PUBLISH_BARRIER", &fx.ctl)
        .stdout(Stdio::null())
        .stderr(Stdio::null())
        .spawn()
        .unwrap();
    let link = fx.repo.join(".vepo/mounts/work");
    let mounted = wait_until(Duration::from_secs(60), || {
        link.join("src/lib.ts").is_file()
    });
    if !mounted {
        let _ = mount.kill();
        panic!("mounted src/lib.ts did not appear");
    }
    // Give the watcher loop time to start waiting for events.
    std::thread::sleep(Duration::from_millis(200));
    fs::write(link.join("src/fresh.txt"), FRESH).unwrap();

    let gc_finished_early = fx.gc_at_barrier("mount");
    let published = wait_until(Duration::from_secs(20), || {
        String::from_utf8_lossy(&fx.run(&["diff", "work", "--ops-only"]).stdout)
            .contains("fresh.txt")
    });
    let fresh = fx.read("src/fresh.txt");
    let lib = fx.read("src/lib.ts");
    let _ = fx.run(&["unmount", "work"]);
    wait_exit(&mut mount, Duration::from_secs(20));

    assert!(published, "the mount never published the save");
    assert_eq!(
        fresh,
        Ok(FRESH.to_string()),
        "the save `vepo mount` published does not read back after a concurrent `vepo gc`"
    );
    assert!(
        lib.is_ok(),
        "an unchanged file of the published Delta does not read back"
    );
    assert!(
        !gc_finished_early,
        "`vepo gc` ran to completion while `vepo mount` was between lift and publish"
    );
}
