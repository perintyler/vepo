#![cfg(unix)]
//! Saves made through editors, mounts and the primary workspace racing `vepo gc` and other writers.
//!
//! The gc tests stop the publisher between lifting a save and publishing its Delta with
//! `VEPO_TEST_PUBLISH_BARRIER` (honoured by debug builds only), run `vepo gc` there, and then
//! check that every file of the published Delta still reads back.

use std::fs;
use std::io::Write;
use std::os::unix::fs::PermissionsExt;
use std::path::{Path, PathBuf};
use std::process::{Child, Command, Output, Stdio};
use std::time::{Duration, Instant};
use tempfile::TempDir;

#[cfg(debug_assertions)]
#[path = "publication_race/workspace.rs"]
mod workspace_publication;

#[path = "publication_race/host.rs"]
mod guarded_host;

#[cfg(debug_assertions)]
#[path = "publication_race/create.rs"]
mod ref_creation;

#[cfg(debug_assertions)]
#[path = "publication_race/land.rs"]
mod land_cleanup;

#[cfg(debug_assertions)]
#[path = "publication_race/owner.rs"]
mod lease_owner;

#[cfg(debug_assertions)]
#[path = "publication_race/mount.rs"]
mod mount;

struct Fixture {
    _tmp: TempDir,
    repo: PathBuf,
    home: PathBuf,
    skeletons: PathBuf,
    indexes: PathBuf,
    /// Barrier files for `VEPO_TEST_PUBLISH_BARRIER`, and control files for editor scripts.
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
            .env("VEPO_DATA_DIR", self.home.join("vepo-data"))
            .env("VEPO_SKELETON_DIR", &self.skeletons)
            .env("VEPO_INDEX_DIR", &self.indexes)
            .env("CTL", &self.ctl)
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

    /// Another writer: `vepo edit work <path> --stdin`.
    fn edit(&self, path: &str, content: &str) {
        let mut child = self
            .vepo()
            .args(["edit", "work", path, "--stdin"])
            .stdin(Stdio::piped())
            .stdout(Stdio::piped())
            .stderr(Stdio::piped())
            .spawn()
            .unwrap();
        child
            .stdin
            .take()
            .unwrap()
            .write_all(content.as_bytes())
            .unwrap();
        let out = child.wait_with_output().unwrap();
        assert!(
            out.status.success(),
            "vepo edit work {path} failed: {}",
            String::from_utf8_lossy(&out.stderr)
        );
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
        if !wait_until(Duration::from_secs(30), || gc.try_wait().unwrap().is_some()) {
            let _ = gc.kill();
            let _ = gc.wait();
            panic!("gc still blocked after releasing {site}");
        }
        let out = gc.wait_with_output().unwrap();
        eprintln!("{site}: GC finished before release={finished_early}, {out:?}");
        assert!(
            out.status.success(),
            "vepo gc failed: {}",
            String::from_utf8_lossy(&out.stderr)
        );
        finished_early
    }
}

#[cfg(debug_assertions)]
impl Fixture {
    fn pause_writer(&self, args: &[&str], site: &str) -> Child {
        for other in [
            "workspace-blob",
            "workspace-commit",
            "ref-create",
            "land-delete",
            "land-before-cas",
        ] {
            if other != site {
                fs::write(self.ctl.join(format!("{other}.release")), b"").unwrap();
            } else {
                // A retry in the same fixture must wait for its own release.
                for suffix in ["reached", "release"] {
                    let path = self.ctl.join(format!("{site}.{suffix}"));
                    if path.exists() {
                        fs::remove_file(path).unwrap();
                    }
                }
            }
        }
        let mut writer = self
            .vepo()
            .args(args)
            .env("VEPO_TEST_PUBLISH_BARRIER", &self.ctl)
            .stdout(Stdio::piped())
            .stderr(Stdio::piped())
            .spawn()
            .unwrap();
        let reached = self.ctl.join(format!("{site}.reached"));
        if !wait_until(Duration::from_secs(30), || {
            reached.exists() || writer.try_wait().unwrap().is_some()
        }) || !reached.exists()
        {
            let _ = writer.kill();
            panic!("missing {site}: {:?}", writer.wait_with_output());
        }
        writer
    }

    fn finish_writer(&self, mut writer: Child) -> Output {
        if !wait_until(Duration::from_secs(30), || {
            writer.try_wait().unwrap().is_some()
        }) {
            let _ = writer.kill();
            let _ = writer.wait();
            panic!("writer did not finish");
        }
        let out = writer.wait_with_output().unwrap();
        eprintln!("writer: {out:?}");
        out
    }

    fn resume_writer(&self, child: Child, site: &str) -> Output {
        fs::write(self.ctl.join(format!("{site}.release")), b"").unwrap();
        self.finish_writer(child)
    }

    fn store(&self) -> vepo_core::VepoStore {
        vepo_core::VepoStore::open_readonly(&self.repo).unwrap()
    }

    fn history_ids(&self, name: &str) -> Vec<i64> {
        self.store()
            .list_op_log(100, Some(name))
            .unwrap()
            .into_iter()
            .map(|op| op.id)
            .collect()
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
fn open_saves_symlink_and_mode_only_change_without_touching_host() {
    use vepo_direct::{source::Leaf, VirtualView};

    let fx = Fixture::new();
    // Uncommitted host ignores do not describe the mounted sources.
    fs::write(fx.repo.join(".gitignore"), "src/lib.ts\nalias.ts\n").unwrap();
    let host = fx.repo.join("src/lib.ts");
    let bytes = fs::read(&host).unwrap();
    let mode = fs::metadata(&host).unwrap().permissions().mode();
    let editor = fx.editor_script("cd \"$1\"\nchmod a+x src/lib.ts\nln -s src/lib.ts alias.ts\n");
    let (mut open, log) = fx.spawn_open(&editor, false);
    let rc = wait_exit(&mut open, Duration::from_secs(60));
    assert_eq!(rc, Some(0), "{}", fs::read_to_string(log).unwrap());

    let store = fx.store();
    let saved = store.resolve("work").unwrap();
    let view = VirtualView::for_delta(&fx.repo, &saved, store.cas());
    assert_eq!(
        view.leaf("alias.ts").unwrap(),
        Leaf::Link(b"src/lib.ts".to_vec())
    );
    assert_eq!(fs::read(&host).unwrap(), bytes);
    assert_eq!(view.leaf("src/lib.ts").unwrap(), Leaf::File(bytes, true));
    assert_eq!(fs::metadata(host).unwrap().permissions().mode(), mode);
    assert_eq!(
        fs::symlink_metadata(fx.repo.join("alias.ts"))
            .unwrap_err()
            .kind(),
        std::io::ErrorKind::NotFound
    );
}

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

/// An editor that saves twice: `$1` at once, then `$2` after `$CTL/go` appears. It stays open
/// until `$CTL/exit` appears. Each save is `(relative path, content)`.
///
/// Each save is written to `$CTL` and renamed into place, so `vepo open` sees the old bytes or
/// the new ones and never the empty file a shell `>` redirection leaves between truncating and
/// writing. `vepo open` polls, and would record such an empty file as one more save (or refuse
/// it with one more message), which these tests count.
fn two_save_editor(fx: &Fixture, first: (&str, &str), second: (&str, &str)) -> PathBuf {
    fx.editor_script(&format!(
        r#"printf '%s' "$1" > "$CTL/mount_path"
printf '%s\n' '{}' > "$CTL/save.tmp" && mv "$CTL/save.tmp" "$1/{}"
while [ ! -f "$CTL/go" ]; do sleep 0.05; done
printf '%s\n' '{}' > "$CTL/save.tmp" && mv "$CTL/save.tmp" "$1/{}"
while [ ! -f "$CTL/exit" ]; do sleep 0.05; done
"#,
        first.1, first.0, second.1, second.0
    ))
}

fn saves_reported(stderr: &str) -> usize {
    stderr.matches("auto-lifted save").count()
}

#[test]
fn open_save_after_another_writer_changed_a_different_path_keeps_both() {
    let fx = Fixture::new();
    let editor = two_save_editor(
        &fx,
        ("src/first.ts", "export const first = 1;"),
        ("src/second.ts", "export const second = 2;"),
    );
    let (mut open, log) = fx.spawn_open(&editor, false);
    let stderr = || fs::read_to_string(&log).unwrap_or_default();

    let first_saved = wait_until(Duration::from_secs(60), || fx.read("src/first.ts").is_ok());
    if first_saved {
        // Another process moves the ref between the editor's two saves.
        fx.edit("src/agent.ts", "export const agent = 7;\n");
    }
    fs::write(fx.ctl.join("go"), b"").unwrap();
    wait_until(Duration::from_secs(10), || saves_reported(&stderr()) >= 2);
    fs::write(fx.ctl.join("exit"), b"").unwrap();
    let rc = wait_exit(&mut open, Duration::from_secs(60));
    let stderr = stderr();
    assert!(first_saved, "first save never recorded: {stderr}");
    assert_eq!(rc, Some(0), "vepo open failed: {stderr}");

    assert_eq!(
        fx.read("src/agent.ts").as_deref(),
        Ok("export const agent = 7;\n"),
        "the other writer's change is missing from the Delta"
    );
    assert_eq!(
        fx.read("src/first.ts").as_deref(),
        Ok("export const first = 1;\n")
    );
    assert_eq!(
        fx.read("src/second.ts").as_deref(),
        Ok("export const second = 2;\n"),
        "the editor's second save is missing from the Delta; vepo open said: {stderr}"
    );
    assert_eq!(saves_reported(&stderr), 2, "{stderr}");
}

#[test]
fn open_save_after_another_writer_changed_the_same_path_is_not_reported_as_saved() {
    let fx = Fixture::new();
    let editor = two_save_editor(
        &fx,
        ("src/lib.ts", "export const editor = 1;"),
        ("src/lib.ts", "export const editor = 2;"),
    );
    let (mut open, log) = fx.spawn_open(&editor, false);
    let stderr = || fs::read_to_string(&log).unwrap_or_default();

    let first_saved = wait_until(Duration::from_secs(60), || {
        fx.read("src/lib.ts").as_deref() == Ok("export const editor = 1;\n")
    });
    if first_saved {
        fx.edit("src/lib.ts", "export const agent = 7;\n");
    }
    fs::write(fx.ctl.join("go"), b"").unwrap();
    // Wait until vepo open has dealt with the second save, one way or the other.
    wait_until(Duration::from_secs(10), || {
        let s = stderr();
        s.contains("not recorded") || saves_reported(&s) >= 2
    });
    let slot = PathBuf::from(fs::read_to_string(fx.ctl.join("mount_path")).unwrap());
    let on_disk = fs::read_to_string(slot.join("src/lib.ts"));
    fs::write(fx.ctl.join("exit"), b"").unwrap();
    let rc = wait_exit(&mut open, Duration::from_secs(60));
    let stderr = stderr();
    assert!(first_saved, "first save never recorded: {stderr}");

    assert_eq!(
        saves_reported(&stderr),
        1,
        "vepo open reported a save that the Delta does not hold: {stderr}"
    );
    // One line when the save is refused (the exit error names the path again).
    let not_recorded: Vec<&str> = stderr
        .lines()
        .filter(|l| l.starts_with("[vepo open] save of") && l.contains("not recorded"))
        .collect();
    assert_eq!(not_recorded.len(), 1, "{stderr}");
    assert!(not_recorded[0].contains("src/lib.ts"), "{stderr}");
    assert_eq!(
        fx.read("src/lib.ts").as_deref(),
        Ok("export const agent = 7;\n"),
        "the other writer's content is not what the Delta holds"
    );
    assert_eq!(
        on_disk.as_deref().ok(),
        Some("export const editor = 2;\n"),
        "the editor's file was changed on disk"
    );

    // The session ends by handing the unrecorded file back instead of deleting it.
    assert_ne!(rc, Some(0), "{stderr}");
    let saved = Path::new(
        stderr
            .split("Unsaved files preserved at ")
            .nth(1)
            .unwrap_or_else(|| panic!("{stderr}"))
            .lines()
            .next()
            .unwrap(),
    );
    assert_eq!(
        fs::read_to_string(saved.join("src/lib.ts")).unwrap(),
        "export const editor = 2;\n"
    );
}

#[test]
fn open_defers_truncation_across_sibling_saves_but_keeps_empty_file_on_exit() {
    let fx = Fixture::new();
    let editor = fx.editor_script(
        r#"wait_for() {
    n=0
    while [ ! -f "$CTL/$1" ]; do
        n=$((n + 1))
        [ "$n" -lt 600 ] || exit 1
        sleep 0.05
    done
}
: > "$1/src/lib.ts"
for phase in first second; do
    echo "$phase" > "$CTL/save.tmp"
    mv "$CTL/save.tmp" "$1/sibling.txt"
    wait_for "$phase"
done
echo 'export const complete = 1;' > "$1/src/lib.ts"
wait_for complete
: > "$1/src/lib.ts"
"#,
    );
    let store = fx.store();
    let read = |delta: &vepo_core::Delta, path: &str| {
        vepo_direct::VirtualView::for_delta(&fx.repo, delta, store.cas())
            .read_file(path)
            .unwrap()
            .map(|(bytes, _)| bytes)
    };
    let original = fs::read(fx.repo.join("src/lib.ts")).unwrap();
    let complete = b"export const complete = 1;\n";
    let (mut open, log) = fx.spawn_open(&editor, false);
    // Acknowledge actual saved bytes, so the empty window spans multiple
    // complete polling cycles regardless of scheduling or filesystem latency.
    let mut stalled = None;
    for (gate, path, bytes) in [
        ("first", "sibling.txt", b"first\n".as_slice()),
        ("second", "sibling.txt", b"second\n".as_slice()),
        ("complete", "src/lib.ts", complete.as_slice()),
    ] {
        if stalled.is_none()
            && !wait_until(Duration::from_secs(20), || {
                read(&store.resolve("work").unwrap(), path).as_deref() == Some(bytes)
            })
        {
            stalled = Some(gate);
        }
        fs::write(fx.ctl.join(gate), b"").unwrap();
    }
    let rc = wait_exit(&mut open, Duration::from_secs(30));
    let stderr = fs::read_to_string(log).unwrap();
    assert_eq!(stalled, None, "{stderr}");
    assert_eq!(rc, Some(0), "{stderr}");

    // Check every published revision, including any short-lived intermediate save.
    let history = store.history("work", 10).unwrap();
    assert_eq!(history.len(), 5, "{stderr}");
    for (delta, (lib, sibling)) in history.iter().rev().skip(1).zip([
        (original.as_slice(), "first\n"),
        (original.as_slice(), "second\n"),
        (complete.as_slice(), "second\n"),
        (b"".as_slice(), "second\n"),
    ]) {
        assert_eq!(read(delta, "src/lib.ts").as_deref(), Some(lib), "{stderr}");
        assert_eq!(
            read(delta, "sibling.txt").as_deref(),
            Some(sibling.as_bytes()),
            "{stderr}"
        );
    }
}

#[test]
fn open_saves_reverts_to_the_mounted_revision_after_an_intermediate_save() {
    use vepo_direct::{source::Leaf, VirtualView};

    let fx = Fixture::new();
    fx.edit("src/prior.ts", "export const prior = 1;\n");
    let host = fs::read(fx.repo.join("src/lib.ts")).unwrap();
    let store = fx.store();
    let snapshot = || {
        let delta = store.resolve("work").unwrap();
        let view = VirtualView::for_delta(&fx.repo, &delta, store.cas());
        ["src/lib.ts", "src/prior.ts", "src/temporary.ts"].map(|path| view.leaf(path).unwrap())
    };
    let initial = snapshot();
    assert_eq!(initial[2], Leaf::Absent);

    // Restore one Git file, one file already saved in the Delta, and one
    // absence. Each replacement is atomic, so this test never sees a truncate.
    let editor = fx.editor_script(
        r#"for name in lib prior; do
    cp "$1/src/$name.ts" "$CTL/$name.original"
done
for name in lib prior temporary; do
    printf 'changed\n' > "$CTL/save.tmp"
    mv "$CTL/save.tmp" "$1/src/$name.ts"
done
while [ ! -f "$CTL/go" ]; do sleep 0.05; done
for name in lib prior; do
    mv "$CTL/$name.original" "$1/src/$name.ts"
done
rm "$1/src/temporary.ts"
while [ ! -f "$CTL/exit" ]; do sleep 0.05; done
"#,
    );
    let (mut open, log) = fx.spawn_open(&editor, false);
    // Wait for the published contents, not merely an editor write or a poll.
    let changed = Leaf::File(b"changed\n".to_vec(), false);
    let saved = wait_until(Duration::from_secs(60), || {
        snapshot().iter().all(|leaf| leaf == &changed)
    });
    fs::write(fx.ctl.join("go"), b"").unwrap();
    let reverted = saved && wait_until(Duration::from_secs(15), || snapshot() == initial);
    fs::write(fx.ctl.join("exit"), b"").unwrap();
    let rc = wait_exit(&mut open, Duration::from_secs(60));
    let stderr = fs::read_to_string(log).unwrap();
    assert_eq!(rc, Some(0), "{stderr}");
    assert!(saved, "intermediate save missing: {stderr}");
    assert_eq!(snapshot(), initial, "revert missing after exit: {stderr}");
    assert!(
        reverted,
        "revert missing while the editor was open: {stderr}"
    );
    assert_eq!(fs::read(fx.repo.join("src/lib.ts")).unwrap(), host);
    assert!(!fx.repo.join("src/prior.ts").exists());
    assert!(!fx.repo.join("src/temporary.ts").exists());
}

#[test]
fn open_does_not_publish_partially_written_truncated_file() {
    let fx = Fixture::new();
    // Editor simulates truncate-then-write saves: waits for the poll loop to be running,
    // performs 3 cycles of truncating `src/lib.ts` to 0 bytes for 90ms (strictly shorter
    // than `--poll-ms 150`, so at most one poll can observe any 0-byte window) and writing
    // complete content, then sleeps briefly so the final write settles before exit.
    let editor = fx.editor_script(
        "sleep 0.25\n\
         for i in 1 2 3; do\n\
           : > \"$1/src/lib.ts\"\n\
           sleep 0.09\n\
           printf 'export const finalValue = %d;\\n' \"$i\" > \"$1/src/lib.ts\"\n\
           sleep 0.05\n\
         done\n\
         printf 'export const finalValue = 42;\\n' > \"$1/src/lib.ts\"\n\
         sleep 0.35\n",
    );
    let log = fx.ctl.join("open-truncate.stderr");
    let mut open = fx
        .vepo()
        .args(["open", "work", "--poll-ms", "150", "--editor"])
        .arg(&editor)
        .stdout(Stdio::null())
        .stderr(Stdio::from(fs::File::create(&log).unwrap()))
        .spawn()
        .unwrap();

    assert_eq!(
        wait_exit(&mut open, Duration::from_secs(30)),
        Some(0),
        "stderr:\n{}",
        fs::read_to_string(&log).unwrap_or_default()
    );
    let stderr = fs::read_to_string(&log).unwrap();

    // Final tip must contain the complete file.
    assert_eq!(
        fx.read("src/lib.ts").as_deref(),
        Ok("export const finalValue = 42;\n"),
        "final tip missing complete write; stderr:\n{stderr}"
    );

    // Every auto-lifted Delta published during `vepo open` must hold complete content —
    // never the transient 0-byte truncated state.
    let published_ids: Vec<&str> = stderr
        .lines()
        .filter_map(|l| {
            let rest = l.split("auto-lifted save -> `work` (").nth(1)?;
            rest.strip_suffix(')')
        })
        .collect();
    assert!(
        !published_ids.is_empty(),
        "expected at least one published save; stderr:\n{stderr}"
    );
    for id in published_ids {
        let out = fx.vepo().args(["read", id, "src/lib.ts"]).output().unwrap();
        assert!(
            out.status.success(),
            "vepo read {id} src/lib.ts failed: {}",
            String::from_utf8_lossy(&out.stderr)
        );
        let body = String::from_utf8_lossy(&out.stdout);
        assert!(
            !body.is_empty(),
            "vepo open published a truncated 0-byte file in Delta {id}; stderr:\n{stderr}"
        );
    }
}

#[cfg(all(debug_assertions, any(target_os = "macos", target_os = "linux")))]
#[path = "publication_race/verified.rs"]
mod strict_publication;

#[test]
#[cfg(debug_assertions)]
fn queue_keeps_selected_bytes_across_unrelated_replacement_and_gc() {
    let f = Fixture::new();
    f.edit("selected.txt", "original\n");
    let id = f.store().resolve("work").unwrap().id;
    let site = "queue-selected";
    let queue = f.pause_writer(
        &[
            "queue",
            "work",
            "--json",
            "--",
            "grep",
            "-qx",
            "original",
            "selected.txt",
        ],
        site,
    );
    vepo_core::VepoStore::open(&f.repo)
        .unwrap()
        .delete_ref("work")
        .unwrap();
    f.ok(&["new", "work"]);
    f.edit("selected.txt", "replacement\n");
    f.ok(&["gc"]);
    let output = f.resume_writer(queue, site);
    assert!(output.status.success(), "{output:?}");
    let verdict: serde_json::Value = serde_json::from_slice(&output.stdout).unwrap();
    assert_eq!(verdict["accepted"], serde_json::json!(["work"]));
    assert_eq!(f.read("selected.txt").unwrap().trim(), "replacement");
    f.ok(&["gc"]);
    assert!(f.store().get_delta(&id).is_err());
}

#[test]
#[cfg(debug_assertions)]
fn queue_reports_selected_ids_in_input_order_after_rebase_and_concurrent_edit() {
    let f = Fixture::new();
    f.edit("selected.txt", "original\n");
    let before_rebase = f.store().resolve("work").unwrap().id;
    let advance = Command::new("git")
        .current_dir(&f.repo)
        .args(["commit", "--allow-empty", "-qm", "advance"])
        .output()
        .unwrap();
    assert!(advance.status.success(), "{advance:?}");
    f.ok(&["new", "alpha"]);
    f.ok(&[
        "edit",
        "alpha",
        "src/lib.ts",
        "--replace",
        "a + b",
        "--with",
        "a - b",
    ]);
    let alpha = f.store().resolve("alpha").unwrap().id;

    // The names are intentionally in reverse lexical order. Selection has completed
    // when the barrier fires, so a later ref move must not affect the JSON pins.
    let site = "queue-selected";
    let queue = f.pause_writer(
        &[
            "queue",
            "--auto-rebase",
            "--json",
            "work",
            "alpha",
            "--",
            "grep",
            "-qx",
            "original",
            "selected.txt",
        ],
        site,
    );
    let selected = f.store().resolve("work").unwrap().id;
    f.edit("selected.txt", "replacement\n");
    let output = f.resume_writer(queue, site);
    assert!(output.status.success(), "{output:?}");
    assert_ne!(selected, before_rebase);
    assert_ne!(selected, f.store().resolve("work").unwrap().id);
    let verdict: serde_json::Value = serde_json::from_slice(&output.stdout).unwrap();
    assert_eq!(verdict["accepted"], serde_json::json!(["work", "alpha"]));
    assert_eq!(
        verdict["input_delta_ids"],
        serde_json::json!({"work":before_rebase.as_str(),"alpha":alpha.as_str()})
    );
    assert_eq!(
        verdict["accepted_delta_ids"],
        serde_json::json!([selected.as_str(), alpha.as_str()])
    );
    assert_eq!(verdict["publication_eligible"], false);
}

#[test]
#[cfg(debug_assertions)]
fn guarded_rebase_rejects_an_edit_after_selection_even_on_noop() {
    for advance in [false, true] {
        let f = Fixture::new();
        f.edit("selected.txt", "original\n");
        let selected = f.store().resolve("work").unwrap().id;
        if advance {
            let commit = Command::new("git")
                .current_dir(&f.repo)
                .args(["commit", "--allow-empty", "-qm", "advance"])
                .output()
                .unwrap();
            assert!(commit.status.success(), "{commit:?}");
        }

        // A no-op skips the final compare-and-swap. Both paths must still
        // detect this writer and withhold the success receipt.
        let site = "rebase-selected";
        let rebase = f.pause_writer(
            &[
                "rebase",
                "work",
                "--expected-delta-id",
                selected.as_str(),
                "--json",
            ],
            site,
        );
        f.edit("selected.txt", "replacement\n");
        let winner = f.store().resolve("work").unwrap().id;
        let history = f.history_ids("work");
        let out = f.resume_writer(rebase, site);
        assert_ne!(selected, winner);
        assert!(!out.status.success(), "advance={advance}: {out:?}");
        assert!(out.stdout.is_empty(), "{out:?}");
        let error = String::from_utf8_lossy(&out.stderr);
        assert!(
            error.contains(selected.as_str()) && error.contains(winner.as_str()),
            "{error}"
        );
        assert_eq!(f.history_ids("work"), history);
        assert_eq!(f.store().resolve("work").unwrap().id, winner);
        assert_eq!(f.read("selected.txt").unwrap(), "replacement\n");
        assert_eq!(
            f.ok(&["read", selected.as_str(), "selected.txt"]),
            "original\n"
        );
    }
}
