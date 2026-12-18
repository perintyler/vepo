//! Compatibility entry points for library users with a VirtualView.
//! CLI and MCP use publish::export_and_publish so the actual prior marker
//! travels with its ancestry decision.
use super::{export_marker, export_with_prior, GitError, VirtualView};
use std::path::Path;

/// Export a checked Git tree for this view to a real Git branch.
///
/// Refuses to overwrite an existing branch whose tip is not `base_oid` unless `force` is true.
/// **Never touches the user's working tree or `.git/index`!**
pub fn export_to_branch(
    repo_root: &Path,
    view: &VirtualView<'_>,
    base_oid: &str,
    branch_name: &str,
    commit_message: &str,
    force: bool,
) -> Result<String, GitError> {
    export_to_branch_opts(
        repo_root,
        view,
        base_oid,
        branch_name,
        commit_message,
        force,
        false,
    )
}

// Export a `VirtualView` to a real Git branch with optional `--append` mode.
pub fn export_to_branch_opts(
    repo_root: &Path,
    view: &VirtualView<'_>,
    base_oid: &str,
    branch_name: &str,
    commit_message: &str,
    force: bool,
    append: bool,
) -> Result<String, GitError> {
    export_to_branch_with_lineage(
        repo_root,
        view,
        base_oid,
        branch_name,
        commit_message,
        force,
        append,
        None,
        false,
    )
}

/// The caller must keep the marker stable from the ancestry check through
/// publication. Prefer [`crate::publish::export_and_publish`] for named Deltas.
#[allow(clippy::too_many_arguments)]
pub fn export_to_branch_with_lineage(
    repo_root: &Path,
    view: &VirtualView<'_>,
    base_oid: &str,
    branch_name: &str,
    commit_message: &str,
    force: bool,
    append: bool,
    delta_id: Option<&str>,
    is_descendant_of_prev: bool,
) -> Result<String, GitError> {
    export_to_branch_with_parents(
        repo_root,
        view,
        base_oid,
        branch_name,
        commit_message,
        force,
        append,
        delta_id,
        is_descendant_of_prev,
        &[],
    )
}

/// Same marker stability requirement as [`export_to_branch_with_lineage`].
#[allow(clippy::too_many_arguments)]
pub fn export_to_branch_with_parents(
    repo_root: &Path,
    view: &VirtualView<'_>,
    base_oid: &str,
    branch_name: &str,
    commit_message: &str,
    force: bool,
    append: bool,
    delta_id: Option<&str>,
    is_descendant_of_prev: bool,
    extra_parents: &[String],
) -> Result<String, GitError> {
    let prior = if is_descendant_of_prev {
        export_marker(repo_root, branch_name)
    } else {
        None
    };
    export_with_prior(
        repo_root,
        view,
        base_oid,
        branch_name,
        commit_message,
        force,
        append,
        delta_id,
        prior,
        extra_parents,
    )
}

/// Original three-field marker access for library callers. Only the internal
/// reader exposes whether the candidate is safe to reuse.
pub fn read_export_marker(
    repo_root: &Path,
    branch_name: &str,
) -> Option<(String, String, Option<String>)> {
    export_marker(repo_root, branch_name).map(|m| (m.commit, m.base, m.delta))
}
