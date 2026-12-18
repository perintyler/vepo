//! Generalized Shared Computation Engine (Architecture A + O(k) Merkle Subtree Hashing).
//!
//! Design philosophy:
//! - SQLite WAL multi-variant action cache (`.vepo/compute/cache.db`)
//! - Content-addressed artifact CAS (`.vepo/compute/artifacts/<digest>/`)
//! - O(k) Adaptive Merkle Subtree input hashing (`BaseMerkleCache`)
//! - Two-level singleflight (in-process sharded `Condvar` + cross-process per-key `flock`)
//! - Early-cutoff DAG scheduler with Common Subexpression Elimination (CSE)
//! - Fast Copy-on-Write (APFS `clonefile`) workspace pool over immutable cached base trees

#[cfg(target_os = "linux")]
pub(super) use crate::pnpm::deps;

pub mod engine;
pub mod executor;
pub mod key;
pub mod singleflight;
pub mod spec;
pub mod store;
#[cfg(target_os = "linux")]
mod virtual_runner;

#[cfg(test)]
mod tests;

pub use engine::{BatchReport, ComputeEngine, StepReport, StepStatus};
pub use key::{
    collect_delta_affected_paths, compute_input_digest, compute_key, hash_leaf, recipe_digest,
    resolve_toolchain, BaseMerkleCache, MerkleNode,
};
pub use spec::{ComputePlan, ComputeSpec, InputSpec, ToolchainSpec};
pub use store::{
    ActionRecord, ArtifactCas, ArtifactEntry, ArtifactManifest, CacheStats, ComputeStore,
};

use thiserror::Error;
use vepo_core::{PathError, StoreError};
use vepo_direct::DirectError;

#[derive(Debug, Error)]
pub enum ComputeError {
    #[error("invalid compute plan: {0}")]
    InvalidPlan(String),
    #[error("toolchain binary not found on PATH: {0}")]
    ToolchainNotFound(String),
    #[error("artifact integrity error: {0}")]
    ArtifactIntegrity(String),
    #[error("SQLite error: {0}")]
    Sql(#[from] rusqlite::Error),
    #[error("JSON error: {0}")]
    Json(#[from] serde_json::Error),
    #[error("I/O error: {0}")]
    Io(#[from] std::io::Error),
    #[error("invalid path: {0}")]
    InvalidPath(#[from] PathError),
    #[error("direct view error: {0}")]
    Direct(#[from] DirectError),
    #[error("store error: {0}")]
    Store(#[from] StoreError),
    #[error("project error: {0}")]
    Project(#[from] crate::ProjectError),
    #[error("execution error: {0}")]
    Execution(String),
}

fn check_cancelled(flag: Option<&std::sync::atomic::AtomicBool>) -> Result<(), ComputeError> {
    if flag.is_some_and(|f| f.load(std::sync::atomic::Ordering::Acquire)) {
        return Err(ComputeError::Execution("compute cancelled".into()));
    }
    Ok(())
}

// Keep ordinary locks blocking. Only requests that can be cancelled need
// bounded waits, so they can release revision pins while another client runs.
fn lock_interruptibly(
    flag: &std::sync::atomic::AtomicBool,
    mut attempt: impl FnMut() -> Result<(), std::fs::TryLockError>,
) -> Result<(), ComputeError> {
    loop {
        check_cancelled(Some(flag))?;
        match attempt() {
            Ok(()) => return Ok(()),
            Err(std::fs::TryLockError::WouldBlock) => {
                std::thread::sleep(std::time::Duration::from_millis(10))
            }
            Err(std::fs::TryLockError::Error(e)) => return Err(e.into()),
        }
    }
}
