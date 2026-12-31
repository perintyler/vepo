//! `vepo export`: build the branch commit, optionally push it and open a pull request.
//!
//! The same code runs in two places: in the CLI process, or inside the host-side lease daemon when
//! `vepo export` is invoked from a sandboxed Slot (`VEPO_LEASE_SOCK`), where the Slot's own process
//! may not write the repository's `.git` directory or reach the network.

use anyhow::{bail, Result};
use serde::{Deserialize, Serialize};
use std::path::Path;
use vepo_core::VepoStore;
use vepo_git::publish::{self, PrOpts, PublishOpts};

#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct ExportReq {
    pub target: String,
    /// Branch to write; derived from the Delta name when omitted (only with push/pr).
    #[serde(default)]
    pub branch: Option<String>,
    #[serde(default)]
    pub message: Option<String>,
    #[serde(default)]
    pub append: bool,
    #[serde(default)]
    pub merge_parent: Option<String>,
    #[serde(default)]
    pub force: bool,
    #[serde(default)]
    pub push: bool,
    #[serde(default)]
    pub remote: String,
    #[serde(default)]
    pub pr: bool,
    #[serde(default)]
    pub title: Option<String>,
    #[serde(default)]
    pub body: Option<String>,
    #[serde(default)]
    pub base: Option<String>,
    #[serde(default)]
    pub draft: bool,
}

#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct ExportOut {
    pub target: String,
    pub branch: String,
    pub commit: String,
    pub pushed: bool,
    #[serde(default)]
    pub remote: Option<String>,
    #[serde(default)]
    pub unchanged: bool,
    #[serde(default)]
    pub pr_url: Option<String>,
    #[serde(default)]
    pub pr_existed: bool,
    #[serde(default)]
    pub pr_error: Option<String>,
}

/// Never send a checkpoint request back to the daemon handling this export.
/// Trust is determined by the caller, never by the serialized request.
pub enum Origin {
    Local,
    Lease(Option<String>),
}

pub fn run_export(repo_root: &Path, req: &ExportReq, origin: Origin) -> Result<ExportOut> {
    let want_push = req.push || req.pr;
    if !want_push && req.branch.as_deref().is_none_or(str::is_empty) {
        bail!("--branch is required unless --push or --pr is given");
    }
    let (untrusted, expected) = match origin {
        Origin::Lease(id) => (true, id),
        Origin::Local => (
            std::env::var_os("VEPO_LEASE_SOCK").is_some(),
            vepo_project::lease_client::checkpoint_before_read(repo_root, &req.target)
                .map_err(anyhow::Error::msg)?,
        ),
    };
    let store = VepoStore::open(repo_root)?;
    let d = vepo_direct::literal::resolve(&store, &req.target, expected.as_deref())?;
    let branch = publish::export_branch(&store, &req.target, &d, req.branch.as_deref())?;
    if d.has_conflicts() {
        bail!(
            "UNRESOLVED_CONFLICTS: cannot export delta `{}` with {} unresolved conflict(s)",
            req.target,
            d.conflicts.len()
        );
    }
    let commit_msg =
        crate::build_commit_message(&store, req.message.as_deref(), &req.target, &d, "Export");
    let remote = if req.remote.is_empty() {
        "origin"
    } else {
        req.remote.as_str()
    };
    let opts = PublishOpts {
        branch: &branch,
        message: &commit_msg,
        force: req.force,
        append: req.append,
        merge_parent: req.merge_parent.as_deref().filter(|s| !s.is_empty()),
        push: req.push,
        remote,
        pr: req.pr.then(|| PrOpts {
            title: req.title.clone(),
            body: req.body.clone(),
            base: req.base.clone(),
            draft: req.draft,
        }),
        untrusted,
    };
    let o = publish::export_and_publish(repo_root, &store, &d, &opts)?;
    Ok(ExportOut {
        target: req.target.clone(),
        branch: o.branch,
        commit: o.commit,
        pushed: o.pushed,
        remote: o.remote,
        unchanged: o.unchanged,
        pr_url: o.pr_url,
        pr_existed: o.pr_existed,
        pr_error: o.pr_error,
    })
}
