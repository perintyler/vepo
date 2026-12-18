use anyhow::{bail, Result};
use std::collections::BTreeMap;
use std::path::Path;
use vepo_core::{BaseRef, Provenance, VepoStore};

/// Rebase a Delta onto `new_oid`, storing and returning the new Delta (without moving refs).
pub fn rebase_delta_onto(
    repo_root: &Path,
    store: &VepoStore,
    target: &str,
    d: &vepo_core::Delta,
    new_oid: &str,
    onto_label: &str,
) -> Result<vepo_core::Delta> {
    let mut by_path: BTreeMap<String, Vec<vepo_core::DeltaOp>> = BTreeMap::new();
    for op in &d.ops {
        by_path.entry(op.path.clone()).or_default().push(op.clone());
    }

    let mut rebased_ops = Vec::new();
    let mut conflicts = d.conflicts.clone();

    use crate::reconcile::source::{open_repo, Base, Leaf};
    use vepo_core::OpKind;
    let repo = open_repo(repo_root)?;
    let old = Base::open(&repo, &d.base.git_oid, store.cas())?;
    let new = Base::open(&repo, new_oid, store.cas())?;
    let upstream = &new_oid[..new_oid.len().min(12)];

    for (path, ops) in by_path {
        let before = old.project(&path, &[])?;
        let desired = old.project(&path, &ops)?;
        let after = new.project(&path, &[])?;
        if after == Leaf::Absent && desired != Leaf::Absent {
            new.check_parents(&path)?;
        }

        // A rename borrows its source from the base. Replaying just one
        // endpoint on a different tree could retarget it or lose the source.
        if let Some(from) = ops.iter().find_map(|op| match &op.op {
            OpKind::RenameFile { from } => Some(from),
            _ => None,
        }) {
            if before != after || old.project(from, &[])? != new.project(from, &[])? {
                bail!("cannot rebase rename {from} -> {path}: an endpoint changed upstream ({upstream})");
            }
            rebased_ops.extend(ops);
            continue;
        }
        if desired == after || desired == before {
            continue;
        }
        if before == after {
            // The original ops still describe this exact base, including
            // PutSymlink and same-byte link -> file replacements.
            rebased_ops.extend(ops);
            continue;
        }

        // Both sides changed. Only regular files can use hunk/symbol replay.
        let (key, reason) = match (&before, &desired, &after) {
            (Leaf::Absent, _, _) => ("rebase:add-add", "file added differently on both sides"),
            (_, Leaf::Absent, _) => (
                "rebase:delete-modify",
                "deleted in delta and modified upstream",
            ),
            (_, _, Leaf::Absent) => (
                "rebase:modify-delete",
                "modified in delta and deleted upstream",
            ),
            (
                Leaf::File(original, base_exec),
                Leaf::File(_, author_exec),
                Leaf::File(bytes, exec),
            ) => {
                match vepo_lift::replay_file(&path, original, bytes, *exec, &ops, store.cas()) {
                    Ok(Some((projected, _))) => {
                        // PutBlob records a mode even for a bytes-only edit. Merge
                        // the executable bit independently of the replayed bytes.
                        let mode = if author_exec == base_exec {
                            *exec
                        } else {
                            *author_exec
                        };
                        rebased_ops.extend(vepo_lift::lift_file_with_mode(
                            &path,
                            Some(bytes),
                            Some(&projected),
                            *exec,
                            mode,
                            store.cas(),
                        )?);
                        continue;
                    }
                    Err(vepo_lift::LiftError::ProjectionFailed(_)) => (),
                    Err(err) => return Err(err.into()),
                    Ok(None) => bail!("unexpected deletion during rebase of {path}"),
                }
                ("rebase:*", "same symbol/hunk modified on both sides")
            }
            _ => (
                "rebase:symlink",
                "incompatible link target or file type changes",
            ),
        };
        let sides = ops
            .into_iter()
            .map(|op| vepo_core::ConflictSide {
                delta_id: d.id.clone(),
                op,
            })
            .collect();
        conflicts.push(vepo_core::Conflict::new(
            path,
            key,
            format!("rebase conflict between delta `{target}` and {upstream}: {reason}"),
            sides,
        ));
    }

    let new_delta = vepo_core::Delta::new(
        vec![d.id.clone()],
        BaseRef {
            repo_root: d.base.repo_root.clone(),
            git_oid: new_oid.to_string(),
        },
        rebased_ops,
        conflicts,
        Provenance::new("vepo-rebase", format!("rebase onto {onto_label}")),
    );
    store.put_delta(&new_delta)?;
    Ok(new_delta)
}

#[test]
fn binary_and_text_edits_preserve_upstream_chmod_in_both_directions() -> Result<()> {
    use crate::reconcile::source::{open_repo, Base, Leaf};

    let tmp = tempfile::tempdir()?;
    let root = tmp.path();
    let git = |args: &[&str]| {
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
    };

    // Exercise PutBlob and the text replay path with the same mode-only changes.
    let binary = (b"before\0line\n", b"after\0line\n");
    let text = (b"before line\n", b"after line\n");
    let files = [
        ("enable.bin", false, binary),
        ("disable.bin", true, binary),
        ("enable.txt", false, text),
        ("disable.txt", true, text),
    ];
    git(&["init", "-q"]);
    for (path, executable, (before, _)) in files {
        std::fs::write(root.join(path), before)?;
        git(&[
            "add",
            if executable {
                "--chmod=+x"
            } else {
                "--chmod=-x"
            },
            path,
        ]);
    }
    git(&["commit", "-qm", "base"]);
    let base = BaseRef {
        repo_root: root.display().to_string(),
        git_oid: git(&["rev-parse", "HEAD"]),
    };
    git(&["update-index", "--chmod=+x", "enable.bin", "enable.txt"]);
    git(&["update-index", "--chmod=-x", "disable.bin", "disable.txt"]);
    git(&["commit", "-qm", "change modes only"]);
    let target = git(&["rev-parse", "HEAD"]);

    let store = VepoStore::init(root)?;
    let mut ops = Vec::new();
    for (path, executable, (before, edited)) in files {
        ops.extend(vepo_lift::lift_file(
            path,
            Some(before),
            Some(edited),
            executable,
            store.cas(),
        )?);
    }
    let author = store.create_root_delta(
        "author",
        base,
        ops,
        Provenance::new("test", "edit bytes"),
        false,
    )?;
    let rebased = rebase_delta_onto(root, &store, "author", &author, &target, "HEAD")?;
    assert!(rebased.conflicts.is_empty());
    assert_eq!(rebased.base.git_oid, target);
    assert_eq!(store.resolve("author")?.id, author.id);
    let repo = open_repo(root)?;
    let upstream = Base::open(&repo, &target, store.cas())?;
    for (path, executable, (before, edited)) in files {
        assert_eq!(
            upstream.project(path, &[])?,
            Leaf::File(before.to_vec(), !executable),
            "{path}"
        );
        let ops: Vec<_> = rebased
            .ops
            .iter()
            .filter(|op| op.path == path)
            .cloned()
            .collect();
        assert_eq!(
            upstream.project(path, &ops)?,
            Leaf::File(edited.to_vec(), !executable),
            "{path}"
        );
    }
    Ok(())
}
