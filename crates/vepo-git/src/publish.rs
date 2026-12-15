//! Export a Delta to a Git branch, push it, and open a pull request.
//!
//! Everything here runs on the host with plain `git`/`gh` subprocesses whose working directory is
//! the real repository root. Commits are built by [`crate::export_to_branch_with_parents`]; this
//! module only decides how to call it (fast-forward follow-ups instead of refusals when the branch
//! already holds an earlier export), pushes, and opens or finds the pull request.

use crate::{export_to_branch_with_parents, read_export_marker, run_git, GitError};
use std::ffi::OsString;
use std::path::Path;
use std::process::{Command, Stdio};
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
        if seg.ends_with(".lock") {
            seg.truncate(seg.len() - ".lock".len());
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
/// When pushing without `--force`, an existing branch is extended with a fast-forward follow-up
/// commit (the `--append` semantics) so re-running after more edits never needs a force-push. If
/// the branch already contains this exact Delta revision nothing new is written.
pub fn export_and_publish(
    repo_root: &Path,
    store: &VepoStore,
    delta: &Delta,
    opts: &PublishOpts<'_>,
) -> Result<PublishOutcome, GitError> {
    let want_push = opts.push || opts.pr.is_some();
    let append = opts.append || (want_push && !opts.force);
    let branch = opts.branch;
    let ref_name = format!("refs/heads/{branch}");

    let marker = read_export_marker(repo_root, branch);
    let tip = run_git(repo_root, &["rev-parse", "--verify", &ref_name], &[]).ok();
    let unchanged = append
        && opts.merge_parent.is_none()
        && match (&tip, &marker) {
            (Some(tip), Some((commit, base, Some(did)))) => {
                commit == tip && *base == delta.base.git_oid && *did == delta.id.0
            }
            _ => false,
        };

    let commit = if unchanged {
        tip.clone().unwrap_or_default()
    } else {
        let view = VirtualView::for_delta(repo_root, delta, store.cas());
        let is_descendant_of_prev = append
            && marker
                .as_ref()
                .and_then(|(_, _, prev)| prev.clone())
                .map(|prev| {
                    prev == delta.id.0
                        || store.is_ancestor(&HashId(prev), &delta.id).unwrap_or(false)
                })
                .unwrap_or(false);
        let extra: Vec<String> = opts.merge_parent.iter().map(|s| s.to_string()).collect();
        export_to_branch_with_parents(
            repo_root,
            &view,
            &delta.base.git_oid,
            branch,
            opts.message,
            opts.force,
            append,
            Some(&delta.id.0),
            is_descendant_of_prev,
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

    push_branch(repo_root, opts.remote, branch, opts.force && !append).map_err(|e| {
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

fn host_git(repo_root: &Path) -> Command {
    let mut cmd = Command::new("git");
    cmd.current_dir(repo_root);
    // A Slot shell may carry Git plumbing variables that point elsewhere; the push targets the repo.
    for k in ["GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"] {
        cmd.env_remove(k);
    }
    cmd
}

fn push_branch(repo_root: &Path, remote: &str, branch: &str, force: bool) -> Result<(), String> {
    let mut cmd = host_git(repo_root);
    cmd.arg("push");
    if force {
        // The user asked to overwrite the remote branch (e.g. after the divergence error below).
        cmd.arg("--force");
    }
    let refspec = format!("refs/heads/{branch}:refs/heads/{branch}");
    cmd.arg(remote).arg(&refspec);
    let out = cmd.output().map_err(|e| format!("cannot run git: {e}"))?;
    if out.status.success() {
        return Ok(());
    }
    let stderr = String::from_utf8_lossy(&out.stderr).trim().to_string();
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

struct GhResult {
    ok: bool,
    stdout: String,
    stderr: String,
}

fn run_gh(repo_root: &Path, args: &[&str]) -> Result<GhResult, String> {
    let bin = gh_bin();
    let mut cmd = Command::new(&bin);
    cmd.current_dir(repo_root)
        .args(args)
        .stdin(Stdio::null())
        .env("GH_PROMPT_DISABLED", "1");
    for k in ["GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"] {
        cmd.env_remove(k);
    }
    match cmd.output() {
        Ok(o) => Ok(GhResult {
            ok: o.status.success(),
            stdout: String::from_utf8_lossy(&o.stdout).trim().to_string(),
            stderr: String::from_utf8_lossy(&o.stderr).trim().to_string(),
        }),
        Err(e) if e.kind() == std::io::ErrorKind::NotFound => Err(format!(
            "GitHub CLI `{}` not found; install it (https://cli.github.com) and run `gh auth login`, or set VEPO_GH_BIN",
            bin.to_string_lossy()
        )),
        Err(e) => Err(format!("cannot run `{}`: {e}", bin.to_string_lossy())),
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
    let r = run_gh(repo_root, &["pr", "view", branch, "--json", "url,state"])?;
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
