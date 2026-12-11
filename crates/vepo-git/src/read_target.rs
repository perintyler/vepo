use std::path::Path;
use vepo_core::{Delta, VepoStore};

/// Unified read-only target resolution result across Git commits and Vepo Deltas.
#[derive(Debug, Clone)]
#[allow(clippy::large_enum_variant)]
pub enum ResolvedReadTarget {
    GitCommit(String),
    Delta(Delta),
}

/// Resolve a read target (`"HEAD"`, Delta ref/ID, or Git rev/SHA) using unified precedence:
///
/// 1. If `target == "HEAD"` and `current_head(repo_root)` resolves to a born Git commit,
///    return `GitCommit(oid)` so a Delta literally named `"HEAD"` cannot shadow Git `HEAD`.
/// 2. Else if `store` is `Some(s)`, resolve via `s.get_ref_id(target)` -> `s.get_delta(&id)`
///    or `s.resolve(target)` and return `Delta(d)`.
/// 3. Else if `resolve_commit(repo_root, target)` succeeds, return `GitCommit(oid)`.
/// 4. Else return a descriptive error.
pub fn resolve_read_target(
    repo_root: &Path,
    store: Option<&VepoStore>,
    target: &str,
) -> Result<ResolvedReadTarget, String> {
    if target == "HEAD" {
        if let Ok(oid) = crate::current_head(repo_root) {
            if oid != "UNBORN" {
                return Ok(ResolvedReadTarget::GitCommit(oid));
            }
        }
    }

    if let Some(s) = store {
        if let Ok(Some(id)) = s.get_ref_id(target) {
            let d = s.get_delta(&id).map_err(|e| e.to_string())?;
            return Ok(ResolvedReadTarget::Delta(d));
        }
        if let Ok(d) = s.resolve(target) {
            return Ok(ResolvedReadTarget::Delta(d));
        }
    }

    if let Ok(oid) = crate::resolve_commit(repo_root, target) {
        return Ok(ResolvedReadTarget::GitCommit(oid));
    }

    Err(format!(
        "delta or git ref not found: `{target}` (repo={})",
        repo_root.display()
    ))
}
