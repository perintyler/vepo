//! A producer can publish one previously absent directory after retirement.
//! Consumers receive normal immutable input entries sharing the producer's bytes.
use super::*;
use anyhow::{bail, ensure, Result};

pub(super) enum Role {
    None,
    Producer(String, BTreeSet<String>),
    Consumer(String),
}

impl Role {
    pub(super) fn protects(&self, path: &str) -> bool {
        matches!(self, Self::Consumer(root) if Path::new(root).starts_with(path) || Path::new(path).starts_with(root))
    }
}

#[derive(Clone, Debug)]
pub(crate) struct Artifact {
    pub(crate) observed: BTreeSet<String>,
    path: String,
    digest: String,
    files: Arc<BTreeMap<String, DeltaEntry>>,
    dirs: Arc<BTreeSet<String>>,
}

const MAGIC: &[u8] = b"vepo.artifact.v1\0";
const MAX_ENTRIES: usize = 16_384;
const MAX_PAYLOAD: usize = 128 * 1024 * 1024;

// The cache format is the exact byte stream hashed during sealing, followed
// by the raw digest. The first directory names the root of the entire tree.
fn emit_entry(name: &str, file: Option<(&[u8], bool)>, mut emit: impl FnMut(&[u8])) {
    emit(&(name.len() as u64).to_le_bytes());
    emit(name.as_bytes());
    if let Some((bytes, executable)) = file {
        emit(&[b'f', u8::from(executable)]);
        emit(&(bytes.len() as u64).to_le_bytes());
        emit(bytes);
    } else {
        emit(b"d");
    }
}

fn read_field<'a>(input: &mut &'a [u8], limit: usize) -> Result<&'a [u8]> {
    let mut buf = [0; 8];
    input.read_exact(&mut buf)?;
    let len = usize::try_from(u64::from_le_bytes(buf))?;
    ensure!(
        len <= limit && len <= input.len(),
        "invalid artifact field length"
    );
    let (field, rest) = input.split_at(len);
    *input = rest;
    Ok(field)
}

impl Artifact {
    pub(crate) fn path(&self) -> &str {
        &self.path
    }
    pub(crate) fn digest(&self) -> &str {
        &self.digest
    }

    pub(crate) fn encode(&self) -> Result<Vec<u8>> {
        let mut names: Vec<_> = self.dirs.iter().chain(self.files.keys()).collect();
        names.sort_unstable();
        let mut out = MAGIC.to_vec();
        for name in names {
            let file = match self.files.get(name) {
                None => None,
                Some(DeltaEntry::File { bytes, executable }) => {
                    Some((bytes.as_slice(), *executable))
                }
                _ => bail!("unsupported sealed entry"),
            };
            emit_entry(name, file, |part| out.extend_from_slice(part));
        }
        out.extend_from_slice(blake3::Hash::from_hex(&self.digest)?.as_bytes());
        Ok(out)
    }

    pub(crate) fn decode(bytes: &[u8]) -> Result<Self> {
        ensure!(bytes.len() >= MAGIC.len() + 32, "truncated artifact");
        let (body, expected) = bytes.split_at(bytes.len() - 32);
        let digest = blake3::hash(body);
        ensure!(digest.as_bytes() == expected, "artifact digest mismatch");
        ensure!(body.starts_with(MAGIC), "unknown artifact format");
        let mut input = &body[MAGIC.len()..];
        let mut files = BTreeMap::new();
        let mut dirs = BTreeSet::new();
        let mut remaining = MAX_PAYLOAD;
        let mut previous = "";
        while !input.is_empty() {
            ensure!(
                files.len() + dirs.len() < MAX_ENTRIES,
                "too many artifact entries"
            );
            let name = std::str::from_utf8(read_field(&mut input, 4095)?)?;
            validate(name)?;
            ensure!(name > previous, "unordered or duplicate artifact entry");
            let mut tag = [0];
            input.read_exact(&mut tag)?;
            if previous.is_empty() {
                ensure!(tag[0] == b'd', "artifact directory missing");
            } else {
                ensure!(
                    dirs.contains(VfsEngine::parent_rel(name)),
                    "orphan artifact entry"
                );
            }
            previous = name;
            match tag {
                [b'd'] => {
                    dirs.insert(name.to_owned());
                }
                [b'f'] => {
                    let mut flag = [0];
                    input.read_exact(&mut flag)?;
                    ensure!(flag[0] <= 1, "invalid executable bit");
                    let data = read_field(&mut input, remaining)?;
                    remaining -= data.len();
                    files.insert(
                        name.to_owned(),
                        DeltaEntry::File {
                            bytes: Arc::new(data.to_vec()),
                            executable: flag[0] == 1,
                        },
                    );
                }
                _ => bail!("unsupported artifact entry"),
            }
        }
        ensure!(!files.is_empty(), "empty artifact");
        Ok(Self {
            observed: BTreeSet::new(),
            path: dirs.first().unwrap().clone(),
            digest: digest.to_hex().to_string(),
            files: Arc::new(files),
            dirs: Arc::new(dirs),
        })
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
        self.artifact = Role::Producer(path.to_owned(), BTreeSet::new());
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
            matches!(&self.artifact, Role::Producer(root, _) if root == path),
            "undeclared artifact"
        );
        self.check_artifact_parents(path)?;
        ensure!(
            matches!(self.upper.get(path), Some(UpperEntry::Dir { .. })),
            "artifact directory missing"
        );
        let mut files = BTreeMap::new();
        let mut dirs = BTreeSet::new();
        let mut remaining = MAX_PAYLOAD;
        let mut hash = blake3::Hasher::new();
        hash.update(MAGIC);
        // Ordered traversal, parents before children. As with Git, preserve
        // execution bits but omit timestamps and normalize access modes.
        for (name, entry) in &self.upper {
            if !Path::new(name).starts_with(path) {
                continue;
            }
            validate(name)?;
            ensure!(
                files.len() + dirs.len() < MAX_ENTRIES,
                "too many artifact entries"
            );
            ensure!(
                name == path || dirs.contains(Self::parent_rel(name)),
                "orphan artifact entry"
            );
            match entry {
                UpperEntry::Dir { mode, .. } => {
                    ensure!(mode & !0o777 == 0, "special artifact mode");
                    emit_entry(name, None, |part| {
                        hash.update(part);
                    });
                    dirs.insert(name.clone());
                }
                UpperEntry::File { bytes, mode, .. } => {
                    ensure!(mode & !0o777 == 0, "special artifact mode");
                    // Bound retained allocation even after truncate.
                    ensure!(bytes.capacity() <= remaining, "artifact exceeds 128 MiB");
                    remaining -= bytes.capacity();
                    let executable = mode & 0o111 != 0;
                    emit_entry(name, Some((bytes, executable)), |part| {
                        hash.update(part);
                    });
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
        let Role::Producer(_, observed) = &self.artifact else {
            unreachable!()
        };
        Ok(Artifact {
            observed: observed.clone(),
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
    fn artifact_cache_roundtrip() -> Result<()> {
        let tmp = tempfile::tempdir()?;
        let mut producer = engine(tmp.path());
        producer.require_artifact_destination("out")?;
        let dir = producer.mkdir(ROOT_INO, "out", 0o755)?.ino;
        producer.mkdir(dir, "empty", 0o755)?;
        let f = producer.create_file(dir, "bin", 0o755)?.ino;
        producer.write(f, 0, b"\0data")?;
        let original = producer.seal_artifact("out")?;
        let mut bytes = original.encode()?;
        let decoded = Artifact::decode(&bytes)?;
        assert_eq!(decoded.digest(), original.digest());
        assert_eq!(decoded.encode()?, bytes);
        let mut consumer = engine(tmp.path());
        consumer.install_artifact(&decoded)?;
        let dir = consumer.lookup(ROOT_INO, "out")?.ino;
        consumer.lookup(dir, "empty")?;
        let bin = consumer.lookup(dir, "bin")?;
        assert_eq!(bin.mode, 0o555);
        assert_eq!(consumer.read(bin.ino, 0, 5)?, b"\0data");
        for end in 0..bytes.len() {
            assert!(Artifact::decode(&bytes[..end]).is_err());
        }
        bytes[MAGIC.len()] ^= 1;
        assert!(Artifact::decode(&bytes).is_err());
        Ok(())
    }

    #[test]
    fn artifact_cache_rejects_well_hashed_invalid_entries() {
        for bad in [
            "out",
            "outside/file",
            "out/missing/file",
            "out/../file",
            "out/.git",
            "out/node_modules",
        ] {
            let mut bytes = MAGIC.to_vec();
            emit_entry("out", None, |part| bytes.extend_from_slice(part));
            emit_entry(bad, Some((b"x", false)), |part| {
                bytes.extend_from_slice(part)
            });
            let digest = blake3::hash(&bytes);
            bytes.extend_from_slice(digest.as_bytes());
            assert!(Artifact::decode(&bytes).is_err(), "{bad}");
        }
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
