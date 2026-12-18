//! Verify the CLI across the producer barrier and the actual Linux FUSE mount.
#![cfg(unix)]

use serde_json::{json, Value};
use std::{
    fs,
    io::Write,
    process::{Command, Stdio},
};

const VEPO: &str = env!("CARGO_BIN_EXE_vepo");
struct Fixture(tempfile::TempDir);

impl Fixture {
    fn run(&self, bin: &str, args: &[&str], body: &str, ok: bool) -> String {
        let mut cmd = Command::new(bin)
            .args(args)
            .current_dir(self.0.path())
            .env_clear()
            .env("PATH", std::env::var_os("PATH").unwrap())
            .env("HOME", self.0.path())
            .env("VEPO_DATA_DIR", self.0.path().join("data"))
            .env("GIT_CONFIG_NOSYSTEM", "1")
            .stdin(Stdio::piped())
            .stdout(Stdio::piped())
            .stderr(Stdio::piped())
            .spawn()
            .unwrap();
        cmd.stdin
            .take()
            .unwrap()
            .write_all(body.as_bytes())
            .unwrap();
        let out = cmd.wait_with_output().unwrap();
        assert!(
            out.status.code().is_some() && out.status.success() == ok,
            "{args:?} {out:?}"
        );
        String::from_utf8(out.stdout).unwrap()
    }

    fn new() -> (Self, Value) {
        let repo = Self(tempfile::tempdir().unwrap());
        fs::create_dir(repo.0.path().join("build")).unwrap();
        fs::write(repo.0.path().join("build/base"), "base").unwrap();
        repo.run("git", &["init", "-qb", "main"], "", true);
        repo.run("git", &["add", "build/base"], "", true);
        repo.run(
            "git",
            &[
                "-c",
                "user.name=Test",
                "-c",
                "user.email=t@example.invalid",
                "commit",
                "-qm",
                "base",
            ],
            "",
            true,
        );
        repo.run(VEPO, &["init"], "", true);
        let edit = |name: &str, path: &str| {
            repo.run(VEPO, &["new", name], "", true);
            repo.run(VEPO, &["edit", name, path, "--stdin"], name, true);
            let out = repo.run(VEPO, &["read", name, path, "--json"], "", true);
            serde_json::from_str::<Value>(&out).unwrap()["delta_id"].clone()
        };
        let id = edit("seed", "build/base");
        let mut checks = vec![json!({"key":"produce","inputs":[id],
            "argv":["sh","-ec","test ! -e variant; mkdir build/out; cp build/base build/out/result; touch build/private"]})];
        for key in ["one", "two"] {
            let extra = edit(key, "variant");
            checks.push(json!({"key":key,"inputs":[id,extra],
                "argv":["/usr/bin/python3","-IB","-c",CONSUMER,key]}));
        }
        (repo, json!({"generation":1,"checks":checks}))
    }

    fn batch(&self, frames: &str, ok: bool) -> Vec<Value> {
        let out = self.run(
            VEPO,
            &["live", "--artifact-dir", "build/out", "--jobs", "2"],
            frames,
            ok,
        );
        assert!(!self.0.path().join("build/out").exists());
        assert!(!self.0.path().join("build/private").exists());
        assert_eq!(
            fs::read_to_string(self.0.path().join("build/base")).unwrap(),
            "base"
        );
        out.lines()
            .map(|line| serde_json::from_str(line).unwrap())
            .collect()
    }
}

const CONSUMER: &str = r#"
import sys
from pathlib import Path
assert Path.cwd() == Path('/work')
[mount] = [line for line in Path('/proc/self/mountinfo').read_text().splitlines() if line.split()[4] == '/work']
assert ' - fuse vepo-' in mount
assert Path('variant').read_text() == sys.argv[1]
result = Path('build/out/result')
assert result.read_text() == 'seed'
for op in [lambda: result.open("r+b"), lambda: result.write_text('bad'), result.unlink,
           lambda: result.parent.joinpath('new').touch(), lambda: Path('build').rename('gone')]:
    try:
        op()
    except PermissionError:
        pass
    else:
        raise AssertionError('mutable artifact')
assert result.read_text() == 'seed'
with Path('build/private').open('x') as f:
    f.write(sys.argv[1])
assert Path('build/private').read_text() == sys.argv[1]
"#;

#[test]
fn virtual_source_artifact_rejects_unrelated_or_multiple_snapshots_before_launch() {
    let (repo, frame) = Fixture::new();
    let mut unrelated = frame.clone();
    unrelated["checks"][2]["inputs"]
        .as_array_mut()
        .unwrap()
        .remove(0);
    let mut policy = frame.clone();
    policy["checks"][1]["readonly_paths"] = json!(["variant"]);
    let mut second = frame.clone();
    second["generation"] = json!(2);
    for frames in [
        unrelated.to_string(),
        policy.to_string(),
        format!("{frame}\n{second}\n"),
    ] {
        let events = repo.batch(&frames, false);
        assert!(events.iter().all(|e| e["event"] != "started"), "{events:?}");
    }
}

#[cfg(target_os = "linux")]
#[test]
#[ignore = "requires Linux FUSE and bubblewrap"]
fn virtual_source_artifact_publishes_after_retirement_only() {
    let (repo, frame) = Fixture::new();
    let mut broken = frame.clone();
    broken["checks"][0]["argv"] = json!([
        "sh",
        "-ec",
        "mkdir build/out; touch build/out/result; exit 17"
    ]);
    let events = repo.batch(&broken.to_string(), false);
    assert!(
        events.iter().any(|e| e["event"] == "failed"
            && e["key"] == "produce"
            && e["diagnostic"]["exec"]["exit_code"] == 17),
        "{events:?}"
    );
    assert!(
        events
            .iter()
            .all(|e| e["event"] != "started" || e["key"] == "produce"),
        "{events:?}"
    );

    let events = repo.batch(&frame.to_string(), true);
    assert_eq!(events[2]["event"], "finished", "{events:?}");
    assert_eq!(events[2]["key"], "produce");
    let artifact = &events[2]["diagnostic"]["receipt"]["artifact"];
    assert_eq!(artifact["path"], "build/out");
    assert_eq!(artifact["producer"], frame["checks"][0]["inputs"][0]);
    assert_eq!(artifact["digest"].as_str().unwrap().len(), 64);
    let mut attempts = std::collections::HashSet::new();
    for check in frame["checks"].as_array().unwrap() {
        let done = events
            .iter()
            .find(|e| e["event"] == "finished" && e["key"] == check["key"])
            .unwrap();
        assert_eq!(done["inputs"], check["inputs"]);
        assert_eq!(done["diagnostic"]["delta_id"], done["integrated"]);
        let receipt = &done["diagnostic"]["receipt"];
        assert_eq!(&receipt["artifact"], artifact);
        assert_eq!(receipt["retired"], true);
        assert!(attempts.insert(receipt["attempt"].as_str().unwrap()));
    }
    assert_eq!(events.last().unwrap()["success"], true);
    assert!(fs::read_dir(repo.0.path().join(".vepo/pnpm-runs"))
        .unwrap()
        .next()
        .is_none());
}
