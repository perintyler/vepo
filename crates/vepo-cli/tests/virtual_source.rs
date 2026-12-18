//! Explicit Linux acceptance gate. Missing FUSE or namespace support must fail.
use serde_json::{json, Value};
use std::{
    collections::HashSet,
    fs,
    io::Write,
    path::Path,
    process::{Command, Output, Stdio},
};

const VEPO: &str = env!("CARGO_BIN_EXE_vepo");
const PYTHON: [&str; 5] = ["/usr/bin/python3", "-IB", "-m", "unittest", "discover"];
const TEST: &str = r#"import json, os, unittest
from pathlib import Path
import sibling

class TestCheckout(unittest.TestCase):
    def test_revision(self):
        self.assertEqual(Path.cwd(), Path('/work'))
        self.assertEqual(Path(sibling.__file__), Path('/work/sibling.py'))
        source = Path(sibling.__file__)
        self.assertEqual(source.read_text(), 'answer = %d\n' % sibling.answer)
        [mount] = [line for line in Path('/proc/self/mountinfo').read_text().splitlines()
                   if line.split()[4] == '/work']
        kind, label = mount.split(' - ')[1].split()[:2]
        self.assertEqual(kind, 'fuse')
        self.assertRegex(label, r'^vepo-[0-9a-f]{16}$')
        self.assertNotIn('HOST_SENTINEL', os.environ)
        self.assertFalse(Path('/tools/pnpm').exists())
        self.assertFalse(Path('node_modules').exists())
        self.assertFalse(Path('.venv').exists())
        self.assertFalse(Path('../host-only').exists())
        self.assertEqual(Path('protected').read_text(), 'safe')
        with self.assertRaises(PermissionError):
            Path('protected').write_text('overwritten')
        dist = Path('dist')
        self.assertFalse(dist.exists())
        dist.mkdir()
        (dist/'result').write_text('private')
        self.assertEqual((dist/'result').read_text(), 'private')
        source.write_text('modified\n')
        self.assertEqual(source.read_text(), 'modified\n')
        print(json.dumps(dict(label=label, answer=sibling.answer,
                              net=os.readlink('/proc/self/ns/net'))))
        self.assertEqual(sibling.answer, 42)
"#;

struct Fixture<'a>(&'a Path);
impl Fixture<'_> {
    fn run(&self, bin: &str, args: &[&str], input: &str, code: i32) -> Output {
        let mut command = Command::new(bin);
        command.env_clear();
        if matches!(args.first(), Some(&"mcp" | &"run")) {
            command.env("VEPO_TRACE_LOG", self.0.join(".diagnostic-trace"));
        }
        let mut child = command
            .args(args)
            .current_dir(self.0)
            .env("PATH", "/usr/bin:/bin")
            .env("HOME", self.0.parent().unwrap())
            .env("GIT_CONFIG_NOSYSTEM", "1")
            .env("HOST_SENTINEL", "private")
            .stdin(Stdio::piped())
            .stdout(Stdio::piped())
            .stderr(Stdio::piped())
            .spawn()
            .unwrap();
        child
            .stdin
            .take()
            .unwrap()
            .write_all(input.as_bytes())
            .unwrap();
        let out = child.wait_with_output().unwrap();
        assert_eq!(out.status.code(), Some(code), "{args:?} {out:?}");
        out
    }
    fn cli(&self, args: &[&str]) -> Value {
        serde_json::from_slice(&self.run(VEPO, args, "", 0).stdout).unwrap()
    }
    fn git(&self, args: &[&str]) -> String {
        String::from_utf8(self.run("git", args, "", 0).stdout).unwrap()
    }
    fn mcp(&self, args: Value) -> Value {
        let rpc = json!({"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"vepo_run","arguments":args}});
        let out = self.run(VEPO, &["mcp"], &format!("{rpc}\n"), 0);
        let reply: Value = serde_json::from_slice(&out.stdout).unwrap();
        let result = &reply["result"];
        assert_ne!(result["isError"], true, "{reply}");
        serde_json::from_str(result["content"][0]["text"].as_str().unwrap()).unwrap()
    }
}

#[test]
#[ignore = "requires Linux, FUSE, bubblewrap, user namespaces and /usr/bin/python3"]
fn virtual_source_python_cli_and_mcp() {
    assert_eq!(std::env::consts::OS, "linux", "Linux proof required");
    let host_net = fs::read_link("/proc/self/ns/net").unwrap();
    let tmp = tempfile::tempdir().unwrap();
    let root = tmp.path().join("project");
    fs::create_dir(&root).unwrap();
    let repo = Fixture(&root);
    repo.git(&["init", "-qb", "main"]);
    fs::write(root.join("test_checkout.py"), TEST).unwrap();
    fs::write(root.join("protected"), "safe").unwrap();
    fs::write(root.join("sibling.py"), "answer = 0\n").unwrap();
    repo.git(&["add", "."]);
    repo.git(&[
        "-c",
        "user.name=Fixture",
        "-c",
        "user.email=test@example.invalid",
        "commit",
        "-qm",
        "base",
    ]);
    let base = repo.git(&["rev-parse", "HEAD"]);
    repo.run(VEPO, &["init"], "", 0);
    let revision = |name: &str, n: &str| {
        repo.run(VEPO, &["new", name], "", 0);
        repo.run(
            VEPO,
            &["edit", name, "sibling.py", "--replace", "0", "--with", n],
            "",
            0,
        );
        repo.cli(&["read", name, "sibling.py", "--json"])["delta_id"]
            .as_str()
            .unwrap()
            .to_owned()
    };
    let pass = revision("pass", "42");
    let fail = revision("fail", "7");
    assert_ne!(pass, fail);
    // Real untracked dependency trees and a host sibling make absence observable.
    fs::create_dir(root.join("node_modules")).unwrap();
    fs::create_dir(root.join(".venv")).unwrap();
    fs::write(root.join("node_modules/host"), "host").unwrap();
    fs::write(root.join(".venv/host"), "host").unwrap();
    fs::write(tmp.path().join("host-only"), "host").unwrap();
    let index = fs::read(root.join(".git/index")).unwrap();
    let mut labels = HashSet::new();
    let mut journal = Vec::new();
    fs::write(root.join(".diagnostic-trace"), "").unwrap();
    let mut inspect = |stdout: &str, stderr: &str, answer: i32| {
        let observed: Value =
            serde_json::from_str(stdout).unwrap_or_else(|_| panic!("{stdout} {stderr}"));
        assert_eq!(observed["answer"], answer);
        assert_ne!(
            observed["net"].as_str().unwrap(),
            host_net.to_str().unwrap()
        );
        let label = observed["label"].as_str().unwrap().to_owned();
        assert!(labels.insert(label.clone()));
        assert!(
            stderr.contains(if answer == 42 {
                "OK"
            } else {
                "AssertionError: 7 != 42"
            }),
            "{stderr}"
        );
        assert!(!root.join("dist").exists());
        assert!(!tmp.path().join("dist").exists());
        assert_eq!(
            fs::read_dir(root.join(".vepo/pnpm-runs")).unwrap().count(),
            0
        );
        let mut digest = blake3::Hasher::new();
        let stderr = stderr.split("[vepo] virtual diagnostic").next().unwrap();
        for bytes in [stdout.as_bytes(), stderr.as_bytes()] {
            digest
                .update(&(bytes.len() as u64).to_le_bytes())
                .update(bytes);
        }
        journal.push(json!({
            "attempt":label, "base":base.trim(), "installation":null, "retired":true,
            "command_digest":blake3::hash(&serde_json::to_vec(&PYTHON).unwrap()).to_string(),
            "output_digest":digest.finalize().to_string(), "draft_digest":null,
            "exit_code": if answer==42 {0} else {1}
        }));
        label
    };
    for (target, id, n, code) in [(pass.as_str(), &pass, 42, 0), ("fail", &fail, 7, 1)] {
        let mut args = vec![
            "run",
            target,
            "--virtual",
            "--no-capture",
            "--readonly",
            "protected",
            "--",
        ];
        args.extend(PYTHON);
        let out = repo.run(VEPO, &args, "", code);
        let stderr = String::from_utf8(out.stderr).unwrap();
        let label = inspect(std::str::from_utf8(&out.stdout).unwrap(), &stderr, n);
        assert!(
            stderr.contains(&format!(
                "delta={id} exit={code} attempt={label} retired=true base={}",
                base.trim()
            )),
            "{stderr}"
        );
    }
    let draft = repo.cli(&["draft", "start", "repair", "--from", "fail"]);
    let token = draft["heads"][0]["token"].as_str().unwrap();
    let edited = repo.run(
        VEPO,
        &["draft", "edit", "repair", "--token", token],
        r#"[{"path":"sibling.py","start_byte":9,"end_byte":10,"content":"42"}]"#,
        0,
    );
    let state: Value = serde_json::from_slice(&edited.stdout).unwrap();
    let token = state["heads"][0]["token"].as_str().unwrap();
    for (target, n, code) in [("repair", 42, 0), (fail.as_str(), 7, 1)] {
        let mut args = json!({"delta":target,"command":PYTHON,"virtual":true,"capture":false,"readonly_paths":["protected"]});
        if target == "repair" {
            args["draft_token"] = json!(token);
        }
        let result = repo.mcp(args);
        assert_eq!(result["delta_id"], fail);
        assert!(result["installation"].is_null());
        let exec = &result["exec"];
        assert_eq!(exec["exit_code"], code, "{exec}");
        let label = inspect(
            exec["stdout"].as_str().unwrap(),
            exec["stderr"].as_str().unwrap(),
            n,
        );
        let receipt = &result["receipt"];
        assert_eq!(receipt["base"], base.trim());
        assert_eq!(receipt["attempt"], label);
        assert_eq!(receipt["retired"], true);
        assert_eq!(receipt["exit_code"], code);
        assert!(receipt["installation"].is_null());
        if target == "repair" {
            assert_eq!(
                receipt["draft_digest"],
                blake3::hash(token.as_bytes()).to_string()
            );
        }
    }
    let trace = fs::read_to_string(root.join(".diagnostic-trace")).unwrap();
    assert!(!trace.contains(token) && !trace.contains("unittest"));
    journal[2]["draft_digest"] = json!(blake3::hash(token.as_bytes()).to_string());
    // Compare the complete durable metadata. Neither output nor argv belongs here.
    let rows = repo.run(
        "/usr/bin/python3",
        &[
            "-IB",
            "-c",
            r#"import sqlite3, json
db = sqlite3.connect("file:.vepo/vepo.db?mode=ro", uri=True)
query = "SELECT delta_id, current_at_exit, metadata FROM virtual_diagnostics ORDER BY id"
print(json.dumps([[d,c,json.loads(m)] for d,c,m in db.execute(query)]))"#,
        ],
        "",
        0,
    );
    let records: Vec<Value> = serde_json::from_slice(&rows.stdout).unwrap();
    assert_eq!(records.len(), 4);
    for (i, receipt) in journal.iter().enumerate() {
        let id = if i == 0 { &pass } else { &fail };
        assert_eq!(records[i], json!([id, 1, receipt]));
    }
    let after = repo.cli(&["draft", "read", "repair", "sibling.py"]);
    assert_eq!(after["heads"][0]["token"], token);
    assert_eq!(after["file"]["content"], "answer = 42\n");
    for (name, id) in [("pass", pass), ("fail", fail)] {
        assert_eq!(
            repo.cli(&["read", name, "sibling.py", "--json"])["delta_id"],
            id
        );
    }
    assert_eq!(fs::read(root.join(".git/index")).unwrap(), index);
    assert_eq!(
        fs::read_to_string(root.join("sibling.py")).unwrap(),
        "answer = 0\n"
    );
    assert_eq!(fs::read_to_string(root.join("protected")).unwrap(), "safe");
}
