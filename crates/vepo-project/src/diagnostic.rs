//! A virtual diagnostic runs either source alone or an exact frozen installation.
//! A successful result describes only a retired attempt on the selected input.
use crate::pnpm;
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
