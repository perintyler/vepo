//! Prospective commits use raw Git semantics. Verify the host independently
//! of its index stat cache, and match the proposed objects to the pinned Delta.
use super::{
    native::working,
    source::{open_tree, read_leaf, Base, Leaf},
    Entry,
};
use crate::reconcile::source::LeafEntry as _;
use crate::ProjectError;
use std::{
    collections::{BTreeMap, BTreeSet},
    fs,
    path::Path,
};
use vepo_core::{Delta, VepoStore};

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
    let mut paths = BTreeMap::<String, Vec<_>>::new();
    for rev in [oid.as_str(), commit] {
        for rel in git(root, &["ls-tree", "-r", "-z", "--name-only", rev])?.split_terminator('\0') {
            if !super::valid_path(rel)
                || rel
                    .split('/')
                    .any(|s| s.eq_ignore_ascii_case(".gitattributes"))
            {
                return Err(refuse(format!("unsupported strict path {rel:?}")));
            }
            paths.entry(rel.into()).or_default();
        }
    }
    for op in &delta.ops {
        paths.entry(op.path.clone()).or_default().push(op.clone());
    }
    let mut files = Manifest::new();
    for (name, ops) in paths {
        let before = read_leaf(&old, &name)?;
        if working(root, &name)? != before.entry() {
            return Err(refuse(format!(
                "host content differs from pinned base at {name:?}"
            )));
        }
        let actual = read_leaf(&proposed, &name)?;
        if actual != base.project(&name, &ops)? {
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
    Ok((proposed.id().to_string(), files))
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
