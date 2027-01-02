use anyhow::{bail, Result};
use std::collections::BTreeMap;
use std::path::Path;
use vepo_core::{BaseRef, Provenance, VepoStore};

use vepo_direct::VirtualView;

/// The caller holds the publication lock until the candidate and ref are
/// committed in one transaction. Ordinary rebase never infers a landing.
pub(super) fn prepare(
    repo_root: &Path,
    store: &VepoStore,
    target: &str,
    d: &vepo_core::Delta,
    new_oid: &str,
    onto: &str,
    id: &str,
) -> Result<vepo_core::Delta> {
    vepo_git::require_commit_descendant(repo_root, &d.base.git_oid, new_oid)?;
    anyhow::ensure!(
        id.len() == 64
            && id
                .bytes()
                .all(|b| b.is_ascii_hexdigit() && !b.is_ascii_uppercase()),
        "--landed requires a full lowercase Delta ID"
    );
    let ancestor = store.get_delta(&vepo_core::HashId(id.to_owned()))?;
    anyhow::ensure!(
        ancestor.id != d.id
            && ancestor.base == d.base
            && !ancestor.has_conflicts()
            && !d.has_conflicts()
            && store.is_ancestor(&ancestor.id, &d.id)?,
        "--landed requires a distinct ancestor on the same base and two conflict-free Deltas"
    );
    // The complete Git tree is the witness. Matching one file or
    // a commit-message trailer cannot establish that the rest landed.
    let tree = |delta: &vepo_core::Delta| {
        vepo_git::delta_tree_id(&VirtualView::for_delta(repo_root, delta, store.cas()))
    };
    anyhow::ensure!(
        tree(&ancestor)? == vepo_git::commit_tree_id(repo_root, new_oid)?,
        "the target Git tree differs from the --landed Delta"
    );
    let candidate = rebase_after_landing(repo_root, store, target, d, new_oid, onto, &ancestor)?;
    anyhow::ensure!(
        !candidate.has_conflicts() && tree(&candidate)? == tree(d)?,
        "rebased tree differs from the original Delta"
    );
    Ok(candidate)
}

/// Prepare an unsaved rebase after the caller has proved that `landed` is
/// an ancestor of `d` and that its entire projected tree equals `new_oid`.
/// Hold the publication lock across lifting (which can write CAS blobs),
/// final tree verification and publication. Never infer a landing from a path.
fn rebase_after_landing(
    repo_root: &Path,
    store: &VepoStore,
    target: &str,
    d: &vepo_core::Delta,
    new_oid: &str,
    onto_label: &str,
    landed: &vepo_core::Delta,
) -> Result<vepo_core::Delta> {
    use vepo_core::{DeltaOp, OpKind};
    use vepo_project::reconcile::source::{open_repo, Base, Leaf};

    if d.base != landed.base || d.has_conflicts() || landed.has_conflicts() {
        bail!("rebase of {target} after landing requires resolved Deltas with the same base");
    }
    // Both operation sets are relative to the original Git commit. A path
    // present only in the landing was reverted in the descendant.
    let mut paths: BTreeMap<&str, (Vec<DeltaOp>, Vec<DeltaOp>)> = BTreeMap::new();
    for op in &landed.ops {
        if let OpKind::RenameFile { from } = &op.op {
            bail!("cannot rebase after a landed rename {from} -> {}", op.path);
        }
        paths.entry(&op.path).or_default().0.push(op.clone());
    }
    for op in &d.ops {
        paths.entry(&op.path).or_default().1.push(op.clone());
    }

    let repo = open_repo(repo_root)?;
    let old = Base::open(&repo, &d.base.git_oid, store.cas())?;
    let new = Base::open(&repo, new_oid, store.cas())?;
    let mut rebased = Vec::new();
    for (path, (landed_ops, ops)) in paths {
        let after = new.project(path, &[])?;
        if old.project(path, &landed_ops)? != after {
            bail!("landed Delta differs from upstream at {path}");
        }
        let desired = old.project(path, &ops)?;
        if after == Leaf::Absent && desired != Leaf::Absent {
            new.check_parents(path)?;
        }
        let lifted = if let Some(from) = ops.iter().find_map(|op| match &op.op {
            OpKind::RenameFile { from } => Some(from),
            _ => None,
        }) {
            if old.project(path, &[])? != after
                || old.project(from, &[])? != new.project(from, &[])?
            {
                bail!("cannot rebase rename {from} -> {path}: an endpoint changed upstream");
            }
            ops
        } else {
            desired.lift_from(path, &after, store)?
        };
        if new.project(path, &lifted)? != desired {
            bail!("lossy rebase of {target} after landing at {path}");
        }
        rebased.extend(lifted);
    }
    let candidate = vepo_core::Delta::new(
        vec![d.id.clone()],
        BaseRef {
            repo_root: d.base.repo_root.clone(),
            git_oid: new_oid.to_owned(),
        },
        rebased,
        vec![],
        Provenance::new(
            "vepo-rebase",
            format!("rebase onto {onto_label} after landing {}", landed.id),
        ),
    );
    vepo_direct::validate_namespace(repo_root, &candidate)?;
    Ok(candidate)
}

#[cfg(test)]
fn test_git(root: &Path, args: &[&str]) -> String {
    let out = std::process::Command::new("git")
        .current_dir(root)
        .env_clear()
        .env("PATH", std::env::var_os("PATH").unwrap())
        .env("HOME", root)
        .env("GIT_CONFIG_NOSYSTEM", "1")
        .args([
            "-c",
            "user.name=test",
            "-c",
            "user.email=test@example.invalid",
        ])
        .args(args)
        .output()
        .unwrap();
    assert!(out.status.success(), "{out:?}");
    String::from_utf8(out.stdout).unwrap().trim().to_owned()
}

#[test]
fn explicit_landing_reprojects_reverts_modes_and_followup_edits_without_saving() -> Result<()> {
    use vepo_core::Delta;
    use vepo_project::reconcile::source::{open_repo, Base, Leaf};

    let tmp = tempfile::tempdir()?;
    let root = tmp.path();
    let git = |args: &[&str]| test_git(root, args);
    git(&["init", "-q"]);
    std::fs::write(root.join("script"), b"original")?;
    git(&["add", "--chmod=-x", "script"]);
    git(&["commit", "-qm", "base"]);
    let base = BaseRef {
        repo_root: root.display().to_string(),
        git_oid: git(&["rev-parse", "HEAD"]),
    };
    std::fs::write(root.join("script"), b"landed")?;
    std::fs::write(root.join("extra"), b"added")?;
    git(&["add", "--chmod=+x", "script", "extra"]);
    git(&["commit", "-qm", "landed"]);
    let target = git(&["rev-parse", "HEAD"]);
    let store = VepoStore::init(root)?;
    let _guard = store.acquire_pub_lock()?;
    let original = Leaf::File(b"original".to_vec(), false);
    let mut ops = Leaf::File(b"landed".to_vec(), true).lift_from("script", &original, &store)?;
    ops.extend(Leaf::File(b"added".to_vec(), true).lift_from("extra", &Leaf::Absent, &store)?);
    let landed = Delta::new(
        vec![],
        base.clone(),
        ops,
        vec![],
        Provenance::new("test", "landed"),
    );
    let repo = open_repo(root)?;
    let upstream = Base::open(&repo, &target, store.cas())?;
    for desired in [original.clone(), Leaf::File(b"followup".to_vec(), false)] {
        let child = Delta::new(
            vec![landed.id.clone()],
            base.clone(),
            desired.lift_from("script", &original, &store)?,
            vec![],
            Provenance::new("test", "child"),
        );
        let candidate =
            rebase_after_landing(root, &store, "child", &child, &target, "HEAD", &landed)?;
        assert_eq!(candidate.parents, vec![child.id.clone()]);
        assert!(store.get_delta(&candidate.id).is_err());
        for (path, expected) in [("script", desired), ("extra", Leaf::Absent)] {
            let ops: Vec<_> = candidate
                .ops
                .iter()
                .filter(|op| op.path == path)
                .cloned()
                .collect();
            assert_eq!(upstream.project(path, &ops)?, expected);
        }
        assert!(
            rebase_after_landing(root, &store, "child", &child, &base.git_oid, "old", &landed)
                .is_err()
        );
    }
    Ok(())
}
