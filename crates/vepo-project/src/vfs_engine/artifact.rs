//! A producer can publish one previously absent directory after retirement.
//! Consumers receive normal immutable input entries sharing the producer's bytes.
use super::*;
use anyhow::{bail, ensure, Result};

pub(super) enum Role {
    None,
    Producer(String),
    Consumer(String),
}

impl Role {
    pub(super) fn protects(&self, path: &str) -> bool {
        matches!(self, Self::Consumer(root) if Path::new(root).starts_with(path) || Path::new(path).starts_with(root))
    }
}

#[derive(Clone, Debug)]
pub(crate) struct Artifact {
    path: String,
    digest: String,
    files: Arc<BTreeMap<String, DeltaEntry>>,
    dirs: Arc<BTreeSet<String>>,
}

impl Artifact {
    pub(crate) fn path(&self) -> &str {
        &self.path
    }
    pub(crate) fn digest(&self) -> &str {
        &self.digest
    }
}

fn validate(path: &str) -> Result<()> {
    ensure!(
        path.len() < 4096
            && validate_rel_path(path)? == path
            && !vepo_core::is_slot_marker_path(path),
        "invalid artifact path"
    );
    for component in path.split('/') {
        ensure!(
            component.len() <= 255
                && !matches!(
                    component.to_ascii_lowercase().as_str(),
                    ".git" | ".vepo" | "node_modules"
                ),
            "unsafe artifact component"
        );
    }
    Ok(())
}

impl VfsEngine {
    fn check_artifact_parents(&mut self, path: &str) -> Result<()> {
        for (offset, _) in path.match_indices('/') {
            let parent = &path[..offset];
            ensure!(
                !self.delta_deleted.contains(parent)
                    && self.attr_for_path(parent)?.kind == VfsItemKind::Directory,
                "artifact parent is not a directory"
            );
        }
        Ok(())
    }

    pub(crate) fn require_artifact_destination(&mut self, path: &str) -> Result<()> {
        validate(path)?;
        ensure!(
            matches!(self.artifact, Role::None) && self.upper.is_empty(),
            "artifact setup requires a fresh attempt"
        );
        self.check_artifact_parents(path)?;
        ensure!(
            self.existing(path)?.is_none()
                && !self
                    .delta_deleted
                    .iter()
                    .any(|p| Path::new(p).starts_with(path)),
            "artifact path collides with source or deletion: {path}"
        );
        self.artifact = Role::Producer(path.to_owned());
        Ok(())
    }

    pub(crate) fn install_artifact(&mut self, artifact: &Artifact) -> Result<()> {
        self.require_artifact_destination(artifact.path())?;
        self.delta_files
            .extend(artifact.files.iter().map(|(k, v)| (k.clone(), v.clone())));
        self.delta_dirs.extend(artifact.dirs.iter().cloned());
        self.artifact = Role::Consumer(artifact.path.clone());
        Ok(())
    }

    pub(crate) fn seal_artifact(&mut self, path: &str) -> Result<Artifact> {
        ensure!(
            matches!(&self.artifact, Role::Producer(root) if root == path),
            "undeclared artifact"
        );
        self.check_artifact_parents(path)?;
        ensure!(
            matches!(self.upper.get(path), Some(UpperEntry::Dir { .. })),
            "artifact directory missing"
        );
        let mut files = BTreeMap::new();
        let mut dirs = BTreeSet::new();
        let mut remaining = 128usize * 1024 * 1024;
        let mut hash = blake3::Hasher::new();
        hash.update(b"vepo.artifact.v1\0");
        // Ordered traversal, parents before children. As with Git, preserve
        // execution bits but omit timestamps and normalize access modes.
        for (name, entry) in &self.upper {
            if !Path::new(name).starts_with(path) {
                continue;
            }
            validate(name)?;
            ensure!(
                files.len() + dirs.len() < 16_384,
                "too many artifact entries"
            );
            ensure!(
                name == path || dirs.contains(Self::parent_rel(name)),
                "orphan artifact entry"
            );
            hash.update(&(name.len() as u64).to_le_bytes());
            hash.update(name.as_bytes());
            match entry {
                UpperEntry::Dir { mode, .. } => {
                    ensure!(mode & !0o777 == 0, "special artifact mode");
                    hash.update(b"d");
                    dirs.insert(name.clone());
                }
                UpperEntry::File { bytes, mode, .. } => {
                    ensure!(mode & !0o777 == 0, "special artifact mode");
                    // Bound retained allocation even after truncate.
                    ensure!(bytes.capacity() <= remaining, "artifact exceeds 128 MiB");
                    remaining -= bytes.capacity();
                    let executable = mode & 0o111 != 0;
                    hash.update(&[b'f', u8::from(executable)]);
                    hash.update(&(bytes.len() as u64).to_le_bytes());
                    hash.update(bytes);
                    files.insert(
                        name.clone(),
                        DeltaEntry::File {
                            bytes: Arc::clone(bytes),
                            executable,
                        },
                    );
                }
                UpperEntry::Symlink { .. } | UpperEntry::Whiteout => {
                    bail!("unsupported artifact entry: {name}")
                }
            }
        }
        ensure!(!files.is_empty(), "empty artifact");
        Ok(Artifact {
            path: path.to_owned(),
            digest: hash.finalize().to_hex().to_string(),
            files: Arc::new(files),
            dirs: Arc::new(dirs),
        })
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn engine(repo: &Path) -> VfsEngine {
        fs::create_dir_all(repo.join("sdk")).unwrap();
        let cas = vepo_core::CasStore::open(repo.join(".vepo/objects")).unwrap();
        let view = VirtualView::new(repo, &[], &cas);
        VfsEngine::new(repo, "test", "v", &view, None, false, vec![]).unwrap()
    }

    #[test]
    fn virtual_source_artifact_shared_readonly_inputs() {
        let tmp = tempfile::tempdir().unwrap();
        let mut p = engine(tmp.path());
        p.require_artifact_destination("sdk/dist").unwrap();
        let sdk = p.lookup(ROOT_INO, "sdk").unwrap().ino;
        let dir = p.mkdir(sdk, "dist", 0o755).unwrap().ino;
        let file = p.create_file(dir, "x.map", 0o755).unwrap().ino;
        p.write(file, 0, b"abc").unwrap();
        p.create_file(dir, "types.d.ts", 0o644).unwrap();
        let a = p.seal_artifact("sdk/dist").unwrap();
        let mut c = engine(tmp.path());
        c.install_artifact(&a).unwrap();
        assert!(Arc::ptr_eq(
            &p.file_body("sdk/dist/x.map").unwrap(),
            &c.file_body("sdk/dist/x.map").unwrap()
        ));
        p.write(file, 0, b"xyz").unwrap();
        assert_ne!(p.seal_artifact("sdk/dist").unwrap().digest(), a.digest());
        let sdk = c.lookup(ROOT_INO, "sdk").unwrap().ino;
        let dir = c.lookup(sdk, "dist").unwrap().ino;
        let file = c.lookup(dir, "x.map").unwrap();
        assert_eq!(file.mode, 0o555);
        assert_eq!(c.getattr(dir).unwrap().mode, 0o555);
        assert_eq!(c.lookup(dir, "types.d.ts").unwrap().mode, 0o444);
        assert_ne!(c.getattr(sdk).unwrap().mode & 0o200, 0);
        assert!(c.write(file.ino, 0, b"xyz").is_err());
        assert!(c.remove(dir, "x.map").is_err());
        assert!(c.create_file(dir, "new", 0o644).is_err());
        assert!(c.rename(ROOT_INO, "sdk", ROOT_INO, "old").is_err());
        assert!(c
            .setattr(
                sdk,
                &SetAttrReq {
                    mode: Some(0o700),
                    ..Default::default()
                }
            )
            .is_err());
        assert_eq!(c.read(file.ino, 0, 3).unwrap(), b"abc");
        assert!(c.changed_paths().is_empty());
        c.mkdir(sdk, "dist2", 0o755).unwrap();
        fs::create_dir(tmp.path().join("sdk/dist")).unwrap();
        assert!(engine(tmp.path()).install_artifact(&a).is_err());
    }

    #[test]
    fn virtual_source_artifact_rejects_invalid_trees() {
        let tmp = tempfile::tempdir().unwrap();
        let mut p = engine(tmp.path());
        for bad in [
            "sdk",
            "",
            "sdk/../out",
            "/out",
            "sdk//out",
            ".git",
            ".vepo/out",
            "sdk/node_modules/lib",
            "missing/out",
        ] {
            assert!(p.require_artifact_destination(bad).is_err(), "{bad}");
        }
        p.require_artifact_destination("out").unwrap();
        assert!(p.seal_artifact("out").is_err());
        let dir = p.mkdir(ROOT_INO, "out", 0o755).unwrap().ino;
        assert!(p.seal_artifact("out").is_err());
        p.create_file(dir, "ok", 0o644).unwrap();
        p.symlink(dir, "link", "../../escape").unwrap();
        assert!(p.seal_artifact("out").is_err());
        p.upper.insert("out/link".into(), UpperEntry::Whiteout);
        assert!(p.seal_artifact("out").is_err());
    }
}
