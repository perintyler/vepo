//! A producer can publish one previously absent directory after retirement.
//! Consumers receive normal immutable input entries sharing the producer's bytes.
use super::*;
use anyhow::{bail, ensure, Result};

pub(super) enum Role {
    None,
    Producer {
        destination: String,
        observed: BTreeSet<String>,
        always_keyed_prefixes: Vec<String>,
        ignored_prefixes: Vec<String>,
    },
    Consumer(Vec<String>),
}

impl Role {
    pub(super) fn protects(&self, path: &str) -> bool {
        match self {
            Self::Consumer(roots) => roots
                .iter()
                .any(|root| Path::new(root).starts_with(path) || Path::new(path).starts_with(root)),
            _ => false,
        }
    }

    pub(super) fn is_readonly_artifact(&self, path: &str) -> bool {
        match self {
            Self::Consumer(roots) => roots.iter().any(|root| Path::new(path).starts_with(root)),
            _ => false,
        }
    }

    pub(super) fn observe(&mut self, rel: &str) {
        if let Self::Producer {
            observed,
            always_keyed_prefixes,
            ignored_prefixes,
            ..
        } = self
        {
            if rel.is_empty() {
                return;
            }
            let rel_path = Path::new(rel);
            if always_keyed_prefixes
                .iter()
                .chain(ignored_prefixes.iter())
                .any(|prefix| !prefix.is_empty() && rel_path.starts_with(prefix))
            {
                return;
            }
            observed.insert(rel.to_owned());
        }
    }

    pub(super) fn observe_root_dir(&mut self) {
        if let Self::Producer { observed, .. } = self {
            observed.insert(String::new());
        }
    }
}

#[derive(Clone, Debug)]
pub(crate) struct Artifact {
    #[cfg_attr(not(test), allow(dead_code))]
    pub(crate) observed: BTreeSet<String>,
    path: String,
    digest: String,
    files: Arc<BTreeMap<String, DeltaEntry>>,
    dirs: Arc<BTreeSet<String>>,
}

const MAGIC: &[u8] = b"vepo.artifact.v1\0";
pub(crate) const MAX_ENTRIES: usize = 16_384;
pub(crate) const MAX_PAYLOAD: usize = 128 * 1024 * 1024;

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

#[cfg(test)]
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

    #[cfg(test)]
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

    #[cfg(test)]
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

/// Keep the producer and the consumer on the same bounded representation:
/// every regular file may be loaded once and retained until unmount.
pub(crate) fn validate_compute_artifact(entries: &[crate::compute::ArtifactEntry]) -> Result<()> {
    ensure!(entries.len() <= MAX_ENTRIES, "too many artifact entries");
    let mut remaining = MAX_PAYLOAD as u64;
    for entry in entries {
        validate(&entry.rel_path)?;
        ensure!(
            matches!(entry.kind.as_str(), "dir" | "file"),
            "unsupported artifact entry: {}",
            entry.rel_path
        );
        ensure!(entry.size <= remaining, "artifact exceeds 128 MiB");
        remaining -= entry.size;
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

    pub(crate) fn check_artifact_destination_available(&mut self, path: &str) -> Result<()> {
        validate(path)?;
        self.check_artifact_parents(path)?;
        ensure!(
            self.existing(path)?.is_none()
                && !self
                    .delta_deleted
                    .iter()
                    .any(|p| Path::new(p).starts_with(path)),
            "artifact path collides with an input or deletion: {path}"
        );
        Ok(())
    }

    pub(crate) fn require_artifact_destination(&mut self, path: &str) -> Result<()> {
        self.require_artifact_destination_with(path, Vec::new(), vec!["node_modules/".to_owned()])
    }

    pub(crate) fn require_artifact_destination_with(
        &mut self,
        path: &str,
        always_keyed_prefixes: Vec<String>,
        ignored_prefixes: Vec<String>,
    ) -> Result<()> {
        ensure!(
            matches!(self.artifact, Role::None) && self.upper.is_empty(),
            "artifact setup requires a fresh attempt"
        );
        self.check_artifact_destination_available(path)?;
        self.artifact = Role::Producer {
            destination: path.to_owned(),
            observed: BTreeSet::new(),
            always_keyed_prefixes,
            ignored_prefixes,
        };
        Ok(())
    }

    pub(crate) fn install_artifact(&mut self, artifact: &Artifact) -> Result<()> {
        ensure!(
            matches!(self.artifact, Role::None | Role::Consumer(_)) && self.upper.is_empty(),
            "artifact setup requires a fresh attempt"
        );
        if let Role::Consumer(roots) = &self.artifact {
            ensure!(
                !roots.iter().any(|root| {
                    Path::new(root).starts_with(artifact.path())
                        || Path::new(artifact.path()).starts_with(root)
                }),
                "artifact path collides with mounted artifact: {}",
                artifact.path()
            );
        }
        self.check_artifact_destination_available(artifact.path())?;
        self.delta_files
            .extend(artifact.files.iter().map(|(k, v)| (k.clone(), v.clone())));
        self.delta_dirs.extend(artifact.dirs.iter().cloned());
        match &mut self.artifact {
            Role::None => {
                self.artifact = Role::Consumer(vec![artifact.path.clone()]);
            }
            Role::Consumer(roots) => {
                roots.push(artifact.path.clone());
            }
            Role::Producer { .. } => unreachable!(),
        }
        Ok(())
    }

    /// Install only names, modes and authenticated file lengths. The caller
    /// holds the compute activity guard through unmount and checks the returned
    /// failure flag before accepting a verdict, even if the tool ignored EIO.
    #[cfg(any(target_os = "linux", test))]
    pub(crate) fn install_compute_artifact(
        &mut self,
        cas: &crate::compute::ArtifactCas,
        digest: &str,
    ) -> Result<Arc<std::sync::atomic::AtomicBool>> {
        use crate::compute::store::ensure_no_symlink_ancestors;

        ensure!(
            self.upper.is_empty(),
            "artifact setup requires a fresh attempt"
        );
        let mut roots = match &self.artifact {
            Role::None => Vec::new(),
            Role::Consumer(roots) => roots.clone(),
            Role::Producer { .. } => bail!("cannot mount on an SDK producer"),
        };
        let manifest = cas.read_manifest(digest, false)?;
        let mut dirs = BTreeSet::new();
        let mut files = BTreeMap::new();
        let mut declared = BTreeSet::new();
        for root in manifest.output_roots {
            validate(&root)?;
            ensure!(
                !roots.iter().any(|other| Path::new(other).starts_with(&root)
                    || Path::new(&root).starts_with(other)),
                "overlapping artifact root: {root}"
            );
            // A consumer may see no source under e.g. packages/sdk. Synthesize
            // just the missing ancestors without exposing unrelated source.
            for (offset, _) in root.match_indices('/') {
                let parent = &root[..offset];
                ensure!(
                    !self.delta_deleted.contains(parent),
                    "deleted artifact ancestor"
                );
                match self.existing(parent)? {
                    Some(attr) => ensure!(
                        attr.kind == VfsItemKind::Directory,
                        "non-directory artifact ancestor: {parent}"
                    ),
                    None => {
                        dirs.insert(parent.to_owned());
                    }
                }
            }
            ensure!(
                self.existing(&root)?.is_none()
                    && !self
                        .delta_deleted
                        .iter()
                        .any(|p| Path::new(p).starts_with(&root)),
                "artifact collides with source: {root}"
            );
            declared.insert(root.clone());
            roots.push(root);
        }
        ensure!(!declared.is_empty(), "artifact has no roots");
        let failed = Arc::new(std::sync::atomic::AtomicBool::new(false));
        let base = cas.artifact_dir(digest).join("files");
        ensure!(
            fs::symlink_metadata(&base)?.is_dir(),
            "invalid artifact base"
        );
        validate_compute_artifact(&manifest.entries)?;
        let mut seen = BTreeSet::new();
        for entry in manifest.entries {
            let name = entry.rel_path;
            ensure!(seen.insert(name.clone()), "duplicate artifact path: {name}");
            ensure!(
                declared.contains(&name)
                    || (dirs.contains(Self::parent_rel(&name))
                        && seen.contains(Self::parent_rel(&name))),
                "orphan artifact path: {name}"
            );
            match entry.kind.as_str() {
                "dir" => {
                    dirs.insert(name);
                }
                "file" => {
                    ensure_no_symlink_ancestors(&base, &name)?;
                    let len = usize::try_from(entry.size)?;
                    let file = image::ImageFile::artifact(
                        base.join(&name),
                        Arc::clone(&failed),
                        len,
                        blake3::Hash::from_hex(&entry.blake3)?,
                    );
                    files.insert(
                        name,
                        DeltaEntry::Packed {
                            file: Arc::new(file),
                            executable: entry.executable,
                        },
                    );
                }
                _ => bail!("unsupported artifact entry: {name}"),
            }
        }
        ensure!(declared.is_subset(&seen), "missing artifact root");
        self.delta_dirs.extend(dirs);
        self.delta_files.extend(files);
        self.artifact = Role::Consumer(roots);
        Ok(failed)
    }

    pub(crate) fn seal_artifact(&mut self, path: &str) -> Result<Artifact> {
        ensure!(
            matches!(&self.artifact, Role::Producer { destination, .. } if destination == path),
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
        let Role::Producer { observed, .. } = &self.artifact else {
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
    fn compute_mount_rejects_excess_retained_bytes_and_entries() -> Result<()> {
        let mut entry = crate::compute::ArtifactEntry {
            rel_path: "result".to_owned(),
            kind: "file".to_owned(),
            executable: false,
            blake3: blake3::hash(b"").to_string(),
            size: 0,
            link_target: None,
        };
        let entries = vec![entry.clone(); MAX_ENTRIES + 1];
        assert!(validate_compute_artifact(&entries).is_err());
        entry.size = MAX_PAYLOAD as u64;
        validate_compute_artifact(std::slice::from_ref(&entry))?;
        let mut next = entry.clone();
        next.rel_path = "other".to_owned();
        next.size = 1;
        assert!(validate_compute_artifact(&[entry, next]).is_err());
        Ok(())
    }

    #[test]
    fn compute_mount_reads_on_demand_and_rejects_corruption() -> Result<()> {
        use std::sync::atomic::Ordering;
        let tmp = tempfile::tempdir()?;
        let producer = tmp.path().join("work");
        fs::create_dir_all(producer.join("packages/sdk/dist"))?;
        fs::write(producer.join("packages/sdk/dist/index.js"), b"abc")?;
        fs::write(producer.join("result"), b"ok")?;
        let cas = crate::compute::ArtifactCas::open(tmp.path())?;
        let digest = cas
            .publish_outputs(&producer, &["packages/sdk/dist".into(), "result".into()])?
            .unwrap();
        let mut view = engine(tmp.path());
        let failed = view.install_compute_artifact(&cas, &digest)?;
        assert!(view.install_compute_artifact(&cas, &digest).is_err());
        for path in [
            "sdk",
            "result",
            "packages/sdk/dist",
            "packages/sdk/dist/index.js",
        ] {
            assert!(
                view.check_artifact_destination_available(path).is_err(),
                "{path}"
            );
        }
        view.check_artifact_destination_available("packages/sdk/sibling")?;
        let packages = view.lookup(ROOT_INO, "packages")?.ino;
        let sdk = view.lookup(packages, "sdk")?.ino;
        let dist = view.lookup(sdk, "dist")?.ino;
        let file = view.lookup(dist, "index.js")?;
        assert_eq!(file.size, 3);
        assert_eq!(file.mode, 0o444);
        assert!(view
            .rename(ROOT_INO, "packages", ROOT_INO, "elsewhere")
            .is_err());
        assert!(view.remove(dist, "index.js").is_err());
        assert!(view.write(file.ino, 0, b"bad").is_err());
        view.mkdir(sdk, "sibling", 0o755)?;
        let result = view.lookup(ROOT_INO, "result")?.ino;
        assert_eq!(view.read(result, 1, 1)?, b"k");
        assert!(!failed.load(Ordering::Acquire));
        // No payload read during setup, lookup, or blocked mutations.
        let path = cas
            .artifact_dir(&digest)
            .join("files/packages/sdk/dist/index.js");
        fs::remove_file(&path)?;
        fs::write(path, b"xyz")?;
        assert!(view.read(file.ino, 0, 1).is_err());
        assert!(failed.load(Ordering::Acquire));
        Ok(())
    }

    #[test]
    fn compute_mount_authenticates_file_length_before_stat() -> Result<()> {
        let tmp = tempfile::tempdir()?;
        let producer = tmp.path().join("work");
        fs::create_dir(&producer)?;
        fs::write(producer.join("result"), b"ok")?;
        let cas = crate::compute::ArtifactCas::open(tmp.path())?;
        let digest = cas.publish_outputs(&producer, &["result".into()])?.unwrap();
        let manifest = cas.artifact_dir(&digest).join("manifest.json");
        let mut data = cas.verify_artifact(&digest)?;
        data.entries[0].size = 0;
        fs::write(manifest, serde_json::to_vec(&data)?)?;
        let mut view = engine(tmp.path());
        assert!(view.install_compute_artifact(&cas, &digest).is_err());
        assert!(view.lookup(ROOT_INO, "result").is_err());
        Ok(())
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

    #[test]
    fn multi_artifact_consumer_protects_all_roots_and_ancestors() -> Result<()> {
        let tmp = tempfile::tempdir()?;
        fs::create_dir_all(tmp.path().join("core"))?;
        fs::create_dir_all(tmp.path().join("sdk"))?;

        let mut p1 = engine(tmp.path());
        p1.require_artifact_destination("core/dist")?;
        let core_ino = p1.lookup(ROOT_INO, "core")?.ino;
        let core_dist = p1.mkdir(core_ino, "dist", 0o755)?.ino;
        let core_js = p1.create_file(core_dist, "index.js", 0o644)?.ino;
        p1.write(core_js, 0, b"export const core = 1;")?;
        let core_artifact = p1.seal_artifact("core/dist")?;

        let mut p2 = engine(tmp.path());
        p2.require_artifact_destination("sdk/dist")?;
        let sdk_ino = p2.lookup(ROOT_INO, "sdk")?.ino;
        let sdk_dist = p2.mkdir(sdk_ino, "dist", 0o755)?.ino;
        let sdk_bin = p2.create_file(sdk_dist, "cli.js", 0o755)?.ino;
        p2.write(sdk_bin, 0, b"#!/usr/bin/env node\n")?;
        let sdk_artifact = p2.seal_artifact("sdk/dist")?;

        let mut c = engine(tmp.path());
        c.install_artifact(&core_artifact)?;
        c.install_artifact(&sdk_artifact)?;
        // Duplicate or colliding mount must be rejected.
        assert!(c.install_artifact(&core_artifact).is_err());

        // Both mounted artifacts share bytes and expose readonly modes.
        assert!(Arc::ptr_eq(
            &p1.file_body("core/dist/index.js")?,
            &c.file_body("core/dist/index.js")?
        ));
        assert!(Arc::ptr_eq(
            &p2.file_body("sdk/dist/cli.js")?,
            &c.file_body("sdk/dist/cli.js")?
        ));

        let c_core = c.lookup(ROOT_INO, "core")?.ino;
        let c_core_dist = c.lookup(c_core, "dist")?.ino;
        let c_core_js = c.lookup(c_core_dist, "index.js")?;
        let c_sdk = c.lookup(ROOT_INO, "sdk")?.ino;
        let c_sdk_dist = c.lookup(c_sdk, "dist")?.ino;
        let c_sdk_bin = c.lookup(c_sdk_dist, "cli.js")?;

        assert_eq!(c_core_js.mode, 0o444);
        assert_eq!(c_sdk_bin.mode, 0o555);
        assert_eq!(c.getattr(c_core_dist)?.mode, 0o555);
        assert_eq!(c.getattr(c_sdk_dist)?.mode, 0o555);

        // Cannot write, remove, or create inside either artifact root.
        assert!(c.write(c_core_js.ino, 0, b"x").is_err());
        assert!(c.remove(c_core_dist, "index.js").is_err());
        assert!(c.create_file(c_core_dist, "extra.js", 0o644).is_err());
        assert!(c.write(c_sdk_bin.ino, 0, b"x").is_err());
        assert!(c.remove(c_sdk_dist, "cli.js").is_err());
        assert!(c.create_file(c_sdk_dist, "extra.js", 0o644).is_err());

        // Cannot rename or setattr ancestors of either mounted artifact.
        assert!(c.rename(ROOT_INO, "core", ROOT_INO, "core_old").is_err());
        assert!(c.rename(ROOT_INO, "sdk", ROOT_INO, "sdk_old").is_err());
        assert!(c
            .setattr(
                c_core,
                &SetAttrReq {
                    mode: Some(0o700),
                    ..Default::default()
                }
            )
            .is_err());
        assert!(c
            .setattr(
                c_sdk,
                &SetAttrReq {
                    mode: Some(0o700),
                    ..Default::default()
                }
            )
            .is_err());

        // Sibling writes under ancestors remain allowed.
        c.mkdir(c_core, "dist2", 0o755)?;
        c.mkdir(c_sdk, "dist2", 0o755)?;
        Ok(())
    }

    #[test]
    fn producer_configurable_observation_prefixes() -> Result<()> {
        let tmp = tempfile::tempdir()?;
        fs::create_dir_all(tmp.path().join("packages/core/src"))?;
        fs::write(tmp.path().join("packages/core/src/lib.ts"), b"export {}\n")?;
        fs::create_dir_all(tmp.path().join("shared"))?;
        fs::write(tmp.path().join("shared/tsconfig.json"), b"{}\n")?;
        fs::create_dir_all(tmp.path().join("vendor"))?;
        fs::write(tmp.path().join("vendor/dep.js"), b"// dep\n")?;
        fs::create_dir_all(tmp.path().join("node_modules/pkg"))?;
        fs::write(tmp.path().join("node_modules/pkg/index.js"), b"// nm\n")?;

        let mut p = engine(tmp.path());
        p.require_artifact_destination_with(
            "packages/core/dist",
            vec!["packages/core".into()],
            vec!["node_modules/".into(), "vendor/".into()],
        )?;

        // Trigger directory listing at root and lookups across all prefixes.
        let _ = p.readdir(ROOT_INO, 0, 100)?;
        let packages = p.lookup(ROOT_INO, "packages")?.ino;
        let core = p.lookup(packages, "core")?.ino;
        let core_src = p.lookup(core, "src")?.ino;
        let _ = p.lookup(core_src, "lib.ts")?;
        let shared = p.lookup(ROOT_INO, "shared")?.ino;
        let _ = p.lookup(shared, "tsconfig.json")?;
        let vendor = p.lookup(ROOT_INO, "vendor")?.ino;
        let _ = p.lookup(vendor, "dep.js")?;
        let nm = p.lookup(ROOT_INO, "node_modules")?.ino;
        let nm_pkg = p.lookup(nm, "pkg")?.ino;
        let _ = p.lookup(nm_pkg, "index.js")?;
        // Negative lookup outside always-keyed/ignored prefixes must still be recorded.
        assert!(p.lookup(shared, "missing.json").is_err());

        let dist = p.mkdir(core, "dist", 0o755)?.ino;
        let out = p.create_file(dist, "index.js", 0o644)?.ino;
        p.write(out, 0, b"export {}\n")?;
        let sealed = p.seal_artifact("packages/core/dist")?;

        // Root listing, shared files, and negative lookups are recorded.
        assert!(sealed.observed.contains(""));
        assert!(sealed.observed.contains("shared/tsconfig.json"));
        assert!(sealed.observed.contains("shared/missing.json"));
        // Always-keyed and ignored prefixes are excluded from observed set.
        assert!(!sealed
            .observed
            .iter()
            .any(|path| Path::new(path).starts_with("packages/core")));
        assert!(!sealed
            .observed
            .iter()
            .any(|path| Path::new(path).starts_with("node_modules")));
        assert!(!sealed
            .observed
            .iter()
            .any(|path| Path::new(path).starts_with("vendor")));
        Ok(())
    }
}
