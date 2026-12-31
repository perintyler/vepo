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
///    or `s.resolve(target)` and return `Delta(d)`. Only a store "not found" continues to
///    step 3. Any other store failure is returned as itself: an ambiguous Delta ID prefix
///    (`AMBIGUOUS_TARGET`), a Delta that cannot be loaded, a store that cannot be read.
/// 3. Else if `resolve_commit(repo_root, target)` succeeds, return `GitCommit(oid)`.
/// 4. Else return a "not found" error (see [`is_not_found`]), carrying the store's hint when
///    `target` is a Delta ID prefix that is too short to be accepted.
pub fn resolve_read_target(
    repo_root: &Path,
    store: Option<&VepoStore>,
    target: &str,
) -> Result<ResolvedReadTarget, String> {
    use vepo_core::StoreError;

    if target == "HEAD" {
        if let Ok(oid) = crate::current_head(repo_root) {
            if oid != "UNBORN" {
                return Ok(ResolvedReadTarget::GitCommit(oid));
            }
        }
    }

    // What the store said about a name it does not have, beyond the name itself.
    let mut hint = String::new();
    if let Some(s) = store {
        // A store failure is reported as itself. Falling through to Git here would answer from
        // the commit of the same name, or report an existing Delta as not found.
        if let Some(id) = s.get_ref_id(target).map_err(|e| e.to_string())? {
            let d = s.get_delta(&id).map_err(|e| e.to_string())?;
            return Ok(ResolvedReadTarget::Delta(d));
        }
        match s.resolve(target) {
            Ok(d) => return Ok(ResolvedReadTarget::Delta(d)),
            // Not a Delta. A hex prefix shorter than the accepted minimum lands here too, and
            // may still be an abbreviated Git commit.
            Err(StoreError::NotFound(detail)) => {
                if let Some(extra) = detail.strip_prefix(target) {
                    hint = extra.to_string();
                }
            }
            // Includes a Delta ID prefix shared by several Deltas (`AMBIGUOUS_TARGET`), which
            // names its candidates.
            Err(e) => return Err(e.to_string()),
        }
    }

    if let Ok(oid) = crate::resolve_commit(repo_root, target) {
        return Ok(ResolvedReadTarget::GitCommit(oid));
    }

    Err(format!(
        "{NOT_FOUND_PREFIX} `{target}`{hint} (repo={})",
        repo_root.display()
    ))
}

const NOT_FOUND_PREFIX: &str = "delta or git ref not found:";

/// Whether an error from [`resolve_read_target`] means that `target` names neither a Delta nor a
/// Git revision, as opposed to a store that could not be read.
pub fn is_not_found(err: &str) -> bool {
    err.starts_with(NOT_FOUND_PREFIX)
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::collections::HashMap;
    use vepo_core::{BaseRef, Provenance};

    #[test]
    fn ambiguous_delta_id_prefix_is_reported_as_ambiguous_not_missing() {
        let dir = tempfile::TempDir::new().unwrap();
        let store = VepoStore::init(dir.path()).unwrap();
        let base = BaseRef {
            repo_root: dir.path().display().to_string(),
            git_oid: "0123456789abcdef".into(),
        };
        // Two Deltas sharing their first 8 hex digits: a birthday search over 32 bits.
        let mut seen: HashMap<String, Delta> = HashMap::new();
        let (first, second) = (0u64..)
            .find_map(|i| {
                let delta = Delta::new(
                    vec![],
                    base.clone(),
                    vec![],
                    vec![],
                    Provenance::new("t", format!("{i}")),
                );
                let prefix = delta.id.as_str()[..8].to_string();
                seen.insert(prefix, delta.clone())
                    .map(|earlier| (earlier, delta))
            })
            .unwrap();
        store.put_delta(&first).unwrap();
        store.put_delta(&second).unwrap();
        let prefix = &first.id.as_str()[..8];

        let err = resolve_read_target(dir.path(), Some(&store), prefix).unwrap_err();
        assert!(err.starts_with("AMBIGUOUS_TARGET"), "{err}");
        assert!(err.contains("matches 2 Deltas"), "{err}");
        assert!(err.contains(first.id.short()), "{err}");
        assert!(err.contains(second.id.short()), "{err}");

        // The full ID still reads, and an unknown name is still "not found".
        let found = resolve_read_target(dir.path(), Some(&store), first.id.as_str()).unwrap();
        assert!(matches!(found, ResolvedReadTarget::Delta(d) if d.id == first.id));
        let err = resolve_read_target(dir.path(), Some(&store), "no-such-target").unwrap_err();
        assert!(err.contains("not found"), "{err}");
    }
}
