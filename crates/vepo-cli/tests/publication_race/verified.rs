use super::*;
#[path = "../common/strict.rs"]
mod runtime;

const SITE: &str = "verified-publish";

fn during_publication(change: impl FnOnce(&Fixture)) {
    let f = Fixture::new();
    f.edit("src/lib.ts", "saved\n");
    let head = || {
        let out = Command::new("git")
            .current_dir(&f.repo)
            .args(["rev-parse", "HEAD"])
            .output()
            .unwrap();
        assert!(out.status.success());
        out.stdout
    };
    let before = head();
    let cmd = [
        "land",
        "work",
        "--require-verified",
        "--verify-cmd",
        "test \"$(cat src/lib.ts)\" = saved",
        "--delete",
        "--json",
    ];
    if runtime::unavailable() {
        let refusal = f.run(&cmd);
        assert_eq!(refusal.status.code(), Some(6));
        assert_eq!(head(), before);
        assert!(f.store().get_ref_id("work").unwrap().is_some());
        eprintln!("runtime unavailable: confirmed refusal");
        return;
    }
    let child = f.pause_writer(&cmd, SITE);
    change(&f);
    let result = f.resume_writer(child, SITE);
    assert!(!result.status.success(), "{result:?}");
    assert_eq!(head(), before);
    assert!(f.store().get_ref_id("work").unwrap().is_some());
}

#[test]
fn changed_input() {
    during_publication(|f| f.edit("src/lib.ts", "new owner\n"));
}
#[test]
fn moved_branch_same_commit() {
    during_publication(|f| {
        assert!(Command::new("git")
            .current_dir(&f.repo)
            .args(["switch", "-qc", "other"])
            .status()
            .unwrap()
            .success())
    });
}
#[test]
fn removed_log() {
    during_publication(|f| {
        let path = fs::read_dir(f.repo.join(".vepo/logs"))
            .unwrap()
            .flatten()
            .map(|d| d.path())
            .find(|p| p.to_string_lossy().ends_with(".attempt.json"))
            .unwrap();
        let record: serde_json::Value = serde_json::from_slice(&fs::read(path).unwrap()).unwrap();
        fs::remove_file(
            f.repo
                .join(".vepo/logs")
                .join(format!("{}.stdout", record["log_id"].as_str().unwrap())),
        )
        .unwrap();
    });
}
#[test]
fn host_drift() {
    during_publication(|f| fs::write(f.repo.join("src/lib.ts"), "unexpected host edit\n").unwrap());
}
