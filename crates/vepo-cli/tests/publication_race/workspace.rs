//! Exercise the shared switch/recover writer in fresh repositories. Each
//! readback starts a new CLI, after the competing collector has exited.
use super::{Fixture, FRESH};
use std::fs;
use std::path::PathBuf;

const TRACKED: &str = "src/lib.ts";
const EDIT: &str = "export const outgoing = 123;\n";
const FILE: &str = "src/unique.txt";
const BLOB: &str = "workspace-blob";
const COMMIT: &str = "workspace-commit";
const RECOVER: &[&str] = &["workspace", "recover", "user-primary", "--as", "saved"];

impl Fixture {
    fn dirty_workspace(&self, detached: bool) -> PathBuf {
        self.ok(&["new", "other"]);
        let path = if detached {
            self.ok(&["switch", "--detached", "work"])
        } else {
            self.ok(&["switch", "work"])
        };
        let ws = PathBuf::from(path.trim());
        assert_eq!(ws, self.repo.join(".vepo/workspaces/primary"));
        fs::write(ws.join(TRACKED), EDIT).unwrap();
        fs::write(ws.join(FILE), FRESH).unwrap();
        ws
    }

    fn collect_during_save(&self, args: &[&str], site: &str, target: &str) {
        let writer = self.pause_writer(args, site);
        // Check exclusion directly, independently of GC startup speed.
        let lock = fs::File::open(self.repo.join(".vepo/gc.lock")).unwrap();
        let blocked = matches!(lock.try_lock(), Err(fs::TryLockError::WouldBlock));
        drop(lock);
        let early = self.gc_at_barrier(site);
        let out = self.finish_writer(writer);
        assert!(out.status.success(), "{out:?}");
        let tracked = self.ok(&["read", target, TRACKED]);
        assert_eq!(tracked, EDIT);
        let read = self.ok(&["read", target, FILE]);
        eprintln!("after GC: {target} {FILE} = {read:?}, exclusive lock blocked={blocked}");
        assert_eq!(read, FRESH);
        assert!(blocked && !early);
    }
}

#[test]
fn switch_keeps_outgoing_bytes_after_gc() {
    let f = Fixture::new();
    let ws = f.dirty_workspace(false);
    f.collect_during_save(&["switch", "other"], BLOB, "work");
    assert_ne!(fs::read_to_string(ws.join(TRACKED)).unwrap(), EDIT);
    assert!(!ws.join(FILE).exists());
    assert!(!f.run(&["read", "other", FILE]).status.success());
}

#[test]
fn recover_keeps_new_ref_readable_after_gc() {
    let f = Fixture::new();
    let ws = f.dirty_workspace(false);
    f.collect_during_save(RECOVER, BLOB, "saved");
    assert_eq!(fs::read_to_string(ws.join(TRACKED)).unwrap(), EDIT);
    assert_eq!(fs::read_to_string(ws.join(FILE)).unwrap(), FRESH);
    assert!(f.read(FILE).is_err());
}

#[test]
fn save_as_keeps_detached_edits_through_commit() {
    let f = Fixture::new();
    let ws = f.dirty_workspace(true);
    f.collect_during_save(&["switch", "other", "--save-as", "saved"], COMMIT, "saved");
    assert_ne!(fs::read_to_string(ws.join(TRACKED)).unwrap(), EDIT);
    assert!(!ws.join(FILE).exists());
    assert!(f.read(FILE).is_err());
}

#[test]
fn merge_keeps_both_writers_through_commit() {
    let f = Fixture::new();
    f.dirty_workspace(false);
    f.edit("src/peer.txt", "second writer\n");
    f.collect_during_save(&["switch", "other"], COMMIT, "work");
    assert_eq!(f.read("src/peer.txt").unwrap(), "second writer\n");
}

#[test]
fn rejected_save_keeps_bytes_and_releases_guard() {
    let f = Fixture::new();
    let ws = f.dirty_workspace(false);
    let writer = f.pause_writer(&["switch", "other"], COMMIT);
    f.edit("src/peer.txt", "advanced\n");
    fs::write(f.ctl.join("workspace-commit.release"), b"").unwrap();
    let out = f.finish_writer(writer);
    assert!(!out.status.success());
    assert!(String::from_utf8_lossy(&out.stderr).contains("nothing on disk was changed"));
    f.ok(&["gc"]);
    assert_eq!(fs::read_to_string(ws.join(TRACKED)).unwrap(), EDIT);
    assert_eq!(fs::read_to_string(ws.join(FILE)).unwrap(), FRESH);
    assert_eq!(f.read("src/peer.txt").unwrap(), "advanced\n");
    assert!(f.read(FILE).is_err());
    f.ok(&["switch", "other"]);
    assert_eq!(f.read(TRACKED).unwrap(), EDIT);
    assert_eq!(f.read(FILE).unwrap(), FRESH);
    assert_eq!(f.read("src/peer.txt").unwrap(), "advanced\n");
}

#[test]
fn interrupted_rescue_can_be_retried_twice_after_gc() {
    let f = Fixture::new();
    let ws = f.dirty_workspace(false);
    let mut writer = f.pause_writer(RECOVER, COMMIT);
    let journal = f.repo.join(".vepo/workspaces/primary.transition.json");
    assert!(journal.is_file());
    writer.kill().unwrap();
    assert!(!writer.wait().unwrap().success());
    f.ok(&["gc"]);
    assert_eq!(fs::read_to_string(ws.join(TRACKED)).unwrap(), EDIT);
    assert_eq!(fs::read_to_string(ws.join(FILE)).unwrap(), FRESH);
    assert!(!f.run(&["read", "saved", FILE]).status.success());
    assert!(!f.run(&["switch", "other"]).status.success());
    let mut previous = None;
    for _ in 0..2 {
        f.ok(RECOVER);
        f.ok(&["gc"]);
        assert_eq!(f.ok(&["read", "saved", TRACKED]), EDIT);
        assert_eq!(f.ok(&["read", "saved", FILE]), FRESH);
        assert_eq!(fs::read_to_string(ws.join(TRACKED)).unwrap(), EDIT);
        assert_eq!(fs::read_to_string(ws.join(FILE)).unwrap(), FRESH);
        assert!(!journal.exists());
        let store = vepo_core::VepoStore::open(&f.repo).unwrap();
        let id = store.get_ref_id("saved").unwrap().unwrap();
        if let Some(first) = previous.replace(id.clone()) {
            assert_eq!(first, id);
        }
    }
}

#[test]
fn inspecting_dirty_workspace_does_not_stage_bytes() {
    let f = Fixture::new();
    f.dirty_workspace(false);
    let list = f.ok(&["workspace", "list", "--json"]);
    let entries: serde_json::Value = serde_json::from_str(&list).unwrap();
    assert_eq!(entries[0]["pending_writes"], true);
    let store = vepo_core::VepoStore::open(&f.repo).unwrap();
    assert!(store
        .get_blob(&vepo_core::HashId::from_bytes(FRESH.as_bytes()))
        .is_err());
    f.ok(&["switch", "other"]);
    assert_eq!(f.read(TRACKED).unwrap(), EDIT);
    assert_eq!(f.read(FILE).unwrap(), FRESH);
}
