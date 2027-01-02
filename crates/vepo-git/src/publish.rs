//! Export a Delta to a Git branch, push it, and open a pull request.
//!
//! Everything here runs on the host with plain `git`/`gh` subprocesses whose working directory is
//! the real repository root. Commits are built by the shared Git tree builder; this
//! module only decides how to call it (fast-forward follow-ups instead of refusals when the branch
//! already holds an earlier export), pushes, and opens or finds the pull request.

use crate::{export_marker, export_with_prior, run_git, GitError, Source};
use std::ffi::OsString;
use std::path::Path;
use std::process::{Command, Stdio};
use std::time::{Duration, Instant};
use vepo_core::{Delta, HashId, VepoStore};
use vepo_direct::VirtualView;

/// Pull request settings. `None` fields fall back to the export commit message.
#[derive(Debug, Clone, Default)]
pub struct PrOpts {
    pub title: Option<String>,
    pub body: Option<String>,
    /// Base branch; `None` lets `gh` pick the repository default branch.
    pub base: Option<String>,
    pub draft: bool,
}

#[derive(Debug, Clone)]
pub struct PublishOpts<'a> {
    pub branch: &'a str,
    pub message: &'a str,
    pub force: bool,
    pub append: bool,
    pub merge_parent: Option<&'a str>,
    pub push: bool,
    pub remote: &'a str,
    /// Open (or find) a pull request after pushing. Implies `push`.
    pub pr: Option<PrOpts>,
    /// The request comes from a sandboxed Slot (through the lease daemon): never write the
    /// checked-out branch or the remote's default branch, and only `force` vepo-owned branches.
    pub untrusted: bool,
}

#[derive(Debug, Clone, Default)]
pub struct PublishOutcome {
    pub branch: String,
    pub commit: String,
    pub pushed: bool,
    pub remote: Option<String>,
    /// The branch already held this exact Delta revision, so no new commit was written.
    pub unchanged: bool,
    pub pr_url: Option<String>,
    /// The pull request already existed (the push updated it).
    pub pr_existed: bool,
    /// Why no pull request could be opened or found (the push itself succeeded).
    pub pr_error: Option<String>,
}

/// Derive a valid Git branch name from a Delta ref: `vepo/<sanitised name>`.
pub fn default_branch_name(target: &str) -> String {
    let mut out = String::new();
    let mut prev_dash = false;
    for c in target.chars() {
        let ok = c.is_ascii_alphanumeric() || matches!(c, '-' | '_' | '.' | '/');
        let c = if ok { c } else { '-' };
        if c == '-' && prev_dash {
            continue;
        }
        prev_dash = c == '-';
        out.push(c);
    }
    let mut parts: Vec<String> = Vec::new();
    for seg in out.split('/') {
        let mut seg = seg.trim_matches(|c| c == '-' || c == '.').to_string();
        while seg.contains("..") {
            seg = seg.replace("..", ".");
        }
        // Git rejects any path component ending in `.lock`, however often it repeats.
        while seg.ends_with(".lock") {
            seg.truncate(seg.len() - ".lock".len());
            seg.truncate(seg.trim_end_matches(['-', '.']).len());
        }
        if !seg.is_empty() {
            parts.push(seg);
        }
    }
    let name = parts.join("/");
    if name.is_empty() {
        "vepo/delta".to_string()
    } else {
        format!("vepo/{name}")
    }
}

/// The Delta's ref name for deriving a default branch: the typed `target` when it is a ref name,
/// else the sole ref pointing at this Delta. Never pick a branch by alias sort order.
pub fn delta_ref_name(store: &VepoStore, target: &str, delta: &Delta) -> Option<String> {
    let refs = store.list_refs().ok()?;
    if refs.iter().any(|(n, _)| n == target) {
        return Some(target.to_string());
    }
    let mut aliases = refs.into_iter().filter(|(_, id)| *id == delta.id);
    let (name, _) = aliases.next()?;
    aliases.next().is_none().then_some(name)
}

/// Derive the destination from the same selected input that will be exported.
pub fn export_branch(
    store: &VepoStore,
    target: &str,
    delta: &Delta,
    explicit: Option<&str>,
) -> Result<String, GitError> {
    if let Some(name) = explicit.filter(|s| !s.is_empty()) {
        return Ok(name.to_owned());
    }
    delta_ref_name(store, target, delta)
        .map(|name| default_branch_name(&name))
        .ok_or_else(|| {
            GitError::GitCmd(format!(
                "delta `{target}` has no unique name for export. Pass --branch to choose a destination"
            ))
        })
}

/// Split an export commit message into a PR title (first line) and body (the rest, without the
/// trailing `Vepo-*` trailers).
pub fn split_commit_message(message: &str) -> (String, String) {
    let msg = message.trim();
    let mut lines = msg.lines();
    let title = lines.next().unwrap_or("").trim().to_string();
    let mut rest: Vec<&str> = lines.collect();
    while rest.last().is_some_and(|l| {
        let l = l.trim();
        l.is_empty() || l.starts_with("Vepo-Delta:") || l.starts_with("Vepo-Agent:")
    }) {
        rest.pop();
    }
    (title, rest.join("\n").trim().to_string())
}

/// Export `delta` to `opts.branch` and optionally push it and open a pull request.
///
/// An append without a merge parent can reuse a checked export when its
/// commit, base and Delta ID still match. Legacy markers require validation.
/// The push uses the checked commit, even if the local branch subsequently moves.
pub fn export_and_publish(
    repo_root: &Path,
    store: &VepoStore,
    delta: &Delta,
    opts: &PublishOpts<'_>,
) -> Result<PublishOutcome, GitError> {
    let want_push = opts.push || opts.pr.is_some();
    let branch = opts.branch;
    if branch.is_empty() || branch.starts_with('-') {
        return Err(GitError::GitCmd(format!(
            "invalid branch name `{branch}` (must not be empty or start with `-`)"
        )));
    }
    let ref_name = format!("refs/heads/{branch}");
    if want_push {
        validate_remote(repo_root, opts.remote)?;
    }

    let marker = export_marker(repo_root, branch);
    let tip = run_git(repo_root, &["rev-parse", "--verify", &ref_name]).ok();
    let vepo_owned = matches!((&tip, &marker), (Some(t), Some(m)) if &m.commit == t);

    if opts.untrusted {
        if checked_out_branch(repo_root).as_deref() == Some(branch) {
            return Err(GitError::GitCmd(format!(
                "refusing to export onto `{branch}`: it is the branch checked out in the host repository. Run `vepo export` from the host shell (outside the Slot) if this is intentional"
            )));
        }
        if want_push && remote_default_branch(repo_root, opts.remote).as_deref() == Some(branch) {
            return Err(GitError::GitCmd(format!(
                "refusing to export onto `{branch}`: it is the default branch of `{}`. Run `vepo export` from the host shell (outside the Slot) if this is intentional",
                opts.remote
            )));
        }
        if opts.force && !vepo_owned {
            return Err(GitError::GitCmd(format!(
                "refusing `--force` from a Slot on `{branch}`: the branch was not created by a previous `vepo export`. Run `vepo export --force` from the host shell (outside the Slot) if this is intentional"
            )));
        }
    }

    let lineage = |prev: &str| {
        prev == delta.id.0
            || store
                .is_ancestor(&HashId(prev.to_string()), &delta.id)
                .unwrap_or(false)
    };
    // Bind the ancestry check to this exact marker, even if another export
    // updates the branch and replaces its marker during publication.
    let prior = marker.filter(|m| m.delta.as_deref().is_some_and(lineage));
    // Pushing extends a branch vepo itself created (fast-forward follow-up). An ordinary existing
    // branch is never extended implicitly: that needs an explicit `--append` or `--force`.
    let append = opts.append || (want_push && !opts.force && vepo_owned && prior.is_some());
    let unchanged = append
        && opts.merge_parent.is_none()
        && vepo_owned
        && prior.as_ref().is_some_and(|m| {
            m.source != Source::Legacy
                && m.base == delta.base.git_oid
                && m.delta.as_deref() == Some(&delta.id.0)
        });

    let commit = if unchanged {
        tip.clone().unwrap_or_default()
    } else {
        let view = VirtualView::for_delta(repo_root, delta, store.cas());
        let extra: Vec<String> = opts.merge_parent.iter().map(|s| s.to_string()).collect();
        export_with_prior(
            repo_root,
            &view,
            &delta.base.git_oid,
            branch,
            opts.message,
            opts.force,
            append,
            Some(&delta.id.0),
            prior,
            &extra,
        )?
    };

    let mut out = PublishOutcome {
        branch: branch.to_string(),
        commit: commit.clone(),
        unchanged,
        ..Default::default()
    };
    if !want_push {
        return Ok(out);
    }

    push_commit(
        repo_root,
        opts.remote,
        branch,
        &commit,
        opts.force && !append,
    )
    .map_err(|e| {
        GitError::GitCmd(format!(
            "exported `{branch}` ({}) but `git push {} {branch}` failed: {e}",
            &commit[..commit.len().min(12)],
            opts.remote
        ))
    })?;
    out.pushed = true;
    out.remote = Some(opts.remote.to_string());

    if let Some(pr) = &opts.pr {
        let (def_title, def_body) = split_commit_message(opts.message);
        let title =
            pr.title
                .clone()
                .filter(|t| !t.trim().is_empty())
                .unwrap_or(if def_title.is_empty() {
                    branch.to_string()
                } else {
                    def_title
                });
        let body = pr.body.clone().unwrap_or(def_body);
        match open_pull_request(repo_root, opts.remote, branch, &title, &body, pr) {
            Ok((url, existed)) => {
                out.pr_url = Some(url);
                out.pr_existed = existed;
            }
            Err(e) => out.pr_error = Some(e),
        }
    }
    Ok(out)
}

fn timeout_for(default_secs: u64) -> Duration {
    let secs = std::env::var("VEPO_PUBLISH_TIMEOUT_SECS")
        .ok()
        .and_then(|v| v.trim().parse::<u64>().ok())
        .filter(|s| *s > 0)
        .unwrap_or(default_secs);
    Duration::from_secs(secs)
}

struct Captured {
    ok: bool,
    stdout: String,
    stderr: String,
}

/// Run `cmd` non-interactively (no stdin, no prompts) and kill its whole process group when it
/// exceeds `timeout`. stdout/stderr are drained on threads so a full pipe cannot deadlock it.
fn run_captured(
    mut cmd: Command,
    timeout: Duration,
    what: &str,
) -> Result<Captured, std::io::Error> {
    use std::io::Read;
    use std::os::unix::process::CommandExt;
    for k in ["GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"] {
        cmd.env_remove(k);
    }
    cmd.env("GIT_TERMINAL_PROMPT", "0")
        .env("GH_PROMPT_DISABLED", "1");
    if std::env::var_os("GIT_SSH_COMMAND").is_none() {
        cmd.env("GIT_SSH_COMMAND", "ssh -oBatchMode=yes");
    }
    cmd.stdin(Stdio::null())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .process_group(0);
    let mut child = cmd.spawn()?;
    let drain = |mut r: Box<dyn Read + Send>| {
        std::thread::spawn(move || {
            let mut buf = Vec::new();
            let _ = r.read_to_end(&mut buf);
            buf
        })
    };
    let out_t = drain(Box::new(child.stdout.take().unwrap()));
    let err_t = drain(Box::new(child.stderr.take().unwrap()));
    let start = Instant::now();
    let mut timed_out = false;
    let status = loop {
        if let Some(st) = child.try_wait()? {
            break st;
        }
        if start.elapsed() >= timeout {
            timed_out = true;
            // SAFETY: signalling the process group we created for this child.
            unsafe {
                libc::kill(-(child.id() as i32), libc::SIGKILL);
            }
            let _ = child.kill();
            break child.wait()?;
        }
        std::thread::sleep(Duration::from_millis(20));
    };
    // Make sure stragglers in the group are gone so the pipes close.
    unsafe {
        libc::kill(-(child.id() as i32), libc::SIGKILL);
    }
    let stdout = String::from_utf8_lossy(&out_t.join().unwrap_or_default())
        .trim()
        .to_string();
    let stderr = String::from_utf8_lossy(&err_t.join().unwrap_or_default())
        .trim()
        .to_string();
    if timed_out {
        return Err(std::io::Error::new(
            std::io::ErrorKind::TimedOut,
            format!(
                "{what} timed out after {}s and was killed (set VEPO_PUBLISH_TIMEOUT_SECS to change the limit)",
                timeout.as_secs()
            ),
        ));
    }
    Ok(Captured {
        ok: status.success(),
        stdout,
        stderr,
    })
}

fn host_git(repo_root: &Path) -> Command {
    let mut cmd = Command::new("git");
    cmd.current_dir(repo_root);
    cmd
}

fn checked_out_branch(repo_root: &Path) -> Option<String> {
    let head = run_git(repo_root, &["symbolic-ref", "-q", "HEAD"]).ok()?;
    head.strip_prefix("refs/heads/").map(str::to_string)
}

/// The remote's default branch: the cached `refs/remotes/<remote>/HEAD`, else `ls-remote --symref`.
fn remote_default_branch(repo_root: &Path, remote: &str) -> Option<String> {
    let cached = format!("refs/remotes/{remote}/HEAD");
    if let Ok(r) = run_git(repo_root, &["symbolic-ref", "-q", &cached]) {
        if let Some(b) = r.strip_prefix(&format!("refs/remotes/{remote}/")) {
            return Some(b.to_string());
        }
    }
    let mut cmd = host_git(repo_root);
    cmd.args(["ls-remote", "--symref", "--", remote, "HEAD"]);
    let out = run_captured(cmd, timeout_for(120), "git ls-remote").ok()?;
    out.stdout.lines().find_map(|l| {
        l.strip_prefix("ref: refs/heads/")
            .and_then(|r| r.split_whitespace().next())
            .map(str::to_string)
    })
}

/// Only a remote that `git remote` lists for the host repository may be pushed to: never a URL,
/// a path (which could carry hooks) or something git would parse as an option.
fn validate_remote(repo_root: &Path, remote: &str) -> Result<(), GitError> {
    let listed = run_git(repo_root, &["remote"])?;
    let names: Vec<&str> = listed
        .lines()
        .map(str::trim)
        .filter(|l| !l.is_empty())
        .collect();
    if remote.is_empty() || remote.starts_with('-') || !names.contains(&remote) {
        return Err(GitError::GitCmd(format!(
            "unknown remote `{remote}`: only a configured remote name is accepted (configured remotes: {})",
            if names.is_empty() {
                "none".to_string()
            } else {
                names.join(", ")
            }
        )));
    }
    Ok(())
}

fn push_commit(
    repo_root: &Path,
    remote: &str,
    branch: &str,
    commit: &str,
    force: bool,
) -> Result<(), String> {
    let mut cmd = host_git(repo_root);
    cmd.arg("push");
    if force {
        // The user asked to overwrite the remote branch (e.g. after the divergence error below).
        cmd.arg("--force");
    }
    let refspec = format!("{commit}:refs/heads/{branch}");
    cmd.arg("--").arg(remote).arg(&refspec);
    let out = run_captured(cmd, timeout_for(120), "git push")
        .map_err(|e| format!("cannot run git push: {e}"))?;
    if out.ok {
        return Ok(());
    }
    let stderr = out.stderr;
    let lower = stderr.to_ascii_lowercase();
    if lower.contains("non-fast-forward")
        || lower.contains("fetch first")
        || lower.contains("[rejected]")
        || lower.contains("stale info")
    {
        return Err(format!(
            "the remote branch `{remote}/{branch}` has commits that are not in the exported branch (diverged); fetch and integrate them, or pass --force to overwrite it. git said: {stderr}"
        ));
    }
    Err(stderr)
}

fn gh_bin() -> OsString {
    std::env::var_os("VEPO_GH_BIN")
        .filter(|v| !v.is_empty())
        .unwrap_or_else(|| OsString::from("gh"))
}

type GhResult = Captured;

fn run_gh(repo_root: &Path, args: &[&str]) -> Result<GhResult, String> {
    let bin = gh_bin();
    let mut cmd = Command::new(&bin);
    cmd.current_dir(repo_root).args(args);
    match run_captured(cmd, timeout_for(60), "gh") {
        Ok(o) => Ok(o),
        Err(e) if e.kind() == std::io::ErrorKind::NotFound => Err(format!(
            "GitHub CLI `{}` not found; install it (https://cli.github.com) and run `gh auth login`, or set VEPO_GH_BIN",
            bin.to_string_lossy()
        )),
        Err(e) => Err(format!("`{}`: {e}", bin.to_string_lossy())),
    }
}

fn classify_gh_failure(stderr: &str) -> String {
    let lower = stderr.to_ascii_lowercase();
    if lower.contains("known github host")
        || lower.contains("not a github")
        || lower.contains("none of the git remotes")
    {
        format!(
            "the remote is not a GitHub repository, so `gh` cannot open a pull request: {stderr}"
        )
    } else if lower.contains("auth login")
        || lower.contains("not logged in")
        || lower.contains("gh_token")
        || lower.contains("authentication")
    {
        format!("GitHub CLI is not authenticated; run `gh auth login` on the host: {stderr}")
    } else {
        format!("`gh pr create` failed: {stderr}")
    }
}

fn json_str_field(json: &str, key: &str) -> Option<String> {
    let needle = format!("\"{key}\"");
    let at = json.find(&needle)? + needle.len();
    let rest = json[at..].trim_start().strip_prefix(':')?.trim_start();
    let rest = rest.strip_prefix('"')?;
    Some(rest[..rest.find('"')?].to_string())
}

fn find_open_pr(repo_root: &Path, branch: &str) -> Result<Option<String>, String> {
    let r = run_gh(
        repo_root,
        &["pr", "view", "--json", "url,state", "--", branch],
    )?;
    if !r.ok {
        let lower = r.stderr.to_ascii_lowercase();
        if lower.contains("auth login") || lower.contains("not logged in") {
            return Err(classify_gh_failure(&r.stderr));
        }
        return Ok(None);
    }
    let state = json_str_field(&r.stdout, "state");
    if state
        .as_deref()
        .is_some_and(|s| !s.eq_ignore_ascii_case("OPEN"))
    {
        return Ok(None);
    }
    Ok(json_str_field(&r.stdout, "url"))
}

/// Returns `(url, already_existed)`; the error text explains how to open the PR manually.
fn open_pull_request(
    repo_root: &Path,
    remote: &str,
    branch: &str,
    title: &str,
    body: &str,
    pr: &PrOpts,
) -> Result<(String, bool), String> {
    let manual = format!(
        "branch `{branch}` is pushed to `{remote}`; open the pull request manually (or fix the problem and re-run the same command)"
    );
    if let Some(url) = find_open_pr(repo_root, branch).map_err(|e| format!("{e}; {manual}"))? {
        return Ok((url, true));
    }
    let mut args: Vec<&str> = vec![
        "pr", "create", "--head", branch, "--title", title, "--body", body,
    ];
    if let Some(base) = pr.base.as_deref().filter(|b| !b.is_empty()) {
        args.push("--base");
        args.push(base);
    }
    if pr.draft {
        args.push("--draft");
    }
    let r = run_gh(repo_root, &args).map_err(|e| format!("{e}; {manual}"))?;
    if r.ok {
        let url = r
            .stdout
            .lines()
            .rev()
            .map(str::trim)
            .find(|l| l.starts_with("http"))
            .map(str::to_string);
        return match url {
            Some(u) => Ok((u, false)),
            None => Err(format!(
                "`gh pr create` succeeded but printed no URL; {manual}"
            )),
        };
    }
    // Lost a race with another creator: the PR exists now.
    if r.stderr.to_ascii_lowercase().contains("already exists") {
        if let Ok(Some(url)) = find_open_pr(repo_root, branch) {
            return Ok((url, true));
        }
    }
    Err(format!("{}; {manual}", classify_gh_failure(&r.stderr)))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn branch_name_is_sanitised() {
        assert_eq!(default_branch_name("fix-bug"), "vepo/fix-bug");
        assert_eq!(default_branch_name("a b:c"), "vepo/a-b-c");
        assert_eq!(default_branch_name("feat/x.lock"), "vepo/feat/x");
        assert_eq!(default_branch_name("x.lock.lock"), "vepo/x");
        assert_eq!(default_branch_name("x-.lock"), "vepo/x");
        assert_eq!(default_branch_name("..//"), "vepo/delta");
        assert_eq!(default_branch_name("a..b"), "vepo/a.b");
    }

    #[test]
    fn commit_message_split() {
        let (t, b) = split_commit_message(
            "Fix thing\n\nLonger text\nmore\n\nVepo-Delta: x (abc)\nVepo-Agent: codex",
        );
        assert_eq!(t, "Fix thing");
        assert_eq!(b, "Longer text\nmore");
        let (t, b) = split_commit_message("Only title\n\nVepo-Delta: x (abc)");
        assert_eq!((t.as_str(), b.as_str()), ("Only title", ""));
    }

    #[test]
    fn json_field() {
        let j = r#"{"state": "OPEN","url":"https://x/pull/1"}"#;
        assert_eq!(
            json_str_field(j, "url").as_deref(),
            Some("https://x/pull/1")
        );
        assert_eq!(json_str_field(j, "state").as_deref(), Some("OPEN"));
    }
}
