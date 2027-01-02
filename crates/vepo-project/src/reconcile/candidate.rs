//! Prospective commits use raw Git semantics. Verify the host independently
//! of its index stat cache, and match the proposed objects to the pinned Delta.
use super::{
    native::working,
    source::{open_tree, Base, Leaf},
    Entry,
};
use crate::reconcile::source::LeafEntry as _;
use crate::ProjectError;
use std::{
    collections::{BTreeMap, BTreeSet},
    fs,
    path::Path,
};
use vepo_core::{Delta, DeltaOp, VepoStore};
use vepo_direct::source::{selected_leaf_ids, LeafId};

type Result<T> = std::result::Result<T, ProjectError>;
pub type Manifest = BTreeMap<String, Entry>;

fn refuse(s: impl Into<String>) -> ProjectError {
    ProjectError::Backend(s.into())
}

fn git(root: &Path, args: &[&str]) -> Result<String> {
    let out = crate::slot_head::git_command()
        .env("GIT_NO_REPLACE_OBJECTS", "1")
        .current_dir(root)
        .args(args)
        .output()?;
    if !out.status.success() {
        return Err(refuse(format!(
            "Git {} failed: {}",
            args[0],
            String::from_utf8_lossy(&out.stderr)
        )));
    }
    String::from_utf8(out.stdout).map_err(|_| refuse("non-UTF-8 tree is unsupported"))
}

pub struct Candidate {
    pub tree: String,
    pub files: Manifest,
    pub root: tempfile::TempDir,
}

impl Candidate {
    pub fn prepare(root: &Path, store: &VepoStore, delta: &Delta, commit: &str) -> Result<Self> {
        let dir = tempfile::Builder::new().prefix("vepo-strict-").tempdir()?;
        let (tree, files) = derive(root, store, delta, commit, Some(dir.path()))?;
        Ok(Self {
            tree,
            files,
            root: dir,
        })
    }

    pub fn recheck(
        &self,
        root: &Path,
        store: &VepoStore,
        delta: &Delta,
        commit: &str,
    ) -> Result<()> {
        let (tree, files) = derive(root, store, delta, commit, None)?;
        if tree != self.tree || files != self.files {
            return Err(refuse("prospective tree changed"));
        }
        Ok(())
    }
}

fn derive(
    root: &Path,
    store: &VepoStore,
    delta: &Delta,
    commit: &str,
    install: Option<&Path>,
) -> Result<(String, Manifest)> {
    let oid = &delta.base.git_oid;
    let mut repo =
        gix::open_opts(root, gix::open::Options::isolated()).map_err(|e| refuse(e.to_string()))?;
    repo.objects.ignore_replacements = true;
    let base = Base::open(&repo, oid, store.cas())?;
    let old = open_tree(&repo, oid)?;
    let proposed = open_tree(&repo, commit)?;
    if git(root, &["write-tree"])?.trim() != old.id().to_string() {
        return Err(refuse("host index differs from base"));
    }
    // Build both inventories afresh on each side of the check. Repeated
    // path lookups would decode and hash a wide directory once per sibling.
    #[derive(Default)]
    struct Inputs {
        old: Option<LeafId>,
        proposed: Option<LeafId>,
        ops: Vec<DeltaOp>,
    }
    let tree = proposed.id().to_string();
    let mut paths = BTreeMap::<String, Inputs>::new();
    for (is_base, revision) in [(true, old), (false, proposed)] {
        for (path, id) in selected_leaf_ids(revision, |_| true)? {
            if !super::valid_path(&path)
                || path
                    .split('/')
                    .any(|s| s.eq_ignore_ascii_case(".gitattributes"))
            {
                return Err(refuse(format!("unsupported strict path {path:?}")));
            }
            let input = paths.entry(path).or_default();
            if is_base {
                input.old = Some(id);
            } else {
                input.proposed = Some(id);
            }
        }
    }
    for op in &delta.ops {
        if !super::valid_path(&op.path) {
            return Err(refuse(format!("invalid source path {:?}", op.path)));
        }
        paths
            .entry(op.path.clone())
            .or_default()
            .ops
            .push(op.clone());
    }
    let mut files = Manifest::new();
    for (name, Inputs { old, proposed, ops }) in paths {
        let read = |id: Option<LeafId>| -> Result<Leaf> {
            Ok(match id {
                Some(id) => id.read(&repo, &name)?,
                None => Leaf::Absent,
            })
        };
        let before = read(old)?;
        if working(root, &name)? != before.entry() {
            return Err(refuse(format!(
                "host content differs from pinned base at {name:?}"
            )));
        }
        // Equal typed IDs need only one authenticated blob read. Still
        // replay every edited path, including edits that restore the base.
        let actual = if old == proposed {
            before
        } else {
            read(proposed)?
        };
        let matches = if ops.is_empty() {
            old == proposed
        } else {
            actual == base.project(&name, &ops)?
        };
        if !matches {
            return Err(refuse(format!(
                "Git candidate differs from Delta at {name:?}"
            )));
        }
        match &actual {
            Leaf::Absent => continue,
            Leaf::Link(bytes) => {
                let value = std::str::from_utf8(bytes).map_err(|_| refuse("non-UTF-8 link"))?;
                if value.starts_with('/') || value.split('/').any(|p| p == "..") {
                    return Err(refuse(format!("external link unsupported at {name:?}")));
                }
            }
            _ => (),
        }
        if let Some(dir) = install {
            let path = crate::mac_skeleton::private::destination(dir, &name)?;
            super::native::create(&actual, &path, false)?;
        }
        files.insert(name, actual.entry());
    }
    Ok((tree, files))
}

/// Run inside the final execution namespace, without trusting any index.
/// Include unexpected directories as well as leaves, even when ignored.
pub fn check_installed(root: &Path, files: &Manifest) -> Result<()> {
    let mut dirs = BTreeSet::new();
    for name in files.keys() {
        for part in Path::new(name).ancestors().skip(1) {
            dirs.insert(part);
        }
        if working(root, name)? != files[name] {
            return Err(refuse(format!("incorrect installed content: {name}")));
        }
    }
    let mut pending = vec![root.to_owned()];
    let mut count = 0;
    while let Some(dir) = pending.pop() {
        for entry in fs::read_dir(dir)? {
            let entry = entry?;
            let path = entry.path();
            let rel = path
                .strip_prefix(root)
                .map_err(|_| refuse("invalid source root"))?;
            if entry.file_type()?.is_dir() && dirs.contains(rel) {
                pending.push(path);
            } else if rel.to_str().is_some_and(|p| files.contains_key(p)) {
                count += 1;
            } else {
                return Err(refuse(format!("unexpected installed entry {rel:?}")));
            }
        }
    }
    if count != files.len() {
        return Err(refuse("incomplete installed tree or aliased paths"));
    }
    Ok(())
}
