//! The live editor can publish and install different trees when a writer
//! advances the ref between capture and CAS. Force that interleaving.
use super::*;

struct Mount(Child);

impl Drop for Mount {
    fn drop(&mut self) {
        let _ = self.0.kill();
        let _ = self.0.wait();
    }
}

fn start(fx: &Fixture, barrier: bool) -> (Mount, PathBuf) {
    let mut cmd = fx.vepo();
    if barrier {
        cmd.env("VEPO_TEST_PUBLISH_BARRIER", &fx.ctl);
    }
    let child = Mount(
        cmd.args(["mount", "work", "--poll-ms", "30"])
            .spawn()
            .unwrap(),
    );
    let mounts = fx.repo.join(".vepo/mounts");
    assert!(wait_until(Duration::from_secs(30), || mounts
        .join("work.pid")
        .exists()));
    (child, mounts.join("work"))
}

fn race(fx: &Fixture, winner: &str) -> (Mount, PathBuf) {
    let (mount, link) = start(fx, true);
    fs::write(link.join("local"), "editor").unwrap();
    assert!(wait_until(Duration::from_secs(20), || fx
        .ctl
        .join("mount.reached")
        .exists()));
    fx.edit(winner, "other");
    fs::write(fx.ctl.join("mount.release"), "").unwrap();
    (mount, link)
}

#[test]
fn tracked_cache_paths_are_source_but_untracked_outputs_are_disposable() {
    let fx = Fixture::new();
    fx.edit("target/fixture", "original");
    let (mut mount, link) = start(&fx, false);
    fs::write(link.join("target/fixture"), "keep").unwrap();
    fs::write(link.join("target/build-output"), "skip").unwrap();
    fx.ok(&["unmount", "work"]);
    assert!(mount.0.wait().unwrap().success());
    assert_eq!(fx.read("target/fixture").unwrap(), "keep");
    assert!(fx.read("target/build-output").is_err());
}

#[test]
fn retry_installs_the_other_writers_disjoint_change() {
    let fx = Fixture::new();
    let (mut mount, link) = race(&fx, "remote");
    assert!(wait_until(Duration::from_secs(10), || {
        fs::read_to_string(link.join("remote")).as_deref().ok() == Some("other")
    }));
    fx.ok(&["unmount", "work"]);
    assert!(mount.0.wait().unwrap().success());
    assert_eq!(fx.read("local").unwrap(), "editor");
    assert_eq!(fx.read("remote").unwrap(), "other");
}

fn preserved_file(fx: &Fixture, mount: &mut Mount, path: &str) -> String {
    assert!(wait_until(Duration::from_secs(15), || mount
        .0
        .try_wait()
        .unwrap()
        .is_some()));
    assert!(!mount.0.wait().unwrap().success());
    let msg = fs::read_to_string(fx.repo.join(".vepo/mounts/work.recovery")).unwrap();
    let (_, saved) = msg
        .rsplit_once("preserved at ")
        .expect("recovery directory");
    fs::read_to_string(Path::new(saved.trim()).join(path)).unwrap()
}

#[test]
fn retry_rejects_a_concurrent_descendant() {
    let fx = Fixture::new();
    let (mut mount, _) = race(&fx, "local/child");
    assert_eq!(preserved_file(&fx, &mut mount, "local"), "editor");
    assert_eq!(fx.read("local/child").unwrap(), "other");
    assert!(!fx
        .store()
        .resolve("work")
        .unwrap()
        .ops
        .iter()
        .any(|op| op.path == "local"));
}

#[test]
fn switch_does_not_acknowledge_staged_conflict_on_cleanup() {
    let fx = Fixture::new();
    fx.ok(&["new", "other"]);
    fx.edit("src/lib.ts", "staged version");
    let (mut mount, link) = start(&fx, false);
    let stage = Command::new("git")
        .current_dir(&link)
        .args(["add", "src/lib.ts"])
        .status()
        .unwrap();
    assert!(stage.success());
    let reply = fx.run(&["mount", "work", "--switch", "other"]);
    assert!(!reply.status.success(), "{reply:?}");
    assert!(!String::from_utf8_lossy(&reply.stdout).contains("Switched"));
    assert_eq!(
        preserved_file(&fx, &mut mount, "src/lib.ts"),
        "staged version"
    );
}

fn mount_at(fx: &Fixture, target: &str, path: &Path) -> Mount {
    Mount(
        fx.vepo()
            .args(["mount", target, "--poll-ms", "30", "--path"])
            .arg(path)
            .spawn()
            .unwrap(),
    )
}

fn start_custom(fx: &Fixture) -> (Mount, PathBuf) {
    let link = fx.ctl.join("editor");
    let mount = mount_at(fx, "work", &link);
    assert!(wait_until(Duration::from_secs(30), || fx
        .repo
        .join(".vepo/mounts/work.pid")
        .exists()));
    (mount, link)
}

#[test]
fn unmount_preserves_user_file_replacing_custom_link() {
    let fx = Fixture::new();
    let (mut mount, link) = start_custom(&fx);
    fs::remove_file(&link).unwrap();
    fs::write(&link, b"local notes").unwrap();
    fx.ok(&["unmount", "work"]);
    assert!(mount.0.wait().unwrap().success());
    assert!(link.symlink_metadata().unwrap().is_file());
    assert_eq!(fs::read(&link).unwrap(), b"local notes");
}

#[test]
fn second_mount_cannot_take_over_live_custom_link() {
    let fx = Fixture::new();
    fx.ok(&["new", "other"]);
    let (mut first, link) = start_custom(&fx);
    let original = fs::read_link(&link).unwrap();

    let mut second = mount_at(&fx, "other", &link);
    let other_pid = fx.repo.join(".vepo/mounts/other.pid");
    assert!(wait_until(Duration::from_secs(15), || {
        other_pid.exists() || second.0.try_wait().unwrap().is_some()
    }));
    assert!(!other_pid.exists(), "second mount claimed a live path");
    assert_ne!(second.0.wait().unwrap().code().unwrap(), 0);
    assert_eq!(fs::read_link(&link).unwrap(), original);

    fs::write(link.join("local"), "editor").unwrap();
    fx.ok(&["unmount", "work"]);
    assert!(first.0.wait().unwrap().success());
    assert_eq!(fx.read("local").unwrap(), "editor");
    assert_eq!(
        link.symlink_metadata().unwrap_err().kind(),
        std::io::ErrorKind::NotFound
    );
}
