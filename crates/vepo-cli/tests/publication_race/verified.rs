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

#[test]
fn verified_group_rejects_nonprimary_ref_movement_before_cas() {
    if runtime::unavailable() {
        // The verification-boundary tests assert refusal on this host.
        return;
    }
    let f = Fixture::new();
    f.edit("src/lib.ts", "checked\n");
    f.ok(&["new", "first"]);
    let before = f.store().resolve("work").unwrap();
    let first = format!("first={}", f.store().resolve("first").unwrap().id);
    let second = format!("work={}", before.id);
    let child = f.pause_writer(
        &[
            "land",
            "first",
            "--verified-input",
            &first,
            "--verified-input",
            &second,
            "--require-verified",
            "--verify-cmd",
            "test \"$(cat src/lib.ts)\" = checked",
            "--expected-head",
            &before.base.git_oid,
            "--expected-branch",
            "main",
            "--json",
        ],
        SITE,
    );
    f.edit("src/lib.ts", "new owner\n");
    f.ok(&["gc"]);
    let output = f.resume_writer(child, SITE);
    assert_eq!(output.status.code(), Some(4), "{output:?}");
    let head = Command::new("git")
        .current_dir(&f.repo)
        .args(["rev-parse", "HEAD"])
        .output()
        .unwrap();
    assert!(head.status.success());
    assert_eq!(
        String::from_utf8(head.stdout).unwrap().trim(),
        before.base.git_oid
    );
    assert_eq!(f.read("src/lib.ts").unwrap(), "new owner\n");
    assert!(f.store().get_ref_id("first").unwrap().is_some());
}

fn refuse_invalid_config(after_check: bool) {
    let f = Fixture::new();
    f.edit("src/lib.ts", "checked\n");
    let before = f.store().resolve("work").unwrap();
    let cmd = [
        "land",
        "work",
        "--require-verified",
        "--verify-cmd",
        "true",
        "--delete",
    ];
    // A malformed replacement must not compare equal to the defaults that
    // were in force when verification started with no config file.
    let paused = after_check.then(|| f.pause_writer(&cmd, SITE));
    fs::write(f.repo.join("vepo.toml"), "check_cmd = 5\n").unwrap();
    let out = match paused {
        Some(child) => f.resume_writer(child, SITE),
        None => f.run(&cmd),
    };
    assert_eq!(out.status.code(), Some(6), "{out:?}");
    assert!(
        String::from_utf8_lossy(&out.stderr).contains("INVALID_CONFIG:"),
        "{out:?}"
    );
    assert_eq!(
        vepo_git::current_head(&f.repo).unwrap(),
        before.base.git_oid
    );
    assert_eq!(f.store().resolve("work").unwrap().id, before.id);
    let logs = f.repo.join(".vepo/logs");
    let attempted = logs.exists()
        && fs::read_dir(logs).unwrap().any(|e| {
            e.unwrap()
                .file_name()
                .to_string_lossy()
                .ends_with(".attempt.json")
        });
    assert_eq!(attempted, after_check);
}

#[test]
fn invalid_config_refuses_verified_land_before_launch() {
    refuse_invalid_config(false);
}

#[test]
fn invalid_config_after_success_refuses_verified_land() {
    if !runtime::unavailable() {
        refuse_invalid_config(true);
    }
}
