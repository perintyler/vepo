//! Stop real foreground daemons at registration and teardown. Each child is
//! owned by this fixture, including an unreachable loser on a broken build.
use super::{wait_until, Child, Duration, Fixture, PathBuf, Stdio};
use serde_json::Value;
use std::{fs, os::unix::net::UnixListener};

const START: &[&str] = &["lease", "start", "work"];
const END: &[&str] = &["lease", "end", "work"];
const FILE: &str = "src/lib.ts";

struct Daemon(Child);
impl Drop for Daemon {
    fn drop(&mut self) {
        let _ = self.0.kill();
        let _ = self.0.wait();
    }
}

struct Task(Fixture);
impl Drop for Task {
    fn drop(&mut self) {
        // Only this temporary repository's endpoint, after reaping children.
        let _ = fs::remove_file(self.socket());
    }
}

impl Task {
    fn socket(&self) -> PathBuf {
        vepo_project::lease_client::lease_sock_path(&self.0.repo, "work")
    }
    fn record(&self) -> PathBuf {
        vepo_project::lease_client::transition_path(&self.0.repo, "work").with_extension("json")
    }
    fn meta(&self) -> Value {
        serde_json::from_slice(&fs::read(self.record()).unwrap()).unwrap()
    }
    fn release(&self, site: &str) {
        fs::write(self.0.ctl.join(format!("{site}.release")), b"").unwrap();
    }
    fn reached(&self, site: &str) {
        assert!(
            wait_until(Duration::from_secs(12), || self
                .0
                .ctl
                .join(format!("{site}.reached"))
                .exists()),
            "missing {site}"
        );
    }
    fn launch(&self, site: &str) -> Daemon {
        self.launch_with_interval(site, "1")
    }
    fn launch_with_interval(&self, site: &str, interval: &str) -> Daemon {
        let mut cmd = self.0.vepo();
        if !site.is_empty() {
            for other in ["lease-bind", "lease-bound", "lease-close"] {
                if site != other {
                    self.release(other);
                }
            }
            cmd.env("VEPO_TEST_PUBLISH_BARRIER", &self.0.ctl);
        }
        let daemon = Daemon(
            cmd.args(START)
                .arg("--foreground")
                .env("VEPO_LEASE_AUTOSAVE_SECS", interval)
                .env("VEPO_SLOT_PREWARM", "0")
                .spawn()
                .unwrap(),
        );
        if matches!(site, "lease-bind" | "lease-bound") {
            self.reached(site);
        }
        daemon
    }
    fn ready(&self, d: &mut Daemon) -> bool {
        assert!(
            wait_until(Duration::from_secs(12), || {
                d.0.try_wait().unwrap().is_some()
                    || (self.socket().exists()
                        && fs::read(self.record())
                            .ok()
                            .and_then(|raw| serde_json::from_slice::<Value>(&raw).ok())
                            .is_some_and(|meta| meta["pid"] == d.0.id()))
            }),
            "daemon neither registered nor refused"
        );
        if let Some(status) = d.0.try_wait().unwrap() {
            assert!(!status.success());
            return false;
        }
        assert!(self.0.ok(START).contains(&format!("pid={}", d.0.id())));
        true
    }
    fn end(&self, d: &mut Daemon) {
        self.0.ok(END);
        assert!(wait_until(Duration::from_secs(8), || d
            .0
            .try_wait()
            .unwrap()
            .is_some()));
        assert!(d.0.wait().unwrap().success());
    }
}

#[test]
fn competing_start_cannot_hide_an_autosaving_writer() {
    let t = Task(Fixture::new());
    let mut a = t.launch("lease-bind");
    let mut b = t.launch("");
    let other = t.ready(&mut b).then(|| t.meta());
    t.release("lease-bind");
    assert!(t.ready(&mut a));
    let active = t.meta();
    eprintln!("early={other:?}, listed={active}");
    let first = other.as_ref().unwrap_or(&active);
    let path = PathBuf::from(first["slot_dir"].as_str().unwrap()).join(FILE);
    fs::write(&path, "saved by first owner\n").unwrap();
    let saved = wait_until(Duration::from_secs(7), || {
        t.0.read(FILE).as_deref() == Ok("saved by first owner\n")
    });
    let visible =
        fs::read_to_string(PathBuf::from(active["slot_dir"].as_str().unwrap()).join(FILE)).unwrap();
    eprintln!("autosaved={saved} listed bytes={visible:?}");
    assert!(other.is_none(), "two owners registered");
    assert!(saved);
    assert_eq!(visible, "saved by first owner\n");
    t.0.ok(&["gc"]);
    assert_eq!(t.0.read(FILE).unwrap(), visible);
    t.end(&mut a);
}

#[test]
fn old_teardown_cannot_unlink_a_successor() {
    let t = Task(Fixture::new());
    let mut a = t.launch("lease-close");
    assert!(t.ready(&mut a));
    let end = t.0.vepo().args(END).stderr(Stdio::piped()).spawn().unwrap();
    t.reached("lease-close");
    let mut b = t.launch("");
    let raced = t.ready(&mut b);
    t.release("lease-close");
    let reply = end.wait_with_output().unwrap();
    assert!(reply.status.success(), "{reply:?}");
    assert!(a.0.wait().unwrap().success());
    eprintln!(
        "raced={raced}, successor socket={} record={}",
        t.socket().exists(),
        t.record().exists()
    );
    assert!(!raced);
    let mut successor = t.launch("");
    assert!(t.ready(&mut successor));
    assert!(t.0.ok(&["lease", "ls"]).contains("work"));
    t.end(&mut successor);
}

#[test]
fn cleanup_preserves_replaced_registration_files() {
    let t = Task(Fixture::new());
    let mut a = t.launch("lease-close");
    assert!(t.ready(&mut a));
    let end = t.0.vepo().args(END).spawn().unwrap();
    t.reached("lease-close");
    fs::rename(t.socket(), t.0.ctl.join("retired")).unwrap();
    let _replacement = UnixListener::bind(t.socket()).unwrap();
    fs::rename(t.record(), t.0.ctl.join("prior")).unwrap();
    fs::write(t.record(), b"successor").unwrap();
    t.release("lease-close");
    let _ = end.wait_with_output().unwrap();
    let _ = a.0.wait().unwrap();
    assert!(t.socket().exists());
    assert_eq!(fs::read(t.record()).unwrap(), b"successor");
}

#[test]
fn metadata_must_match_the_connected_process() {
    let t = Task(Fixture::new());
    let mut d = t.launch("");
    assert!(t.ready(&mut d));
    let mut record = t.meta();
    record["pid"] = std::process::id().into();
    fs::write(t.record(), record.to_string()).unwrap();
    let start = t.0.run(START);
    let listed = t.0.ok(&["lease", "ls"]);
    let end = t.0.run(END);
    eprintln!("start={start:?} list={listed:?} end={end:?}");
    assert!(!start.status.success() && !listed.contains("work") && !end.status.success());
    record["pid"] = d.0.id().into();
    fs::write(t.record(), record.to_string()).unwrap();
    t.end(&mut d);
}

fn restart(site: &str) {
    let t = Task(Fixture::new());
    let a = t.launch(site);
    drop(a);
    let mut b = t.launch("");
    assert!(t.ready(&mut b));
    t.0.ok(&["gc"]);
    assert_eq!(t.meta()["pid"], b.0.id());
    t.end(&mut b);
}

#[test]
fn crash_before_bind_releases_task() {
    restart("lease-bind");
}
#[test]
fn crash_after_bind_releases_task() {
    restart("lease-bound");
}

fn orphan(missing_root: bool, interval: &str) {
    let t = Task(Fixture::new());
    let mut daemon = t.launch_with_interval("", interval);
    assert!(t.ready(&mut daemon));
    let slot = PathBuf::from(t.meta()["slot_dir"].as_str().unwrap());
    let sock = t.socket();
    let before = t.0.read(FILE).unwrap();
    let file = slot.join(FILE);
    fs::write(&file, "private edit\n").unwrap();
    let moved = t.0.home.join("offline");
    if missing_root {
        fs::rename(&t.0.repo, &moved).unwrap();
    } else {
        fs::remove_file(&sock).unwrap();
    }
    let exited = wait_until(Duration::from_secs(5), || {
        daemon.0.try_wait().unwrap().is_some()
    });
    if missing_root {
        fs::rename(moved, &t.0.repo).unwrap();
    }
    eprintln!("root missing={missing_root} interval={interval} exited={exited}");
    assert!(exited);
    assert!(!sock.exists());
    assert_eq!(fs::read_to_string(&file).unwrap(), "private edit\n");
    assert_eq!(t.0.read(FILE).unwrap(), before);
    t.0.ok(&["gc"]);
    assert_eq!(fs::read_to_string(file).unwrap(), "private edit\n");
}

#[test]
fn liveness_missing_root_autosave_off() {
    orphan(true, "0");
}
#[test]
fn liveness_missing_root_default() {
    orphan(true, "15");
}
#[test]
fn liveness_missing_socket_autosave_off() {
    orphan(false, "0");
}
#[test]
fn liveness_healthy_idle_never_checkpoints_with_autosave_off() {
    let t = Task(Fixture::new());
    let mut daemon = t.launch_with_interval("", "0");
    assert!(t.ready(&mut daemon));
    let slot = PathBuf::from(t.meta()["slot_dir"].as_str().unwrap());
    let before = t.0.read(FILE).unwrap();
    fs::write(slot.join(FILE), "private edit\n").unwrap();
    std::thread::sleep(Duration::from_millis(2200));
    assert!(t.ready(&mut daemon));
    assert_eq!(t.0.read(FILE).unwrap(), before);
    t.end(&mut daemon);
    assert_eq!(t.0.read(FILE).unwrap(), "private edit\n");
}

#[test]
fn fresh_owner_keeps_late_edits_at_teardown() {
    let t = Task(Fixture::new());
    let mut a = t.launch("lease-close");
    assert!(t.ready(&mut a));
    let slot = PathBuf::from(t.meta()["slot_dir"].as_str().unwrap());
    let end = t.0.vepo().args(END).stderr(Stdio::piped()).spawn().unwrap();
    t.reached("lease-close");
    fs::write(slot.join(FILE), "late edit").unwrap();
    t.release("lease-close");
    let reply = end.wait_with_output().unwrap();
    assert!(!reply.status.success());
    assert!(String::from_utf8_lossy(&reply.stderr).contains("late Slot edits"));
    assert!(!a.0.wait().unwrap().success());
    t.0.ok(&["gc"]);
    assert_eq!(fs::read_to_string(slot.join(FILE)).unwrap(), "late edit");
    assert!(slot.join(".vepo-slot-dirty").is_file());
}

#[test]
fn fresh_owner_rejects_a_replaced_root_at_teardown() {
    let t = Task(Fixture::new());
    let mut a = t.launch("lease-close");
    assert!(t.ready(&mut a));
    let slot = PathBuf::from(t.meta()["slot_dir"].as_str().unwrap());
    let old = t.0.home.join("saved");
    let end = t.0.vepo().args(END).stderr(Stdio::piped()).spawn().unwrap();
    t.reached("lease-close");
    fs::rename(&slot, &old).unwrap();
    fs::create_dir(&slot).unwrap();
    fs::write(slot.join("unique"), "successor").unwrap();
    t.release("lease-close");
    let reply = end.wait_with_output().unwrap();
    assert!(!reply.status.success());
    assert!(String::from_utf8_lossy(&reply.stderr).contains("Slot directory changed"));
    assert!(!a.0.wait().unwrap().success());
    assert_eq!(
        fs::read_to_string(slot.join("unique")).unwrap(),
        "successor"
    );
    assert!(old.join(FILE).is_file());
}

#[test]
fn slot_remove_keeps_a_newer_ref_even_if_empty() {
    for flag in ["--drop", "--drop-empty"] {
        let t = Task(Fixture::new());
        let mut daemon = t.launch_with_interval("", "0");
        assert!(t.ready(&mut daemon));
        let child = t.0.pause_writer(
            &["slot", "remove", "work", flag, "--no-capture", "--json"],
            "slot-delete",
        );
        assert!(daemon.0.wait().unwrap().success());
        let before = t.0.store().get_ref_id("work").unwrap().unwrap();
        if flag == "--drop-empty" {
            t.0.ok(&["new", "replacement"]);
            t.0.ok(&["fork", "replacement", "work", "--force"]);
        } else {
            t.0.edit(FILE, "after release\n");
        }
        let winner = t.0.store().get_ref_id("work").unwrap().unwrap();
        assert_ne!(before, winner);
        let history = t.0.history_ids("work");
        let out = t.0.resume_writer(child, "slot-delete");
        assert!(out.status.success());
        let report: Value = serde_json::from_slice(&out.stdout).unwrap();
        assert_eq!(report["dropped"], false);
        assert!(report["note"].is_string());
        assert_eq!(t.0.store().get_ref_id("work").unwrap(), Some(winner));
        assert_eq!(t.0.history_ids("work"), history);
    }
}

#[test]
fn slot_remove_drops_its_own_final_save() {
    let t = Task(Fixture::new());
    let mut daemon = t.launch_with_interval("", "0");
    assert!(t.ready(&mut daemon));
    let slot = PathBuf::from(t.meta()["slot_dir"].as_str().unwrap());
    fs::write(slot.join(FILE), "last edit\n").unwrap();
    let report: Value =
        serde_json::from_str(&t.0.ok(&["slot", "remove", "work", "--drop", "--json"])).unwrap();
    assert!(daemon.0.wait().unwrap().success());
    assert_eq!(report["lifted"], 1);
    assert_eq!(report["dropped"], true);
    assert!(t.0.store().get_ref_id("work").unwrap().is_none());
}

#[test]
fn slot_remove_keeps_a_final_save_rebased_over_another_writer() {
    let t = Task(Fixture::new());
    let mut daemon = t.launch_with_interval("", "0");
    assert!(t.ready(&mut daemon));
    let slot = PathBuf::from(t.meta()["slot_dir"].as_str().unwrap());
    t.0.edit("other.ts", "external edit\n");
    fs::write(slot.join(FILE), "local edit\n").unwrap();
    let report: Value =
        serde_json::from_str(&t.0.ok(&["slot", "remove", "work", "--drop", "--json"])).unwrap();
    assert!(daemon.0.wait().unwrap().success());
    assert_eq!(report["lifted"], 1);
    assert_eq!(report["dropped"], false);
    assert_eq!(t.0.read(FILE).unwrap(), "local edit\n");
    assert_eq!(t.0.read("other.ts").unwrap(), "external edit\n");
}
