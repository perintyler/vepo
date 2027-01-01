use super::*;
#[path = "../common/strict.rs"]
mod runtime;

fn land(f: &Fixture, script: &str) -> (i32, String, String) {
    f.run(
        env!("CARGO_BIN_EXE_vepo"),
        &[
            "land",
            "beta",
            "--require-verified",
            "--verify-cmd",
            script,
            "--json",
        ],
    )
}
#[test]
fn exact_commit_and_direct_replay() {
    let f = Fixture::new();
    let command="test \"$(cat source)\" = base && test \"$(cat marker)\" = beta && test ! -e .git && echo verified";
    let (code, out, err) = land(&f, command);
    if runtime::unavailable() {
        assert_eq!(code, 6);
        return;
    }
    assert_eq!(code, 0, "{err}");
    let result: Value = serde_json::from_str(&out).unwrap();
    let proof = &result["verification"];
    assert_eq!(proof["tree"], f.git(&["rev-parse", "HEAD^{tree}"]).trim());
    assert_eq!(proof["commit"], f.git(&["rev-parse", "HEAD"]).trim());
    assert_eq!(proof["reusable"], false);
    assert_eq!(
        f.ok(&[
            "logs",
            proof["log_id"].as_str().unwrap(),
            "--stream",
            "stdout"
        ]),
        "verified\n"
    );
    let (code, out, _) = f.run(
        "/bin/sh",
        &[
            "-ec",
            "test \"$(cat source)\" = base && test \"$(cat marker)\" = beta && echo verified",
        ],
    );
    assert_eq!((code, out), (0, "verified\n".to_string()));
}
#[test]
fn failed_or_mutating_checks_never_publish() {
    let f = Fixture::new();
    let before = f.head_and_tree();
    for script in [
        "test \"$(cat marker)\" = alpha",
        "echo edit > source; echo base > source",
        "rm source; echo base > source",
        "mv marker hidden; mv hidden marker",
        "touch extra",
        "chmod +x marker",
    ] {
        let (code, _, err) = land(&f, script);
        assert_eq!(code, 6, "{err}");
        assert_eq!(f.head_and_tree(), before);
        assert_eq!(f.ok(&["read", "beta", "marker"]), "beta\n");
    }
}
#[test]
fn host_stat_cache_and_setup_are_insufficient() {
    for f in [
        Fixture::new(),
        Fixture::with_config("setup_cmd = \"echo wrong > marker\"\n"),
    ] {
        let root = f.0.path().join("repo");
        if !fs::read_to_string(root.join("vepo.toml"))
            .unwrap()
            .contains("setup_cmd")
        {
            f.git(&["update-index", "--assume-unchanged", "source"]);
            fs::write(root.join("source"), "host\n").unwrap();
        }
        let before = f.head_and_tree();
        assert_ne!(land(&f, "true").0, 0);
        assert_eq!(f.head_and_tree(), before);
    }
}

#[test]
fn a_deleted_file_and_new_executable_are_exact() {
    use std::os::unix::fs::PermissionsExt;
    let f = Fixture::new();
    let file = f.0.path().join("repo/script");
    fs::write(&file, "#!/bin/sh\necho checked\n").unwrap();
    fs::set_permissions(&file, fs::Permissions::from_mode(0o755)).unwrap();
    f.git(&["add", "script"]);
    f.git(&["commit", "-qm", "script"]);
    f.ok(&["new", "tip"]);
    f.ok(&["rm", "tip", "tracked.log"]);
    let script = "test ! -e tracked.log && test -x script && test \"$(./script)\" = checked";
    let result = f.run(
        env!("CARGO_BIN_EXE_vepo"),
        &["land", "tip", "--require-verified", "--verify-cmd", script],
    );
    if runtime::unavailable() {
        assert_ne!(result.0, 0);
        return;
    }
    assert_eq!(result.0, 0, "{result:?}");
    assert_eq!(f.run("/bin/sh", &["-ec", script]).0, 0);
}

#[test]
fn verified_group_checks_combined_commit_in_selected_order() {
    let f = Fixture::new();
    f.ok(&[
        "edit",
        "alpha",
        "source",
        "--replace",
        "base",
        "--with",
        "changed",
    ]);
    let before = f.head_and_tree();
    let report: Value =
        serde_json::from_str(&f.ok(&["queue", "--json", "beta", "alpha", "--", "true"])).unwrap();
    assert_eq!(report["publication_eligible"], false);
    assert_eq!(report["accepted"], serde_json::json!(["beta", "alpha"]));
    let pins = &report["accepted_delta_ids"];
    let first = format!("beta={}", pins[0].as_str().unwrap());
    let second = format!("alpha={}", pins[1].as_str().unwrap());
    let land = |check: &str| {
        f.run(
            env!("CARGO_BIN_EXE_vepo"),
            &[
                "land",
                "beta",
                "--json",
                "--verified-input",
                &first,
                "--verified-input",
                &second,
                "--expected-head",
                report["pinned_head"].as_str().unwrap(),
                "--expected-branch",
                "main",
                "--require-verified",
                "--verify-cmd",
                check,
            ],
        )
    };

    // A passing queue diagnostic must never override a failing fresh check.
    assert_eq!(land("test \"$(cat source)\" = base").0, 6);
    assert_eq!(f.head_and_tree(), before);
    let (code, stdout, stderr) =
        land("test \"$(cat source)\" = changed && test \"$(cat marker)\" = beta");
    if runtime::unavailable() {
        assert_eq!(code, 6);
        assert_eq!(f.head_and_tree(), before);
        return;
    }
    assert_eq!(code, 0, "{stderr}");
    let result: Value = serde_json::from_str(&stdout).unwrap();
    let proof = &result["verification"];
    assert_eq!(proof["ordered_delta_ids"], *pins);
    assert_eq!(
        proof["candidate_delta_id"].as_str().unwrap().len(),
        vepo_core::DELTA_ID_LEN
    );
    assert_eq!(proof["commit"], f.git(&["rev-parse", "HEAD"]).trim());
    assert_eq!(proof["commit"], result["commit_oid"]);
    assert_eq!(proof["tree"], f.git(&["rev-parse", "HEAD^{tree}"]).trim());
    assert_eq!(proof["head"], report["pinned_head"]);
    assert_eq!(proof["reusable"], false);
    assert_eq!(f.git(&["show", "HEAD:source"]), "changed\n");
    assert_eq!(f.git(&["show", "HEAD:marker"]), "beta\n");
    assert_eq!(result["ref_deleted"], false);
}

#[test]
fn verified_group_refuses_unpinned_or_stale_selection() {
    let f = Fixture::new();
    let before = f.head_and_tree();
    let head = f.git(&["rev-parse", "HEAD"]);
    let store = vepo_core::VepoStore::open_readonly(f.0.path().join("repo")).unwrap();
    let a = format!("alpha={}", store.resolve("alpha").unwrap().id);
    let b = format!("beta={}", store.resolve("beta").unwrap().id);
    let run = |first: &str, second: &str, extra: &[&str]| {
        let mut args = vec![
            "land",
            "alpha",
            "--verified-input",
            first,
            "--verified-input",
            second,
            "--expected-head",
            head.trim(),
            "--expected-branch",
            "main",
        ];
        args.extend_from_slice(extra);
        f.run(env!("CARGO_BIN_EXE_vepo"), &args)
    };
    assert_ne!(run(&a, &b, &[]).0, 0);
    let verify = ["--require-verified", "--verify-cmd", "true"];
    assert_ne!(run(&b, &a, &verify).0, 0);
    assert_ne!(run(&a, &a, &verify).0, 0);
    assert_ne!(run(&a, "beta=12345678", &verify).0, 0);
    f.ok(&[
        "edit",
        "beta",
        "marker",
        "--replace",
        "beta",
        "--with",
        "later",
    ]);
    assert_eq!(run(&a, &b, &verify).0, 4);
    assert_eq!(f.head_and_tree(), before);
}
