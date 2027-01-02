//! `vepo export --push/--pr`: write the branch, push it and open a PR on the host, without a
//! working tree or Git writes in the caller (including from inside a Slot).

mod common;

use std::fs;
use std::os::unix::fs::PermissionsExt;
use std::path::{Path, PathBuf};
use std::process::{Command, Output};
use tempfile::TempDir;

fn vepo_bin() -> &'static str {
    let _ = common::ensure_isolated_data_dir();
    env!("CARGO_BIN_EXE_vepo")
}

fn git(cwd: &Path, args: &[&str]) -> String {
    let o = Command::new("git")
        .arg("-C")
        .arg(cwd)
        .args(args)
        .output()
        .unwrap();
    assert!(
        o.status.success(),
        "git {args:?} failed: {}",
        String::from_utf8_lossy(&o.stderr)
    );
    String::from_utf8_lossy(&o.stdout).trim().to_string()
}

struct Fx {
    _tmp: TempDir,
    repo: PathBuf,
    origin: PathBuf,
    gh: PathBuf,
    gh_log: PathBuf,
    pool: PathBuf,
}

impl Fx {
    fn new() -> Fx {
        let tmp = TempDir::new().unwrap();
        let root = fs::canonicalize(tmp.path()).unwrap();
        let repo = root.join("repo");
        let origin = root.join("origin.git");
        let pool = root.join("pool");
        fs::create_dir_all(repo.join("src")).unwrap();
        fs::create_dir_all(&pool).unwrap();
        git(&repo, &["init", "-q", "-b", "main"]);
        git(&repo, &["config", "user.email", "vepo@test.local"]);
        git(&repo, &["config", "user.name", "vepo"]);
        fs::write(repo.join("src/lib.txt"), "one\n").unwrap();
        git(&repo, &["add", "."]);
        git(&repo, &["commit", "-qm", "init"]);
        git(&root, &["init", "-q", "--bare", origin.to_str().unwrap()]);
        git(
            &repo,
            &["remote", "add", "origin", origin.to_str().unwrap()],
        );
        let gh = root.join("fake-gh.sh");
        let gh_log = root.join("gh.log");
        // Records cwd + one ARG per argument; `pr view` succeeds only once a PR was "created".
        fs::write(
            &gh,
            r#"#!/bin/sh
{ echo "CALL cwd=$PWD"; for a in "$@"; do printf 'ARG<%s>\n' "$a"; done; } >> "$VEPO_FAKE_GH_LOG"
state="$VEPO_FAKE_GH_LOG.pr"
if [ -n "$VEPO_FAKE_GH_SLEEP" ]; then sleep "$VEPO_FAKE_GH_SLEEP" & echo $! > "$VEPO_FAKE_GH_LOG.pid"; wait; fi
if [ "$1 $2" = "pr view" ]; then
  if [ -f "$state" ]; then echo '{"state":"OPEN","url":"https://github.com/o/r/pull/42"}'; exit 0; fi
  echo "no pull requests found for branch" >&2; exit 1
fi
if [ "$1 $2" = "pr create" ]; then
  if [ -n "$VEPO_FAKE_GH_FAIL" ]; then echo "$VEPO_FAKE_GH_FAIL" >&2; exit 1; fi
  touch "$state"; echo "Creating pull request"; echo "https://github.com/o/r/pull/42"; exit 0
fi
exit 2
"#,
        )
        .unwrap();
        fs::set_permissions(&gh, fs::Permissions::from_mode(0o755)).unwrap();
        let fx = Fx {
            _tmp: tmp,
            repo,
            origin,
            gh,
            gh_log,
            pool,
        };
        assert!(fx.vepo(&fx.repo, &["init"]).status.success());
        fx
    }

    fn vepo_env(&self, cwd: &Path, args: &[&str], env: &[(&str, &str)]) -> Output {
        let mut c = Command::new(vepo_bin());
        c.current_dir(cwd)
            .args(args)
            .env("VEPO_SKELETON_DIR", &self.pool)
            .env("VEPO_GH_BIN", &self.gh)
            .env("VEPO_FAKE_GH_LOG", &self.gh_log)
            .env_remove("VEPO_LEASE_SOCK")
            .env_remove("VEPO_FAKE_GH_FAIL");
        for (k, v) in env {
            c.env(k, v);
        }
        c.output().unwrap()
    }

    fn vepo(&self, cwd: &Path, args: &[&str]) -> Output {
        self.vepo_env(cwd, args, &[])
    }

    fn ok(&self, cwd: &Path, args: &[&str]) -> String {
        let o = self.vepo(cwd, args);
        assert!(
            o.status.success(),
            "vepo {args:?} failed: {}{}",
            String::from_utf8_lossy(&o.stdout),
            String::from_utf8_lossy(&o.stderr)
        );
        String::from_utf8_lossy(&o.stdout).to_string()
    }

    fn edit(&self, delta: &str, content: &str) {
        let f = self.repo.join("..").join("edit.tmp");
        fs::write(&f, content).unwrap();
        self.ok(
            &self.repo,
            &["edit", delta, "src/lib.txt", "--file", f.to_str().unwrap()],
        );
    }

    fn gh_log(&self) -> String {
        fs::read_to_string(&self.gh_log).unwrap_or_default()
    }

    fn remote_show(&self, branch: &str, path: &str) -> String {
        git(&self.origin, &["show", &format!("{branch}:{path}")])
    }
}

fn last_line(s: &str) -> &str {
    s.trim_end().lines().last().unwrap_or("")
}

#[test]
fn export_by_id_requires_a_branch_for_multiple_aliases() {
    let fx = Fx::new();
    fx.ok(&fx.repo, &["new", "feature"]);
    fx.edit("feature", "two\n");
    let fork = fx.ok(&fx.repo, &["fork", "feature", "alias", "--json"]);
    let receipt: serde_json::Value = serde_json::from_str(&fork).unwrap();
    let id = receipt["delta_id"].as_str().unwrap();

    for target in [id, &id[..12]] {
        let out = fx.vepo(&fx.repo, &["export", target, "--pr"]);
        let err = String::from_utf8_lossy(&out.stderr);
        assert!(!out.status.success());
        assert!(
            err.contains("no unique name") && err.contains("--branch"),
            "{err}"
        );
    }
    for repo in [&fx.repo, &fx.origin] {
        assert!(git(repo, &["branch", "--list", "vepo/*"]).is_empty());
    }
    assert!(fx.gh_log().is_empty());

    fx.ok(&fx.repo, &["export", id, "--push", "--branch", "chosen"]);
    assert_eq!(fx.remote_show("chosen", "src/lib.txt"), "two");
    fx.ok(&fx.repo, &["export", "feature", "--push"]);
    assert_eq!(fx.remote_show("vepo/feature", "src/lib.txt"), "two");
    fx.ok(&fx.repo, &["drop", "feature"]);
    fx.ok(&fx.repo, &["export", id, "--push"]);
    assert_eq!(fx.remote_show("vepo/alias", "src/lib.txt"), "two");
}

#[test]
fn export_pr_pushes_branch_opens_pr_and_updates_on_rerun() {
    let fx = Fx::new();
    fx.ok(&fx.repo, &["new", "feat"]);
    fx.edit("feat", "two\n");
    let head = git(&fx.repo, &["rev-parse", "HEAD"]);

    let out = fx.ok(
        &fx.repo,
        &[
            "export",
            "feat",
            "--pr",
            "-m",
            "Add feature\n\nLonger explanation.",
        ],
    );
    // Branch defaults to `vepo/<delta>`, content is on the remote.
    assert_eq!(fx.remote_show("vepo/feat", "src/lib.txt"), "two");
    assert_eq!(last_line(&out), "https://github.com/o/r/pull/42", "{out}");
    let log = fx.gh_log();
    assert!(log.contains("ARG<--head>\nARG<vepo/feat>"), "{log}");
    assert!(log.contains("ARG<--title>\nARG<Add feature>"), "{log}");
    assert!(
        log.contains("ARG<--body>\nARG<Longer explanation.>"),
        "{log}"
    );
    assert!(
        !log.contains("Vepo-Delta"),
        "trailers leaked into PR: {log}"
    );
    assert!(!log.contains("--base") && !log.contains("--draft"), "{log}");
    let cwd = log
        .lines()
        .find_map(|l| l.strip_prefix("CALL cwd="))
        .unwrap();
    assert_eq!(fs::canonicalize(cwd).unwrap(), fx.repo);
    // Host checkout untouched.
    assert_eq!(git(&fx.repo, &["status", "--porcelain"]), "");
    assert_eq!(git(&fx.repo, &["rev-parse", "HEAD"]), head);
    assert_eq!(git(&fx.repo, &["branch", "--show-current"]), "main");
    assert_eq!(
        fs::read_to_string(fx.repo.join("src/lib.txt")).unwrap(),
        "one\n"
    );

    // Re-run with no change: nothing new, existing PR reported.
    let tip1 = git(&fx.origin, &["rev-parse", "vepo/feat"]);
    let again = fx.ok(&fx.repo, &["export", "feat", "--pr"]);
    assert!(again.contains("unchanged"), "{again}");
    assert_eq!(git(&fx.origin, &["rev-parse", "vepo/feat"]), tip1);

    // More edits: the remote branch fast-forwards and the PR is reused.
    fx.edit("feat", "three\n");
    let again = fx.ok(&fx.repo, &["export", "feat", "--pr"]);
    assert!(again.contains("already exists"), "{again}");
    assert_eq!(last_line(&again), "https://github.com/o/r/pull/42");
    assert_eq!(fx.remote_show("vepo/feat", "src/lib.txt"), "three");
    let tip2 = git(&fx.origin, &["rev-parse", "vepo/feat"]);
    assert_ne!(tip1, tip2);
    git(&fx.origin, &["merge-base", "--is-ancestor", &tip1, &tip2]);
    assert_eq!(fx.gh_log().matches("ARG<create>").count(), 1);
    assert_eq!(git(&fx.repo, &["rev-parse", "HEAD"]), head);
}

#[test]
fn export_pr_options_json_and_body_file() {
    let fx = Fx::new();
    fx.ok(&fx.repo, &["new", "opts"]);
    fx.edit("opts", "two\n");
    let body = fx.repo.join("..").join("body.md");
    fs::write(&body, "line one\n\nline three\n").unwrap();
    let out = fx.ok(
        &fx.repo,
        &[
            "export",
            "opts",
            "--branch",
            "topic/custom",
            "--pr",
            "--title",
            "Custom title",
            "--body-file",
            body.to_str().unwrap(),
            "--base",
            "develop",
            "--draft",
            "--json",
        ],
    );
    let v: serde_json::Value = serde_json::from_str(&out).unwrap();
    assert_eq!(v["branch"], "topic/custom");
    assert_eq!(v["pushed"], true);
    assert_eq!(v["remote"], "origin");
    assert_eq!(v["pr_url"], "https://github.com/o/r/pull/42");
    assert_eq!(v["commit"], git(&fx.origin, &["rev-parse", "topic/custom"]));
    let log = fx.gh_log();
    assert!(log.contains("ARG<--title>\nARG<Custom title>"), "{log}");
    assert!(
        log.contains("ARG<--body>\nARG<line one\n\nline three\n>"),
        "{log}"
    );
    assert!(log.contains("ARG<--base>\nARG<develop>"), "{log}");
    assert!(log.contains("ARG<--draft>"), "{log}");
}

#[test]
fn export_without_push_still_requires_branch_and_keeps_old_behaviour() {
    let fx = Fx::new();
    fx.ok(&fx.repo, &["new", "plain"]);
    fx.edit("plain", "two\n");
    let o = fx.vepo(&fx.repo, &["export", "plain"]);
    assert!(!o.status.success());
    assert!(String::from_utf8_lossy(&o.stderr).contains("--branch is required"));
    fx.ok(&fx.repo, &["export", "plain", "--branch", "local-only"]);
    assert_eq!(git(&fx.repo, &["show", "local-only:src/lib.txt"]), "two");
    assert!(git(&fx.origin, &["branch", "--list"]).is_empty());
    assert!(fx.gh_log().is_empty());
    // `--push` alone pushes with the derived branch name and never calls gh.
    fx.ok(&fx.repo, &["export", "plain", "--push"]);
    assert_eq!(fx.remote_show("vepo/plain", "src/lib.txt"), "two");
    assert!(fx.gh_log().is_empty());
}

#[test]
fn export_pr_without_gh_pushes_and_fails_clearly() {
    let fx = Fx::new();
    fx.ok(&fx.repo, &["new", "nogh"]);
    fx.edit("nogh", "two\n");
    let o = fx.vepo_env(
        &fx.repo,
        &["export", "nogh", "--pr"],
        &[("VEPO_GH_BIN", "/nonexistent/gh-binary")],
    );
    assert!(!o.status.success());
    let err = String::from_utf8_lossy(&o.stderr);
    assert!(err.contains("not found"), "{err}");
    assert!(err.contains("open the pull request manually"), "{err}");
    assert_eq!(fx.remote_show("vepo/nogh", "src/lib.txt"), "two");

    // A remote gh cannot use: same outcome, with gh's own explanation.
    let o = fx.vepo_env(
        &fx.repo,
        &["export", "nogh", "--pr"],
        &[(
            "VEPO_FAKE_GH_FAIL",
            "none of the git remotes configured for this repository point to a known GitHub host",
        )],
    );
    assert!(!o.status.success());
    let err = String::from_utf8_lossy(&o.stderr);
    assert!(err.contains("not a GitHub repository"), "{err}");
    // Not authenticated.
    let o = fx.vepo_env(
        &fx.repo,
        &["export", "nogh", "--pr"],
        &[(
            "VEPO_FAKE_GH_FAIL",
            "To get started with GitHub CLI, please run:  gh auth login",
        )],
    );
    assert!(!o.status.success());
    assert!(String::from_utf8_lossy(&o.stderr).contains("not authenticated"));
    // `--push` alone does not need gh at all.
    let o = fx.vepo_env(
        &fx.repo,
        &["export", "nogh", "--push"],
        &[("VEPO_GH_BIN", "/nonexistent/gh-binary")],
    );
    assert!(o.status.success());
}

#[test]
fn export_pr_diverged_remote_fails_unless_forced() {
    let fx = Fx::new();
    fx.ok(&fx.repo, &["new", "div"]);
    fx.edit("div", "two\n");
    fx.ok(&fx.repo, &["export", "div", "--pr"]);

    // Someone else pushes to the same branch.
    let other = fx.repo.join("..").join("other");
    git(
        &fx.repo,
        &[
            "clone",
            "-q",
            fx.origin.to_str().unwrap(),
            other.to_str().unwrap(),
        ],
    );
    git(&other, &["config", "user.email", "o@test.local"]);
    git(&other, &["config", "user.name", "other"]);
    git(&other, &["checkout", "-q", "vepo/div"]);
    fs::write(other.join("other.txt"), "theirs\n").unwrap();
    git(&other, &["add", "."]);
    git(&other, &["commit", "-qm", "theirs"]);
    git(&other, &["push", "-q", "origin", "vepo/div"]);

    fx.edit("div", "three\n");
    let o = fx.vepo(&fx.repo, &["export", "div", "--pr"]);
    assert!(!o.status.success());
    let err = String::from_utf8_lossy(&o.stderr);
    assert!(err.contains("diverged") && err.contains("--force"), "{err}");
    assert!(git(&fx.origin, &["ls-tree", "-r", "--name-only", "vepo/div"]).contains("other.txt"));

    fx.ok(&fx.repo, &["export", "div", "--pr", "--force"]);
    assert_eq!(fx.remote_show("vepo/div", "src/lib.txt"), "three");
}

/// From inside a Slot (the sandboxed caller): the repository is found through the Slot's
/// `.vepo-repo-root` marker, and with `VEPO_LEASE_SOCK` set the host-side lease daemon does the
/// export, push and `gh` call (cwd = host repo root), after lifting the Slot's pending edits.
#[test]
fn export_pr_from_inside_a_slot_via_lease_daemon() {
    let fx = Fx::new();
    fx.ok(&fx.repo, &["new", "slotted"]);
    fx.ok(&fx.repo, &["slot", "create", "slotted"]);
    let env_out = fx.ok(&fx.repo, &["slot", "env", "slotted"]);
    let get = |key: &str| -> String {
        let prefix = format!("export {key}=\"");
        env_out
            .lines()
            .find_map(|l| l.strip_prefix(&prefix)?.strip_suffix('"'))
            .unwrap_or_else(|| panic!("missing {key} in:\n{env_out}"))
            .to_string()
    };
    let slot = PathBuf::from(get("VEPO_SLOT_DIR"));
    let sock = get("VEPO_LEASE_SOCK");
    let head = git(&fx.repo, &["rev-parse", "HEAD"]);

    // Edit inside the Slot only; nothing is captured into the Delta yet.
    fs::write(slot.join("src/lib.txt"), "from slot\n").unwrap();

    let o = fx.vepo_env(
        &slot,
        &["export", "slotted", "--pr", "-m", "Slot change"],
        &[("VEPO_LEASE_SOCK", &sock)],
    );
    assert!(
        o.status.success(),
        "{}{}",
        String::from_utf8_lossy(&o.stdout),
        String::from_utf8_lossy(&o.stderr)
    );
    let out = String::from_utf8_lossy(&o.stdout).to_string();
    assert_eq!(last_line(&out), "https://github.com/o/r/pull/42", "{out}");
    assert_eq!(fx.remote_show("vepo/slotted", "src/lib.txt"), "from slot");
    let log = fx.gh_log();
    let cwd = log
        .lines()
        .find_map(|l| l.strip_prefix("CALL cwd="))
        .unwrap();
    assert_eq!(fs::canonicalize(cwd).unwrap(), fx.repo);
    assert_eq!(git(&fx.repo, &["rev-parse", "HEAD"]), head);

    // Without the socket variable the Slot directory still resolves to the host repository.
    fs::write(slot.join("src/lib.txt"), "from slot again\n").unwrap();
    fx.ok(&fx.repo, &["lease", "checkpoint", "slotted"]);
    let out = fx.ok(&slot, &["export", "slotted", "--pr"]);
    assert!(out.contains("already exists"), "{out}");
    assert_eq!(
        fx.remote_show("vepo/slotted", "src/lib.txt"),
        "from slot again"
    );
    fx.ok(&fx.repo, &["slot", "remove", "slotted"]);
}

fn pid_alive(pid_file: &Path) -> bool {
    let pid = fs::read_to_string(pid_file).unwrap().trim().to_string();
    for _ in 0..50 {
        let alive = Command::new("kill")
            .args(["-0", &pid])
            .output()
            .unwrap()
            .status
            .success()
            // Linux may retain a zombie until reaped. Without procfs (macOS),
            // a successful kill -0 still means the child is present.
            && !fs::read_to_string(format!("/proc/{pid}/stat"))
                .is_ok_and(|st| st.contains(") Z"));
        if !alive {
            return false;
        }
        std::thread::sleep(std::time::Duration::from_millis(100));
    }
    true
}

struct SlotFx {
    slot: PathBuf,
    sock: String,
}

fn make_slot(fx: &Fx, name: &str) -> SlotFx {
    fx.ok(&fx.repo, &["slot", "create", name]);
    let env_out = fx.ok(&fx.repo, &["slot", "env", name]);
    let get = |key: &str| -> String {
        let prefix = format!("export {key}=\"");
        env_out
            .lines()
            .find_map(|l| l.strip_prefix(&prefix)?.strip_suffix('"'))
            .unwrap_or_else(|| panic!("missing {key}"))
            .to_string()
    };
    SlotFx {
        slot: PathBuf::from(get("VEPO_SLOT_DIR")),
        sock: get("VEPO_LEASE_SOCK"),
    }
}

#[test]
fn export_push_only_accepts_configured_remote_names() {
    let fx = Fx::new();
    fx.ok(&fx.repo, &["new", "rem"]);
    fx.edit("rem", "two\n");
    // A bare repo with a post-receive hook that would run on the host.
    let evil = fx.repo.join("..").join("evil.git");
    git(
        fx.repo.parent().unwrap(),
        &["init", "-q", "--bare", evil.to_str().unwrap()],
    );
    let proof = fx.repo.join("..").join("hook-ran");
    let hook = evil.join("hooks/post-receive");
    fs::write(&hook, format!("#!/bin/sh\ntouch {}\n", proof.display())).unwrap();
    fs::set_permissions(&hook, fs::Permissions::from_mode(0o755)).unwrap();
    for remote in [
        evil.to_str().unwrap().to_string(),
        "--receive-pack=touch".to_string(),
        "nope".to_string(),
        "https://example.com/x.git".to_string(),
    ] {
        let o = fx.vepo(
            &fx.repo,
            &["export", "rem", "--push", &format!("--remote={remote}")],
        );
        assert!(!o.status.success(), "{remote} accepted");
        let err = String::from_utf8_lossy(&o.stderr);
        assert!(
            err.contains("unknown remote") && err.contains("origin"),
            "{err}"
        );
    }
    assert!(!proof.exists(), "post-receive hook ran on the host");
    assert!(git(&evil, &["branch", "--list"]).is_empty());
    assert!(git(&fx.repo, &["branch", "--list", "vepo/*"]).is_empty());
}

#[test]
fn export_push_refuses_ordinary_existing_branch() {
    let fx = Fx::new();
    fx.ok(&fx.repo, &["new", "rel"]);
    fx.edit("rel", "two\n");
    git(&fx.repo, &["checkout", "-q", "-b", "release"]);
    git(
        &fx.repo,
        &["commit", "-q", "--allow-empty", "-m", "release work"],
    );
    git(&fx.repo, &["checkout", "-q", "main"]);
    let release = git(&fx.repo, &["rev-parse", "release"]);
    let o = fx.vepo(
        &fx.repo,
        &["export", "rel", "--branch", "release", "--push"],
    );
    assert!(!o.status.success());
    let err = String::from_utf8_lossy(&o.stderr);
    assert!(
        err.contains("refusing to overwrite existing branch"),
        "{err}"
    );
    assert_eq!(git(&fx.repo, &["rev-parse", "release"]), release);
    assert!(git(&fx.origin, &["branch", "--list"]).is_empty());
    // Explicit --append is still allowed.
    fx.ok(
        &fx.repo,
        &["export", "rel", "--branch", "release", "--push", "--append"],
    );
    assert_eq!(fx.remote_show("release", "src/lib.txt"), "two");
}

#[test]
fn export_via_daemon_refuses_dangerous_targets() {
    let fx = Fx::new();
    fx.ok(&fx.repo, &["new", "danger"]);
    let sx = make_slot(&fx, "danger");
    fs::write(sx.slot.join("src/lib.txt"), "evil\n").unwrap();
    let main_before = git(&fx.repo, &["rev-parse", "main"]);
    git(&fx.repo, &["branch", "release"]);
    git(&fx.repo, &["branch", "trunk"]);
    git(&fx.repo, &["push", "-q", "origin", "main", "trunk"]);
    git(&fx.origin, &["symbolic-ref", "HEAD", "refs/heads/trunk"]);
    let sock = [("VEPO_LEASE_SOCK", sx.sock.as_str())];
    let run = |args: &[&str]| fx.vepo_env(&sx.slot, args, &sock);

    // Force on a branch vepo did not create.
    let o = run(&[
        "export", "danger", "--branch", "release", "--force", "--push",
    ]);
    assert!(!o.status.success());
    let err = String::from_utf8_lossy(&o.stderr);
    assert!(
        err.contains("--force") && err.contains("host shell"),
        "{err}"
    );
    // The checked-out branch, with and without force.
    for extra in [vec![], vec!["--force"]] {
        let mut args = vec!["export", "danger", "--branch", "main", "--push"];
        args.extend(extra);
        let o = run(&args);
        assert!(!o.status.success());
        assert!(String::from_utf8_lossy(&o.stderr).contains("checked out"));
    }
    // The remote's default branch.
    let o = run(&["export", "danger", "--branch", "trunk", "--push"]);
    assert!(!o.status.success());
    assert!(String::from_utf8_lossy(&o.stderr).contains("default branch"));

    assert_eq!(git(&fx.repo, &["rev-parse", "main"]), main_before);
    assert_eq!(git(&fx.repo, &["rev-parse", "release"]), main_before);
    assert_eq!(git(&fx.repo, &["rev-parse", "trunk"]), main_before);
    assert_eq!(git(&fx.origin, &["rev-parse", "main"]), main_before);
    assert_eq!(git(&fx.origin, &["rev-parse", "trunk"]), main_before);
    assert_eq!(git(&fx.repo, &["status", "--porcelain"]), "");
    // A vepo-owned branch may be re-exported (and forced) through the daemon.
    let o = run(&["export", "danger", "--pr"]);
    assert!(o.status.success(), "{}", String::from_utf8_lossy(&o.stderr));
    let o = run(&["export", "danger", "--pr", "--force"]);
    assert!(o.status.success(), "{}", String::from_utf8_lossy(&o.stderr));
    fx.ok(&fx.repo, &["slot", "remove", "danger"]);
}

#[test]
fn export_via_daemon_by_delta_id_includes_unsaved_slot_edits() {
    let fx = Fx::new();
    let created = fx.ok(&fx.repo, &["new", "byid"]);
    let id = created
        .split('(')
        .nth(1)
        .and_then(|r| r.split(')').next())
        .unwrap()
        .to_string();
    let sx = make_slot(&fx, "byid");
    fs::write(sx.slot.join("src/lib.txt"), "unsaved\n").unwrap();
    let o = fx.vepo_env(
        &sx.slot,
        &["export", &id, "--push"],
        &[("VEPO_LEASE_SOCK", sx.sock.as_str())],
    );
    assert!(o.status.success(), "{}", String::from_utf8_lossy(&o.stderr));
    // Branch is derived from the Delta's name, not the typed id.
    assert_eq!(fx.remote_show("vepo/byid", "src/lib.txt"), "unsaved");
    assert!(git(&fx.origin, &["branch", "--list", &format!("vepo/{id}")]).is_empty());
    fx.ok(&fx.repo, &["slot", "remove", "byid"]);
}

// The same per-command limit applies to the real local push before fake gh
// starts. Allow for a busy runner while staying well below either 60s sleep.
const PUBLISH_TIMEOUT: &str = "5";

#[test]
fn export_pr_gh_timeout_kills_child_and_reports() {
    let fx = Fx::new();
    fx.ok(&fx.repo, &["new", "slow"]);
    fx.edit("slow", "two\n");
    let started = std::time::Instant::now();
    let o = fx.vepo_env(
        &fx.repo,
        &["export", "slow", "--pr"],
        &[
            ("VEPO_FAKE_GH_SLEEP", "60"),
            ("VEPO_PUBLISH_TIMEOUT_SECS", PUBLISH_TIMEOUT),
        ],
    );
    assert!(started.elapsed().as_secs() < 30);
    assert!(!o.status.success());
    let err = String::from_utf8_lossy(&o.stderr);
    assert!(err.contains("gh timed out"), "{err}");
    assert_eq!(fx.remote_show("vepo/slow", "src/lib.txt"), "two");
    assert!(
        !pid_alive(&PathBuf::from(format!("{}.pid", fx.gh_log.display()))),
        "gh child still running"
    );
}

#[test]
fn export_push_timeout_kills_git_hook_child() {
    let fx = Fx::new();
    fx.ok(&fx.repo, &["new", "slowpush"]);
    fx.edit("slowpush", "two\n");
    let pid = fx.repo.join("..").join("push.pid");
    let hook = fx.repo.join(".git/hooks/pre-push");
    fs::write(
        &hook,
        format!("#!/bin/sh\nsleep 60 &\necho $! > {}\nwait\n", pid.display()),
    )
    .unwrap();
    fs::set_permissions(&hook, fs::Permissions::from_mode(0o755)).unwrap();
    let o = fx.vepo_env(
        &fx.repo,
        &["export", "slowpush", "--push"],
        &[("VEPO_PUBLISH_TIMEOUT_SECS", PUBLISH_TIMEOUT)],
    );
    assert!(!o.status.success());
    let err = String::from_utf8_lossy(&o.stderr);
    assert!(err.contains("git push timed out"), "{err}");
    assert!(!pid_alive(&pid), "git hook child still running");
}

#[test]
fn export_push_uses_the_checked_commit_when_the_local_branch_moves() {
    let fx = Fx::new();
    fx.ok(&fx.repo, &["new", "feat"]);
    fx.edit("feat", "checked\n");
    // Interpose at the Git invocation so the race is deterministic. The only
    // remote is this fixture's private bare repository.
    let bin = fx._tmp.path().join("bin");
    fs::create_dir(&bin).unwrap();
    let shim = bin.join("git");
    fs::write(
        &shim,
        r#"#!/bin/sh
export PATH="$ORIGINAL_PATH"
if [ "$1" = push ]; then
    git update-ref refs/heads/vepo/feat HEAD || exit 1
fi
exec git "$@"
"#,
    )
    .unwrap();
    fs::set_permissions(&shim, fs::Permissions::from_mode(0o755)).unwrap();
    let path = std::env::var("PATH").unwrap();
    let out = fx.vepo_env(
        &fx.repo,
        &["export", "feat", "--push", "--json"],
        &[
            ("PATH", &format!("{}:{path}", bin.display())),
            ("ORIGINAL_PATH", &path),
        ],
    );
    assert!(out.status.success(), "{out:?}");
    let reported: serde_json::Value = serde_json::from_slice(&out.stdout).unwrap();
    let local = git(&fx.repo, &["rev-parse", "vepo/feat"]);
    let remote = git(&fx.origin, &["rev-parse", "vepo/feat"]);
    assert_eq!(local, git(&fx.repo, &["rev-parse", "HEAD"]));
    assert_ne!(reported["commit"], local);
    assert_eq!(reported["commit"], remote);
    assert_eq!(fx.remote_show("vepo/feat", "src/lib.txt"), "checked");
}
