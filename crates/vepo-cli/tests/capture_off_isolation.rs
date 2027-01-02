//! A run with capture off (`vepo run --no-capture`, MCP `vepo_run` with `capture: false`)
//! must never publish its writes into the Delta, including when a lease is active for it:
//! not immediately, and not later through autosave, a read that checkpoints first,
//! `vepo slot sync`, or `vepo lease end`.
#![cfg(unix)]

use serde_json::{json, Value};
use std::fs;
use std::io::Write;
use std::path::PathBuf;
use std::process::{Command, Stdio};
use std::time::Duration;
use tempfile::TempDir;

const ORIGINAL_LIB: &str = "export const value = 1;\n";
const AUTOSAVE_SECS: u64 = 1;

struct Fixture {
    _tmp: TempDir,
    repo: PathBuf,
    home: PathBuf,
    skeleton_dir: PathBuf,
    index_dir: PathBuf,
    autosave_secs: u64,
    leased: Vec<String>,
}

impl Fixture {
    fn new(autosave_secs: u64) -> Self {
        let tmp = TempDir::new().unwrap();
        let root = tmp.path().canonicalize().unwrap();
        let fixture = Self {
            repo: root.join("repo"),
            home: root.join("home"),
            skeleton_dir: root.join("skeletons"),
            index_dir: root.join("index"),
            autosave_secs,
            leased: Vec::new(),
            _tmp: tmp,
        };
        for dir in [&fixture.home, &fixture.skeleton_dir, &fixture.index_dir] {
            fs::create_dir_all(dir).unwrap();
        }
        fs::create_dir_all(fixture.repo.join("src")).unwrap();
        fs::write(fixture.repo.join("src/lib.ts"), ORIGINAL_LIB).unwrap();
        for args in [
            &["init", "-q", "-b", "main"][..],
            &["config", "user.email", "capture-off@vepo.test"],
            &["config", "user.name", "vepo"],
            &["add", "."],
            &["commit", "-q", "-m", "init"],
        ] {
            let out = Command::new("git")
                .args(args)
                .current_dir(&fixture.repo)
                .output()
                .unwrap();
            assert!(out.status.success(), "git {args:?} failed");
        }
        fixture.vepo_ok(&["init"]);
        fixture
    }

    fn command(&self, args: &[&str]) -> Command {
        let mut cmd = Command::new(env!("CARGO_BIN_EXE_vepo"));
        cmd.args(args)
            .current_dir(&self.repo)
            .env("HOME", &self.home)
            .env("VEPO_DATA_DIR", self.home.join("vepo-data"))
            .env("VEPO_SKELETON_DIR", &self.skeleton_dir)
            .env("VEPO_INDEX_DIR", &self.index_dir)
            .env("VEPO_LEASE_AUTOSAVE_SECS", self.autosave_secs.to_string());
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

    /// Start a lease for `delta` and return the leased Slot directory.
    fn lease_start(&mut self, delta: &str) -> PathBuf {
        self.vepo_ok(&["lease", "start", delta]);
        self.leased.push(delta.to_string());
        let status: Value = serde_json::from_str(&self.vepo_ok(&["status", "--json"])).unwrap();
        let slot = status["active_slots"]
            .as_array()
            .unwrap()
            .iter()
            .find(|s| s["delta"] == delta)
            .unwrap_or_else(|| panic!("no active slot for `{delta}`: {status}"));
        PathBuf::from(slot["path"].as_str().unwrap())
    }

    fn lease_end(&mut self, delta: &str) {
        self.vepo_ok(&["lease", "end", delta]);
        self.leased.retain(|d| d != delta);
    }

    fn lease_request(&self, delta: &str, request: Value) -> Value {
        use std::io::{BufRead, BufReader};
        use std::os::unix::net::UnixStream;
        let sock = vepo_project::lease_client::lease_sock_path(&self.repo, delta);
        let mut stream = UnixStream::connect(sock).unwrap();
        writeln!(stream, "{request}").unwrap();
        let mut line = String::new();
        BufReader::new(stream).read_line(&mut line).unwrap();
        serde_json::from_str(&line).unwrap()
    }

    /// The Delta ID `name` currently points at. `vepo status` only reads the store.
    fn delta_id(&self, name: &str) -> String {
        let status: Value = serde_json::from_str(&self.vepo_ok(&["status", "--json"])).unwrap();
        status["deltas"]
            .as_array()
            .unwrap()
            .iter()
            .find(|d| d["name"] == name)
            .unwrap_or_else(|| panic!("no delta `{name}`: {status}"))["id"]
            .as_str()
            .unwrap()
            .to_string()
    }

    /// Content of `path` in the Delta (not in any Slot), or `None` when it has no such file.
    fn delta_file(&self, delta: &str, path: &str) -> Option<String> {
        let (rc, out, _) = self.vepo(&["read", delta, path]);
        (rc == 0).then_some(out)
    }

    /// Call one MCP tool over `vepo mcp` stdio and return `(is_error, text)`.
    fn mcp_tool(&self, name: &str, arguments: Value) -> (bool, String) {
        self.mcp_tool_from(self.command(&["mcp"]), name, arguments)
    }

    /// `mcp_tool` against the given `vepo mcp` server command.
    fn mcp_tool_from(&self, mut server: Command, name: &str, arguments: Value) -> (bool, String) {
        let request = json!({
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": { "name": name, "arguments": arguments },
        });
        let mut child = server
            .stdin(Stdio::piped())
            .stdout(Stdio::piped())
            .stderr(Stdio::piped())
            .spawn()
            .unwrap();
        writeln!(child.stdin.take().unwrap(), "{request}").unwrap();
        let out = child.wait_with_output().unwrap();
        let stdout = String::from_utf8_lossy(&out.stdout);
        let line = stdout.lines().next().unwrap_or_else(|| {
            panic!(
                "no MCP response for {name}: {}",
                String::from_utf8_lossy(&out.stderr)
            )
        });
        let resp: Value = serde_json::from_str(line).unwrap();
        let result = &resp["result"];
        (
            result["isError"].as_bool().unwrap_or(false),
            result["content"][0]["text"]
                .as_str()
                .unwrap_or_else(|| panic!("unexpected MCP response for {name}: {resp}"))
                .to_string(),
        )
    }

    /// MCP `vepo_run` of a shell script; returns the parsed run outcome.
    fn mcp_run(&self, delta: &str, script: &str, capture: bool) -> Value {
        self.mcp_run_readonly(delta, script, capture, &[])
    }

    fn mcp_run_readonly(&self, delta: &str, script: &str, capture: bool, ro: &[&str]) -> Value {
        let (is_error, text) = self.mcp_tool(
            "vepo_run",
            json!({
                "delta": delta,
                "command": ["sh", "-c", script],
                "capture": capture,
                "readonly_paths": ro,
            }),
        );
        assert!(!is_error, "MCP vepo_run failed: {text}");
        let outcome: Value = serde_json::from_str(&text).unwrap();
        assert_eq!(outcome["exec"]["exit_code"], 0, "{outcome}");
        outcome
    }
}

impl Drop for Fixture {
    fn drop(&mut self) {
        for delta in self.leased.clone() {
            let _ = self.vepo(&["lease", "end", &delta, "--no-capture"]);
        }
    }
}

/// Modifies a tracked file and creates a new one.
const WRITE_SCRIPT: &str =
    "echo 'export const leaked = 1;' >> src/lib.ts && echo 'export const fresh = 1;' > src/capture_off_new.ts";

enum Client {
    Cli,
    Mcp,
}

/// Run `WRITE_SCRIPT` with capture off while a lease is active, then go through every way the
/// leased Slot gets saved. Every stage is checked so one failure lists all the leaks.
fn assert_capture_off_run_is_never_published(client: Client) {
    let mut f = Fixture::new(AUTOSAVE_SECS);
    f.vepo_ok(&["new", "work"]);
    let slot = f.lease_start("work");
    let before = f.delta_id("work");

    let mut leaks: Vec<String> = Vec::new();
    let check = |f: &Fixture, leaks: &mut Vec<String>, stage: &str| {
        let id = f.delta_id("work");
        if id != before {
            leaks.push(format!("{stage}: Delta ID changed {before} -> {id}"));
        }
        let lib = f.delta_file("work", "src/lib.ts");
        if lib.as_deref() != Some(ORIGINAL_LIB) {
            leaks.push(format!("{stage}: Delta src/lib.ts is {lib:?}"));
        }
        if let Some(new_file) = f.delta_file("work", "src/capture_off_new.ts") {
            leaks.push(format!(
                "{stage}: Delta has src/capture_off_new.ts ({new_file:?})"
            ));
        }
    };

    match client {
        Client::Cli => {
            let (rc, out, err) = f.vepo(&[
                "run",
                "--no-capture",
                "work",
                "--",
                "sh",
                "-c",
                WRITE_SCRIPT,
            ]);
            assert_eq!(
                rc, 0,
                "capture-off run failed\nstdout:\n{out}\nstderr:\n{err}"
            );
        }
        Client::Mcp => {
            f.mcp_run("work", WRITE_SCRIPT, false);
        }
    }
    check(&f, &mut leaks, "immediately after the run");

    std::thread::sleep(Duration::from_secs(2 * AUTOSAVE_SECS) + Duration::from_millis(500));
    check(&f, &mut leaks, "after two autosave intervals");

    let (is_error, text) = f.mcp_tool(
        "vepo_read",
        json!({ "delta": "work", "path": "src/lib.ts" }),
    );
    assert!(!is_error, "MCP vepo_read failed: {text}");
    if text.contains("leaked") {
        leaks.push(format!("MCP vepo_read returned the run's write: {text}"));
    }
    check(&f, &mut leaks, "after MCP vepo_read");

    f.vepo_ok(&["slot", "sync", "work"]);
    check(&f, &mut leaks, "after `vepo slot sync`");

    // The writes must not stay in the live leased Slot, where any later save publishes them.
    if slot.join("src/capture_off_new.ts").exists() {
        leaks.push("leased Slot still holds src/capture_off_new.ts".to_string());
    }
    let slot_lib = fs::read_to_string(slot.join("src/lib.ts")).unwrap();
    if slot_lib != ORIGINAL_LIB {
        leaks.push(format!("leased Slot src/lib.ts is {slot_lib:?}"));
    }

    f.lease_end("work");
    check(&f, &mut leaks, "after `vepo lease end`");

    assert!(
        leaks.is_empty(),
        "capture-off run was published:\n  {}",
        leaks.join("\n  ")
    );
}

#[test]
fn mcp_capture_off_run_with_active_lease_is_never_published() {
    assert_capture_off_run_is_never_published(Client::Mcp);
}

#[test]
fn cli_no_capture_run_with_active_lease_is_never_published() {
    assert_capture_off_run_is_never_published(Client::Cli);
}

/// Unsaved work already in the leased Slot is the user's: a capture-off run sees it (the lease
/// saves it first), leaves it in place, and a later checkpoint saves exactly that work.
fn assert_pending_lease_work_is_unaffected(client: Client) {
    // Autosave off: only the paths under test may save the pending work.
    let mut f = Fixture::new(0);
    f.vepo_ok(&["new", "work"]);
    let slot = f.lease_start("work");

    let pending_new = "export const pending = 1;\n";
    let pending_lib = "export const value = 2;\n";
    fs::write(slot.join("src/pending.ts"), pending_new).unwrap();
    fs::write(slot.join("src/lib.ts"), pending_lib).unwrap();
    assert_eq!(f.delta_file("work", "src/pending.ts"), None);

    let script =
        "cat src/pending.ts src/lib.ts && echo junk > src/junk.ts && echo junk >> src/pending.ts";
    let seen = match client {
        Client::Cli => {
            let (rc, out, err) = f.vepo(&["run", "--no-capture", "work", "--", "sh", "-c", script]);
            assert_eq!(
                rc, 0,
                "capture-off run failed\nstdout:\n{out}\nstderr:\n{err}"
            );
            out
        }
        Client::Mcp => f.mcp_run("work", script, false)["exec"]["stdout"]
            .as_str()
            .unwrap()
            .to_string(),
    };
    assert_eq!(
        seen,
        format!("{pending_new}{pending_lib}"),
        "capture-off run must see the lease's unsaved work"
    );

    let assert_only_pending_work = |f: &Fixture, stage: &str| {
        assert_eq!(
            fs::read_to_string(slot.join("src/pending.ts")).unwrap(),
            pending_new,
            "{stage}: pending file changed in the leased Slot"
        );
        assert_eq!(
            fs::read_to_string(slot.join("src/lib.ts")).unwrap(),
            pending_lib,
            "{stage}: pending edit changed in the leased Slot"
        );
        assert!(
            !slot.join("src/junk.ts").exists(),
            "{stage}: capture-off write is in the leased Slot"
        );
        assert_eq!(
            f.delta_file("work", "src/pending.ts").as_deref(),
            Some(pending_new),
            "{stage}: pending file not saved as written"
        );
        assert_eq!(
            f.delta_file("work", "src/lib.ts").as_deref(),
            Some(pending_lib),
            "{stage}: pending edit not saved as written"
        );
        assert_eq!(
            f.delta_file("work", "src/junk.ts"),
            None,
            "{stage}: capture-off write was saved"
        );
    };
    assert_only_pending_work(&f, "after the capture-off run");
    let saved = f.delta_id("work");

    f.vepo_ok(&["lease", "checkpoint", "work"]);
    assert_only_pending_work(&f, "after `vepo lease checkpoint`");
    assert_eq!(
        f.delta_id("work"),
        saved,
        "checkpoint had nothing left to save"
    );

    f.lease_end("work");
    assert_eq!(
        f.delta_id("work"),
        saved,
        "lease end had nothing left to save"
    );
    assert_eq!(
        f.delta_file("work", "src/pending.ts").as_deref(),
        Some(pending_new)
    );
    assert_eq!(f.delta_file("work", "src/junk.ts"), None);
}

#[test]
fn mcp_capture_off_run_leaves_pending_lease_work_unaffected() {
    assert_pending_lease_work_is_unaffected(Client::Mcp);
}

#[test]
fn cli_no_capture_run_leaves_pending_lease_work_unaffected() {
    assert_pending_lease_work_is_unaffected(Client::Cli);
}

/// The lease daemon itself must not save on a checkpoint request that says `capture: false`,
/// whichever client sends it.
#[test]
fn lease_daemon_checkpoint_request_with_capture_off_saves_nothing() {
    let mut f = Fixture::new(0);
    f.vepo_ok(&["new", "work"]);
    let slot = f.lease_start("work");
    let before = f.delta_id("work");
    let request =
        |capture: bool| f.lease_request("work", json!({ "op": "checkpoint", "capture": capture }));

    fs::write(slot.join("src/unsaved.ts"), "export const unsaved = 1;\n").unwrap();
    let off = request(false);
    assert_eq!(off["ok"], true, "{off}");
    assert_eq!(off["delta_id"], before.as_str(), "{off}");
    assert_eq!(f.delta_id("work"), before, "capture-off checkpoint saved");
    assert_eq!(f.delta_file("work", "src/unsaved.ts"), None);

    // The work stays pending: a normal checkpoint still saves it.
    let on = request(true);
    assert_eq!(on["ok"], true, "{on}");
    assert_ne!(f.delta_id("work"), before);
    assert_eq!(
        f.delta_file("work", "src/unsaved.ts").as_deref(),
        Some("export const unsaved = 1;\n")
    );
    f.lease_end("work");
}

#[test]
fn lease_capture_rejects_stale_owner_or_base_before_saving_new_pending_work() {
    let mut f = Fixture::new(0);
    f.vepo_ok(&["new", "work"]);
    f.lease_start("work");
    let sync = json!({"op":"sync_all","capture":true});
    let old = f.lease_request("work", sync.clone());
    f.lease_end("work");
    let slot = f.lease_start("work");
    let new = f.lease_request("work", sync);
    assert_ne!(old["slot_session"], new["slot_session"]);
    assert!(old["slot_session"].is_string() && new["slot_session"].is_string());
    let before = f.delta_id("work");
    fs::write(slot.join("pending"), "keep").unwrap();
    for (session, base) in [
        (&old["slot_session"], &new["base_oid"]),
        (&new["slot_session"], &json!("stale")),
    ] {
        let response = f.lease_request(
            "work",
            json!({
                "op":"checkpoint", "capture":true, "slot_session":session, "expected_base_oid":base,
            }),
        );
        assert_eq!(response["ok"], false, "{response}");
        assert_eq!(f.delta_id("work"), before);
        assert_eq!(fs::read_to_string(slot.join("pending")).unwrap(), "keep");
    }
    f.lease_end("work");
    assert_eq!(f.delta_file("work", "pending").as_deref(), Some("keep"));
}

/// Control: a leased run with capture on still runs in the leased Slot and saves its writes.
#[test]
fn capture_on_leased_runs_still_save() {
    let mut f = Fixture::new(AUTOSAVE_SECS);
    f.vepo_ok(&["new", "work"]);
    f.lease_start("work");
    let before = f.delta_id("work");

    let (rc, _, err) = f.vepo(&[
        "run",
        "work",
        "--",
        "sh",
        "-c",
        "echo 'export const cli = 1;' > src/cli.ts",
    ]);
    assert_eq!(rc, 0, "{err}");
    assert!(
        err.contains("lease=slot-"),
        "expected the lease path: {err}"
    );
    let after_cli = f.delta_id("work");
    assert_ne!(after_cli, before, "captured CLI run must save");
    assert_eq!(
        f.delta_file("work", "src/cli.ts").as_deref(),
        Some("export const cli = 1;\n")
    );

    let outcome = f.mcp_run("work", "echo 'export const mcp = 1;' > src/mcp.ts", true);
    assert_eq!(
        outcome["leased"], true,
        "expected the lease path: {outcome}"
    );
    let after_mcp = f.delta_id("work");
    assert_ne!(after_mcp, after_cli, "captured MCP run must save");
    assert_eq!(outcome["new_delta_id"], after_mcp.as_str());
    assert_eq!(
        f.delta_file("work", "src/mcp.ts").as_deref(),
        Some("export const mcp = 1;\n")
    );

    f.lease_end("work");
    assert_eq!(f.delta_id("work"), after_mcp);
}

#[test]
fn lease_capture_preserves_nonzero_exit_and_saves_writes() {
    let mut f = Fixture::new(0);
    f.vepo_ok(&["new", "work"]);
    f.lease_start("work");
    let (rc, _, err) = f.vepo(&[
        "run",
        "work",
        "--",
        "sh",
        "-c",
        "echo cli >> edits; exit 17",
    ]);
    assert_eq!(rc, 17, "{err}");
    assert_eq!(f.delta_file("work", "edits").as_deref(), Some("cli\n"));
    let (failed, message) = f.mcp_tool(
        "vepo_run",
        json!({"delta":"work", "command":["sh","-c","echo mcp >> edits; exit 19"], "capture":true}),
    );
    assert!(!failed, "{message}");
    let report: Value = serde_json::from_str(&message).unwrap();
    assert_eq!(report["exec"]["exit_code"], 19, "{report}");
    assert_eq!(report["new_delta_id"], f.delta_id("work"));
    assert_eq!(f.delta_file("work", "edits").as_deref(), Some("cli\nmcp\n"));
    f.lease_end("work");
}

/// macOS refuses a second Seatbelt profile inside an already sandboxed process, which is how
/// these tests run under `vepo check`.
#[cfg(target_os = "macos")]
fn inside_outer_seatbelt() -> bool {
    let probe = Command::new("/usr/bin/sandbox-exec")
        .args(["-p", OUTER_SEATBELT_PROFILE, "/usr/bin/true"])
        .output()
        .unwrap();
    !probe.status.success()
        && String::from_utf8_lossy(&probe.stderr).contains("sandbox_apply: Operation not permitted")
}

#[cfg(target_os = "macos")]
const OUTER_SEATBELT_PROFILE: &str = "(version 1)(allow default)";
#[cfg(target_os = "macos")]
const NESTED_SEATBELT_WARNING: &str = "outer kernel sandbox blocked nested sandbox-exec";

/// A captured MCP run in a leased Slot applies the Seatbelt policy. When an outer sandbox
/// forbids that, it runs the command anyway and reports the missing policy, as CLI runs do.
#[cfg(target_os = "macos")]
#[test]
fn mcp_leased_capture_run_enforces_seatbelt_and_warns_when_it_cannot_nest() {
    let mut f = Fixture::new(0);
    f.vepo_ok(&["new", "work"]);
    f.lease_start("work");
    let run = |server: Command, script: &str| -> Value {
        let (failed, message) = f.mcp_tool_from(
            server,
            "vepo_run",
            json!({"delta":"work", "command":["sh","-c",script], "capture":true,
                   "readonly_paths":["src/"]}),
        );
        assert!(!failed, "{message}");
        let report: Value = serde_json::from_str(&message).unwrap();
        assert_eq!(report["leased"], true, "expected the lease path: {report}");
        report
    };
    let warned = |report: &Value| {
        report["exec"]["stderr"]
            .as_str()
            .unwrap()
            .contains(NESTED_SEATBELT_WARNING)
    };

    let nested = inside_outer_seatbelt();
    if nested {
        eprintln!("skipped: nested sandbox; the inner Seatbelt policy cannot be enforced here");
    } else {
        let report = run(f.command(&["mcp"]), "echo denied >> src/lib.ts");
        assert_ne!(report["exec"]["exit_code"], 0, "{report}");
        assert!(!warned(&report), "{report}");
        assert_eq!(
            f.delta_file("work", "src/lib.ts").as_deref(),
            Some(ORIGINAL_LIB),
            "read-only path was written"
        );

        // A command that prints the nested-sandbox diagnostic itself is not run again
        // without the policy.
        let spoof = "echo once >> spoofed; \
                     echo 'sandbox-exec: sandbox_apply: Operation not permitted' >&2; exit 71";
        let report = run(f.command(&["mcp"]), spoof);
        assert_eq!(report["exec"]["exit_code"], 71, "{report}");
        assert!(!warned(&report), "{report}");
        assert_eq!(f.delta_file("work", "spoofed").as_deref(), Some("once\n"));
    }

    // The server under an outer sandbox: itself when already nested, a wrapper otherwise.
    let wrap_outer = || {
        if nested {
            f.command(&["mcp"])
        } else {
            let inner = f.command(&["mcp"]);
            let mut outer = Command::new("/usr/bin/sandbox-exec");
            outer
                .args(["-p", OUTER_SEATBELT_PROFILE])
                .arg(inner.get_program())
                .args(inner.get_args())
                .current_dir(inner.get_current_dir().unwrap());
            for (key, value) in inner.get_envs() {
                match value {
                    Some(value) => outer.env(key, value),
                    None => outer.env_remove(key),
                };
            }
            outer
        }
    };

    // With explicit `readonly_paths`, nested Seatbelt MUST fail closed rather than dropping protection.
    let (failed, message) = f.mcp_tool_from(
        wrap_outer(),
        "vepo_run",
        json!({"delta":"work", "command":["sh","-c","echo escaped >> src/lib.ts"],
               "capture":true, "readonly_paths":["src/"]}),
    );
    assert!(failed, "expected fail-closed refusal: {message}");
    assert!(
        message.contains("cannot enforce readonly_paths"),
        "unexpected error: {message}"
    );
    assert_eq!(
        f.delta_file("work", "src/lib.ts").as_deref(),
        Some(ORIGINAL_LIB)
    );

    // Without explicit `readonly_paths`, nested Seatbelt warns and runs inside the leased Slot.
    let (failed, message) = f.mcp_tool_from(
        wrap_outer(),
        "vepo_run",
        json!({"delta":"work", "command":["sh","-c","echo nested >> edits; exit 23"],
               "capture":true}),
    );
    assert!(!failed, "{message}");
    let report: Value = serde_json::from_str(&message).unwrap();
    assert_eq!(report["exec"]["exit_code"], 23, "{report}");
    assert!(warned(&report), "{report}");
    assert_eq!(f.delta_file("work", "edits").as_deref(), Some("nested\n"));
    assert_eq!(report["new_delta_id"], f.delta_id("work"));
    f.lease_end("work");
}

/// The kernel can accept the trivial probe profile and still refuse the profile of the run
/// (seen on macOS 26 under an outer sandbox). Without explicit `readonly_paths`, the run degrades
/// with a warning; with `readonly_paths`, it fails closed.
#[cfg(target_os = "macos")]
#[test]
fn mcp_leased_capture_run_warns_when_only_the_run_profile_cannot_nest() {
    use std::os::unix::fs::PermissionsExt;
    let mut f = Fixture::new(0);
    f.vepo_ok(&["new", "work"]);
    f.lease_start("work");

    // A `sandbox-exec` that applies nothing: it accepts the probe profile and refuses every
    // other one the way the real tool does.
    let bin = f.home.join("fake-bin");
    fs::create_dir_all(&bin).unwrap();
    let fake = bin.join("sandbox-exec");
    fs::write(
        &fake,
        format!(
            "#!/bin/sh\n\
             if [ \"$2\" = '{OUTER_SEATBELT_PROFILE}' ]; then shift 2; exec \"$@\"; fi\n\
             echo 'sandbox-exec: sandbox_apply: Operation not permitted' >&2\n\
             exit 71\n"
        ),
    )
    .unwrap();
    fs::set_permissions(&fake, fs::Permissions::from_mode(0o755)).unwrap();
    let mut path = bin.into_os_string();
    path.push(":");
    path.push(std::env::var_os("PATH").unwrap());

    // 1. Explicit `readonly_paths` fails closed when the profile cannot be applied.
    let mut server_ro = f.command(&["mcp"]);
    server_ro.env("PATH", &path);
    let (failed, message) = f.mcp_tool_from(
        server_ro,
        "vepo_run",
        json!({"delta":"work", "command":["sh","-c","echo escaped >> src/lib.ts"],
               "capture":true, "readonly_paths":["src/"]}),
    );
    assert!(failed, "expected fail-closed refusal: {message}");
    assert!(
        message.contains("cannot enforce readonly_paths"),
        "unexpected error: {message}"
    );

    // 2. Without `readonly_paths`, the run degrades with a warning.
    let mut server = f.command(&["mcp"]);
    server.env("PATH", path);
    let (failed, message) = f.mcp_tool_from(
        server,
        "vepo_run",
        json!({"delta":"work", "command":["sh","-c","echo nested >> edits; exit 23"],
               "capture":true}),
    );
    assert!(!failed, "{message}");
    let report: Value = serde_json::from_str(&message).unwrap();
    assert_eq!(report["leased"], true, "expected the lease path: {report}");
    assert_eq!(report["exec"]["exit_code"], 23, "{report}");
    let stderr = report["exec"]["stderr"].as_str().unwrap();
    assert!(stderr.contains(NESTED_SEATBELT_WARNING), "{report}");
    assert!(!stderr.contains("sandbox_apply"), "{report}");
    assert_eq!(f.delta_file("work", "edits").as_deref(), Some("nested\n"));
    assert_eq!(report["new_delta_id"], f.delta_id("work"));
    f.lease_end("work");
}

#[test]
fn slot_sync_by_nested_path_does_not_ping_unrelated_leases() {
    use std::io::Read;
    use std::os::unix::net::{UnixListener, UnixStream};

    let mut f = Fixture::new(0);
    f.vepo_ok(&["new", "work"]);
    f.vepo_ok(&["new", "other"]);
    let slot = f.lease_start("work");
    let nested = slot.join("src/nested");
    fs::create_dir(&nested).unwrap();
    let bytes = "saved via nested path\nsecond line";
    fs::write(nested.join("note.txt"), bytes).unwrap();

    // Give the unrelated registration the same schema as the real daemon's.
    let registration = |name: &str| {
        let hash = blake3::hash(name.as_bytes()).to_hex();
        f.repo
            .join(".vepo/leases")
            .join(format!("{}.json", &hash[..16]))
    };
    let mut other: Value =
        serde_json::from_slice(&fs::read(registration("work")).unwrap()).unwrap();
    let sock = vepo_project::lease_client::lease_sock_path(&f.repo, "other");
    let other_dir = f.skeleton_dir.join("other");
    fs::create_dir(&other_dir).unwrap();
    other["delta"] = json!("other");
    other["slot_dir"] = json!(other_dir);
    other["sock_path"] = json!(sock);
    other["pid"] = json!(std::process::id());
    fs::write(registration("other"), serde_json::to_vec(&other).unwrap()).unwrap();
    let listener = UnixListener::bind(&sock).unwrap();
    let probe = std::thread::spawn(move || {
        let (mut stream, _) = listener.accept().unwrap();
        let mut first = [0];
        stream.read_exact(&mut first).is_ok() && first == [0]
    });

    let (rc, out, err) = f.vepo(&["slot", "sync", nested.to_str().unwrap(), "--json"]);
    // Wake accept after sync. Any earlier connection (even an immediate EOF) fails.
    let mut wake = UnixStream::connect(&sock);
    if let Ok(stream) = &mut wake {
        let _ = stream.write_all(&[0]);
    }
    fs::remove_file(sock).unwrap();
    fs::remove_file(registration("other")).unwrap();
    let untouched = probe.join().unwrap();
    drop(wake);
    assert!(untouched, "sync contacted an unrelated lease");
    assert_eq!(rc, 0, "{err}");
    let reply: Value = serde_json::from_str(&out).unwrap();
    assert_eq!(reply["delta"], "work");
    let saved = reply["delta_id"].as_str().unwrap();
    let file: Value =
        serde_json::from_str(&f.vepo_ok(&["read", saved, "src/nested/note.txt", "--json"]))
            .unwrap();
    assert_eq!(file["content"], bytes);
}

/// No child before a complete sync. After the child even a nominally
/// successful checkpoint from a different Slot cannot confirm the save.
#[test]
fn lease_capture_requires_the_same_slot_at_both_boundaries() {
    use std::io::{BufRead, BufReader};
    use std::os::unix::net::{UnixListener, UnixStream};
    for client in [Client::Cli, Client::Mcp] {
        for bad_sync in [true, false] {
            let f = Fixture::new(0);
            f.vepo_ok(&["new", "work"]);
            let marker = f.skeleton_dir.join("ran");
            let before = f.delta_id("work");
            let mut reply = json!({
                "ok":true, "slot_dir":f.skeleton_dir, "slot_index":0,
                "delta_id":before, "base_oid":"a".repeat(40)
            });
            if bad_sync {
                reply.as_object_mut().unwrap().remove("slot_index");
            }
            let sock = vepo_project::lease_client::lease_sock_path(&f.repo, "work");
            let listener = UnixListener::bind(&sock).unwrap();
            let owner = std::thread::spawn(move || {
                for op in ["sync_all", "checkpoint"] {
                    let (mut stream, _) = listener.accept().unwrap();
                    let mut line = String::new();
                    BufReader::new(&stream).read_line(&mut line).unwrap();
                    let request: Value = serde_json::from_str(&line).unwrap();
                    assert_eq!(request["op"], op);
                    assert_eq!(request["capture"], true);
                    writeln!(stream, "{reply}").unwrap();
                    if bad_sync {
                        break;
                    }
                    reply["slot_index"] = json!(1);
                }
            });
            let script = "echo once >> ran";
            let (failed, message) = match client {
                Client::Cli => {
                    let (rc, _, err) = f.vepo(&["run", "work", "--", "sh", "-c", script]);
                    (rc != 0, err)
                }
                Client::Mcp => f.mcp_tool(
                    "vepo_run",
                    json!({"delta":"work","command":["sh","-c",script],"capture":true}),
                ),
            };
            // Wake accept even if a regression skipped the request.
            drop(UnixStream::connect(&sock));
            fs::remove_file(sock).unwrap();
            owner.join().unwrap();
            let phase = if bad_sync { "sync_all" } else { "checkpoint" };
            assert!(failed && message.contains(phase), "{message}");
            if bad_sync {
                assert!(!marker.exists());
            } else {
                assert_eq!(fs::read_to_string(marker).unwrap(), "once\n");
                assert!(message.contains("exited 0"), "{message}");
            }
            assert_eq!(f.delta_id("work"), before, "unexpected fallback run");
        }
    }
}

/// Epoch seconds printed by a test script as `<key>=<secs>`.
fn stamp(output: &str, key: &str) -> u64 {
    let prefix = format!("{key}=");
    output
        .lines()
        .find_map(|l| l.strip_prefix(&prefix))
        .unwrap_or_else(|| panic!("no `{key}=` line in:\n{output}"))
        .parse()
        .unwrap()
}

/// A captured leased run and two capture-off runs overlap on one leased Delta: the captured
/// writes are saved, no capture-off write ever is, and the capture-off runs do not see each
/// other's writes.
#[test]
fn concurrent_capture_on_and_capture_off_runs_stay_separate() {
    let mut f = Fixture::new(AUTOSAVE_SECS);
    f.vepo_ok(&["new", "work"]);
    let slot = f.lease_start("work");

    // Each command writes, stays alive for 3 s, then reports what it sees.
    let on_script = "echo start=$(date +%s); echo 'export const on = 1;' > src/on.ts; sleep 3; \
                     echo end=$(date +%s)";
    let off_script = |tag: &str| {
        format!(
            "echo start=$(date +%s); echo {tag} > src/{tag}.ts; echo {tag} >> src/lib.ts; \
             sleep 3; echo end=$(date +%s); echo files:$(ls src | tr '\n' ' '); cat src/lib.ts"
        )
    };
    let (off1_script, off2_script) = (off_script("off1"), off_script("off2"));
    let (on, off1, off2) = std::thread::scope(|scope| {
        let on = scope.spawn(|| f.vepo(&["run", "work", "--", "sh", "-c", on_script]));
        let off1 = scope.spawn(|| {
            f.vepo(&[
                "run",
                "--no-capture",
                "work",
                "--",
                "sh",
                "-c",
                &off1_script,
            ])
        });
        let off2 = scope.spawn(|| f.mcp_run("work", &off2_script, false));
        (
            on.join().unwrap(),
            off1.join().unwrap(),
            off2.join().unwrap(),
        )
    });
    assert_eq!(on.0, 0, "captured run failed: {}", on.2);
    assert!(
        on.2.contains("lease=slot-"),
        "expected the lease path: {}",
        on.2
    );
    assert_eq!(off1.0, 0, "CLI capture-off run failed: {}", off1.2);
    assert!(
        !off1.2.contains("lease=slot-"),
        "ran in the lease: {}",
        off1.2
    );
    assert_ne!(off2["leased"], true, "ran in the lease: {off2}");
    let off2_out = off2["exec"]["stdout"].as_str().unwrap().to_string();

    // All three were running at the same time.
    let outputs = [on.1.as_str(), off1.1.as_str(), off2_out.as_str()];
    let last_start = outputs.iter().map(|o| stamp(o, "start")).max().unwrap();
    let first_end = outputs.iter().map(|o| stamp(o, "end")).min().unwrap();
    assert!(last_start < first_end, "runs did not overlap: {outputs:?}");

    // Each capture-off run saw its own writes and not the other's.
    for (own, other, out) in [("off1", "off2", &off1.1), ("off2", "off1", &off2_out)] {
        assert!(
            out.contains(&format!("{own}.ts")),
            "{own} lost its own file:\n{out}"
        );
        assert!(
            !out.contains(&format!("{other}.ts")),
            "{own} saw {other}'s file:\n{out}"
        );
        assert!(
            out.ends_with(&format!("{ORIGINAL_LIB}{own}\n")),
            "{own} saw another run's edit to src/lib.ts:\n{out}"
        );
    }

    let assert_only_captured_work = |f: &Fixture, stage: &str| {
        assert_eq!(
            f.delta_file("work", "src/on.ts").as_deref(),
            Some("export const on = 1;\n"),
            "{stage}: captured write not saved"
        );
        assert_eq!(
            f.delta_file("work", "src/lib.ts").as_deref(),
            Some(ORIGINAL_LIB),
            "{stage}: capture-off edit saved"
        );
        for tag in ["off1", "off2"] {
            assert_eq!(
                f.delta_file("work", &format!("src/{tag}.ts")),
                None,
                "{stage}: capture-off file saved"
            );
            assert!(
                !slot.join(format!("src/{tag}.ts")).exists(),
                "{stage}: capture-off file in the leased Slot"
            );
        }
    };
    assert_only_captured_work(&f, "immediately after the runs");
    let saved = f.delta_id("work");
    std::thread::sleep(Duration::from_secs(2 * AUTOSAVE_SECS) + Duration::from_millis(500));
    assert_only_captured_work(&f, "after two autosave intervals");
    assert_eq!(f.delta_id("work"), saved, "autosave saved something more");
    f.lease_end("work");
    assert_only_captured_work(&f, "after `vepo lease end`");
    assert_eq!(f.delta_id("work"), saved, "lease end saved something more");
}

/// A capture-off command that keeps writing across several autosave intervals is never saved,
/// neither while it runs nor afterwards.
fn assert_long_capture_off_run_is_never_autosaved(client: Client) {
    let mut f = Fixture::new(AUTOSAVE_SECS);
    f.vepo_ok(&["new", "work"]);
    f.lease_start("work");
    let before = f.delta_id("work");

    // Writes every half second for 3.5 s: more than two autosave intervals.
    let script = "i=0; while [ $i -lt 7 ]; do echo $i >> src/lib.ts; echo $i > src/tick_$i.ts; \
                  sleep 0.5; i=$((i+1)); done";
    let polls = std::thread::scope(|scope| {
        let run = scope.spawn(|| match client {
            Client::Cli => {
                let (rc, _, err) =
                    f.vepo(&["run", "--no-capture", "work", "--", "sh", "-c", script]);
                assert_eq!(rc, 0, "capture-off run failed: {err}");
            }
            Client::Mcp => {
                f.mcp_run("work", script, false);
            }
        });
        let mut polls = 0;
        while !run.is_finished() {
            assert_eq!(f.delta_id("work"), before, "saved while the command ran");
            polls += 1;
            std::thread::sleep(Duration::from_millis(250));
        }
        run.join().unwrap();
        polls
    });
    assert!(
        polls >= 4,
        "the command did not outlive the polling ({polls})"
    );

    std::thread::sleep(Duration::from_secs(2 * AUTOSAVE_SECS) + Duration::from_millis(500));
    assert_eq!(f.delta_id("work"), before, "saved by a later autosave");
    f.lease_end("work");
    assert_eq!(f.delta_id("work"), before, "saved by `vepo lease end`");
    assert_eq!(
        f.delta_file("work", "src/lib.ts").as_deref(),
        Some(ORIGINAL_LIB)
    );
    assert_eq!(f.delta_file("work", "src/tick_0.ts"), None);
}

#[test]
fn mcp_long_capture_off_run_is_never_autosaved() {
    assert_long_capture_off_run_is_never_autosaved(Client::Mcp);
}

#[test]
fn cli_long_capture_off_run_is_never_autosaved() {
    assert_long_capture_off_run_is_never_autosaved(Client::Cli);
}

/// If the lease cannot save its pending work, the capture-off run does not start, and the
/// pending work stays in the leased Slot untouched.
#[test]
fn capture_off_run_fails_when_pending_lease_work_cannot_be_saved() {
    let mut f = Fixture::new(0);
    f.vepo_ok(&["new", "work"]);
    let slot = f.lease_start("work");

    // The Slot and the Delta now both change `src/lib.ts`: the lease refuses to checkpoint.
    let pending_lib = "export const value = 'slot';\n";
    let pending_new = "export const pending = 1;\n";
    fs::write(slot.join("src/lib.ts"), pending_lib).unwrap();
    fs::write(slot.join("src/pending.ts"), pending_new).unwrap();
    f.vepo_ok(&[
        "edit",
        "work",
        "src/lib.ts",
        "--replace",
        "value = 1",
        "--with",
        "value = 'direct'",
    ]);
    let before = f.delta_id("work");
    let script = "echo ran; echo junk > src/junk.ts";

    let (rc, out, err) = f.vepo(&["run", "--no-capture", "work", "--", "sh", "-c", script]);
    assert_ne!(rc, 0, "run must fail\nstdout:\n{out}\nstderr:\n{err}");
    assert!(!out.contains("ran"), "the command ran: {out}");
    assert!(
        err.contains("with capture off") && err.contains("could not save its pending work"),
        "unexpected error: {err}"
    );
    assert!(
        err.contains("src/lib.ts"),
        "error must name the cause: {err}"
    );

    let (is_error, text) = f.mcp_tool(
        "vepo_run",
        json!({ "delta": "work", "command": ["sh", "-c", script], "capture": false }),
    );
    assert!(is_error, "MCP run must fail: {text}");
    assert!(
        text.contains("with capture off") && text.contains("could not save its pending work"),
        "unexpected MCP error: {text}"
    );

    assert_eq!(
        fs::read_to_string(slot.join("src/lib.ts")).unwrap(),
        pending_lib
    );
    assert_eq!(
        fs::read_to_string(slot.join("src/pending.ts")).unwrap(),
        pending_new
    );
    assert!(!slot.join("src/junk.ts").exists());
    assert_eq!(f.delta_id("work"), before, "a failed run changed the Delta");
    assert_eq!(f.delta_file("work", "src/pending.ts"), None);
    assert_eq!(f.delta_file("work", "src/junk.ts"), None);
}

/// MCP `readonly_paths` are enforced both for a captured run dispatched to the lease and for a
/// capture-off run, which executes outside it.
#[cfg(target_os = "linux")]
#[test]
fn mcp_readonly_paths_hold_on_the_lease_path_and_for_capture_off_runs() {
    let mut f = Fixture::new(0);
    f.vepo_ok(&["new", "work"]);
    let slot = f.lease_start("work");
    let script = "if sh -c 'echo changed > src/lib.ts'; then exit 41; fi; \
                  if touch src/new.ts; then exit 42; fi; \
                  if rm src/lib.ts; then exit 43; fi; \
                  echo ok > allowed.txt && echo checked";

    // `mcp_run_readonly` asserts exit code 0, so no write under `src/` succeeded.
    let off = f.mcp_run_readonly("work", script, false, &["src/"]);
    assert_ne!(off["leased"], true, "capture-off run used the lease: {off}");
    assert!(off["exec"]["stdout"].as_str().unwrap().contains("checked"));
    assert!(!slot.join("allowed.txt").exists());
    assert_eq!(f.delta_file("work", "allowed.txt"), None);

    let on = f.mcp_run_readonly("work", script, true, &["src/"]);
    assert_eq!(on["leased"], true, "captured run must use the lease: {on}");
    assert!(on["exec"]["stdout"].as_str().unwrap().contains("checked"));
    assert_eq!(
        fs::read_to_string(slot.join("src/lib.ts")).unwrap(),
        ORIGINAL_LIB
    );
    assert!(!slot.join("src/new.ts").exists());
    assert_eq!(
        f.delta_file("work", "src/lib.ts").as_deref(),
        Some(ORIGINAL_LIB)
    );
    assert_eq!(f.delta_file("work", "src/new.ts"), None);
    assert_eq!(f.delta_file("work", "allowed.txt").as_deref(), Some("ok\n"));
    f.lease_end("work");
}

/// A valid but unrelated index must not determine which tracked files a
/// diagnostic checks, even when the cached source bytes are still correct.
#[cfg(target_os = "macos")]
#[test]
fn private_check_and_build_reconstruct_the_pinned_index() {
    let f = Fixture::new(AUTOSAVE_SECS);
    fs::write(
        f.repo.join("vepo.toml"),
        "check_cmd = 'git ls-files --error-unmatch src/lib.ts'\n",
    )
    .unwrap();
    f.vepo_ok(&["new", "work"]);
    f.vepo_ok(&["check", "work"]);

    // This fixture has a dedicated HOME and just one repository and commit.
    let bases = f.home.join(".cache/vepo/private-bases");
    let repo = fs::read_dir(bases).unwrap().next().unwrap().unwrap().path();
    let head = Command::new("git")
        .current_dir(&f.repo)
        .args(["rev-parse", "HEAD"])
        .output()
        .unwrap();
    assert!(head.status.success());
    let index = repo
        .join(String::from_utf8(head.stdout).unwrap().trim())
        .join("tree/.git/index");
    assert!(index.is_file(), "no private base cache at {index:?}");

    for args in [
        &["check", "work"][..],
        &[
            "run",
            "work",
            "--no-capture",
            "--",
            "git",
            "ls-files",
            "--error-unmatch",
            "src/lib.ts",
        ],
    ] {
        let poison = Command::new("git")
            .current_dir(&f.repo)
            .env("GIT_INDEX_FILE", &index)
            .args(["read-tree", "--empty"])
            .output()
            .unwrap();
        assert!(poison.status.success(), "{poison:?}");
        let output = f.vepo_ok(args);
        assert!(output.lines().any(|line| line == "src/lib.ts"), "{output}");
    }
}

/// `vepo check` / MCP `vepo_check` are always capture-off: their writes must not stay in the
/// leased Slot or reach the Delta, however the lease gets saved afterwards.
#[test]
fn check_with_active_lease_never_leaves_writes_in_slot_or_delta() {
    let mut f = Fixture::new(AUTOSAVE_SECS);
    fs::write(
        f.repo.join("vepo.toml"),
        format!("check_cmd = {WRITE_SCRIPT:?}\n"),
    )
    .unwrap();
    f.vepo_ok(&["new", "work"]);
    let slot = f.lease_start("work");
    let before = f.delta_id("work");

    let (rc, out, err) = f.vepo(&["check", "work"]);
    assert_eq!(rc, 0, "vepo check failed\nstdout:\n{out}\nstderr:\n{err}");
    assert!(err.contains("[vepo check] passed in "), "{err}");
    assert!(
        !err.contains("lease=slot-"),
        "check must not run in the leased Slot: {err}"
    );
    let (is_error, text) = f.mcp_tool("vepo_check", json!({ "delta": "work" }));
    assert!(!is_error, "MCP vepo_check failed: {text}");
    let outcome: Value = serde_json::from_str(&text).unwrap();
    assert_eq!(outcome["exit_code"], 0, "{outcome}");
    assert_ne!(outcome["leased"], true, "{outcome}");

    std::thread::sleep(Duration::from_secs(2 * AUTOSAVE_SECS) + Duration::from_millis(500));
    f.vepo_ok(&["slot", "sync", "work"]);
    assert!(!slot.join("src/capture_off_new.ts").exists());
    assert_eq!(
        fs::read_to_string(slot.join("src/lib.ts")).unwrap(),
        ORIGINAL_LIB
    );
    f.lease_end("work");
    assert_eq!(f.delta_id("work"), before);
    assert_eq!(
        f.delta_file("work", "src/lib.ts").as_deref(),
        Some(ORIGINAL_LIB)
    );
    assert!(f.delta_file("work", "src/capture_off_new.ts").is_none());
}

#[test]
fn slot_transition_mcp_refuses_fresh_slot_when_recovery_is_pending() {
    let f = Fixture::new(0);
    f.vepo_ok(&["new", "pending"]);
    let path = vepo_project::lease_client::transition_path(&f.repo, "pending");
    fs::create_dir_all(path.parent().unwrap()).unwrap();
    fs::write(&path, b"interrupted").unwrap();
    for capture in [true, false] {
        let (error, message) = f.mcp_tool(
            "vepo_run",
            json!({
                "delta":"pending", "command":["true"],"capture":capture
            }),
        );
        assert!(error && message.contains("transition"), "{message}");
    }
    assert_eq!(fs::read(path).unwrap(), b"interrupted");
}

#[test]
fn admission_required_hook_never_yields_a_false_mcp_pass() {
    let f = Fixture::new(0);
    f.vepo_ok(&["new", "work"]);
    fs::write(
        f.repo.join("vepo.toml"),
        "check_cmd = 'echo ran'\n[hooks]\non_mount = 'exit 42'\n",
    )
    .unwrap();
    let (code, stdout, stderr) = f.vepo(&["check", "work"]);
    assert_ne!(code, 0, "{stdout}");
    assert!(stderr.contains("checkout hook failed"), "{stderr}");
    let (failed, message) = f.mcp_tool("vepo_check", json!({"delta":"work"}));
    assert!(failed && message.contains("hook"), "{message}");
}

#[test]
fn admission_checks_backend_before_syncing_the_lease() {
    let mut f = Fixture::new(0);
    f.vepo_ok(&["new", "work"]);
    let slot = f.lease_start("work");
    let before = f.delta_id("work");
    fs::write(slot.join("pending.txt"), "still pending").unwrap();
    let marker = f.home.join("plugin");
    fs::write(
        f.repo.join("vepo.toml"),
        format!("backend = \"plugin:touch {}\"\n", marker.display()),
    )
    .unwrap();
    let (code, out, err) = f.vepo(&["run", "work", "--", "touch", "child"]);
    assert_ne!(code, 0, "{out}");
    assert!(err.contains("lease"), "{err}");
    let (failed, message) = f.mcp_tool(
        "vepo_run",
        json!({"delta":"work", "command":["touch","child"]}),
    );
    assert!(failed && message.contains("backend"), "{message}");
    assert!(!marker.exists() && !slot.join("child").exists());
    assert_eq!(before, f.delta_id("work"), "unexpected checkpoint");
    // Explicit local choice overrides configuration and can still use this owner.
    f.vepo_ok(&[
        "run",
        "work",
        "--backend",
        "mac-skeleton",
        "--",
        "touch",
        "local",
    ]);
    assert!(slot.join("local").exists());
    assert!(!marker.exists());
    f.lease_end("work");
}

#[test]
fn admission_mcp_never_substitutes_a_local_command_for_a_plugin() {
    let f = Fixture::new(0);
    f.vepo_ok(&["new", "work"]);
    let marker = f.home.join("plugin");
    fs::write(
        f.repo.join("vepo.toml"),
        format!("backend = \"plugin:touch {}\"\n", marker.display()),
    )
    .unwrap();
    let before = f.delta_id("work");
    let (failed, message) = f.mcp_tool(
        "vepo_run",
        json!({"delta":"work", "command":["touch","child"]}),
    );
    assert!(failed && message.contains("backend"), "{message}");
    assert!(!marker.exists());
    assert_eq!(before, f.delta_id("work"));
}

#[test]
fn admission_config_and_command_use_one_snapshot_across_checkpoint() {
    use std::io::{BufRead, BufReader};
    use std::os::unix::net::UnixListener;
    for client in [Client::Cli, Client::Mcp] {
        let f = Fixture::new(0);
        f.vepo_ok(&["new", "work"]);
        let cfg = f.repo.join("vepo.toml");
        fs::write(&cfg, "check_cmd = 'echo original'\n").unwrap();
        let sock = vepo_project::lease_client::lease_sock_path(&f.repo, "work");
        let listener = UnixListener::bind(&sock).unwrap();
        let owner = std::thread::spawn(move || {
            let (mut s, _) = listener.accept().unwrap();
            let mut line = String::new();
            BufReader::new(&s).read_line(&mut line).unwrap();
            let request: Value = serde_json::from_str(&line).unwrap();
            assert_eq!(request["op"], "checkpoint");
            fs::write(cfg, "check_cmd = 'exit 41'\nbackend = 'remote'\n").unwrap();
            fs::remove_file(sock).unwrap();
            writeln!(s, "{}", json!({"ok":true})).unwrap();
        });
        match client {
            Client::Cli => assert!(f.vepo_ok(&["check", "work"]).contains("original")),
            Client::Mcp => {
                let (err, msg) = f.mcp_tool("vepo_check", json!({"delta":"work"}));
                assert!(!err && msg.contains("original"), "{msg}");
            }
        }
        owner.join().unwrap();
    }
}

#[test]
fn admission_refuses_changed_links_before_external_transport() {
    use std::os::unix::fs::{symlink, PermissionsExt};
    let f = Fixture::new(0);
    symlink("src/lib.ts", f.repo.join("link")).unwrap();
    for args in [["add", "link"].as_slice(), &["commit", "-qm", "link"]] {
        assert!(Command::new("git")
            .args(args)
            .current_dir(&f.repo)
            .status()
            .unwrap()
            .success());
    }
    f.vepo_ok(&["new", "work"]);
    // An unchanged link needs no staging and is accepted by a recording plugin.
    f.vepo_ok(&[
        "run",
        "work",
        "--no-capture",
        "--backend",
        "plugin:cat >/dev/null; echo '{\"exit_code\":0}'",
        "--",
        "true",
    ]);
    f.vepo_ok(&["mv", "work", "link", "moved"]);
    // Supply only local stubs for every external transport, even on regression.
    for name in ["ssh", "limactl", "tar", "plugin-stub"] {
        let stub = f.home.join(name);
        fs::write(&stub, "#!/bin/sh\ntouch \"$HOME/launched\"\nexit 1\n").unwrap();
        fs::set_permissions(stub, fs::Permissions::from_mode(0o755)).unwrap();
    }
    let path = std::env::join_paths(
        std::iter::once(f.home.clone())
            .chain(std::env::split_paths(&std::env::var_os("PATH").unwrap())),
    )
    .unwrap();
    for backend in [
        &["plugin:plugin-stub"][..],
        &["mac-vm", "--vm", "guest"],
        &[
            "remote",
            "--remote-host",
            "unused.invalid",
            "--remote-repo",
            "/repo",
        ],
    ] {
        for capture in [true, false] {
            let mut args = vec!["run", "work", "--backend"];
            args.extend_from_slice(backend);
            if !capture {
                args.push("--no-capture");
            }
            args.extend(["--", "true"]);
            let output = f.command(&args).env("PATH", &path).output().unwrap();
            let err = String::from_utf8_lossy(&output.stderr);
            assert!(
                !output.status.success()
                    && err.contains("changed symlink")
                    && err.contains("moved"),
                "{args:?} {err}"
            );
            assert!(!f.home.join("launched").exists());
        }
    }
}

#[test]
fn admission_refuses_host_hooks_before_checkpoint_or_plugin_launch() {
    let mut f = Fixture::new(0);
    f.vepo_ok(&["new", "work"]);
    let slot = f.lease_start("work");
    let before = f.delta_id("work");
    fs::write(slot.join("pending.txt"), "pending").unwrap();
    let plugin = "plugin:touch plugin-started; cat >/dev/null; echo '{\"exit_code\":0}'";
    for flag in ["--on-mount", "--on-teardown"] {
        let (code, out, err) = f.vepo(&[
            "run",
            "work",
            "--no-capture",
            "--backend",
            plugin,
            flag,
            "touch host-changed",
            "--",
            "touch",
            "child",
        ]);
        assert!(
            !f.repo.join("host-changed").exists(),
            "hook wrote to repository"
        );
        assert!(!f.repo.join("plugin-started").exists());
        assert!(!slot.join("child").exists());
        assert_ne!(code, 0, "{out}");
        assert!(err.contains("CHECKOUT_HOOK_UNAVAILABLE"), "{err}");
        assert_eq!(before, f.delta_id("work"));
    }
    f.lease_end("work");
}

#[test]
fn resolve_clients_keep_the_whole_side_and_only_move_named_refs() {
    use vepo_core::{
        Conflict, ConflictSide, Delta, DeltaOp, HashId, OpKind, OpTier, Provenance, VepoStore,
    };
    let f = Fixture::new(0);
    fs::write(f.repo.join("cfg.json"), "{}\n").unwrap();
    for args in [&["add", "cfg.json"][..], &["commit", "-qm", "config"]] {
        assert!(Command::new("git")
            .args(args)
            .current_dir(&f.repo)
            .status()
            .unwrap()
            .success());
    }
    f.vepo_ok(&["new", "cli"]);
    let store = VepoStore::open(&f.repo).unwrap();
    let initial = store.resolve("cli").unwrap();
    let side = |owner: &str, key: &str| ConflictSide {
        delta_id: HashId::from_bytes(owner.as_bytes()),
        op: DeltaOp {
            path: "cfg.json".into(),
            tier: OpTier::Structural,
            key: format!("key:/{key}"),
            op: OpKind::SetKey {
                key_path: format!("/{key}"),
                value_json: "1".into(),
                base_value_json: None,
                after_key: None,
            },
        },
    };
    let group = side("one", "a");
    let conflict = Conflict::new(
        "cfg.json",
        "file:*",
        "file conflict",
        vec![group.clone(), side("one", "b"), side("two", "c")],
    );
    let index = conflict
        .sides
        .iter()
        .position(|s| s.delta_id == group.delta_id)
        .unwrap();
    let cid = conflict.id.short().to_owned();
    let parent = Delta::new(
        vec![initial.id],
        initial.base,
        vec![],
        vec![conflict],
        Provenance::new("fixture", "group"),
    );
    store.put_delta_and_set_ref(&parent, "cli").unwrap();
    store.set_ref("mcp", &parent.id).unwrap();
    f.vepo_ok(&["resolve", "cli", &cid, "--side", &index.to_string()]);
    let (error, msg) = f.mcp_tool(
        "vepo_resolve",
        json!({"delta":"mcp","conflict_id":cid,"side":index}),
    );
    assert!(!error, "{msg}");
    for name in ["cli", "mcp"] {
        let resolved = store.resolve(name).unwrap();
        assert!(resolved.conflicts.is_empty());
        let contents = f.delta_file(name, "cfg.json").unwrap();
        assert_eq!(
            serde_json::from_str::<Value>(&contents).unwrap(),
            json!({"a":1,"b":1}),
            "{name}"
        );
    }
    for target in [parent.id.as_str(), parent.id.short()] {
        assert_ne!(f.vepo(&["resolve", target, &cid, "--drop"]).0, 0);
        assert!(
            f.mcp_tool(
                "vepo_resolve",
                json!({"delta":target, "conflict_id":cid,"drop":true})
            )
            .0
        );
        assert!(store.resolve_ref_delta(target).unwrap().is_none());
    }
}

#[test]
fn exports_include_live_edits_and_mcp_cannot_force_over_a_foreign_branch() {
    let mut f = Fixture::new(0);
    f.vepo_ok(&["new", "work"]);
    let slot = f.lease_start("work");
    for (branch, body) in [("from-mcp", "first"), ("from-cli", "second")] {
        fs::write(slot.join("pending.txt"), body).unwrap();
        if branch == "from-mcp" {
            let (error, msg) = f.mcp_tool("vepo_export", json!({"delta":"work","branch":branch}));
            assert!(!error, "{msg}");
        } else {
            f.vepo_ok(&["export", "work", "--branch", branch]);
        }
        let out = Command::new("git")
            .current_dir(&f.repo)
            .args(["show", &format!("{branch}:pending.txt")])
            .output()
            .unwrap();
        assert!(out.status.success());
        assert_eq!(out.stdout, body.as_bytes());
    }
    assert!(Command::new("git")
        .current_dir(&f.repo)
        .args(["branch", "foreign"])
        .status()
        .unwrap()
        .success());
    let (error, msg) = f.mcp_tool(
        "vepo_export",
        json!({"delta":"work","branch":"foreign","force":true}),
    );
    assert!(error && msg.contains("--force"), "{msg}");
    f.lease_end("work");
}
