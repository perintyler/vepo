//! Virtual diagnostics and frozen pnpm preparation. One selection and one validation path for
//! CLI and MCP. A directory backend is never a substitute for this request.
#[cfg(target_os = "linux")]
mod attempt;
mod build;
pub use build::run_sdk;
pub(crate) use build::run_sdk_configured;
#[cfg(target_os = "linux")]
pub(crate) mod deps;
mod inputs;
mod installation;
#[cfg(target_os = "linux")]
pub(crate) mod pinned;

fn pin_requested() -> Result<bool> {
    match std::env::var_os("VEPO_PIN_PNPM_TOOLS").as_deref() {
        None => Ok(false),
        Some(v) if v == "1" => Ok(true),
        Some(v) if v == "0" => Ok(false),
        _ => bail!("VEPO_PIN_PNPM_TOOLS must be 0 or 1"),
    }
}
#[cfg(target_os = "linux")]
#[path = "linux.rs"]
pub(crate) mod platform;
#[cfg(not(target_os = "linux"))]
mod platform {
    use super::*;
    pub(super) fn install(_: &Path, _: &Tools, _: &[String]) -> Result<[String; 2]> {
        bail!("frozen pnpm execution requires Linux FUSE")
    }
    pub(super) fn execute(
        _: Arc<Mutex<VfsEngine>>,
        tools: Option<&Tools>,
        _: &[String],
        _: &Path,
        _: Option<&AtomicBool>,
    ) -> Result<(ExecReport, String, String)> {
        if tools.is_none() {
            bail!("virtual source execution requires Linux FUSE")
        }
        bail!("frozen pnpm execution requires Linux FUSE")
    }
}

use crate::{
    lease_client,
    vfs_engine::{Artifact, VfsEngine},
    ExecReport, MountOpts,
};
use anyhow::{bail, ensure, Context, Result};
use installation::{Tools, Verified};
use serde::Serialize;
use std::{
    path::Path,
    sync::{
        atomic::{AtomicBool, Ordering},
        Arc, Mutex,
    },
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
    lease_client::require_no_transition(root, target).map_err(anyhow::Error::msg)?;
    let (delta, draft, pins) = if let Some(token) = token {
        let (head, files) = store.draft_snapshot(target)?;
        ensure!(head.token == token, "stale draft token");
        let (base, pins) = store.retain_input(head.base.as_str())?;
        ensure!(base.id == head.base, "draft base changed");
        (base, files, pins)
    } else {
        let (d, pins) = store.retain_input(target)?;
        // Resolution prefers a mutable ref to an ID. A ref named after
        // a composed ID must never redirect an approved live command.
        if target.len() == 64 && target.bytes().all(|b| b.is_ascii_hexdigit()) {
            ensure!(d.id.as_str() == target, "selected revision ID mismatch");
        }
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
    if token.is_none() {
        lease_client::checkpoint_before_read(root, target).map_err(anyhow::Error::msg)?;
    }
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
                    .all(|b| b.is_ascii_alphanumeric() || b"@-_/.".contains(&b)),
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
pub struct Diagnostic<I = String> {
    pub exec: ExecReport,
    pub receipt: Receipt,
    pub delta_id: String,
    pub base: String,
    pub installation: I,
    pub draft_token: Option<String>,
}

/// This describes a specific command after successful retirement. Only
/// verify/queue can certify an integrated publication candidate.
#[derive(Serialize)]
pub struct Receipt {
    pub attempt: String,
    base: String,
    installation: Option<String>,
    draft_digest: Option<String>,
    command_digest: String,
    output_digest: String,
    exit_code: i32,
    pub retired: bool,
    #[serde(skip_serializing_if = "std::ops::Not::not")]
    pub tools_pinned: bool,
    #[serde(skip_serializing_if = "Option::is_none")]
    artifact: Option<ArtifactReceipt>,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub build_reused: Option<bool>,
}

#[derive(Serialize)]
struct ArtifactReceipt {
    producer: String,
    path: String,
    digest: String,
}

impl Receipt {
    pub fn build(&self) -> Option<(&str, &str)> {
        self.artifact
            .as_ref()
            .map(|a| (a.producer.as_str(), a.digest.as_str()))
    }
}

impl ArtifactReceipt {
    fn new(producer: &str, artifact: &Artifact) -> Self {
        Self {
            producer: producer.to_owned(),
            path: artifact.path().to_owned(),
            digest: artifact.digest().to_owned(),
        }
    }
}

#[derive(Clone, Copy)]
pub(crate) enum Transfer<'a> {
    None,
    Produce(&'a str),
    ProduceWith {
        path: &'a str,
        always_keyed_prefixes: &'a [String],
        ignored_prefixes: &'a [String],
    },
    Consume {
        artifact: &'a Artifact,
        producer: &'a str,
        current: Option<(&'a str, bool)>,
    },
}

/// Identical opt-in semantics on both front ends. Never publish the private
/// upper layer or treat a successful process as verification of a task name.
pub struct VirtualRequest<'a, I> {
    pub cancellation: Option<&'a AtomicBool>,
    pub target: &'a str,
    pub draft_token: Option<&'a str>,
    pub installation: I,
    pub command: &'a [String],
    pub capture: bool,
    pub readonly: Vec<String>,
}

pub type Request<'a> = VirtualRequest<'a, &'a str>;

fn validate_command(command: &[String]) -> Result<()> {
    ensure!(
        command.first().is_some_and(|arg| !arg.is_empty()),
        "missing command"
    );
    ensure!(
        !command.iter().any(|arg| arg.contains('\0')),
        "invalid command"
    );
    Ok(())
}

fn check_cancelled(flag: Option<&AtomicBool>) -> Result<()> {
    ensure!(
        !flag.is_some_and(|f| f.load(Ordering::Acquire)),
        "virtual diagnostic cancelled"
    );
    Ok(())
}

pub fn run(root: &Path, store: &VepoStore, request: Request<'_>) -> Result<Diagnostic> {
    run_with(root, store, request, &VepoConfig::load(root), str::to_owned)
}

// Preserve the original pnpm Rust API, whose installation is mandatory.
pub(crate) fn run_with<'a, I: Copy + Into<Option<&'a str>>, O>(
    root: &Path,
    store: &VepoStore,
    request: VirtualRequest<'a, I>,
    cfg: &VepoConfig,
    own: impl FnOnce(I) -> O,
) -> Result<Diagnostic<O>> {
    run_attempt(root, store, request, cfg, own, Transfer::None).map(|(result, _)| result)
}

fn diagnostic_options(
    root: &Path,
    target: &str,
    cfg: &VepoConfig,
    readonly: Vec<String>,
) -> Result<MountOpts> {
    let mut opts = MountOpts::for_run(
        cfg,
        target,
        "virtual",
        crate::RunIntent::Diagnostic,
        readonly,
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
        bail!("unsupported configured backend, hooks, setup, services, environment or writable dependencies for virtual diagnostics");
    }
    for path in &mut opts.readonly_paths {
        *path = vepo_core::validate_rel_path(path).context("invalid readonly path")?;
    }
    // Checkpointing would save another writer's pending edits.
    ensure!(
        !lease_client::lease_sock_path(root, target).try_exists()?,
        "virtual diagnostics require a target without an active lease"
    );
    Ok(opts)
}

/// Validate a plan diagnostic against the single-command admission policy.
/// The caller must include the returned paths in every step's recipe.
pub fn admit_diagnostic_plan(root: &Path, target: &str, cfg: &VepoConfig) -> Result<Vec<String>> {
    let opts = diagnostic_options(root, target, cfg, Vec::new())?;
    lease_client::require_no_transition(root, target).map_err(anyhow::Error::msg)?;
    Ok(opts.readonly_paths)
}

pub(crate) fn run_attempt<'a, I: Copy + Into<Option<&'a str>>, O>(
    root: &Path,
    store: &VepoStore,
    request: VirtualRequest<'a, I>,
    cfg: &VepoConfig,
    own: impl FnOnce(I) -> O,
    transfer: Transfer<'_>,
) -> Result<(Diagnostic<O>, Option<Artifact>)> {
    ensure!(!request.capture, "virtual diagnostics require capture off");
    check_cancelled(request.cancellation)?;
    validate_command(request.command)?;
    let installation = request.installation.into();
    if let Some(id) = installation {
        ensure!(
            id.len() == 64 && id.bytes().all(|b| b.is_ascii_hexdigit()),
            "invalid installation ID"
        );
    }
    let opts = diagnostic_options(root, request.target, cfg, request.readonly)?;
    let selected = select(root, store, request.target, request.draft_token)?;
    if let Transfer::Consume {
        current: Some((expected, _)),
        ..
    } = transfer
    {
        ensure!(
            request.draft_token.is_none() && selected.delta.id.as_str() == expected,
            "source changed during SDK build"
        );
    } else if !matches!(transfer, Transfer::None) {
        ensure!(
            request.draft_token.is_none() && selected.delta.id.as_str() == request.target,
            "artifact jobs require exact saved revisions"
        );
    }
    let view = VirtualView::for_delta(root, &selected.delta, store.cas());
    let (tools, image, layer, times, verified) = if let Some(id) = installation {
        let files = inputs::select(&view, &selected.draft)?;
        let tools = Tools::locate()?;
        let installed = installation::load(
            &store.vepo_dir().join("pnpm"),
            id,
            &files,
            &tools,
            pin_requested()?,
        )?;
        (
            Some(tools),
            Some(installed.image),
            installed.layer,
            installed.input_times,
            Some(installed.verified),
        )
    } else {
        (None, None, Default::default(), Default::default(), None)
    };
    let mut engine = VfsEngine::for_attempt(&view, &opts, selected.draft, layer, times)?;
    match transfer {
        Transfer::None => {}
        Transfer::Produce(path) => engine.require_artifact_destination(path)?,
        Transfer::ProduceWith {
            path,
            always_keyed_prefixes,
            ignored_prefixes,
        } => engine.require_artifact_destination_with(
            path,
            always_keyed_prefixes.to_vec(),
            ignored_prefixes.to_vec(),
        )?,
        Transfer::Consume { artifact, .. } => engine.install_artifact(artifact)?,
    }
    let engine = Arc::new(Mutex::new(engine));
    check_cancelled(request.cancellation)?;
    #[cfg(target_os = "linux")]
    let pinned = match &verified {
        Some(Verified::Pinned(pair)) => Some(pair),
        _ => None,
    };
    let (exec, attempt, output_digest) = platform::execute(
        Arc::clone(&engine),
        tools.as_ref(),
        request.command,
        &store.vepo_dir().join("pnpm-runs"),
        request.cancellation,
        #[cfg(target_os = "linux")]
        pinned,
    )?;
    ensure!(
        !image.is_some_and(|i| i.failed()),
        "package image changed during execution, run prepare-pnpm"
    );
    if !matches!(transfer, Transfer::None) {
        if let (Some(tools), Some(Verified::Live(expected))) = (tools, &verified) {
            ensure!(
                &tools.hashes()? == expected,
                "toolchain changed during artifact job"
            );
        }
    }
    // The sandbox, FUSE worker and attempt directory have retired. Only
    // this owner may seal the in-memory files. Do not publish on journal error.
    let sealed = match transfer {
        Transfer::Produce(path) | Transfer::ProduceWith { path, .. } if exec.exit_code == 0 => {
            check_cancelled(request.cancellation)?;
            let mut engine = Arc::try_unwrap(engine)
                .map_err(|_| anyhow::anyhow!("artifact producer still mounted"))?
                .into_inner()
                .map_err(|_| anyhow::anyhow!("artifact producer state poisoned"))?;
            Some(engine.seal_artifact(path)?)
        }
        _ => None,
    };
    let receipt = Receipt {
        build_reused: match transfer {
            Transfer::Consume {
                current: Some((_, reused)),
                ..
            } => Some(reused),
            _ => None,
        },
        artifact: match transfer {
            Transfer::Consume {
                artifact, producer, ..
            } => Some(ArtifactReceipt::new(producer, artifact)),
            _ => sealed
                .as_ref()
                .map(|a| ArtifactReceipt::new(request.target, a)),
        },
        attempt,
        base: selected.delta.base.git_oid.clone(),
        installation: installation.map(str::to_owned),
        draft_digest: request
            .draft_token
            .map(|t| blake3::hash(t.as_bytes()).to_string()),
        command_digest: blake3::hash(&serde_json::to_vec(request.command)?).to_string(),
        output_digest,
        exit_code: exec.exit_code,
        retired: true,
        #[cfg(target_os = "linux")]
        tools_pinned: pinned.is_some(),
        #[cfg(not(target_os = "linux"))]
        tools_pinned: false,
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
    Ok((
        Diagnostic {
            exec,
            receipt,
            delta_id: selected.delta.id.to_string(),
            base: selected.delta.base.git_oid,
            installation: own(request.installation),
            draft_token: request.draft_token.map(str::to_owned),
        },
        sealed,
    ))
}

#[cfg(test)]
mod tests {
    use super::*;
    use vepo_core::{BaseRef, Provenance};

    #[test]
    fn virtual_source_rejects_a_ref_shadowing_an_approved_id() -> Result<()> {
        let dir = tempfile::tempdir()?;
        let root = dir.path();
        let store = VepoStore::init(root)?;
        let create = |oid: &str| {
            store.create_delta(
                None,
                vec![],
                BaseRef {
                    repo_root: root.display().to_string(),
                    git_oid: oid.repeat(40),
                },
                vec![],
                Provenance::new("test", "source"),
            )
        };
        let approved = create("a")?;
        let other = create("b")?;
        let id = approved.id.as_str();
        assert_eq!(select(root, &store, id, None)?.delta.id, approved.id);
        store.set_ref(id, &other.id)?;
        assert_eq!(store.resolve(id)?.id, other.id);
        let Err(err) = select(root, &store, id, None) else {
            panic!("executing a shadowed ID would select an unapproved input");
        };
        assert_eq!(err.to_string(), "selected revision ID mismatch");
        Ok(())
    }
}
