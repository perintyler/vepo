//! Opt-in frozen pnpm diagnostics. One selection and one validation path for
//! CLI and MCP. A directory backend is never a substitute for this request.
#[cfg(target_os = "linux")]
mod attempt;
mod inputs;
mod installation;
#[cfg(target_os = "linux")]
#[path = "linux.rs"]
mod platform;
#[cfg(not(target_os = "linux"))]
mod platform {
    use super::*;
    pub(super) fn install(_: &Path, _: &Tools, _: &[String]) -> Result<[String; 2]> {
        bail!("frozen pnpm execution requires Linux FUSE")
    }
    pub(super) fn execute(
        _: VfsEngine,
        _: &Tools,
        _: &[String],
        _: &Path,
        _: Option<&AtomicBool>,
    ) -> Result<(ExecReport, String, String)> {
        bail!("frozen pnpm execution requires Linux FUSE")
    }
}

use crate::{lease_client, vfs_engine::VfsEngine, ExecReport, MountOpts};
use anyhow::{bail, ensure, Context, Result};
use installation::Tools;
use serde::Serialize;
use std::{
    path::Path,
    sync::atomic::{AtomicBool, Ordering},
};
use vepo_core::{
    store::{drafts::Buffers, ReadPins},
    Delta, VepoConfig, VepoStore,
};
use vepo_direct::VirtualView;

struct Selected<'a> {
    delta: Delta,
    draft: Buffers,
    _pins: ReadPins<'a>,
}

fn select<'a>(
    root: &Path,
    store: &'a VepoStore,
    target: &str,
    token: Option<&str>,
) -> Result<Selected<'a>> {
    let (delta, draft, pins) = if let Some(token) = token {
        let (head, files) = store.draft_snapshot(target)?;
        ensure!(head.token == token, "stale draft token");
        let (base, pins) = store.retain_input(head.base.as_str())?;
        ensure!(base.id == head.base, "draft base changed");
        (base, files, pins)
    } else {
        lease_client::checkpoint_before_read(root, target).map_err(anyhow::Error::msg)?;
        lease_client::require_no_transition(root, target).map_err(anyhow::Error::msg)?;
        let (d, pins) = store.retain_input(target)?;
        (d, Buffers::new(), pins)
    };
    ensure!(
        !delta.has_conflicts(),
        "cannot execute a conflicted revision"
    );
    ensure!(
        crate::mac_skeleton::is_full_git_oid(&delta.base.git_oid),
        "saved Git base required"
    );
    Ok(Selected {
        delta,
        draft,
        _pins: pins,
    })
}

/// Explicit preparation is the only operation allowed to fetch packages.
pub fn prepare(
    root: &Path,
    target: &str,
    token: Option<&str>,
    mut filter: Vec<String>,
) -> Result<String> {
    let store = VepoStore::open(root)?;
    let selected = select(root, &store, target, token)?;
    let view = VirtualView::for_delta(root, &selected.delta, store.cas());
    let files = inputs::select(&view, &selected.draft)?;
    filter.sort();
    filter.dedup();
    for package in &filter {
        ensure!(
            !package.is_empty()
                && !package.contains("..")
                && package
                    .bytes()
                    .all(|b| b.is_ascii_alphanumeric() || b"@-_/.".contains(&b))
                && inputs::workspace_dirs(&files).any(|dir| {
                    let file = dir.join("package.json");
                    serde_json::from_slice::<serde_json::Value>(&files[file.to_str().unwrap()])
                        .is_ok_and(|manifest| manifest["name"] == *package)
                }),
            "unknown workspace package in filter"
        );
    }
    installation::prepare(
        &store.vepo_dir().join("pnpm"),
        &files,
        &Tools::locate()?,
        filter,
    )
}

#[derive(Serialize)]
pub struct Diagnostic {
    pub exec: ExecReport,
    pub receipt: Receipt,
    pub delta_id: String,
    pub base: String,
    pub installation: String,
    pub draft_token: Option<String>,
}

/// This describes a specific command after successful retirement. Only
/// verify/queue can certify an integrated publication candidate.
#[derive(Serialize)]
pub struct Receipt {
    attempt: String,
    base: String,
    installation: String,
    draft_digest: Option<String>,
    command_digest: String,
    output_digest: String,
    exit_code: i32,
    retired: bool,
}

/// Identical opt-in semantics on both front ends. Never publish the private
/// upper layer or treat a successful process as verification of a task name.
pub struct Request<'a> {
    pub cancellation: Option<&'a AtomicBool>,
    pub target: &'a str,
    pub draft_token: Option<&'a str>,
    pub installation: &'a str,
    pub command: &'a [String],
    pub capture: bool,
    pub readonly: Vec<String>,
}

fn check_cancelled(flag: Option<&AtomicBool>) -> Result<()> {
    ensure!(
        !flag.is_some_and(|f| f.load(Ordering::Acquire)),
        "virtual diagnostic cancelled"
    );
    Ok(())
}

pub fn run(root: &Path, store: &VepoStore, request: Request<'_>) -> Result<Diagnostic> {
    ensure!(
        !request.capture,
        "frozen pnpm diagnostics require capture off"
    );
    check_cancelled(request.cancellation)?;
    ensure!(!request.command.is_empty(), "missing command");
    let cfg = VepoConfig::load(root);
    let opts = MountOpts::for_run(
        &cfg,
        request.target,
        "pnpm",
        crate::RunIntent::Diagnostic,
        request.readonly,
    );
    if cfg.backend != "auto"
        || opts.setup_cmd.is_some()
        || !opts.services.is_empty()
        || opts.on_mount_hook.is_some()
        || opts.on_teardown_hook.is_some()
        || opts.writable_deps
        || !opts.env_templates.is_empty()
        || !opts.sync_files.is_empty()
    {
        bail!("unsupported configured backend, hooks, setup, services, environment or writable dependencies for frozen pnpm");
    }
    let selected = select(root, store, request.target, request.draft_token)?;
    let view = VirtualView::for_delta(root, &selected.delta, store.cas());
    let files = inputs::select(&view, &selected.draft)?;
    let tools = Tools::locate()?;
    let installed = installation::load(
        &store.vepo_dir().join("pnpm"),
        request.installation,
        &files,
        &tools,
    )?;
    let engine = VfsEngine::for_attempt(
        &view,
        &opts,
        selected.draft,
        installed.layer,
        installed.input_times,
    )?;
    let (exec, attempt, output_digest) = platform::execute(
        engine,
        &tools,
        request.command,
        &store.vepo_dir().join("pnpm-runs"),
        request.cancellation,
    )
    .context("virtual pnpm diagnostic")?;
    ensure!(
        !installed.image.failed(),
        "package image changed during execution, run prepare-pnpm"
    );
    let receipt = Receipt {
        attempt,
        base: selected.delta.base.git_oid.clone(),
        installation: request.installation.into(),
        draft_digest: request
            .draft_token
            .map(|t| blake3::hash(t.as_bytes()).to_string()),
        command_digest: blake3::hash(&serde_json::to_vec(request.command)?).to_string(),
        output_digest,
        exit_code: exec.exit_code,
        retired: true,
    };
    // Last cancellation decision after retirement. Once acceptance starts, a
    // late notification cannot retroactively invalidate a completed command.
    check_cancelled(request.cancellation)?;
    ensure!(
        store.record_diagnostic(
            request.target,
            &selected.delta.id,
            request.draft_token,
            &receipt
        )?,
        "stale virtual result: selected revision changed"
    );
    Ok(Diagnostic {
        exec,
        receipt,
        delta_id: selected.delta.id.to_string(),
        base: selected.delta.base.git_oid,
        installation: request.installation.to_owned(),
        draft_token: request.draft_token.map(str::to_owned),
    })
}
