//! `vepo status` must describe each Delta's base by Git ancestry, never advise an action that
//! would replace valid edits, and must not report `0 ops` as if nothing were pending while a
//! Slot holds unsaved edits. `vepo rebase` must refuse to re-anchor a Delta whose base is not
//! behind the target instead of turning valid edits into false conflicts.
#![cfg(unix)]

use serde_json::Value;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};
use tempfile::TempDir;

struct Fixture {
    _tmp: TempDir,
    repo: PathBuf,
    home: PathBuf,
    skeleton_dir: PathBuf,
    index_dir: PathBuf,
    leased: Vec<String>,
}

impl Fixture {
    fn new() -> Self {
        let tmp = TempDir::new().unwrap();
        let root = tmp.path().canonicalize().unwrap();
        let fx = Self {
            repo: root.join("repo"),
            home: root.join("home"),
            skeleton_dir: root.join("skeletons"),
            index_dir: root.join("index"),
            leased: Vec::new(),
            _tmp: tmp,
        };
        for dir in [&fx.repo, &fx.home, &fx.skeleton_dir, &fx.index_dir] {
            fs::create_dir_all(dir).unwrap();
        }
        fx.git(&["init", "-q", "-b", "main"]);
        fx.git(&["config", "user.email", "status@vepo.test"]);
        fx.git(&["config", "user.name", "vepo"]);
        fx
    }

    fn git(&self, args: &[&str]) -> String {
        let out = Command::new("git")
            .args(args)
            .current_dir(&self.repo)
            .output()
            .unwrap();
        assert!(
            out.status.success(),
            "git {args:?} failed: {}",
            String::from_utf8_lossy(&out.stderr)
        );
        String::from_utf8_lossy(&out.stdout).trim().to_string()
    }

    fn commit(&self, file: &str, body: &str) -> String {
        let p = self.repo.join(file);
        if let Some(parent) = p.parent() {
            fs::create_dir_all(parent).unwrap();
        }
        fs::write(&p, body).unwrap();
        self.git(&["add", file]);
        self.git(&["commit", "-q", "-m", file]);
        self.git(&["rev-parse", "HEAD"])
    }

    fn command(&self, args: &[&str]) -> Command {
        let mut cmd = Command::new(env!("CARGO_BIN_EXE_vepo"));
        cmd.args(args)
            .current_dir(&self.repo)
            .env("HOME", &self.home)
            .env("VEPO_DATA_DIR", self.home.join("vepo-data"))
            .env("VEPO_CACHE_DIR", self.home.join("vepo-cache"))
            .env("VEPO_SKELETON_DIR", &self.skeleton_dir)
            .env("VEPO_INDEX_DIR", &self.index_dir)
            .env("VEPO_LEASE_AUTOSAVE_SECS", "0");
        for name in [
            "VEPO_BASE",
            "VEPO_TASK",
            "VEPO_DELTA",
            "VEPO_SLOT",
            "VEPO_SLOT_DIR",
            "VEPO_LEASE_SOCK",
        ] {
            cmd.env_remove(name);
        }
        cmd
    }

    fn vepo(&self, args: &[&str]) -> (i32, String, String) {
        let out = self
            .command(args)
            .stdin(Stdio::null())
            .output()
            .unwrap_or_else(|e| panic!("vepo {args:?} failed to spawn: {e}"));
        (
            out.status.code().unwrap_or(-1),
            String::from_utf8_lossy(&out.stdout).to_string(),
            String::from_utf8_lossy(&out.stderr).to_string(),
        )
    }

    fn vepo_ok(&self, args: &[&str]) -> String {
        let (rc, out, err) = self.vepo(args);
        assert_eq!(
            rc, 0,
            "vepo {args:?} failed\nstdout:\n{out}\nstderr:\n{err}"
        );
        out
    }

    fn status_json(&self) -> Value {
        serde_json::from_str(&self.vepo_ok(&["status", "--json"])).unwrap()
    }

    fn delta_json(status: &Value, name: &str) -> Value {
        status["deltas"]
            .as_array()
            .unwrap()
            .iter()
            .find(|d| d["name"] == name)
            .unwrap_or_else(|| panic!("no delta `{name}`: {status}"))
            .clone()
    }

    /// The `vepo status` text line for Delta `name`.
    fn status_line(text: &str, name: &str) -> String {
        text.lines()
            .find(|l| l.split_whitespace().next() == Some(name))
            .unwrap_or_else(|| panic!("no status line for `{name}`:\n{text}"))
            .to_string()
    }
}

impl Drop for Fixture {
    fn drop(&mut self) {
        for delta in self.leased.clone() {
            let _ = self.vepo(&["lease", "end", &delta, "--no-capture"]);
        }
    }
}

/// History used by the ancestry tests (HEAD = `main` at c1):
///
/// ```text
/// c0 -- c1 (main, HEAD) -- u1 (upstream: adds c.txt)
///   \-- s1 (side: adds s.txt)
/// o1 (orphan, unrelated history)
/// ```
///
/// One Delta per relation, each with one valid edit.
fn ancestry_fixture() -> Fixture {
    let fx = Fixture::new();
    let c0 = fx.commit("a.txt", "a0\n");
    fx.commit("b.txt", "b1\n");
    fx.git(&["checkout", "-q", "-b", "upstream"]);
    fx.commit("c.txt", "c\n");
    fx.git(&["checkout", "-q", "-b", "side", &c0]);
    fx.commit("s.txt", "s\n");
    fx.git(&["checkout", "-q", "--orphan", "orphan"]);
    fx.git(&["rm", "-rf", "-q", "."]);
    fx.commit("o.txt", "o\n");
    fx.git(&["checkout", "-q", "-f", "main"]);
    fx.vepo_ok(&["init"]);

    fx.vepo_ok(&["new", "same"]);
    fx.vepo_ok(&["edit", "same", "a.txt", "--replace", "a0", "--with", "same"]);
    fx.vepo_ok(&["new", "behind", "--base", &c0]);
    fx.vepo_ok(&[
        "edit",
        "behind",
        "a.txt",
        "--replace",
        "a0",
        "--with",
        "behind",
    ]);
    fx.vepo_ok(&["new", "ahead", "--base", "upstream"]);
    fx.vepo_ok(&["edit", "ahead", "c.txt", "--replace", "c", "--with", "C2"]);
    fx.vepo_ok(&["new", "diverged", "--base", "side"]);
    fx.vepo_ok(&[
        "edit",
        "diverged",
        "s.txt",
        "--replace",
        "s",
        "--with",
        "S2",
    ]);
    fx.vepo_ok(&["new", "unrelated", "--base", "orphan"]);
    fx.vepo_ok(&[
        "edit",
        "unrelated",
        "o.txt",
        "--replace",
        "o",
        "--with",
        "O2",
    ]);
    fx
}

#[test]
fn status_text_classifies_base_by_ancestry_and_only_advises_rebase_when_behind() {
    let fx = ancestry_fixture();
    let text = fx.vepo_ok(&["status"]);

    let same = Fixture::status_line(&text, "same");
    assert!(
        !same.contains("rebase") && !same.contains("behind"),
        "{same}"
    );

    let behind = Fixture::status_line(&text, "behind");
    assert!(behind.contains("1 commit behind HEAD"), "{behind}");
    assert!(behind.contains("vepo rebase behind"), "{behind}");

    let ahead = Fixture::status_line(&text, "ahead");
    assert!(ahead.contains("1 commit ahead of HEAD"), "{ahead}");
    assert!(
        !ahead.contains("vepo rebase"),
        "must not advise rebase: {ahead}"
    );
    assert!(!ahead.contains("behind HEAD"), "{ahead}");

    let diverged = Fixture::status_line(&text, "diverged");
    assert!(diverged.contains("diverged from HEAD"), "{diverged}");
    assert!(
        !diverged.contains("vepo rebase"),
        "must not advise rebase: {diverged}"
    );

    let unrelated = Fixture::status_line(&text, "unrelated");
    assert!(unrelated.contains("no history with HEAD"), "{unrelated}");
    assert!(
        !unrelated.contains("vepo rebase"),
        "must not advise rebase: {unrelated}"
    );
}

#[test]
fn status_json_reports_base_relation_and_behind_head_only_when_behind() {
    let fx = ancestry_fixture();
    let status = fx.status_json();
    let cases = [
        ("same", "same", false, Some(0), Some(0)),
        ("behind", "behind", true, Some(0), Some(1)),
        ("ahead", "ahead", false, Some(1), Some(0)),
        ("diverged", "diverged", false, Some(1), Some(1)),
        ("unrelated", "unrelated", false, None, None),
    ];
    for (name, relation, behind, ahead_n, behind_n) in cases {
        let d = Fixture::delta_json(&status, name);
        assert_eq!(d["base_relation"], relation, "{name}: {d}");
        assert_eq!(d["behind_head"], behind, "{name}: {d}");
        assert_eq!(d["rebase_recommended"], behind, "{name}: {d}");
        assert_eq!(
            d["base_commits_ahead"].as_u64(),
            ahead_n.map(|n| n as u64),
            "{name}: {d}"
        );
        assert_eq!(
            d["base_commits_behind"].as_u64(),
            behind_n.map(|n| n as u64),
            "{name}: {d}"
        );
        // Existing fields keep their meaning.
        assert_eq!(d["ops"], 1, "{name}: {d}");
        assert_eq!(d["landed"], false, "{name}: {d}");
        // No Slot open: nothing to ask, so unsaved is not claimed to be 0.
        assert_eq!(d["unsaved_state"], "no_slot", "{name}: {d}");
        assert!(d["unsaved_changes"].is_null(), "{name}: {d}");
    }
    assert_eq!(status["unreachable_slots"], serde_json::json!([]));
}

#[test]
fn rebase_refuses_when_base_is_ahead_diverged_or_unrelated_and_keeps_the_edit() {
    let fx = ancestry_fixture();
    for (name, path, want, needle) in [
        ("ahead", "c.txt", "C2\n", "ahead of"),
        ("diverged", "s.txt", "S2\n", "diverged"),
        ("unrelated", "o.txt", "O2\n", "no history"),
    ] {
        let before = Fixture::delta_json(&fx.status_json(), name)["id"].clone();
        let (rc, out, err) = fx.vepo(&["rebase", name]);
        assert_ne!(
            rc, 0,
            "rebase {name} must refuse\nstdout:\n{out}\nstderr:\n{err}"
        );
        assert!(err.contains(needle), "rebase {name}: {err}");
        assert!(!out.contains("CONFLICT"), "rebase {name}: {out}");
        let after = Fixture::delta_json(&fx.status_json(), name);
        assert_eq!(after["id"], before, "rebase {name} must not move the ref");
        assert_eq!(after["conflicts"], 0, "{after}");
        assert_eq!(fx.vepo_ok(&["read", name, path]), want);
    }

    // Equal: a no-op with an explanation, exit 0.
    let out = fx.vepo_ok(&["rebase", "same"]);
    assert!(out.contains("already anchored"), "{out}");

    // Behind: the meaningful case still works.
    let out = fx.vepo_ok(&["rebase", "behind"]);
    assert!(out.contains("0 conflicts"), "{out}");
    let d = Fixture::delta_json(&fx.status_json(), "behind");
    assert_eq!(d["base_relation"], "same", "{d}");
    assert_eq!(fx.vepo_ok(&["read", "behind", "b.txt"]), "b1\n");

    // `--force` still re-anchors when the user asks for it explicitly.
    let (rc, _, err) = fx.vepo(&["rebase", "diverged", "--force"]);
    assert_eq!(rc, 0, "{err}");
}

#[test]
fn guarded_rebase_receipts_preserve_exact_bytes_and_noop_history() {
    let fx = Fixture::new();
    let base = fx.commit("a.txt", "initial\n");
    let head = fx.commit("b.txt", "upstream\n");
    fx.vepo_ok(&["init"]);
    fx.vepo_ok(&["new", "work", "--base", &base]);
    fx.vepo_ok(&[
        "edit",
        "work",
        "a.txt",
        "--replace",
        "initial",
        "--with",
        "edited",
    ]);
    let history = || -> Value {
        serde_json::from_str(&fx.vepo_ok(&["op", "log", "--ref", "work", "--json"])).unwrap()
    };
    let rebase = |pin: &str| -> Value {
        serde_json::from_str(&fx.vepo_ok(&["rebase", "work", "--expected-delta-id", pin, "--json"]))
            .unwrap()
    };
    let before = history();
    let old = before[0]["new_delta_id"].as_str().unwrap();
    assert_eq!(old.len(), 64);
    let receipt = rebase(old);
    let after = history();
    let current = after[0]["new_delta_id"].as_str().unwrap();
    assert_eq!(current.len(), 64);
    assert_ne!(old, current);
    assert_eq!(
        receipt,
        serde_json::json!({
            "target":"work","previous_delta_id":old,"delta_id":current,
            "base_oid":head,"changed":true,"conflicts":0
        })
    );
    assert_eq!(fx.vepo_ok(&["read", current, "a.txt"]), "edited\n");
    assert_eq!(fx.vepo_ok(&["read", current, "b.txt"]), "upstream\n");

    // The stale caller must fail even though the new head already matches,
    // and even when explicitly overriding ancestry checks.
    let reject = |target: &str, pin: &str, extra: &[&str], code: i32, reason: &str| {
        let mut args = vec!["rebase", target, "--expected-delta-id", pin, "--json"];
        args.extend_from_slice(extra);
        let (rc, out, err) = fx.vepo(&args);
        assert_eq!(rc, code, "{args:?}: {out} {err}");
        assert!(
            out.is_empty() && err.contains(reason),
            "{args:?}: {out} {err}"
        );
    };
    reject("work", old, &[], 1, "STALE_READ");
    reject("work", old, &["--force", "--onto", &base], 1, "STALE_READ");
    reject("work", &current[..8], &[], 1, "STALE_READ");
    reject(current, current, &[], 2, "IMMUTABLE_TARGET");
    assert_eq!(
        rebase(current),
        serde_json::json!({
            "target":"work","previous_delta_id":current,"delta_id":current,
            "base_oid":head,"changed":false,"conflicts":0
        })
    );
    assert_eq!(history(), after);
    assert_eq!(
        Fixture::delta_json(&fx.status_json(), "work")["id"],
        current
    );
}

#[test]
fn rebase_landed_requires_the_exact_ancestor_tree_and_preserves_the_remaining_work() {
    use std::os::unix::fs::PermissionsExt;
    let fx = Fixture::new();
    for path in ["tool", "reverted", "independent", "unrelated"] {
        fs::write(fx.repo.join(path), "original\n").unwrap();
    }
    fs::set_permissions(fx.repo.join("tool"), fs::Permissions::from_mode(0o755)).unwrap();
    fx.git(&["add", "."]);
    fx.git(&["commit", "-qm", "base"]);
    fx.vepo_ok(&["init"]);
    let edit = |name: &str, path: &str, from: &str, to: &str| {
        fx.vepo_ok(&["edit", name, path, "--replace", from, "--with", to]);
    };
    let id = |name: &str| {
        vepo_core::VepoStore::open_readonly(&fx.repo)
            .unwrap()
            .resolve(name)
            .unwrap()
            .id
            .0
    };
    // A sibling produces exactly the same tree by editing in reverse order.
    for (name, paths) in [
        ("work", ["tool", "reverted"]),
        ("sibling", ["reverted", "tool"]),
    ] {
        fx.vepo_ok(&["new", name]);
        for path in paths {
            edit(name, path, "original", "landed");
        }
    }
    let parent = id("work");
    let sibling = id("sibling");
    assert_ne!(parent, sibling);
    edit("work", "tool", "landed", "child");
    edit("work", "reverted", "landed", "original");
    edit("work", "independent", "original", "new");
    let child = id("work");

    // Land only the earlier revision while work still points at its descendant.
    fx.vepo_ok(&[
        "land",
        &parent,
        "--expected-delta-id",
        &parent,
        "-m",
        "partial",
    ]);
    let landed = fx.git(&["rev-parse", "HEAD"]);
    assert_eq!(fx.git(&["show", "HEAD:tool"]), "landed");
    assert_eq!(fx.git(&["show", "HEAD:reverted"]), "landed");
    assert!(fx.git(&["ls-tree", "HEAD", "tool"]).starts_with("100755 "));

    let history = || fx.vepo_ok(&["op", "log", "--ref", "work", "--json"]);
    let before = history();
    let reject = |ancestor: &str, onto: &str, extra: &[&str]| {
        let mut args = vec![
            "rebase", "work", "--landed", ancestor, "--onto", onto, "--json",
        ];
        args.extend_from_slice(extra);
        let (rc, out, err) = fx.vepo(&args);
        assert_ne!(rc, 0, "{args:?}: {out}");
        assert!(out.is_empty(), "{args:?}: {out} {err}");
        assert_eq!(id("work"), child);
        assert_eq!(history(), before);
    };
    let guard = ["--expected-delta-id", child.as_str()];
    reject(&parent, &landed, &[]);
    reject(
        &parent,
        &landed,
        &["--expected-delta-id", &child, "--force"],
    );
    reject(&parent, &landed, &["--expected-delta-id", &parent]);
    reject(&parent[..8], &landed, &guard);
    reject(&sibling, &landed, &guard);

    // This root has the landed tree but no parents. A local replacement makes
    // ordinary Git traversal report the original base as its parent.
    let tree = fx.git(&["rev-parse", "HEAD^{tree}"]);
    let orphan = fx.git(&["commit-tree", &tree, "-m", "unrelated root"]);
    fx.git(&["replace", &orphan, &landed]);
    assert_eq!(
        fx.git(&[
            "--no-replace-objects",
            "rev-list",
            "--parents",
            "-1",
            &orphan
        ]),
        orphan
    );
    fx.git(&["merge-base", "--is-ancestor", "HEAD^", &orphan]);
    reject(&parent, &orphan, &guard);
    fx.git(&["replace", "-d", &orphan]);

    // A mode-only difference or an unrelated edit invalidates tree equality.
    fx.git(&["update-index", "--chmod=-x", "tool"]);
    fx.git(&["commit", "-qm", "mode only"]);
    assert!(fx.git(&["ls-tree", "HEAD", "tool"]).starts_with("100644 "));
    reject(&parent, "HEAD", &guard);
    fx.git(&["update-index", "--chmod=+x", "tool"]);
    let drift = fx.commit("unrelated", "upstream\n");
    assert_eq!(
        fx.git(&["diff", "--name-only", &landed, &drift]),
        "unrelated"
    );
    reject(&parent, &drift, &guard);

    let out = fx.vepo_ok(&[
        "rebase",
        "work",
        "--landed",
        &parent,
        "--onto",
        &landed,
        "--expected-delta-id",
        &child,
        "--json",
    ]);
    let receipt: Value = serde_json::from_str(&out).unwrap();
    let saved = id("work");
    assert_ne!(saved, child);
    assert_eq!(
        receipt,
        serde_json::json!({
            "target":"work","previous_delta_id":child,"delta_id":saved,
            "base_oid":landed,"changed":true,"conflicts":0,"landed_delta_id":parent
        })
    );
    for (path, bytes) in [
        ("tool", "child\n"),
        ("reverted", "original\n"),
        ("independent", "new\n"),
        ("unrelated", "original\n"),
    ] {
        let file: Value =
            serde_json::from_str(&fx.vepo_ok(&["read", &saved, path, "--json"])).unwrap();
        assert_eq!(file["content"], bytes, "{path}");
        assert_eq!(file["executable"], path == "tool", "{path}");
    }
    assert_eq!(fx.git(&["rev-parse", "HEAD"]), drift);
}

#[test]
fn land_explains_a_base_ahead_of_head_instead_of_advising_rebase() {
    let fx = ancestry_fixture();
    let (rc, _, err) = fx.vepo(&["land", "ahead", "-m", "x"]);
    assert_ne!(rc, 0);
    assert!(err.contains("ahead of HEAD"), "{err}");
    assert!(!err.contains("vepo rebase"), "{err}");

    let (rc, _, err) = fx.vepo(&["land", "behind", "-m", "x"]);
    assert_ne!(rc, 0);
    assert!(err.contains("vepo rebase behind --onto HEAD"), "{err}");
}

fn mcp_status(fx: &Fixture) -> Value {
    mcp_status_with(fx, serde_json::json!({}))
}

fn mcp_status_with(fx: &Fixture, arguments: Value) -> Value {
    use std::io::Write;
    let request = serde_json::json!({
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": { "name": "vepo_status", "arguments": arguments },
    });
    let mut child = fx
        .command(&["mcp"])
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .unwrap();
    writeln!(child.stdin.take().unwrap(), "{request}").unwrap();
    let out = child.wait_with_output().unwrap();
    let stdout = String::from_utf8_lossy(&out.stdout);
    let resp: Value = serde_json::from_str(stdout.lines().next().unwrap()).unwrap();
    let text = resp["result"]["content"][0]["text"].as_str().unwrap();
    serde_json::from_str(text).unwrap()
}

#[test]
fn tracked_database_name_does_not_redirect_cli_or_mcp_reads() {
    let fx = Fixture::new();
    let content = "ordinary tracked project content\n";
    fx.commit("vepo.db", content);
    fx.vepo_ok(&["init"]);
    fx.vepo_ok(&["new", "saved"]);
    let summary: Value =
        serde_json::from_str(&fx.vepo_ok(&["status", "--summary", "--json"])).unwrap();
    let mcp = mcp_status_with(&fx, serde_json::json!({"summary": true}));
    assert_eq!(mcp, summary);
    let saved = Fixture::delta_json(&summary, "saved");
    assert!(!saved["delta_id"].as_str().unwrap().is_empty());
    assert_eq!(fx.vepo_ok(&["read", "saved", "vepo.db"]), content);
    assert_eq!(
        fs::read_to_string(fx.repo.join("vepo.db")).unwrap(),
        content
    );
    for sidecar in ["vepo.db-shm", "vepo.db-wal", "vepo.db-journal"] {
        assert!(!fx.repo.join(sidecar).exists());
    }
}

#[test]
fn status_summary_matches_saved_counts_and_marks_skipped_checks() {
    let fx = ancestry_fixture();
    let target = "refs/heads/unavailable";
    let summary: Value = serde_json::from_str(&fx.vepo_ok(&[
        "status",
        "--summary",
        "--json",
        "--target-ref",
        target,
    ]))
    .unwrap();
    let mcp = mcp_status_with(&fx, serde_json::json!({"summary":true,"target_ref":target}));
    assert_eq!(summary, mcp);
    assert_eq!(summary["summary"], true);
    assert_eq!(summary["target_ref"], target);
    assert_eq!(summary.get("target_oid"), Some(&Value::Null));
    let full = fx.status_json();
    assert_eq!(summary["head"], full["head"]);
    assert_eq!(
        summary["deltas"].as_array().unwrap().len(),
        full["deltas"].as_array().unwrap().len()
    );
    for d in full["deltas"].as_array().unwrap() {
        let entry = Fixture::delta_json(&summary, d["name"].as_str().unwrap());
        assert_eq!(entry["delta_id"], d["id"]);
        for field in ["ops", "conflicts", "base_oid"] {
            assert_eq!(entry[field], d[field]);
        }
        for field in [
            "behind_head",
            "landed",
            "rebase_recommended",
            "unsaved_changes",
        ] {
            assert!(entry.get(field).is_none());
        }
    }
    assert!(full.get("summary").is_none());
    for field in ["radar", "active_slots", "unreachable_slots", "mounts"] {
        assert!(summary.get(field).is_none());
    }
    let text = fx.vepo_ok(&["status", "--summary"]);
    for check in [
        "ancestry",
        "radar",
        "landed",
        "slots",
        "unsaved_changes",
        "mounts",
    ] {
        assert!(summary["skipped"]
            .as_array()
            .unwrap()
            .iter()
            .any(|c| c == check));
        assert!(text.contains(check), "{text}");
    }
}

#[test]
fn mcp_status_reports_base_relation_and_behind_head_only_when_behind() {
    let fx = ancestry_fixture();
    let status = mcp_status(&fx);
    for (name, relation, behind) in [
        ("same", "same", false),
        ("behind", "behind", true),
        ("ahead", "ahead", false),
        ("diverged", "diverged", false),
        ("unrelated", "unrelated", false),
    ] {
        let d = Fixture::delta_json(&status, name);
        assert_eq!(d["base_relation"], relation, "{name}: {d}");
        assert_eq!(d["behind_head"], behind, "{name}: {d}");
    }
}

fn slot_fixture() -> (Fixture, PathBuf) {
    let mut fx = Fixture::new();
    fx.commit("src/lib.ts", "export const value = 1;\n");
    fx.vepo_ok(&["init"]);
    fx.vepo_ok(&["new", "feat"]);
    fx.vepo_ok(&["slot", "create", "feat"]);
    fx.leased.push("feat".to_string());
    let status = fx.status_json();
    let slot = status["active_slots"]
        .as_array()
        .unwrap()
        .iter()
        .find(|s| s["delta"] == "feat")
        .unwrap_or_else(|| panic!("no active slot: {status}"))
        .clone();
    let dir = PathBuf::from(slot["path"].as_str().unwrap());
    (fx, dir)
}

fn write(dir: &Path, rel: &str, body: &str) {
    fs::write(dir.join(rel), body).unwrap();
}

#[test]
fn status_reports_unsaved_slot_edits_instead_of_zero_ops() {
    let (fx, slot) = slot_fixture();
    write(&slot, "src/lib.ts", "export const value = 2;\n");
    write(&slot, "NOTES.txt", "scratch\n");

    let text = fx.vepo_ok(&["status"]);
    let line = Fixture::status_line(&text, "feat");
    assert!(line.contains("0 ops"), "{line}");
    assert!(
        line.contains("2 unsaved"),
        "status must show unsaved Slot edits: {line}"
    );

    let status = fx.status_json();
    let d = Fixture::delta_json(&status, "feat");
    assert_eq!(d["ops"], 0, "ops keeps meaning saved ops: {d}");
    assert_eq!(d["unsaved_changes"], 2, "{d}");
    assert_eq!(d["unsaved_state"], "known", "{d}");
    assert_eq!(d["open_slots"], 1, "{d}");
    let s = &status["active_slots"][0];
    assert_eq!(s["unsaved_changes"], 2, "{s}");
    let mut paths: Vec<&str> = s["unsaved_paths"]
        .as_array()
        .unwrap()
        .iter()
        .map(|v| v.as_str().unwrap())
        .collect();
    paths.sort();
    assert_eq!(paths, ["NOTES.txt", "src/lib.ts"], "{s}");

    // After a checkpoint the edits are saved, and status says nothing is pending.
    fx.vepo_ok(&["slot", "sync", "feat"]);
    let status = fx.status_json();
    let d = Fixture::delta_json(&status, "feat");
    assert_eq!(d["ops"].as_u64().map(|n| n > 0), Some(true), "{d}");
    assert_eq!(d["unsaved_changes"], 0, "{d}");
    let line = Fixture::status_line(&fx.vepo_ok(&["status"]), "feat");
    assert!(!line.contains("unsaved"), "{line}");
}

#[test]
fn status_says_unknown_not_zero_when_the_slot_lease_cannot_be_reached() {
    let (mut fx, slot) = slot_fixture();
    write(&slot, "src/lib.ts", "export const value = 3;\n");
    let status = fx.status_json();
    let pid = status["active_slots"][0]["pid"].as_u64().unwrap();
    let _ = Command::new("kill").args(["-9", &pid.to_string()]).status();
    for _ in 0..100 {
        let alive = Command::new("kill")
            .args(["-0", &pid.to_string()])
            .stderr(Stdio::null())
            .status()
            .map(|s| s.success())
            .unwrap_or(false);
        if !alive {
            break;
        }
        std::thread::sleep(std::time::Duration::from_millis(50));
    }
    fx.leased.clear();

    let text = fx.vepo_ok(&["status"]);
    let line = Fixture::status_line(&text, "feat");
    assert!(line.contains("unsaved unknown"), "{line}\n{text}");

    let status = fx.status_json();
    let d = Fixture::delta_json(&status, "feat");
    assert!(d["unsaved_changes"].is_null(), "{d}");
    assert_eq!(d["unsaved_state"], "unknown", "{d}");
    let unreachable = status["unreachable_slots"].as_array().unwrap();
    assert_eq!(unreachable.len(), 1, "{status}");
    assert_eq!(unreachable[0]["delta"], "feat");
    assert!(unreachable[0]["unsaved_changes"].is_null());
}

/// A depth-1 clone whose HEAD moved forward by a depth-1 fetch: the Delta's base is really
/// behind HEAD, but the shallow history does not connect them.
fn shallow_fixture() -> Fixture {
    let fx = Fixture::new();
    let upstream = fx.repo.parent().unwrap().join("upstream");
    let git_in = |dir: &Path, args: &[&str]| {
        let out = Command::new("git")
            .args(args)
            .current_dir(dir)
            .output()
            .unwrap();
        assert!(
            out.status.success(),
            "git {args:?}: {}",
            String::from_utf8_lossy(&out.stderr)
        );
    };
    fs::create_dir_all(&upstream).unwrap();
    git_in(&upstream, &["init", "-q", "-b", "main"]);
    git_in(&upstream, &["config", "user.email", "status@vepo.test"]);
    git_in(&upstream, &["config", "user.name", "vepo"]);
    for (file, body) in [("a.txt", "a0\n"), ("b.txt", "b1\n")] {
        fs::write(upstream.join(file), body).unwrap();
        git_in(&upstream, &["add", file]);
        git_in(&upstream, &["commit", "-q", "-m", file]);
    }
    fs::remove_dir_all(&fx.repo).unwrap();
    let url = format!("file://{}", upstream.display());
    git_in(
        fx.repo.parent().unwrap(),
        &["clone", "-q", "--depth", "1", &url, "repo"],
    );
    fx.git(&["config", "user.email", "status@vepo.test"]);
    fx.git(&["config", "user.name", "vepo"]);
    fx.vepo_ok(&["init"]);
    fx.vepo_ok(&["new", "shallow"]);
    fx.vepo_ok(&[
        "edit",
        "shallow",
        "a.txt",
        "--replace",
        "a0",
        "--with",
        "edited",
    ]);

    fs::write(upstream.join("c.txt"), "c\n").unwrap();
    git_in(&upstream, &["add", "c.txt"]);
    git_in(&upstream, &["commit", "-q", "-m", "c.txt"]);
    fx.git(&["fetch", "-q", "--depth", "1", "origin", "main"]);
    fx.git(&["reset", "-q", "--hard", "origin/main"]);
    assert_eq!(fx.git(&["rev-parse", "--is-shallow-repository"]), "true");
    fx
}

#[test]
fn shallow_clone_reports_unknown_base_relation_not_unrelated() {
    let fx = shallow_fixture();

    let line = Fixture::status_line(&fx.vepo_ok(&["status"]), "shallow");
    assert!(line.contains("git fetch --unshallow"), "{line}");
    assert!(!line.contains("no history"), "{line}");
    assert!(!line.contains("vepo rebase"), "{line}");

    let d = Fixture::delta_json(&fx.status_json(), "shallow");
    assert_eq!(d["base_relation"], "unknown", "{d}");
    assert_eq!(d["behind_head"], false, "{d}");

    let (rc, _, err) = fx.vepo(&["rebase", "shallow"]);
    assert_ne!(rc, 0);
    assert!(err.contains("git fetch --unshallow"), "{err}");
    assert!(!err.contains("no history"), "{err}");

    let (rc, _, err) = fx.vepo(&["land", "shallow", "-m", "x"]);
    assert_ne!(rc, 0);
    assert!(err.contains("git fetch --unshallow"), "{err}");

    // After unshallowing, the real relation (behind) is visible again.
    fx.git(&["fetch", "-q", "--unshallow", "origin"]);
    let d = Fixture::delta_json(&fx.status_json(), "shallow");
    assert_eq!(d["base_relation"], "behind", "{d}");
}

/// Deltas whose edits re-anchor cleanly onto HEAD, so only an ancestry check stops
/// `--auto-rebase` from silently dropping their base's own commits.
fn queue_fixture() -> Fixture {
    let fx = ancestry_fixture();
    fx.vepo_ok(&["new", "ahead-a", "--base", "upstream"]);
    fx.vepo_ok(&[
        "edit",
        "ahead-a",
        "a.txt",
        "--replace",
        "a0",
        "--with",
        "ahead-a",
    ]);
    fx.vepo_ok(&["new", "diverged-a", "--base", "side"]);
    fx.vepo_ok(&[
        "edit",
        "diverged-a",
        "a.txt",
        "--replace",
        "a0",
        "--with",
        "diverged-a",
    ]);
    fx
}

#[test]
fn queue_auto_rebase_only_rebases_bases_strictly_behind_head() {
    let fx = queue_fixture();
    let before = fx.status_json();
    let (_, out, err) = fx.vepo(&[
        "queue",
        "--auto-rebase",
        "--json",
        "behind",
        "ahead-a",
        "diverged-a",
        "--",
        "true",
    ]);
    let after = fx.status_json();
    for name in ["ahead-a", "diverged-a"] {
        let b = Fixture::delta_json(&before, name);
        let a = Fixture::delta_json(&after, name);
        assert_eq!(
            a["id"], b["id"],
            "{name} must not be re-anchored\n{out}\n{err}"
        );
        assert_eq!(a["base_oid"], b["base_oid"], "{name}");
    }
    assert!(out.contains("refusing to auto-rebase"), "{out}\n{err}");
    // The strictly-behind Delta is still rebased.
    let behind = Fixture::delta_json(&after, "behind");
    assert_eq!(behind["base_relation"], "same", "{behind}\n{out}\n{err}");
    let report: Value = serde_json::from_str(&out).unwrap();
    let original = Fixture::delta_json(&before, "behind");
    assert_ne!(original["id"], behind["id"]);
    assert_eq!(
        report["input_delta_ids"],
        serde_json::json!({
            "behind": original["id"],
            "ahead-a": Fixture::delta_json(&before, "ahead-a")["id"],
            "diverged-a": Fixture::delta_json(&before, "diverged-a")["id"]
        })
    );
    assert_eq!(
        report["accepted_delta_ids"],
        serde_json::json!([behind["id"]])
    );
    assert_eq!(fx.vepo_ok(&["read", "ahead-a", "c.txt"]), "c\n");
}

#[test]
fn queue_without_auto_rebase_gives_the_same_advice_as_rebase() {
    let fx = queue_fixture();
    let (rc, _, err) = fx.vepo(&["queue", "ahead-a", "--", "true"]);
    assert_ne!(rc, 0);
    assert!(err.contains("ahead of HEAD"), "{err}");
    assert!(!err.contains("rebase onto HEAD first"), "{err}");
    assert!(!err.contains("--auto-rebase"), "{err}");

    let (rc, _, err) = fx.vepo(&["queue", "diverged-a", "--", "true"]);
    assert_ne!(rc, 0);
    assert!(err.contains("diverged from HEAD"), "{err}");
    assert!(!err.contains("--auto-rebase"), "{err}");

    let (rc, _, err) = fx.vepo(&["queue", "behind", "--", "true"]);
    assert_ne!(rc, 0);
    assert!(err.contains("vepo rebase behind --onto HEAD"), "{err}");
    assert!(err.contains("--auto-rebase"), "{err}");
}

#[test]
fn status_landed_requires_matching_leaf_kind_mode_and_successful_reads() {
    let fx = Fixture::new();
    for path in ["link", "mode", "module", "deleted"] {
        fs::write(fx.repo.join(path), "old").unwrap();
    }
    fx.git(&["add", "."]);
    fx.git(&["commit", "-q", "-m", "base"]);
    let base = fx.git(&["rev-parse", "HEAD"]);
    fx.vepo_ok(&["init"]);
    for name in ["link", "mode", "module", "deleted"] {
        fx.vepo_ok(&["new", name]);
        if matches!(name, "link" | "mode") {
            fx.vepo_ok(&["edit", name, name, "--replace", "old", "--with", "target"]);
        } else {
            fx.vepo_ok(&["rm", name, name]);
        }
    }

    // Same literal bytes, different Git types or executable permissions.
    fx.git(&["rm", "-q", "link", "module", "deleted"]);
    std::os::unix::fs::symlink("target", fx.repo.join("link")).unwrap();
    fs::write(fx.repo.join("mode"), "target").unwrap();
    fx.git(&["add", "link", "mode"]);
    fx.git(&["update-index", "--chmod=+x", "mode"]);
    // A gitlink is unsupported by the leaf reader. Its error must not
    // compare equal to a deletion, unlike an actual absent entry.
    fx.git(&[
        "update-index",
        "--add",
        "--cacheinfo",
        "160000",
        &base,
        "module",
    ]);
    fx.git(&["commit", "-q", "-m", "different leaves"]);

    let status = fx.status_json();
    let mcp = mcp_status(&fx);
    for name in ["link", "mode", "module", "deleted"] {
        let d = Fixture::delta_json(&status, name);
        assert_eq!(d["base_relation"], "behind", "{d}");
        assert_eq!(d["landed"], name == "deleted", "{d}");
        let remote = Fixture::delta_json(&mcp, name);
        assert_eq!(remote["delta_id"], d["id"]);
        for field in [
            "behind_head",
            "landed",
            "rebase_recommended",
            "base_relation",
            "target_advanced",
        ] {
            assert_eq!(remote[field], d[field], "{name}: {field}");
        }
    }

    let preview = fx.vepo_ok(&["gc", "--dry-run", "--prune-landed"]);
    let proposed: Vec<_> = preview
        .lines()
        .filter_map(|line| {
            line.trim()
                .strip_prefix("[dry-run] would drop landed delta ")
        })
        .collect();
    assert_eq!(proposed, ["`deleted`"], "{preview}");
    assert_eq!(fx.status_json()["deltas"], status["deltas"]);
}

#[test]
fn status_radar_deduplicates_paths_and_skips_related_heads_and_other_bases() {
    let fx = Fixture::new();
    fx.commit("one.txt", "old");
    fx.commit("two.txt", "old");
    fx.vepo_ok(&["init"]);
    for name in ["a", "b", "c"] {
        fx.vepo_ok(&["new", name]);
        for file in ["one.txt", "two.txt"] {
            fx.vepo_ok(&["edit", name, file, "--replace", "old", "--with", name]);
        }
    }
    fx.vepo_ok(&["fork", "c", "child"]);
    fx.vepo_ok(&[
        "edit",
        "child",
        "one.txt",
        "--replace",
        "c",
        "--with",
        "child",
    ]);
    fx.commit("other.txt", "advance");
    fx.vepo_ok(&["new", "other"]);
    fx.vepo_ok(&[
        "edit",
        "other",
        "one.txt",
        "--replace",
        "old",
        "--with",
        "other",
    ]);
    let status = fx.status_json();
    let pairs: Vec<_> = status["radar"]
        .as_array()
        .unwrap()
        .iter()
        .map(|warning| warning["deltas"].clone())
        .collect();
    assert_eq!(
        pairs,
        serde_json::json!([
            ["a", "b"],
            ["a", "c"],
            ["a", "child"],
            ["b", "c"],
            ["b", "child"]
        ])
        .as_array()
        .unwrap()
        .clone()
    );
}

#[test]
fn status_radar_interleaved_aliases_preserve_pair_order_with_or_without_named_base() {
    let fx = Fixture::new();
    fx.commit("one.txt", "old");
    fx.vepo_ok(&["init"]);
    fx.vepo_ok(&["new", "parent"]);
    fx.vepo_ok(&[
        "edit",
        "parent",
        "one.txt",
        "--replace",
        "old",
        "--with",
        "base",
    ]);
    for name in ["a", "b", "c"] {
        fx.vepo_ok(&["fork", "parent", name]);
        fx.vepo_ok(&["edit", name, "one.txt", "--replace", "base", "--with", name]);
    }
    let original = fx.status_json();
    assert_eq!(original["radar"].as_array().unwrap().len(), 3);
    for (head, alias) in [("a", "d"), ("b", "e")] {
        fx.vepo_ok(&["fork", head, alias]);
    }
    // "a" and "d" name the same head, as do "b" and "e".
    let expected: Vec<_> = [
        ["a", "b"],
        ["a", "c"],
        ["a", "e"],
        ["b", "c"],
        ["b", "d"],
        ["c", "d"],
        ["c", "e"],
        ["d", "e"],
    ]
    .into_iter()
    .map(|names| {
        let mut warning = original["radar"][0].clone();
        warning["deltas"] = serde_json::json!(names);
        warning
    })
    .collect();
    assert_eq!(fx.status_json()["radar"], Value::Array(expected.clone()));
    fx.vepo_ok(&["drop", "parent"]);
    assert_eq!(fx.status_json()["radar"], Value::Array(expected));
}

#[test]
fn status_radar_dense_rust_variants_preserve_exact_pairs_in_json_and_text() {
    use serde_json::json;

    let fx = Fixture::new();
    let path = "src/quoted\"name.rs";
    let source = |f, g| format!("fn f() -> usize {{ {f} }}\nfn g() -> usize {{ {g} }}\n");
    fx.commit(path, &source(0, 0));
    fx.vepo_ok(&["init"]);
    fx.vepo_ok(&["new", "parent"]);
    let store = vepo_core::VepoStore::open_readonly(&fx.repo).unwrap();
    let parent = store.resolve("parent").unwrap();
    // Alternate two independent declarations in the same file, in reverse name order.
    let mut heads = Vec::new();
    let mut variants =
        vec![json!({"name":"unchanged","edits":[{"path":path,"content":source(0,0)}]})];
    for i in (1..=32).rev() {
        let name = format!("v{i:02}");
        let (symbol, content) = if i % 2 == 0 {
            ("f", source(i, 0))
        } else {
            ("g", source(0, i))
        };
        variants.push(json!({"name":name,"edits":[{"path":path,"content":content}]}));
        heads.push((name, symbol, i));
    }
    fs::write(
        fx.repo.join("plan.json"),
        serde_json::to_vec(&variants).unwrap(),
    )
    .unwrap();
    fx.vepo_ok(&[
        "fork",
        "parent",
        "--expected-delta-id",
        parent.id.as_str(),
        "--variants",
        "plan.json",
        "--json",
    ]);
    assert!(store.resolve("unchanged").unwrap().ops.is_empty());
    let alias = "v17\"alias";
    fx.vepo_ok(&["fork", "v02", alias]);
    heads.push((alias.to_owned(), "f", 2));
    heads.sort();

    // Distinct values for the same declaration conflict. The alias contributes
    // every warning of its own except a comparison with its identical head.
    let mut expected = Vec::new();
    let mut lines = Vec::new();
    for (i, (a, symbol, value)) in heads.iter().enumerate() {
        for (b, other, rhs) in &heads[i + 1..] {
            if symbol == other && value != rhs {
                let key = format!("{path}::decl:{symbol}#body");
                expected.push(json!({"deltas":[a,b],"conflicts":1,"keys":[key]}));
                lines.push(format!("  WARNING: `{a}` <-> `{b}` conflict on {key}"));
            }
        }
    }
    assert_eq!(expected.len(), 255);
    let expected = Value::Array(expected);
    let check = || {
        assert_eq!(fx.status_json()["radar"], expected);
        let text = fx.vepo_ok(&["status"]);
        let mut radar = text
            .lines()
            .filter(|l| l.starts_with("Conflict Radar") || l.starts_with("  WARNING:"));
        assert_eq!(
            radar.next(),
            Some("Conflict Radar (255 overlapping pair(s)):")
        );
        assert_eq!(radar.collect::<Vec<_>>(), lines);
    };
    check();
    // Now every active head edits the same path. Exercise the universal
    // posting list and unnamed parent with exactly the same expected pairs.
    fx.vepo_ok(&["drop", "parent", "unchanged"]);
    check();
}

fn assert_radar_decl_conflict(fx: &Fixture) {
    let status = fx.status_json();
    let (rc, _, err) = fx.vepo(&["compose", "L", "R", "--fail-on-conflict"]);
    assert_eq!(rc, 2, "{err}");
    assert_eq!(
        status["radar"],
        serde_json::json!([{
            "deltas": ["L", "R"],
            "conflicts": 1,
            "keys": ["lib.rs::decl:f#body"],
        }])
    );
}

#[test]
fn status_radar_reports_revert_against_edit_with_disjoint_saved_paths() {
    let fx = Fixture::new();
    fx.commit("lib.rs", "fn f() -> usize { 0 }\n");
    fx.commit("other.rs", "fn f() -> usize { 0 }\n");
    fx.vepo_ok(&["init"]);
    fx.vepo_ok(&["new", "P"]);
    fx.vepo_ok(&["edit", "P", "lib.rs", "--replace", "0", "--with", "1"]);
    fx.vepo_ok(&["fork", "P", "L"]);
    fx.vepo_ok(&["fork", "P", "R"]);
    // Restoring the Git bytes removes lib.rs from L's saved operations.
    fx.vepo_ok(&["edit", "L", "lib.rs", "--replace", "1", "--with", "0"]);
    fx.vepo_ok(&["edit", "L", "other.rs", "--replace", "0", "--with", "3"]);
    fx.vepo_ok(&["edit", "R", "lib.rs", "--replace", "1", "--with", "2"]);
    fx.vepo_ok(&["drop", "P"]);
    assert_radar_decl_conflict(&fx);
}

#[test]
fn status_radar_reports_new_side_of_existing_conflict_without_saved_ops() {
    let fx = Fixture::new();
    fx.commit("lib.rs", "fn f() -> usize { 0 }\n");
    fx.vepo_ok(&["init"]);
    for (name, value) in [("A", "1"), ("B", "2"), ("R", "3")] {
        fx.vepo_ok(&["new", name]);
        fx.vepo_ok(&["edit", name, "lib.rs", "--replace", "0", "--with", value]);
    }
    fx.vepo_ok(&["compose", "A", "B", "--as", "L"]);
    fx.vepo_ok(&["drop", "A", "B"]);
    let left = Fixture::delta_json(&fx.status_json(), "L");
    assert_eq!(left["ops"], 0);
    assert_eq!(left["conflicts"], 1);
    assert_radar_decl_conflict(&fx);
}
