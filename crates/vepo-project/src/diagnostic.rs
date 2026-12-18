//! A virtual diagnostic runs either source alone or an exact frozen installation.
//! A successful result describes only a retired attempt on the selected input.
use crate::{
    pnpm::{self, Transfer},
    vfs_engine::Artifact,
};
use anyhow::Result;
use std::path::Path;
use vepo_core::{VepoConfig, VepoStore};

pub use pnpm::Receipt;
pub type Request<'a> = pnpm::VirtualRequest<'a, Option<&'a str>>;
pub type Diagnostic = pnpm::Diagnostic<Option<String>>;

pub fn run(root: &Path, store: &VepoStore, request: Request<'_>) -> Result<Diagnostic> {
    run_configured(root, store, request, &VepoConfig::load(root), false)
}

/// The CLI and MCP load policy per invocation. Live sessions pass their
/// startup policy to both SDK production and consumption so a following
/// job cannot silently acquire a different read-only policy.
pub fn run_configured(
    root: &Path,
    store: &VepoStore,
    request: Request<'_>,
    cfg: &VepoConfig,
    sdk_build: bool,
) -> Result<Diagnostic> {
    if sdk_build {
        return pnpm::run_sdk_configured(root, store, request, cfg);
    }
    pnpm::run_with(root, store, request, cfg, |id| id.map(str::to_owned))
}

pub(crate) fn produce(
    root: &Path,
    store: &VepoStore,
    request: Request<'_>,
    cfg: &VepoConfig,
    path: &str,
) -> Result<(Diagnostic, Option<Artifact>)> {
    pnpm::run_attempt(
        root,
        store,
        request,
        cfg,
        |id| id.map(str::to_owned),
        Transfer::Produce(path),
    )
}

pub(crate) fn consume(
    root: &Path,
    store: &VepoStore,
    request: Request<'_>,
    cfg: &VepoConfig,
    artifact: &Artifact,
    producer: &str,
) -> Result<Diagnostic> {
    pnpm::run_attempt(
        root,
        store,
        request,
        cfg,
        |id| id.map(str::to_owned),
        Transfer::Consume {
            artifact,
            producer,
            current: None,
        },
    )
    .map(|(result, _)| result)
}
