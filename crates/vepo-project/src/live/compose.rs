//! Admission pins and verifies the source before any child can see it.
use anyhow::{ensure, Result};
use std::{collections::BTreeSet, path::Path};
use vepo_core::{store::ReadPins, Delta, OpKind, VepoStore};
use vepo_direct::{
    source::{base_kind, Kind, Leaf},
    VirtualView,
};

pub(super) fn prepare<'a>(
    root: &Path,
    store: &'a VepoStore,
    inputs: &[String],
) -> Result<(String, ReadPins<'a>)> {
    let labels: Vec<_> = inputs.iter().map(String::as_str).collect();
    let (sources, pins) = store.retain_inputs(&labels)?;
    ensure!(!sources.is_empty(), "missing live input");
    let oid = &sources[0].base.git_oid;
    ensure!(
        vepo_direct::resolve_commit_tree_oid(root, oid).is_some(),
        "live requires a pinned Git commit"
    );
    for (source, requested) in sources.iter().zip(inputs) {
        ensure!(
            source.id.as_str() == requested,
            "live input resolved to a different Delta"
        );
        ensure!(source.conflicts.is_empty(), "unresolved input conflicts");
        ensure!(&source.base.git_oid == oid, "mixed Git bases");
    }
    if sources.len() == 1 {
        return Ok((sources[0].id.0.clone(), pins));
    }
    independent(store, &sources)?;
    let mut paths = BTreeSet::new();
    for source in &sources {
        for op in &source.ops {
            ensure!(
                !matches!(
                    op.op,
                    OpKind::PutSymlink { .. } | OpKind::DeleteFile | OpKind::RenameFile { .. }
                ),
                "live composition requires plain files"
            );
        }
        for path in VirtualView::for_delta(root, source, store.cas()).touched_paths() {
            ensure!(paths.insert(path.clone()), "overlapping live paths");
            // In particular, never descend into a Git link or submodule.
            for (i, _) in path.match_indices('/') {
                ensure!(
                    matches!(
                        base_kind(root, Some(oid), &path[..i])?,
                        Kind::Absent | Kind::Directory
                    ),
                    "invalid live path prefix"
                );
            }
            ensure!(
                matches!(
                    base_kind(root, Some(oid), &path)?,
                    Kind::Absent | Kind::File(_)
                ),
                "expected plain Git file or addition"
            );
        }
    }
    // compose_retained validates the combined namespace (including file/dir
    // collisions). It resolves labels anew, so check exact ordered IDs again.
    let (actual, merged, retained) = vepo_direct::compose_retained(root, store, &labels, "live")?;
    ensure!(actual == inputs, "live inputs changed during composition");
    ensure!(
        merged.conflicts.is_empty() && &merged.base.git_oid == oid,
        "invalid live composition"
    );
    let view = VirtualView::for_delta(root, &merged, store.cas());
    ensure!(
        view.touched_paths().into_iter().eq(paths),
        "live composition changed paths"
    );
    // A clean algebra result need not preserve ordered structural edits.
    for source in &sources {
        let author = VirtualView::for_delta(root, source, store.cas());
        for path in author.touched_paths() {
            let expected = author.leaf(&path)?;
            ensure!(
                matches!(expected, Leaf::File(..)) && view.leaf(&path)? == expected,
                "live composition changed bytes or mode at {path}"
            );
        }
    }
    Ok((merged.id.0, retained))
}

// Checking just one LCA misses shared edits hidden by a later revert or join.
fn independent(store: &VepoStore, sources: &[Delta]) -> Result<()> {
    let mut edited = BTreeSet::new();
    for source in sources {
        let mut seen = BTreeSet::new();
        let mut todo = vec![source.id.clone()];
        while let Some(id) = todo.pop() {
            if !seen.insert(id.clone()) {
                continue;
            }
            let node = store.get_delta(&id)?;
            if !node.ops.is_empty() || !node.conflicts.is_empty() {
                ensure!(edited.insert(id), "shared edited live ancestry");
            }
            todo.extend(node.parents);
        }
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::{fs, process::Command};
    use vepo_core::{BaseRef, HashId, Provenance};

    fn fixture(root: &Path) -> (VepoStore, BaseRef) {
        let git = |args: &[&str]| {
            let out = Command::new("git")
                .args(args)
                .current_dir(root)
                .env_clear()
                .env("PATH", std::env::var_os("PATH").unwrap())
                .env("HOME", root)
                .env("GIT_CONFIG_NOSYSTEM", "1")
                .output()
                .unwrap();
            assert!(out.status.success(), "{out:?}");
            String::from_utf8(out.stdout).unwrap().trim().to_owned()
        };
        git(&["init", "-q"]);
        fs::write(root.join("a.py"), b"# seed\n").unwrap();
        #[cfg(unix)]
        std::os::unix::fs::symlink("src", root.join("alias")).unwrap();
        git(&["add", "."]);
        git(&[
            "-c",
            "user.name=test",
            "-c",
            "user.email=test@example.invalid",
            "commit",
            "-qm",
            "base",
        ]);
        (
            VepoStore::init(root).unwrap(),
            BaseRef {
                repo_root: root.display().to_string(),
                git_oid: git(&["rev-parse", "HEAD"]),
            },
        )
    }

    fn add(store: &VepoStore, base: &BaseRef, path: &str, parents: Vec<HashId>) -> String {
        let ops =
            vepo_lift::lift_file(path, None, Some(path.as_bytes()), true, store.cas()).unwrap();
        store
            .create_delta(
                None,
                parents,
                base.clone(),
                ops,
                Provenance::new("test", path),
            )
            .unwrap()
            .id
            .0
    }

    #[test]
    fn virtual_source_composition_pins_exact_tree_through_gc() {
        let dir = tempfile::tempdir().unwrap();
        let root = dir.path();
        let (store, base) = fixture(root);
        let ids = [
            add(&store, &base, "src/x", vec![]),
            add(&store, &base, "b", vec![]),
        ];
        assert_eq!(prepare(root, &store, &ids[..1]).unwrap().0, ids[0]);
        let (id, pins) = prepare(root, &store, &ids).unwrap();
        let collector = VepoStore::open(root).unwrap();
        collector.gc_prune_unreferenced(false).unwrap();
        let merged = store.get_delta(&HashId(id.clone())).unwrap();
        let view = VirtualView::for_delta(root, &merged, store.cas());
        for name in ["src/x", "b"] {
            assert_eq!(
                view.leaf(name).unwrap(),
                Leaf::File(name.as_bytes().to_vec(), true)
            );
        }
        for id in &ids {
            assert!(store.get_delta(&HashId(id.clone())).is_ok());
        }
        drop(pins);
        collector.gc_prune_unreferenced(false).unwrap();
        assert!(store.get_delta(&HashId(id)).is_err());
    }

    #[test]
    fn virtual_source_refuses_ambiguous_inputs() {
        let dir = tempfile::tempdir().unwrap();
        let root = dir.path();
        let (store, base) = fixture(root);
        let a = add(&store, &base, "src", vec![]);
        let refuse = |other: String| assert!(prepare(root, &store, &[a.clone(), other]).is_err());
        refuse(add(&store, &base, "src/x", vec![]));
        refuse(add(&store, &base, "src", vec![]));
        #[cfg(unix)]
        {
            refuse(add(&store, &base, "alias", vec![]));
            refuse(add(&store, &base, "alias/x", vec![]));
        }
        let mut other = base.clone();
        other.git_oid = "0".repeat(40);
        refuse(add(&store, &other, "different", vec![]));
        let sibling = |path| add(&store, &base, path, vec![HashId(a.clone())]);
        assert!(prepare(root, &store, &[sibling("x"), sibling("y")]).is_err());
        store.set_ref(&a, &HashId(sibling("shadow"))).unwrap();
        assert!(prepare(root, &store, &[a]).is_err());
    }

    fn assert_python_preserved(body: &[u8]) {
        let dir = tempfile::tempdir().unwrap();
        let root = dir.path();
        let (store, base) = fixture(root);

        let ops = vepo_lift::lift_file("a.py", Some(b"# seed\n"), Some(body), false, store.cas())
            .unwrap();
        let a = store
            .create_delta(
                None,
                vec![],
                base.clone(),
                ops,
                Provenance::new("test", "order"),
            )
            .unwrap();
        let b = add(&store, &base, "b.txt", vec![]);
        let expected = Leaf::File(body.to_vec(), false);
        assert_eq!(
            VirtualView::for_delta(root, &a, store.cas())
                .leaf("a.py")
                .unwrap(),
            expected
        );
        let (_, merged, _pins) =
            vepo_direct::compose_retained(root, &store, &[a.id.as_str(), &b], "test").unwrap();
        assert!(merged.conflicts.is_empty());
        assert_eq!(
            VirtualView::for_delta(root, &merged, store.cas())
                .leaf("a.py")
                .unwrap(),
            expected
        );

        // Ordinary composition also admits siblings sharing an edited
        // ancestor. Neither child should reorder inherited declarations.
        let sibling = |path| {
            VirtualView::edit_file(
                &store,
                root,
                &a,
                None,
                path,
                Some(b"child"),
                None,
                "test",
                "child",
            )
            .unwrap()
        };
        let left = sibling("left.txt");
        let right = sibling("right.txt");
        for pair in [[&left, &right], [&right, &left]] {
            let ids = pair.map(|d| d.id.as_str());
            let (_, joined, _pins) =
                vepo_direct::compose_retained(root, &store, &ids, "test").unwrap();
            assert!(joined.conflicts.is_empty());
            assert_eq!(
                VirtualView::for_delta(root, &joined, store.cas())
                    .leaf("a.py")
                    .unwrap(),
                expected
            );
        }

        for ids in [[a.id.0.clone(), b.clone()], [b, a.id.0]] {
            let (id, _pins) = prepare(root, &store, &ids).unwrap();
            let admitted = store.get_delta(&HashId(id)).unwrap();
            assert_eq!(
                VirtualView::for_delta(root, &admitted, store.cas())
                    .leaf("a.py")
                    .unwrap(),
                expected
            );
        }
    }

    // A second author editing another path must preserve Python default
    // argument evaluation order and the original insertion anchors.
    #[test]
    fn virtual_source_preserves_python_declaration_order() {
        assert_python_preserved(b"def aa():\n    return 1\n\n\ndef z():\n    return 7\n\n\ndef b(x=z()):\n    return x\n");
    }

    #[test]
    fn virtual_source_preserves_python_anchor() {
        assert_python_preserved(b"def z():\n    return 7\n\n\ndef a(x=z()):\n    return x\n");
    }
}
