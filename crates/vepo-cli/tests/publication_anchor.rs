#![cfg(unix)]

use serde_json::{json, Value};
use std::{fs, os::unix::fs::PermissionsExt, process::Command};
use vepo_core::{Delta, DeltaOp, OpKind, OpTier, Provenance, VepoStore};

const VEPO: &str = env!("CARGO_BIN_EXE_vepo");
const FILE: &str = "x.txt";

struct Repo(tempfile::TempDir);

impl Repo {
    fn new(contents: &str) -> Self {
        let r = Self(tempfile::tempdir().unwrap());
        r.run("git", &["init", "-qb", "main"]);
        r.commit(contents);
        r.run(VEPO, &["init"]);
        r.run(VEPO, &["new", "base"]);
        r
    }

    fn run(&self, bin: &str, args: &[&str]) -> String {
        let out = Command::new(bin)
            .current_dir(self.0.path())
            .args(args)
            .env_clear()
            .env("PATH", std::env::var_os("PATH").unwrap())
            .env("HOME", self.0.path())
            .env("GIT_CONFIG_NOSYSTEM", "1")
            .env("GIT_AUTHOR_NAME", "Fixture")
            .env("GIT_AUTHOR_EMAIL", "fixture@example.invalid")
            .env("GIT_COMMITTER_NAME", "Fixture")
            .env("GIT_COMMITTER_EMAIL", "fixture@example.invalid")
            .output()
            .unwrap();
        assert!(out.status.success(), "{args:?}: {out:?}");
        String::from_utf8(out.stdout).unwrap()
    }

    fn commit(&self, contents: &str) {
        let path = self.0.path().join(FILE);
        fs::write(&path, contents).unwrap();
        fs::set_permissions(path, fs::Permissions::from_mode(0o755)).unwrap();
        self.run("git", &["add", FILE]);
        self.run("git", &["commit", "-qm", "fixture"]);
    }

    fn json(&self, args: &[&str]) -> Value {
        serde_json::from_str(&self.run(VEPO, args)).unwrap()
    }

    fn publish_first_line(&self) {
        let start = self.json(&["draft", "start", "work", "--from", "base"]);
        let edits = json!([{"path":FILE,"start_line":1,"end_line":1,"content":"CHANGED\n"}]);
        let input = ".git/edits.json";
        fs::write(self.0.path().join(input), edits.to_string()).unwrap();
        let edit = self.json(&[
            "draft",
            "edit",
            "work",
            "--token",
            start["heads"][0]["token"].as_str().unwrap(),
            "--edits",
            input,
        ]);
        self.run(
            VEPO,
            &[
                "draft",
                "publish",
                "work",
                "saved",
                "--token",
                edit["heads"][0]["token"].as_str().unwrap(),
            ],
        );
    }

    fn assert_read(&self, target: &str, expected: &str) {
        let read = self.json(&["read", target, FILE, "--json"]);
        assert_eq!(read["content"], expected);
        assert_eq!(read["executable"], true);
    }

    fn rebase(&self, upstream: &str) -> Delta {
        self.commit(upstream);
        self.run(VEPO, &["rebase", "saved", "--onto", "HEAD"]);
        assert_eq!(
            fs::read_to_string(self.0.path().join(FILE)).unwrap(),
            upstream
        );
        let delta = VepoStore::open(self.0.path())
            .unwrap()
            .resolve("saved")
            .unwrap();
        assert_eq!(
            delta.base.git_oid,
            self.run("git", &["rev-parse", "HEAD"]).trim()
        );
        delta
    }

    fn assert_ambiguous(&self, upstream: &str) {
        let saved = VepoStore::open(self.0.path())
            .unwrap()
            .resolve("saved")
            .unwrap();
        assert_eq!(saved.ops.len(), 1);
        assert!(matches!(saved.ops[0].op, OpKind::ReplaceAnchor { .. }));
        let rebased = self.rebase(upstream);
        assert!(rebased.ops.is_empty());
        assert_eq!(rebased.conflicts.len(), 1);
        let conflict = &rebased.conflicts[0];
        assert_eq!(conflict.path, FILE);
        assert_eq!(conflict.sides.len(), 1);
        assert_eq!(conflict.sides[0].delta_id, saved.id);
        assert_eq!(conflict.sides[0].op, saved.ops[0]);
    }
}

#[test]
fn publication_anchor_overlapping_positions_conflict() {
    let r = Repo::new("same\nsame\n");
    r.publish_first_line();
    r.assert_read("saved", "CHANGED\nsame\n");
    // The two-line anchor can start at byte 0 or 5 in the new source.
    r.assert_ambiguous("same\nsame\nsame\n");
}

#[test]
fn publication_anchor_unique_shift_preserves_executable_and_upstream_edits() {
    let r = Repo::new("same\nsame\n");
    r.publish_first_line();
    let delta = r.rebase("prefix\nsame\nsame\nsuffix\n");
    assert!(delta.conflicts.is_empty());
    r.assert_read("saved", "prefix\nCHANGED\nsame\nsuffix\n");
}

fn historical_delta() -> (Repo, Delta) {
    let r = Repo::new(&"same\n".repeat(4));
    // The original lifter accepted three lines of context + target on four
    // identical lines. Construct its stored payload independently of today's lifter.
    let store = VepoStore::open(r.0.path()).unwrap();
    let base = store.resolve("base").unwrap();
    let legacy = DeltaOp {
        path: FILE.into(),
        key: "hunk:0..1".into(),
        tier: OpTier::Anchored,
        op: OpKind::ReplaceAnchor {
            anchor_before: String::new(),
            target: "same\n".into(),
            anchor_after: "same\nsame\n".into(),
            replacement: "CHANGED\n".into(),
        },
    };
    let saved = store
        .create_root_delta(
            "saved",
            base.base,
            vec![legacy],
            Provenance::new("fixture", "historical anchor"),
            false,
        )
        .unwrap();
    (r, saved)
}

#[test]
fn publication_anchor_historical_delta_reads_exact_base_but_rejects_ambiguous_replay() {
    let (r, saved) = historical_delta();
    let expected = "CHANGED\nsame\nsame\nsame\n";
    r.assert_read("saved", expected);
    r.assert_ambiguous(&"same\n".repeat(5));
    r.assert_read(saved.id.as_str(), expected);
}

#[test]
fn publication_anchor_historical_delta_survives_upstream_mode_change() {
    let (r, _) = historical_delta();
    fs::set_permissions(r.0.path().join(FILE), fs::Permissions::from_mode(0o644)).unwrap();
    r.run("git", &["update-index", "--chmod=-x", FILE]);
    r.run("git", &["commit", "-qm", "mode only"]);
    r.run(VEPO, &["rebase", "saved", "--onto", "HEAD"]);
    let read = r.json(&["read", "saved", FILE, "--json"]);
    assert_eq!(read["content"], "CHANGED\nsame\nsame\nsame\n");
    assert_eq!(read["executable"], false);
}
