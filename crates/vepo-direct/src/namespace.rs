//! A Delta may replace a directory with a file, or vice versa, only if it
//! explicitly removes every displaced leaf. Inspect names and kinds, never
//! blob contents. Historical versions remain available for point reads.
use super::{edit::invalid, *};

fn collision(parent: &str, child: &str) -> DirectError {
    invalid(format!(
        "path conflict: {parent:?} is a file or link and cannot contain {child:?}"
    ))
}

/// Reject an effective Git + Delta tree containing overlapping leaves.
pub fn validate(root: &Path, delta: &Delta) -> Result<(), DirectError> {
    validate_from(root, delta, None)
}

// Only PinnedRepo may supply the already authenticated root for this Delta.
pub(super) fn validate_from(
    root: &Path,
    delta: &Delta,
    verified_tree: Option<&gix::Tree<'_>>,
) -> Result<(), DirectError> {
    // Semantic edits, blobs, links and rename destinations all require a
    // leaf. A rename source is removed by its explicit DeleteFile operation.
    let mut leaves = BTreeSet::new();
    let mut deleted = BTreeSet::new();
    for op in &delta.ops {
        let path = op.path.as_str();
        if validate_rel_path(path)? != path {
            return Err(invalid(format!("noncanonical Delta path {path:?}")));
        }
        if matches!(op.op, OpKind::DeleteFile) {
            deleted.insert(path);
        } else {
            leaves.insert(path);
        }
    }
    if let Some(path) = leaves.intersection(&deleted).next() {
        return Err(invalid(format!(
            "path conflict: both removed and written at {path:?}"
        )));
    }
    let mut parents = BTreeMap::new();
    for &child in &leaves {
        for (i, _) in child.match_indices('/') {
            let parent = &child[..i];
            if leaves.contains(parent) {
                return Err(collision(parent, child));
            }
            parents.insert(parent, child);
        }
    }

    // Walk only directories containing requested leaves or being replaced
    // by one. In the latter case every descendant must have been deleted.
    let repo;
    let tree;
    let base = if let Some(tree) = verified_tree {
        source::require_repo(root)?;
        Some(tree)
    } else {
        let oid = &delta.base.git_oid;
        repo = source::pinned(Some(oid))
            .map(|_| source::repo(root))
            .transpose()?;
        tree = repo
            .as_ref()
            .map(|repo| source::open_tree(repo, oid))
            .transpose()?;
        tree.as_ref()
    };
    if leaves.is_empty() {
        return Ok(());
    }
    let mut todo = vec![(String::new(), None, None::<&str>)];
    while let Some((dir, tree, displaced)) = todo.pop() {
        let mut visit =
            |name: &[u8], directory: bool, id: Option<gix::ObjectId>| -> Result<(), DirectError> {
                let Ok(name) = std::str::from_utf8(name) else {
                    // Unrelated opaque Git names cannot overlap UTF-8 Delta paths.
                    return match displaced {
                        Some(parent) => Err(invalid(format!(
                            "path conflict: {parent:?} contains a non-UTF-8 entry"
                        ))),
                        None => Ok(()),
                    };
                };
                let path = format!("{dir}{name}");
                if directory {
                    let owner = displaced.or_else(|| leaves.get(path.as_str()).copied());
                    if owner.is_some() || parents.contains_key(path.as_str()) {
                        todo.push((format!("{path}/"), id, owner));
                    }
                } else if !deleted.contains(path.as_str()) {
                    if let Some(parent) = displaced {
                        return Err(collision(parent, &path));
                    }
                    if let Some(child) = parents.get(path.as_str()) {
                        return Err(collision(&path, child));
                    }
                }
                Ok(())
            };
        if let Some(base) = base {
            let child;
            let tree = if let Some(id) = tree {
                child = source::tree(base.repo, id)
                    .map_err(|_| invalid(format!("cannot read Git tree at {dir:?}")))?;
                &child
            } else {
                base
            };
            for entry in tree.iter() {
                let entry = entry.map_err(|_| invalid("invalid Git tree entry"))?;
                visit(
                    entry.filename(),
                    entry.mode().is_tree(),
                    Some(entry.object_id()),
                )?;
            }
        } else {
            // Match read_base_file for an unborn or non-Git repository. Use
            // the entry type itself, so a symlink is never traversed.
            for entry in fs::read_dir(root.join(&dir))? {
                let entry = entry?;
                visit(
                    entry.file_name().as_encoded_bytes(),
                    entry.file_type()?.is_dir(),
                    None,
                )?;
            }
        }
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    use tempfile::TempDir;
    use vepo_core::BaseRef;

    struct Fixture {
        dir: TempDir,
        store: VepoStore,
        base: Delta,
    }

    impl Fixture {
        fn new() -> Self {
            let dir = tempfile::tempdir().unwrap();
            let path = dir.path();
            let git = |args: &[&str]| {
                let out = Command::new("git")
                    .current_dir(path)
                    .args(args)
                    .env_clear()
                    .env("PATH", std::env::var_os("PATH").unwrap())
                    .env("HOME", path)
                    .env("GIT_CONFIG_NOSYSTEM", "1")
                    .env("GIT_AUTHOR_NAME", "Fixture")
                    .env("GIT_AUTHOR_EMAIL", "fixture@example.invalid")
                    .env("GIT_COMMITTER_NAME", "Fixture")
                    .env("GIT_COMMITTER_EMAIL", "fixture@example.invalid")
                    .output()
                    .unwrap();
                assert!(out.status.success(), "{out:?}");
                String::from_utf8(out.stdout).unwrap().trim().to_owned()
            };
            git(&["init", "-q"]);
            fs::create_dir_all(path.join("tree/sub")).unwrap();
            fs::write(path.join("tree/sub/a"), "a").unwrap();
            fs::write(path.join("tree/b"), "b").unwrap();
            fs::write(path.join("file"), "base").unwrap();
            #[cfg(unix)]
            std::os::unix::fs::symlink("tree", path.join("link")).unwrap();
            git(&["add", "."]);
            git(&["commit", "-qm", "base"]);
            let oid = git(&["rev-parse", "HEAD"]);
            let store = VepoStore::init(path).unwrap();
            let base = store
                .create_delta(
                    Some("work"),
                    vec![],
                    BaseRef {
                        repo_root: path.display().to_string(),
                        git_oid: oid,
                    },
                    vec![],
                    Provenance::new("test", "base"),
                )
                .unwrap();
            Self { dir, store, base }
        }

        fn edit(
            &self,
            parent: &Delta,
            target: Option<&str>,
            edits: &[(&str, bool)],
        ) -> Result<Delta, DirectError> {
            VirtualView::edit_files(
                &self.store,
                self.dir.path(),
                parent,
                target,
                edits.iter().map(|&(path, write)| FileEdit {
                    path,
                    bytes: write.then_some(path.as_bytes()),
                    executable: None,
                }),
                Provenance::new("test", "edit"),
            )
        }

        fn unchanged(&self) {
            assert_eq!(self.store.resolve("work").unwrap().id, self.base.id);
            assert_eq!(self.store.list_op_log(20, Some("work")).unwrap().len(), 1);
        }
    }

    #[test]
    fn namespace_edits_check_the_entire_result_and_only_the_pinned_base() {
        let f = Fixture::new();
        fs::remove_file(f.dir.path().join("file")).unwrap();
        for names in [
            vec![("a", true), ("a-", true), ("a/b", true)],
            vec![("a/b", true), ("a", true)],
            vec![("file/sub", true)],
            vec![("tree", true), ("tree/b", false)],
        ] {
            let err = f.edit(&f.base, Some("work"), &names).unwrap_err();
            assert!(err.to_string().contains("path conflict"), "{err}");
            f.unchanged();
        }
        let d = f
            .edit(
                &f.base,
                Some("work"),
                &[
                    ("tree", true),
                    ("tree/b", false),
                    ("tree/sub/a", false),
                    ("file/sub", true),
                    ("file", false),
                    ("a", true),
                    ("ab/b", true),
                ],
            )
            .unwrap();
        assert_eq!(d.id, f.store.resolve("work").unwrap().id);
        assert!(f.edit(&d, Some("work"), &[("a/b", true)]).is_err());
        assert_eq!(d.id, f.store.resolve("work").unwrap().id);
    }

    #[test]
    fn namespace_composition_checks_all_sides_before_any_ref_or_log_update() {
        let f = Fixture::new();
        let a = f.edit(&f.base, None, &[("a", true)]).unwrap();
        let b = f.edit(&f.base, None, &[("a/b", true)]).unwrap();
        let third = f.edit(&f.base, None, &[("a-", true)]).unwrap();
        for inputs in [
            vec![a.clone(), b.clone()],
            vec![b.clone(), a.clone()],
            vec![a.clone(), third, b.clone()],
        ] {
            let err = compose_pinned(f.dir.path(), &f.store, &inputs, &[], Some("work"), "test")
                .unwrap_err();
            assert!(err.to_string().contains("a/b"), "{err}");
            f.unchanged();
        }
        let mut ops = a.ops;
        ops.extend(b.ops);
        let old = f
            .store
            .create_delta(
                Some("old"),
                vec![],
                f.base.base.clone(),
                ops,
                Provenance::new("test", "historical"),
            )
            .unwrap();
        assert!(compose_resolved(f.dir.path(), &f.store, &["old"], Some("copy"), "test").is_err());
        assert!(f.store.get_ref_id("copy").unwrap().is_none());
        assert!(f.edit(&old, Some("old"), &[("other", true)]).is_err());
        let repaired = f.edit(&old, Some("old"), &[("a", false)]).unwrap();
        assert_eq!(f.store.resolve("old").unwrap().id, repaired.id);
        let view = VirtualView::for_delta(f.dir.path(), &old, f.store.cas());
        assert_eq!(view.read_file("a").unwrap().unwrap().0, b"a");
        assert_eq!(view.read_file("a/b").unwrap().unwrap().0, b"a/b");
    }

    #[cfg(unix)]
    #[test]
    fn namespace_replacing_a_deleted_link_with_identical_regular_bytes_is_valid() {
        let f = Fixture::new();
        let deleted = f.edit(&f.base, Some("work"), &[("link", false)]).unwrap();
        let replaced = VirtualView::edit_file(
            &f.store,
            f.dir.path(),
            &deleted,
            Some("work"),
            "link",
            Some(b"tree"),
            None,
            "test",
            "link to regular",
        )
        .unwrap();
        let view = VirtualView::for_delta(f.dir.path(), &replaced, f.store.cas());
        assert_eq!(view.read_file("link").unwrap().unwrap().0, b"tree");
        assert!(view.projected_link("link").unwrap().is_none());
    }

    #[test]
    fn namespace_missing_pinned_repository_is_not_a_disk_base() {
        let f = Fixture::new();
        let candidate = f.edit(&f.base, None, &[("new", true)]).unwrap();
        fs::rename(f.dir.path().join(".git"), f.dir.path().join("away")).unwrap();
        assert!(validate(f.dir.path(), &candidate).is_err());
        f.unchanged();
    }

    #[test]
    fn namespace_import_rename_and_links_obey_the_same_rule() {
        let f = Fixture::new();
        let big = f.dir.path().join("large");
        fs::File::create(&big).unwrap().set_len(1_048_577).unwrap();
        assert!(VirtualView::edit_file_from_path(
            &f.store,
            f.dir.path(),
            &f.base,
            Some("work"),
            "file/sub",
            &big,
            None,
            "test",
            "import"
        )
        .is_err());
        assert!(VirtualView::rename_file(
            &f.store,
            &f.base,
            Some("work"),
            "tree/b",
            "file/sub",
            "test",
            "mv"
        )
        .is_err());
        #[cfg(unix)]
        assert!(f
            .edit(&f.base, Some("work"), &[("link/nested", true)])
            .is_err());
        f.unchanged();
        let renamed = VirtualView::rename_file(
            &f.store,
            &f.base,
            Some("work"),
            "file",
            "file/sub",
            "test",
            "mv",
        )
        .unwrap();
        assert_eq!(renamed.id, f.store.resolve("work").unwrap().id);
    }
}
