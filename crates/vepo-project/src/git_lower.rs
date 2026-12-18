//! A lease-local Merkle tree. Resolve a directory once per tree OID, even
//! when it occurs at multiple paths. Never stat the host to decide membership.
use crate::vfs_engine::{VfsError, VfsItemKind};
use gix::ObjectId;
use std::collections::HashMap;
use std::fs;
use std::path::Path;
use vepo_direct::source;

#[derive(Clone, Copy)]
struct Entry {
    id: ObjectId,
    kind: VfsItemKind,
    mode: u32,
}

pub(crate) struct GitLower {
    repo: gix::Repository,
    root: ObjectId,
    trees: HashMap<ObjectId, HashMap<String, Entry>>,
    sizes: HashMap<ObjectId, u64>,
    git_dir: Option<tempfile::TempDir>,
    index_ready: bool,
}

fn io(e: impl std::fmt::Display) -> VfsError {
    VfsError::Io(std::io::Error::other(e.to_string()))
}

impl GitLower {
    pub fn open(path: &Path, base: &str) -> Result<Self, VfsError> {
        let repo = gix::open_opts(path, gix::open::Options::isolated()).map_err(io)?;
        let root = source::open_tree(&repo, base).map_err(io)?.id;
        Ok(Self {
            repo,
            root,
            trees: HashMap::new(),
            sizes: HashMap::new(),
            git_dir: None,
            index_ready: false,
        })
    }

    // Stock Git discovers this private directory by reading the virtual
    // .git file. Finish its index before returning any bytes to that reader.
    // The engine lock serializes first readers. A failed build is retried.
    pub fn ensure_index(&mut self) -> Result<(), VfsError> {
        if self.index_ready {
            return Ok(());
        }
        let git_dir = self.git_dir.as_ref().ok_or(VfsError::NotFound)?;
        let out = crate::slot_head::git_command()
            .current_dir(git_dir.path())
            .arg("--git-dir")
            .arg(git_dir.path())
            .args(["read-tree", "HEAD"])
            .output()?;
        if !out.status.success() {
            return Err(io(String::from_utf8_lossy(&out.stderr)));
        }
        self.index_ready = true;
        Ok(())
    }

    pub fn attach_gitfile(&mut self, path: &Path, base: &str) -> Result<Vec<u8>, VfsError> {
        // Give stock Git a private, detached HEAD and index. Share only the
        // object database via alternates. Don't inherit staged host changes.
        let git_dir = tempfile::Builder::new()
            .prefix("vepo-git-")
            .tempdir_in(path.join(".vepo"))?;
        init_detached_git(
            git_dir.path(),
            &self.repo.common_dir().join("objects"),
            base,
        )?;
        let data = format!("gitdir: {}\n", git_dir.path().display()).into_bytes();
        self.git_dir = Some(git_dir);
        Ok(data)
    }

    fn tree(&mut self, id: ObjectId) -> Result<&HashMap<String, Entry>, VfsError> {
        if let std::collections::hash_map::Entry::Vacant(slot) = self.trees.entry(id) {
            let tree = source::tree(&self.repo, id).map_err(io)?;
            let mut children = HashMap::new();
            for entry in tree.iter() {
                let entry = entry.map_err(io)?;
                let name = std::str::from_utf8(entry.filename()).map_err(io)?;
                let mode = entry.mode();
                let (kind, mode) = if mode.is_tree() || mode.is_commit() {
                    (VfsItemKind::Directory, 0o755)
                } else if mode.is_link() {
                    (VfsItemKind::Symlink, 0o777)
                } else {
                    (
                        VfsItemKind::File,
                        if mode.is_executable() { 0o755 } else { 0o644 },
                    )
                };
                // An uninitialized gitlink appears as an empty directory.
                let id = if entry.mode().is_commit() {
                    ObjectId::empty_tree(self.repo.object_hash())
                } else {
                    entry.oid().to_owned()
                };
                children.insert(name.to_owned(), Entry { id, kind, mode });
            }
            slot.insert(children);
        }
        Ok(&self.trees[&id])
    }

    fn entry(&mut self, rel: &str) -> Result<Entry, VfsError> {
        let mut node = Entry {
            id: self.root,
            kind: VfsItemKind::Directory,
            mode: 0o755,
        };
        for component in rel.split('/').filter(|s| !s.is_empty()) {
            if node.kind != VfsItemKind::Directory {
                return Err(VfsError::NotFound);
            }
            node = *self
                .tree(node.id)?
                .get(component)
                .ok_or(VfsError::NotFound)?;
        }
        Ok(node)
    }

    pub fn children(&mut self, rel: &str) -> Result<Vec<String>, VfsError> {
        match self.entry(rel) {
            Ok(node) if node.kind == VfsItemKind::Directory => {
                Ok(self.tree(node.id)?.keys().cloned().collect())
            }
            Ok(_) | Err(VfsError::NotFound) => Ok(Vec::new()),
            Err(e) => Err(e),
        }
    }

    pub fn stat(&mut self, rel: &str) -> Result<(VfsItemKind, u32, u64), VfsError> {
        let node = self.entry(rel)?;
        let size = if node.kind == VfsItemKind::Directory {
            0
        } else if let Some(size) = self.sizes.get(&node.id) {
            *size
        } else {
            let size = self.repo.find_header(node.id).map_err(io)?.size();
            self.sizes.insert(node.id, size);
            size
        };
        Ok((node.kind, node.mode, size))
    }

    pub fn blob(&mut self, rel: &str) -> Result<Vec<u8>, VfsError> {
        let id = self.entry(rel)?.id;
        Ok(source::object(&self.repo, id)
            .map_err(io)?
            .try_into_blob()
            .map_err(|_| io("expected Git blob"))?
            .take_data())
    }
}

/// Stock Git sees a private detached HEAD. Only Git objects come from the host.
pub(crate) fn init_detached_git(dir: &Path, objects: &Path, base: &str) -> std::io::Result<()> {
    fs::create_dir_all(dir.join("objects/info"))?;
    fs::create_dir(dir.join("refs"))?;
    fs::create_dir(dir.join("info"))?;
    let mut exclude = String::new();
    for m in vepo_core::SLOT_MARKER_FILES {
        exclude.push('/');
        exclude.push_str(m);
        exclude.push('\n');
    }
    exclude.push_str("/.fseventsd/\n/.Spotlight-V100/\n/.Trashes/\n");
    fs::write(dir.join("info/exclude"), exclude)?;
    fs::write(dir.join("HEAD"), format!("{base}\n"))?;
    fs::write(
        dir.join("objects/info/alternates"),
        format!("{}\n", objects.canonicalize()?.display()),
    )?;
    Ok(())
}
