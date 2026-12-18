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
    run_configured(root, store, request, &VepoConfig::load(root))
}

// Live sessions freeze policy at startup so unchanged work can follow
// a newer snapshot without silently changing its readonly configuration.
pub(crate) fn run_configured(
    root: &Path,
    store: &VepoStore,
    request: Request<'_>,
    cfg: &VepoConfig,
) -> Result<Diagnostic> {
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
