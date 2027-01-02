//! Commands must not report success when they did something other than what was asked.
//!
//! One test per defect from the December 2026 command audit. Every test runs in a temporary
//! repository with its own Slot pool and data directory.

use std::fs;
use std::path::Path;
use std::process::{Command, Stdio};
use tempfile::TempDir;

mod common;

struct Fixture {
    repo: TempDir,
    pool: TempDir,
}

impl Fixture {
    /// A repository holding `files`, committed on `main`, with a Vepo store.
    fn new(files: &[(&str, &str)]) -> Self {
        let _ = common::ensure_isolated_data_dir();
        let repo = TempDir::new().unwrap();
        let pool = TempDir::new().unwrap();
        let p = repo.path();
        git(p, &["init", "-q", "-b", "main"]);
        // `vepo export` commits with the repository's own identity; a machine with no global
        // Git identity (CI, a fresh VM) has none unless the fixture sets one.
        git(p, &["config", "user.name", "t"]);
        git(p, &["config", "user.email", "t@t"]);
        for (rel, body) in files {
            fs::create_dir_all(p.join(rel).parent().unwrap()).unwrap();
            fs::write(p.join(rel), body).unwrap();
        }
        git(p, &["add", "."]);
        git(p, &["commit", "-qm", "init"]);
        let f = Self { repo, pool };
        f.ok(&["init"]);
        f
    }

    fn path(&self) -> &Path {
        self.repo.path()
    }

    fn command(&self) -> Command {
        let mut cmd = Command::new(env!("CARGO_BIN_EXE_vepo"));
        common::clear_slot_environment(&mut cmd);
        cmd.current_dir(self.path())
            .env("VEPO_SKELETON_DIR", self.pool.path())
            .env("VEPO_LEASE_AUTOSAVE_SECS", "0")
            .env("VEPO_SLOT_PREWARM", "0")
            .env("GIT_CONFIG_GLOBAL", "/dev/null")
            .stdin(Stdio::null());
        cmd
    }

    fn vepo(&self, args: &[&str]) -> (i32, String, String) {
        let out = self.command().args(args).output().unwrap();
        (
            out.status.code().unwrap_or(-1),
            String::from_utf8_lossy(&out.stdout).to_string(),
            String::from_utf8_lossy(&out.stderr).to_string(),
        )
    }

    fn ok(&self, args: &[&str]) -> String {
        let (rc, out, err) = self.vepo(args);
        assert_eq!(rc, 0, "vepo {args:?} failed\nstdout: {out}\nstderr: {err}");
        out
    }

    /// Run a command that must fail; returns its exit code and stderr.
    fn fails(&self, args: &[&str]) -> (i32, String) {
        let (rc, out, err) = self.vepo(args);
        assert_ne!(
            rc, 0,
            "vepo {args:?} should fail\nstdout: {out}\nstderr: {err}"
        );
        (rc, err)
    }

    fn write(&self, rel: &str, body: &str) {
        let path = self.path().join(rel);
        fs::create_dir_all(path.parent().unwrap()).unwrap();
        fs::write(path, body).unwrap();
    }

    fn read(&self, rel: &str) -> String {
        fs::read_to_string(self.path().join(rel)).unwrap()
    }

    /// Set a file's whole content in a Delta.
    fn edit(&self, delta: &str, rel: &str, body: &str) {
        let src = self.pool.path().join("edit-body");
        fs::write(&src, body).unwrap();
        self.ok(&["edit", delta, rel, "--file", src.to_str().unwrap()]);
    }
}

fn git(dir: &Path, args: &[&str]) -> String {
    let out = Command::new("git")
        .current_dir(dir)
        .args(["-c", "user.name=t", "-c", "user.email=t@t"])
        .args(args)
        .env("GIT_CONFIG_GLOBAL", "/dev/null")
        .output()
        .unwrap();
    assert!(
        out.status.success(),
        "git {args:?}: {}",
        String::from_utf8_lossy(&out.stderr)
    );
    String::from_utf8_lossy(&out.stdout).to_string()
}

// ---------------------------------------------------------------------------------------------
// `vepo apply` must refuse to overwrite local changes, whatever the path looks like.
// ---------------------------------------------------------------------------------------------

fn assert_apply_refused(f: &Fixture, delta: &str, path: &str) {
    let (rc, err) = f.fails(&["apply", delta]);
    assert_eq!(rc, 1, "{err}");
    assert!(
        err.contains("has local changes that collide") && err.contains(path),
        "refusal should name `{path}`: {err}"
    );
}

#[test]
fn apply_refuses_to_overwrite_a_modified_file_whose_name_git_quotes() {
    let f = Fixture::new(&[("sp ace.txt", "base\n"), ("caf\u{e9}.txt", "base\n")]);
    f.ok(&["new", "d"]);
    f.edit("d", "sp ace.txt", "from delta\n");
    f.edit("d", "caf\u{e9}.txt", "from delta\n");
    f.write("sp ace.txt", "local work\n");
    assert_apply_refused(&f, "d", "sp ace.txt");
    assert_eq!(f.read("sp ace.txt"), "local work\n");

    git(f.path(), &["checkout", "--", "sp ace.txt"]);
    f.write("caf\u{e9}.txt", "local work\n");
    assert_apply_refused(&f, "d", "caf\u{e9}.txt");
    assert_eq!(f.read("caf\u{e9}.txt"), "local work\n");
    assert_eq!(
        f.read("sp ace.txt"),
        "base\n",
        "a refused apply writes nothing"
    );
}

#[test]
fn apply_refuses_to_overwrite_a_file_in_an_untracked_directory() {
    let f = Fixture::new(&[("a.txt", "base\n")]);
    f.ok(&["new", "d"]);
    f.edit("d", "notes/todo.txt", "from delta\n");
    f.write("notes/todo.txt", "local work\n");
    assert_apply_refused(&f, "d", "notes/todo.txt");
    assert_eq!(f.read("notes/todo.txt"), "local work\n");
}

#[test]
fn apply_refuses_to_overwrite_a_staged_rename() {
    let f = Fixture::new(&[("old.txt", "one\ntwo\nthree\nfour\n"), ("a.txt", "base\n")]);
    f.ok(&["new", "d"]);
    f.edit("d", "new.txt", "from delta\n");
    git(f.path(), &["mv", "old.txt", "new.txt"]);
    assert_apply_refused(&f, "d", "new.txt");
    assert_eq!(f.read("new.txt"), "one\ntwo\nthree\nfour\n");
}

#[test]
fn apply_refuses_to_overwrite_an_ignored_local_file() {
    let f = Fixture::new(&[(".gitignore", ".env\nbuild/\n"), ("a.txt", "base\n")]);
    f.ok(&["new", "d"]);
    f.edit("d", ".env", "FROM=delta\n");
    f.edit("d", "build/out.txt", "from delta\n");
    f.write("build/out.txt", "local build\n");
    assert_apply_refused(&f, "d", "build/out.txt");
    fs::remove_dir_all(f.path().join("build")).unwrap();
    f.write("build/other.txt", "unrelated local build\n");
    f.write(".env", "SECRET=local\n");
    assert_apply_refused(&f, "d", ".env");
    assert_eq!(f.read(".env"), "SECRET=local\n");
}

#[test]
fn apply_still_writes_when_local_changes_are_elsewhere() {
    let f = Fixture::new(&[
        (".gitignore", "build/\n"),
        ("sp ace.txt", "base\n"),
        ("other file.txt", "base\n"),
    ]);
    f.ok(&["new", "d"]);
    f.edit("d", "sp ace.txt", "from delta\n");
    f.edit("d", "build/gen.txt", "from delta\n");
    f.write("other file.txt", "local work\n");
    f.write("untracked dir/x.txt", "local\n");
    f.write("build/cache.bin", "local\n");
    f.ok(&["apply", "d"]);
    assert_eq!(f.read("sp ace.txt"), "from delta\n");
    assert_eq!(f.read("build/gen.txt"), "from delta\n");
    assert_eq!(f.read("other file.txt"), "local work\n");
}

// ---------------------------------------------------------------------------------------------
// `vepo setup codex --global` / `vepo setup codex-app` must leave `~/.codex/config.toml` exactly
// as they found it after `--uninstall`.
// ---------------------------------------------------------------------------------------------

struct CodexHome {
    fixture: Fixture,
    home: TempDir,
}

impl CodexHome {
    fn new() -> Self {
        Self {
            fixture: Fixture::new(&[("a.txt", "base\n")]),
            home: TempDir::new().unwrap(),
        }
    }

    fn config_path(&self) -> std::path::PathBuf {
        self.home.path().join(".codex/config.toml")
    }

    fn hooks_path(&self) -> std::path::PathBuf {
        self.home.path().join(".codex/hooks.json")
    }

    fn set_config(&self, body: &str) {
        fs::create_dir_all(self.config_path().parent().unwrap()).unwrap();
        fs::write(self.config_path(), body).unwrap();
    }

    fn config(&self) -> String {
        fs::read_to_string(self.config_path()).unwrap()
    }

    fn setup(&self, args: &[&str]) -> String {
        let out = self
            .fixture
            .command()
            .env("HOME", self.home.path())
            .arg("setup")
            .args(args)
            .output()
            .unwrap();
        assert!(
            out.status.success(),
            "vepo setup {args:?}: {}",
            String::from_utf8_lossy(&out.stderr)
        );
        String::from_utf8_lossy(&out.stdout).to_string()
    }
}

const CODEX_CLI: &[&str] = &["codex", "--global", "--no-shim"];
const CODEX_APP: &[&str] = &["codex-app", "--global"];

fn with_uninstall<'a>(args: &[&'a str]) -> Vec<&'a str> {
    let mut v = args.to_vec();
    v.push("--uninstall");
    v
}

/// The vepo table must parse as TOML next to everything else, and nothing else may be lost.
fn assert_valid_toml_with_vepo(config: &str, original: &str) {
    let parsed: toml::Table = toml::from_str(config)
        .unwrap_or_else(|e| panic!("installed config is not valid TOML: {e}\n{config:?}"));
    assert_eq!(
        parsed["mcp_servers"]["vepo"]["args"][0].as_str(),
        Some("mcp")
    );
    let before: toml::Table = toml::from_str(original).unwrap();
    for key in before.keys().filter(|k| *k != "mcp_servers") {
        assert_eq!(parsed.get(key), before.get(key), "key `{key}` changed");
    }
}

const REALISTIC_CODEX_CONFIGS: &[&str] = &[
    "",
    "\n",
    "model = \"gpt-5\"\n",
    "model = \"gpt-5\"",
    "model = \"gpt-5\"\n\n\n",
    "# my settings\nmodel = \"gpt-5\"\napproval_policy = \"on-request\"\n\n[mcp_servers.other]\ncommand = \"other\"\nargs = [\"serve\"]\n",
    "model = \"gpt-5\"\n\n[mcp_servers.other]\ncommand = \"other\"\n\n[profiles.fast]\nmodel = \"gpt-5-mini\"",
    "[profiles.fast]\nmodel = \"gpt-5-mini\"\n# trailing note\n",
];

#[test]
fn codex_config_install_then_uninstall_restores_every_byte() {
    let h = CodexHome::new();
    // (installer, uninstaller): each command undoes itself, and `codex-app --uninstall` also
    // removes the marked block that `codex --global` wrote.
    for (install, uninstall) in [
        (CODEX_APP, CODEX_APP),
        (CODEX_CLI, CODEX_CLI),
        (CODEX_CLI, CODEX_APP),
    ] {
        for original in REALISTIC_CODEX_CONFIGS {
            h.set_config(original);
            h.setup(install);
            let installed = h.config();
            assert_valid_toml_with_vepo(&installed, original);
            assert!(installed.starts_with(original), "{installed:?}");
            h.setup(&with_uninstall(uninstall));
            assert_eq!(
                h.config(),
                *original,
                "{install:?} then {uninstall:?} on {original:?}\ninstalled: {installed:?}"
            );
        }
    }
}

#[test]
fn codex_config_uninstall_keeps_tables_added_after_the_vepo_table() {
    let h = CodexHome::new();
    let later = "\n[mcp_servers.later]\ncommand = \"later\"\n\n# fast profile\n[profiles.fast]\nmodel = \"gpt-5-mini\"\n";
    for (install, uninstall) in [
        (CODEX_APP, CODEX_APP),
        (CODEX_CLI, CODEX_CLI),
        (CODEX_CLI, CODEX_APP),
    ] {
        // Vepo table first (empty file before install) and in the middle.
        for original in ["", "model = \"gpt-5\"\n", "[a]\nx = 1\n\n[b]\ny = 2\n"] {
            h.set_config(original);
            h.setup(install);
            let installed = format!("{}{later}", h.config());
            h.set_config(&installed);
            assert_valid_toml_with_vepo(&installed, &format!("{original}{later}"));
            h.setup(&with_uninstall(uninstall));
            assert_eq!(
                h.config(),
                format!("{original}{later}"),
                "{install:?} then {uninstall:?} on {original:?}"
            );
        }
    }
}

#[test]
fn codex_app_uninstall_handles_tables_written_by_earlier_versions() {
    let h = CodexHome::new();
    let table = "[mcp_servers.vepo]\ncommand = \"/usr/local/bin/vepo\"\nargs = [\"mcp\"]\n";
    let marked = "# BEGIN vepo-mcp\n[mcp_servers.vepo]\ncommand = \"vepo\"\nargs = [\"mcp\"]\n# END vepo-mcp\n";
    for (before, expected) in [
        // Unmarked table (what `setup codex-app` wrote), last, first and in the middle.
        (format!("model = \"gpt-5\"\n\n{table}"), "model = \"gpt-5\"\n".to_string()),
        (format!("\n{table}"), String::new()),
        (
            format!("model = \"gpt-5\"\n\n{table}\n[mcp_servers.other]\ncommand = \"o\"\n"),
            "model = \"gpt-5\"\n\n[mcp_servers.other]\ncommand = \"o\"\n".to_string(),
        ),
        // The next table directly below, with its own comment.
        (
            format!("{table}# the other server\n[mcp_servers.other]\ncommand = \"o\"\n"),
            "# the other server\n[mcp_servers.other]\ncommand = \"o\"\n".to_string(),
        ),
        // A sub-table of the vepo server goes with it.
        (
            format!("model = \"gpt-5\"\n\n{table}\n[mcp_servers.vepo.env]\nVEPO_X = \"1\"\n\n[z]\nq = 1\n"),
            "model = \"gpt-5\"\n\n[z]\nq = 1\n".to_string(),
        ),
        // Marked block (what `setup codex --global` wrote) in the middle.
        (
            format!("model = \"gpt-5\"\n\n{marked}\n[mcp_servers.other]\ncommand = \"o\"\n"),
            "model = \"gpt-5\"\n\n[mcp_servers.other]\ncommand = \"o\"\n".to_string(),
        ),
    ] {
        h.set_config(&before);
        h.setup(&with_uninstall(CODEX_APP));
        let after = h.config();
        assert_eq!(after, expected, "uninstall on {before:?}");
        toml::from_str::<toml::Table>(&after).expect("valid TOML after uninstall");
    }
}

#[test]
fn codex_cli_uninstall_leaves_a_table_it_did_not_mark() {
    let h = CodexHome::new();
    let config =
        "model = \"gpt-5\"\n\n[mcp_servers.vepo]\ncommand = \"/opt/vepo\"\nargs = [\"mcp\"]\n";
    h.set_config(config);
    h.setup(&with_uninstall(CODEX_CLI));
    assert_eq!(h.config(), config);
}

// ---------------------------------------------------------------------------------------------
// `vepo setup codex` upgrades the hook matcher it wrote before `Bash` was added.
// ---------------------------------------------------------------------------------------------

fn post_tool_use(h: &CodexHome) -> Vec<serde_json::Value> {
    let v: serde_json::Value =
        serde_json::from_str(&fs::read_to_string(h.hooks_path()).unwrap()).unwrap();
    v["hooks"]["PostToolUse"].as_array().unwrap().clone()
}

#[test]
fn setup_codex_upgrades_the_stale_hook_matcher_it_wrote() {
    let h = CodexHome::new();
    fs::create_dir_all(h.hooks_path().parent().unwrap()).unwrap();
    let sync = serde_json::json!({ "type": "command", "command": "vepo slot sync --from-hook" });
    let user_entry = serde_json::json!({
        "matcher": "apply_patch",
        "hooks": [{ "type": "command", "command": "my-linter" }],
    });
    fs::write(
        h.hooks_path(),
        serde_json::to_string_pretty(&serde_json::json!({
            "hooks": {
                "PostToolUse": [
                    user_entry,
                    { "matcher": "apply_patch|shell", "hooks": [sync] },
                ],
                "SessionEnd": [{ "hooks": [sync] }],
            },
            "other": true,
        }))
        .unwrap(),
    )
    .unwrap();

    let out = h.setup(CODEX_CLI);
    assert!(out.contains("updated"), "{out}");
    let entries = post_tool_use(&h);
    assert_eq!(
        entries.len(),
        2,
        "upgraded in place, not duplicated: {entries:?}"
    );
    assert_eq!(entries[0], user_entry);
    assert_eq!(entries[1]["matcher"], "apply_patch|shell|Bash");
    assert_eq!(entries[1]["hooks"], serde_json::json!([sync]));

    let before = fs::read(h.hooks_path()).unwrap();
    let out = h.setup(CODEX_CLI);
    assert!(out.contains("already configured"), "{out}");
    assert_eq!(
        fs::read(h.hooks_path()).unwrap(),
        before,
        "second run is a no-op"
    );
}

#[test]
fn setup_codex_leaves_a_customised_hook_entry_alone() {
    let sync = serde_json::json!({ "type": "command", "command": "vepo slot sync --from-hook" });
    for custom in [
        // Another matcher.
        serde_json::json!({ "matcher": "apply_patch", "hooks": [sync] }),
        // The old matcher, but the user added a hook of their own to the entry.
        serde_json::json!({
            "matcher": "apply_patch|shell",
            "hooks": [sync, { "type": "command", "command": "my-linter" }],
        }),
        // The old matcher with an extra setting on the hook.
        serde_json::json!({
            "matcher": "apply_patch|shell",
            "hooks": [{ "type": "command", "command": "vepo slot sync --from-hook", "timeout": 5 }],
        }),
    ] {
        let h = CodexHome::new();
        fs::create_dir_all(h.hooks_path().parent().unwrap()).unwrap();
        fs::write(
            h.hooks_path(),
            serde_json::to_string_pretty(&serde_json::json!({
                "hooks": { "PostToolUse": [custom], "SessionEnd": [{ "hooks": [sync] }] },
            }))
            .unwrap(),
        )
        .unwrap();
        h.setup(CODEX_CLI);
        assert_eq!(post_tool_use(&h), vec![custom.clone()], "entry was changed");
    }
}

// ---------------------------------------------------------------------------------------------
// A `vepo.toml` that cannot be read in full stops commands that run or verify something.
// ---------------------------------------------------------------------------------------------

/// `command` must be an array: this one mistake used to drop `check_cmd` and the policy with it.
const BROKEN_VEPO_TOML: &str =
    "check_cmd = \"exit 7\"\n\n[verify.fast]\ncommand = \"sh -c 'exit 7'\"\n";

#[test]
fn commands_that_run_or_verify_refuse_an_unreadable_vepo_toml() {
    let f = Fixture::new(&[("a.txt", "base\n"), ("vepo.toml", BROKEN_VEPO_TOML)]);
    f.ok(&["new", "d"]);
    f.ok(&["new", "e"]);
    for args in [
        &["check", "d"][..],
        &["run", "d", "--", "true"],
        &["verify", "d", "--policy", "fast"],
        &["verify", "d", "--", "true"],
        &["compare", "d", "e", "--policy", "fast"],
        &["queue", "d", "--", "true"],
    ] {
        let (rc, err) = f.fails(args);
        assert_eq!(rc, 1, "vepo {args:?}: {err}");
        assert!(err.contains("INVALID_CONFIG: "), "vepo {args:?}: {err}");
        assert!(
            err.contains("vepo.toml line 4"),
            "names file and line: {err}"
        );
        assert!(
            err.contains("key `verify.fast.command`"),
            "names the key: {err}"
        );
        assert!(
            err.contains("expected a sequence"),
            "names the problem: {err}"
        );
    }
}

#[test]
fn read_only_commands_still_work_with_an_unreadable_vepo_toml() {
    let f = Fixture::new(&[("a.txt", "base\n"), ("vepo.toml", BROKEN_VEPO_TOML)]);
    f.ok(&["new", "d"]);
    f.ok(&[
        "edit",
        "d",
        "a.txt",
        "--replace",
        "base",
        "--with",
        "changed",
    ]);
    assert!(f.ok(&["read", "d", "a.txt"]).contains("changed"));
    f.ok(&["list"]);
    f.ok(&["status"]);
    f.ok(&["diff", "d"]);
    f.ok(&["grep", "d", "changed"]);
}

#[test]
fn a_valid_vepo_toml_still_runs_its_check_cmd() {
    let f = Fixture::new(&[
        ("a.txt", "base\n"),
        ("vepo.toml", "check_cmd = \"exit 7\"\n"),
    ]);
    f.ok(&["new", "d"]);
    let (rc, _, _) = f.vepo(&["check", "d"]);
    assert_eq!(rc, 7);
}

// ---------------------------------------------------------------------------------------------
// Smaller inconsistencies: a request the command cannot honour is an error, not a quiet no-op.
// ---------------------------------------------------------------------------------------------

#[test]
fn verify_rejects_an_unknown_mode_and_lists_the_valid_ones() {
    let f = Fixture::new(&[("a.txt", "base\n")]);
    f.ok(&["new", "d"]);
    let marker = f.pool.path().join("ran");
    let touch = format!("touch '{}'", marker.display());
    let (rc, err) = f.fails(&[
        "verify",
        "d",
        "--mode",
        "counterfactal",
        "--",
        "sh",
        "-c",
        &touch,
    ]);
    assert_eq!(rc, 2, "{err}");
    assert!(err.contains("counterfactal"), "{err}");
    assert!(
        err.contains("standard") && err.contains("counterfactual"),
        "{err}"
    );
    assert!(
        !marker.exists(),
        "the command must not run in some other mode"
    );

    // A policy carrying a mode that does not exist is refused the same way, before running.
    f.write(
        "vepo.toml",
        &format!("[verify.odd]\nmode = \"strict\"\ncommand = [\"sh\", \"-c\", \"{touch}\"]\n"),
    );
    let (rc, err) = f.fails(&["verify", "d", "--policy", "odd"]);
    assert_eq!(rc, 1, "{err}");
    assert!(
        err.contains("invalid verification mode `strict` in policy `odd`"),
        "{err}"
    );
    assert!(err.contains("standard, counterfactual"), "{err}");
    assert!(!marker.exists());

    f.ok(&["verify", "d", "--mode", "standard", "--", "true"]);
}

#[test]
fn logs_rejects_an_unknown_stream_and_lists_the_valid_ones() {
    let f = Fixture::new(&[("a.txt", "a\n")]);
    let (rc, err) = f.fails(&["logs", "log_none", "--stream", "bogus"]);
    assert_eq!(rc, 2, "{err}");
    for stream in ["stdout", "stderr", "combined"] {
        assert!(err.contains(stream), "{err}");
    }
    // A valid stream reaches the lookup, which fails for its own reason.
    let (rc, err) = f.fails(&["logs", "log_none", "--stream", "stderr"]);
    assert_eq!(rc, 1, "{err}");
    assert!(err.contains("log `log_none` (stderr) not found"), "{err}");
}

#[test]
fn compare_reports_an_unknown_policy_like_verify_does() {
    let f = Fixture::new(&[
        ("a.txt", "base\n"),
        (
            "vepo.toml",
            "[verify.fast]\ncommand = [\"true\"]\n\n[verify.empty]\n",
        ),
    ]);
    f.ok(&["new", "d"]);
    f.ok(&["new", "e"]);
    let (verify_rc, verify_err) = f.fails(&["verify", "d", "--policy", "nope"]);
    assert!(
        verify_err.contains("POLICY_REQUIRED: unknown policy `nope` in vepo.toml"),
        "{verify_err}"
    );
    for args in [
        &["compare", "d", "e", "--policy", "nope"][..],
        // The name is checked even when a command is given, as in `verify`.
        &["compare", "d", "e", "--policy", "nope", "--", "true"],
    ] {
        let (rc, err) = f.fails(args);
        assert_eq!(rc, verify_rc, "{err}");
        assert!(
            err.contains("POLICY_REQUIRED: unknown policy `nope` in vepo.toml"),
            "vepo {args:?}: {err}"
        );
    }
    let (_, err) = f.fails(&["compare", "d", "e", "--policy", "empty"]);
    assert!(
        err.contains("POLICY_REQUIRED: policy `empty` has no command"),
        "{err}"
    );
    f.ok(&["compare", "d", "e", "--policy", "fast"]);
}

#[test]
fn queue_refuses_flags_that_only_configured_land() {
    let f = Fixture::new(&[("a.txt", "base\n")]);
    f.ok(&["new", "d"]);
    f.ok(&[
        "edit",
        "d",
        "a.txt",
        "--replace",
        "base",
        "--with",
        "changed",
    ]);
    let marker = f.pool.path().join("ran");
    let touch = format!("touch '{}'", marker.display());
    for args in [
        &["queue", "d", "--land", "--", "sh", "-c", &touch][..],
        &["queue", "d", "--delete", "--", "sh", "-c", &touch],
        &["queue", "d", "-m", "land it", "--", "sh", "-c", &touch],
    ] {
        let (rc, err) = f.fails(args);
        assert_eq!(rc, 2, "{err}");
        assert!(!marker.exists(), "refused before running the check");
    }
    assert!(f.ok(&["list"]).contains('d'), "the Delta is still there");
    f.ok(&["queue", "d", "--", "true"]);
}

#[test]
fn symbols_of_a_missing_file_is_an_error() {
    let f = Fixture::new(&[("src/lib.rs", "pub fn alpha() {}\n")]);
    f.ok(&["new", "d"]);
    assert!(f.ok(&["symbols", "d", "src/lib.rs"]).contains("alpha"));
    let (rc, err) = f.fails(&["symbols", "d", "src/nope.rs"]);
    assert_eq!(rc, 1, "{err}");
    assert!(err.contains("file `src/nope.rs` not found on `d`"), "{err}");
    // A file that exists and has no symbols is still a success with no output.
    f.edit("d", "notes.txt", "plain words\n");
    assert_eq!(f.ok(&["symbols", "d", "notes.txt"]), "");
}

#[cfg(unix)]
#[test]
fn status_lists_mounts_not_their_state_files() {
    let f = Fixture::new(&[("a.txt", "base\n")]);
    let mounts = f.path().join(".vepo/mounts");
    fs::create_dir_all(&mounts).unwrap();
    std::os::unix::fs::symlink(f.pool.path(), mounts.join("feat")).unwrap();
    for state in ["pid", "owner", "log", "stop", "switch", "recovery"] {
        fs::write(mounts.join(format!("feat.{state}")), "1\n").unwrap();
    }
    let status: serde_json::Value = serde_json::from_str(&f.ok(&["status", "--json"])).unwrap();
    let names: Vec<&str> = status["mounts"]
        .as_array()
        .unwrap()
        .iter()
        .map(|m| m["name"].as_str().unwrap())
        .collect();
    assert_eq!(names, ["feat"]);
    assert_eq!(status["mounts"][0]["pid"], 1);
    assert!(f.ok(&["status"]).contains("Pinned Mounts (1)"));
}

#[test]
fn rebase_onto_an_annotated_tag_anchors_at_its_commit() {
    let f = Fixture::new(&[("a.txt", "base\n"), ("b.txt", "base\n")]);
    f.ok(&["new", "d"]);
    f.ok(&[
        "edit",
        "d",
        "a.txt",
        "--replace",
        "base",
        "--with",
        "changed",
    ]);
    f.write("b.txt", "upstream\n");
    git(f.path(), &["commit", "-qam", "upstream"]);
    git(f.path(), &["tag", "-a", "v1", "-m", "release 1"]);
    let commit = git(f.path(), &["rev-parse", "v1^{commit}"])
        .trim()
        .to_string();
    let tag_object = git(f.path(), &["rev-parse", "v1"]).trim().to_string();
    assert_ne!(commit, tag_object);

    f.ok(&["rebase", "d", "--onto", "v1"]);
    let status: serde_json::Value = serde_json::from_str(&f.ok(&["status", "--json"])).unwrap();
    let text = status.to_string();
    assert!(text.contains(&commit), "base should be the commit: {text}");
    assert!(
        !text.contains(&tag_object),
        "base must not be the tag object: {text}"
    );
    // Rebasing onto the same tag again is recognised as already there.
    assert!(f
        .ok(&["rebase", "d", "--onto", "v1"])
        .contains("already anchored"));
    f.ok(&["export", "d", "--branch", "out"]);
    assert_eq!(git(f.path(), &["rev-parse", "out^"]).trim(), commit);

    let (_, err) = f.fails(&["rebase", "d", "--onto", "no-such-rev"]);
    assert!(err.contains("failed to resolve `no-such-rev`"), "{err}");
}

#[test]
fn export_of_a_conflicted_delta_uses_the_unresolved_conflicts_code() {
    let f = Fixture::new(&[("a.txt", "base\n")]);
    f.ok(&["new", "x"]);
    f.ok(&["new", "y"]);
    f.ok(&[
        "edit",
        "x",
        "a.txt",
        "--replace",
        "base",
        "--with",
        "from x",
    ]);
    f.ok(&[
        "edit",
        "y",
        "a.txt",
        "--replace",
        "base",
        "--with",
        "from y",
    ]);
    f.vepo(&["compose", "x", "y", "--as", "both"]);
    assert!(!f.ok(&["conflicts", "both"]).trim().is_empty());

    let (land_rc, land_err) = f.fails(&["land", "both", "--yes"]);
    let (rc, err) = f.fails(&["export", "both", "--branch", "out"]);
    assert!(
        land_err.contains("UNRESOLVED_CONFLICTS: cannot land delta `both`"),
        "{land_err}"
    );
    assert!(
        err.contains(
            "UNRESOLVED_CONFLICTS: cannot export delta `both` with 1 unresolved conflict(s)"
        ),
        "{err}"
    );
    assert_eq!(rc, land_rc);
    let branches = git(f.path(), &["branch", "--list", "out"]);
    assert!(branches.trim().is_empty(), "nothing was exported");
}

#[cfg(unix)]
#[test]
fn serve_and_try_report_a_child_killed_by_a_signal() {
    let f = Fixture::new(&[("a.txt", "base\n")]);
    f.ok(&["new", "d"]);
    for (cmd, signal, expected) in [
        ("serve", "KILL", 137),
        ("try", "KILL", 137),
        ("serve", "TERM", 143),
    ] {
        let script = format!("kill -{signal} $$");
        let (rc, _, err) = f.vepo(&[cmd, "d", "--poll-ms", "20", "--", "sh", "-c", &script]);
        assert_eq!(rc, expected, "vepo {cmd} after SIG{signal}: {err}");
    }
    // Exit codes of a child that exits by itself are unchanged.
    let (rc, _, _) = f.vepo(&["serve", "d", "--poll-ms", "20", "--", "sh", "-c", "exit 3"]);
    assert_eq!(rc, 3);
    f.ok(&["serve", "d", "--poll-ms", "20", "--", "true"]);
}

#[test]
fn grep_truncation_notice_is_worded_the_same_with_and_without_def() {
    let f = Fixture::new(&[(
        "src/lib.rs",
        "pub fn needle_one() {}\npub fn needle_two() {}\npub fn needle_three() {}\n",
    )]);
    f.ok(&["new", "d"]);
    let (rc, _, plain) = f.vepo(&["grep", "d", "needle", "--max", "1"]);
    assert_eq!(rc, 0);
    let (rc, _, def) = f.vepo(&["grep", "d", "needle", "--def", "--max", "1"]);
    assert_eq!(rc, 0);
    let notice = |stderr: &str| {
        stderr
            .lines()
            .find(|l| l.contains("truncated"))
            .unwrap_or_else(|| panic!("no truncation notice in {stderr:?}"))
            .to_string()
    };
    assert_eq!(
        notice(&plain),
        "[vepo grep] truncated at 1 matches — pass a path filter or --max <N> for more"
    );
    assert_eq!(
        notice(&def),
        "[vepo grep] truncated at 1 matches of 3 — pass a path filter or --max <N> for more"
    );
}

#[cfg(unix)]
#[test]
fn queue_jobs_one_serializes_solo_checks_and_preserves_input_order() {
    let f = Fixture::new(&[
        ("vepo.toml", "backend = \"mac-skeleton\"\n"),
        ("a", "0"),
        ("b", "0"),
        ("c", "0"),
    ]);
    for name in ["a", "b", "c"] {
        f.ok(&["new", name]);
        f.edit(name, name, "1");
    }
    // Fail the full batch to force all three solo checks. Each runs in a
    // private checkout, so use a shared directory outside the repository.
    let state = TempDir::new().unwrap();
    let check = r#"
set -eu
flags=$(cat a b c)
echo "$flags" >> "$1/log"
case "$flags" in
  111) exit 1 ;;
  101) exit 0 ;;
  001|010|100)
    mkdir "$1/running" || { touch "$1/overlap"; exit 2; }
    sleep 0.15
    rmdir "$1/running"
    test "$flags" != 010 ;;
  *) exit 2 ;;
esac
"#;
    let mut args = [
        "queue",
        "--jobs",
        "0",
        "--json",
        "c",
        "a",
        "b",
        "--",
        "sh",
        "-c",
        check,
        "check",
        state.path().to_str().unwrap(),
    ];
    let (rc, err) = f.fails(&args);
    assert_eq!(rc, 2, "{err}");
    let log = state.path().join("log");
    assert!(!log.exists());

    let store = vepo_core::VepoStore::open_readonly(f.path()).unwrap();
    let [a, b, c] = ["a", "b", "c"].map(|name| store.resolve(name).unwrap().id);
    args[2] = "1";
    let result: serde_json::Value = serde_json::from_str(&f.ok(&args)).unwrap();
    let runs = fs::read_to_string(log).unwrap();
    assert!(!state.path().join("overlap").exists(), "{runs}");
    let mut checks: Vec<_> = runs.lines().collect();
    checks.sort_unstable();
    assert_eq!(checks, ["001", "010", "100", "101", "111"]);
    assert_eq!(result["accepted"], serde_json::json!(["c", "a"]));
    assert_eq!(result["solo_failed"], serde_json::json!(["b"]));
    assert_eq!(
        result["input_delta_ids"],
        serde_json::json!({"a":a,"b":b,"c":c})
    );
}
