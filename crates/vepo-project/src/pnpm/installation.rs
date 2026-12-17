//! Only a private, frozen pnpm install may seed the virtual filesystem.
//! The record names the bytes and placement of every package, link and bin.
use super::inputs::{workspace_dirs, Files};
use crate::vfs_engine::DeltaEntry;
use anyhow::{bail, ensure, Context, Result};
use serde::{Deserialize, Serialize};
use std::{
    collections::BTreeMap,
    fs,
    os::unix::fs::PermissionsExt,
    path::{Path, PathBuf},
    sync::Arc,
};
use walkdir::WalkDir;

#[derive(Serialize, Deserialize)]
struct Record {
    format: u32,
    input_times: BTreeMap<String, std::time::Duration>,
    filter: Vec<String>,
    inputs: BTreeMap<String, String>,
    platform: String,
    tools: [String; 2],
    versions: [String; 2],
    packages: String,
}

fn fingerprint(files: &Files) -> BTreeMap<String, String> {
    files
        .iter()
        .map(|(k, v)| (k.clone(), blake3::hash(v).to_string()))
        .collect()
}

fn platform() -> String {
    format!(
        "{}-{}-{}",
        std::env::consts::OS,
        std::env::consts::ARCH,
        if cfg!(target_env = "musl") {
            "musl"
        } else {
            "system"
        }
    )
}

pub(super) struct Tools {
    pub node: PathBuf,
    pub pnpm: PathBuf,
}

impl Tools {
    pub fn locate() -> Result<Self> {
        let env = std::env::var_os("VEPO_PNPM_TOOLS").context(
            "set VEPO_PNPM_TOOLS to a trusted directory containing standalone node and pnpm binaries",
        )?;
        let root = PathBuf::from(env);
        ensure!(
            root.is_absolute(),
            "VEPO_PNPM_TOOLS must be an absolute path"
        );
        Ok(Self {
            node: root.join("node").canonicalize()?,
            pnpm: root.join("pnpm").canonicalize()?,
        })
    }
    fn hashes(&self) -> Result<[String; 2]> {
        let hash = |p: &Path| -> Result<String> {
            let mut hasher = blake3::Hasher::new();
            std::io::copy(&mut fs::File::open(p)?, &mut hasher)?;
            Ok(hasher.finalize().to_string())
        };
        Ok([hash(&self.node)?, hash(&self.pnpm)?])
    }
}

pub(super) type Layer = BTreeMap<String, DeltaEntry>;

/// Build the in-memory layer from the very bytes we hash. Never reopen a
/// verified path to supply later reads, even if the cache is concurrently lost.
fn snapshot(work: &Path, files: &Files) -> Result<(Layer, String)> {
    let root = work.canonicalize()?;
    let mut layer = Layer::new();
    for dir in workspace_dirs(files) {
        let modules = root.join(dir).join("node_modules");
        if !modules.try_exists()? {
            continue;
        }
        ensure!(
            modules.canonicalize()? == modules,
            "linked module root {}",
            dir.display()
        );
        for e in WalkDir::new(&modules)
            .follow_links(false)
            .follow_root_links(false)
        {
            let e = e?;
            if e.file_type().is_dir() {
                continue;
            }
            let path = e.path();
            let rel = path
                .strip_prefix(&root)?
                .to_str()
                .context("non-UTF8 package name")?;
            let entry = if e.file_type().is_symlink() {
                let target = fs::read_link(path)?;
                ensure!(target.is_relative(), "absolute package link {rel}");
                let resolved = path
                    .canonicalize()
                    .with_context(|| format!("dangling package link {rel}"))?;
                let destination = resolved
                    .strip_prefix(&root)
                    .with_context(|| format!("escaping package link {rel}"))?;
                ensure!(
                    destination
                        .components()
                        .any(|s| s.as_os_str() == "node_modules")
                        || workspace_dirs(files).any(|p| p == destination),
                    "unexpected installation link {rel}"
                );
                DeltaEntry::Symlink {
                    target: target
                        .into_os_string()
                        .into_string()
                        .map_err(|_| anyhow::anyhow!("invalid package link {rel}"))?,
                }
            } else {
                ensure!(e.file_type().is_file(), "unsupported package entry {rel}");
                DeltaEntry::File {
                    bytes: Arc::new(fs::read(path)?),
                    executable: e.metadata()?.permissions().mode() & 0o111 != 0,
                }
            };
            ensure!(
                layer.insert(rel.to_owned(), entry).is_none(),
                "duplicate package {rel}"
            );
        }
    }
    ensure!(
        layer.contains_key("node_modules/.modules.yaml"),
        "missing pnpm installation metadata"
    );
    let mut h = blake3::Hasher::new();
    for (path, entry) in &layer {
        let (mode, data): (u8, &[u8]) = match entry {
            DeltaEntry::File { bytes, executable } => (u8::from(*executable), bytes),
            DeltaEntry::Symlink { target } => (2, target.as_bytes()),
        };
        h.update(&(path.len() as u64).to_le_bytes())
            .update(path.as_bytes())
            .update(&[mode])
            .update(blake3::hash(data).as_bytes());
    }
    Ok((layer, h.finalize().to_string()))
}

pub(super) fn prepare(
    cache: &Path,
    files: &Files,
    tools: &Tools,
    filter: Vec<String>,
) -> Result<String> {
    fs::create_dir_all(cache)?;
    let temp = tempfile::tempdir_in(cache)?;
    let work = temp.path().join("work");
    for (path, bytes) in files {
        let dest = work.join(path);
        fs::create_dir_all(dest.parent().unwrap())?;
        fs::write(dest, bytes)?;
    }
    let mut input_times = BTreeMap::new();
    for path in files.keys() {
        input_times.insert(
            path.clone(),
            fs::metadata(work.join(path))?
                .modified()?
                .duration_since(std::time::UNIX_EPOCH)?,
        );
    }
    let hashes = tools.hashes()?;
    let versions = super::platform::install(&work, tools, &filter)?;
    ensure!(
        tools.hashes()? == hashes,
        "toolchain changed during preparation"
    );
    for (path, bytes) in files {
        ensure!(fs::read(work.join(path))? == *bytes, "pnpm changed {path}");
    }
    let (_, packages) = snapshot(&work, files)?;
    let record = Record {
        format: 1,
        input_times,
        filter,
        inputs: fingerprint(files),
        platform: platform(),
        tools: hashes,
        versions,
        packages,
    };
    let data = serde_json::to_vec(&record)?;
    let id = blake3::hash(&data).to_string();
    fs::write(temp.path().join("record.json"), data)?;
    let dest = cache.join(&id);
    if let Err(err) = fs::rename(temp.path(), &dest) {
        if !dest.is_dir() {
            return Err(err.into());
        }
        // Another preparation may have won. Never accept a corrupt winner.
        load(cache, &id, files, tools)?;
    }
    Ok(id)
}

pub(super) struct Installation {
    pub layer: Layer,
    pub input_times: BTreeMap<String, std::time::Duration>,
}
pub(super) fn load(cache: &Path, id: &str, files: &Files, tools: &Tools) -> Result<Installation> {
    ensure!(
        id.len() == 64 && id.bytes().all(|c| c.is_ascii_hexdigit()),
        "invalid installation ID"
    );
    let dir = cache.join(id);
    let bytes = fs::read(dir.join("record.json"))
        .context("missing installation record, run prepare-pnpm")?;
    ensure!(
        blake3::hash(&bytes).to_hex().as_str() == id,
        "damaged installation record"
    );
    let record: Record = serde_json::from_slice(&bytes)?;
    ensure!(
        record.format == 1 && record.platform == platform(),
        "installation platform or format changed"
    );
    let wanted = fingerprint(files);
    for path in record.inputs.keys().chain(wanted.keys()) {
        if record.inputs.get(path) != wanted.get(path) {
            bail!("installation input changed: {path}. Run prepare-pnpm");
        }
    }
    ensure!(
        record.tools == tools.hashes()?,
        "node or pnpm changed, run prepare-pnpm"
    );
    let (layer, packages) = snapshot(&dir.join("work"), files)?;
    ensure!(
        record.packages == packages,
        "package contents or layout changed, run prepare-pnpm"
    );
    Ok(Installation {
        layer,
        input_times: record.input_times,
    })
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::os::unix::fs::symlink;
    #[test]
    fn package_identity_covers_bytes_mode_peer_placement_and_link_targets() {
        let dir = tempfile::tempdir().unwrap();
        let work = dir.path().join("work");
        let modules = work.join("node_modules");
        let peer = modules.join("pkg@1(peer@2)");
        fs::create_dir_all(&peer).unwrap();
        fs::write(modules.join(".modules.yaml"), b"installed").unwrap();
        fs::write(peer.join("bin"), b"foo").unwrap();
        let files = Files::from([("package.json".into(), vec![])]);
        let (frozen, hash) = snapshot(&work, &files).unwrap();
        let bin = peer.join("bin");
        fs::write(&bin, b"bar").unwrap();
        assert_ne!(hash, snapshot(&work, &files).unwrap().1);
        let DeltaEntry::File { bytes, .. } = &frozen["node_modules/pkg@1(peer@2)/bin"] else {
            panic!()
        };
        assert_eq!(bytes.as_slice(), b"foo");
        fs::write(&bin, b"foo").unwrap();
        assert_eq!(hash, snapshot(&work, &files).unwrap().1);
        fs::set_permissions(&bin, fs::Permissions::from_mode(0o755)).unwrap();
        let executable = snapshot(&work, &files).unwrap().1;
        assert_ne!(hash, executable);
        fs::rename(&peer, modules.join("pkg@1(peer@3)")).unwrap();
        assert_ne!(executable, snapshot(&work, &files).unwrap().1);
        let link = modules.join("pkg");
        symlink("pkg@1(peer@3)", &link).unwrap();
        let linked = snapshot(&work, &files).unwrap().1;
        fs::remove_file(&link).unwrap();
        symlink("..", &link).unwrap();
        assert_ne!(linked, snapshot(&work, &files).unwrap().1);
        fs::remove_file(&link).unwrap();
        symlink("../..", &link).unwrap();
        assert!(snapshot(&work, &files).is_err());
    }
}
