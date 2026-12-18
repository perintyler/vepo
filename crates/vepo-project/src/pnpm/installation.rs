//! Only a private, frozen pnpm install may seed the virtual filesystem.
//! The record names the bytes and placement of every package, link and bin.
use super::inputs::{workspace_dirs, Files};
use crate::vfs_engine::{
    image::{Image, ImageFile},
    DeltaEntry,
};
use anyhow::{bail, ensure, Context, Result};
use serde::{Deserialize, Serialize};
use std::{
    collections::{BTreeMap, HashMap, HashSet},
    fs,
    io::{BufReader, BufWriter, Read, Write},
    os::unix::fs::{OpenOptionsExt, PermissionsExt},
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
    pub(super) fn hashes(&self) -> Result<[String; 2]> {
        let hash = |p: &Path| -> Result<String> {
            let mut hasher = blake3::Hasher::new();
            hasher.update_reader(open_regular(p)?)?;
            Ok(hasher.finalize().to_string())
        };
        // Keep both checks byte-based, even across consecutive warm attempts.
        // Share the Rayon pool with other jobs and stream from each descriptor
        // instead of mapping executables that can be replaced or truncated.
        let (node, pnpm) = rayon::join(|| hash(&self.node), || hash(&self.pnpm));
        Ok([node?, pnpm?])
    }
}

pub(super) type Layer = BTreeMap<String, DeltaEntry>;

#[derive(Serialize, Deserialize)]
enum Member {
    File {
        len: usize,
        executable: bool,
        digest: String,
    },
    Link(String),
}

type Index = Vec<(String, Member)>;

/// Serialize pnpm's resolved links, modes and byte ranges once. This is the
/// only walk of node_modules. A record authenticates the ordered index, which
/// in turn authenticates each successive range of the single payload.
fn snapshot(work: &Path, files: &Files, dest: &Path) -> Result<String> {
    let root = work.canonicalize()?;
    let mut entries = Index::new();
    let mut written = HashSet::new();
    let mut output = BufWriter::new(fs::File::create_new(dest.join("packages.bin"))?);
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
            .sort_by_file_name()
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
                Member::Link(
                    target
                        .into_os_string()
                        .into_string()
                        .map_err(|_| anyhow::anyhow!("invalid package link {rel}"))?,
                )
            } else {
                ensure!(e.file_type().is_file(), "unsupported package entry {rel}");
                let data = fs::read(path)?;
                // pnpm can expose the same bytes under its store and several
                // package paths. The first occurrence alone consumes space.
                let digest = blake3::hash(&data);
                if written.insert(digest) {
                    output.write_all(&data)?;
                }
                Member::File {
                    len: data.len(),
                    digest: digest.to_string(),
                    executable: e.metadata()?.permissions().mode() & 0o111 != 0,
                }
            };
            entries.push((rel.to_owned(), entry));
        }
    }
    validate_layout(&entries, files)?;
    output.flush()?;
    let index = serde_json::to_vec(&entries)?;
    fs::write(dest.join("index.json"), &index)?;
    Ok(blake3::hash(&index).to_string())
}

/// Check the namespace we actually serve, both before publication and before
/// admission. A valid digest alone does not establish a valid package layout.
/// Accept direct links only. Never normalize through a symlink ancestor.
fn validate_layout(entries: &Index, files: &Files) -> Result<()> {
    use std::path::Component;
    let workspaces: HashSet<_> = workspace_dirs(files).collect();
    let mut leaves = HashSet::new();
    let mut dirs = HashSet::new();
    let mut metadata = false;
    for (name, member) in entries {
        let (parent, _) = name
            .split_once("node_modules/")
            .context("invalid package path")?;
        ensure!(
            vepo_core::validate_rel_path(name)? == *name
                && (parent.is_empty() || parent.ends_with('/'))
                && workspaces.contains(Path::new(parent)),
            "invalid package path {name}"
        );
        let path = Path::new(name);
        ensure!(leaves.insert(path), "duplicate package {name}");
        for ancestor in path.ancestors().skip(1) {
            if !dirs.insert(ancestor) {
                break;
            }
        }
        metadata |= name == "node_modules/.modules.yaml" && matches!(member, Member::File { .. });
    }
    ensure!(metadata, "missing pnpm installation metadata");
    ensure!(dirs.is_disjoint(&leaves), "package file used as directory");
    for (name, member) in entries {
        let Member::Link(target) = member else {
            continue;
        };
        let mut dest = PathBuf::from(name);
        dest.pop();
        ensure!(!target.is_empty(), "empty package link");
        for part in Path::new(target).components() {
            ensure!(
                !leaves.contains(dest.as_path()),
                "indirect package link {name}"
            );
            match part {
                Component::Normal(s) => dest.push(s),
                Component::ParentDir if dest.pop() => {}
                Component::CurDir => {}
                _ => bail!("escaping package link {name}"),
            }
        }
        ensure!(
            workspaces.contains(dest.as_path())
                || (dirs.contains(dest.as_path()) && dest.iter().any(|s| s == "node_modules")),
            "dangling or unsupported package link {name}"
        );
    }
    Ok(())
}

pub(super) fn open_regular(path: &Path) -> Result<fs::File> {
    let file = fs::File::options()
        .read(true)
        .custom_flags(libc::O_NOFOLLOW | libc::O_NONBLOCK)
        .open(path)
        .with_context(|| format!("cannot open {}, run prepare-pnpm", path.display()))?;
    ensure!(
        file.metadata()?.is_file(),
        "expected regular file: {}",
        path.display()
    );
    Ok(file)
}

fn open_image(dir: &Path, expected: &str, files: &Files) -> Result<(Layer, Arc<Image>)> {
    let mut index = Vec::new();
    open_regular(&dir.join("index.json"))?.read_to_end(&mut index)?;
    ensure!(
        blake3::hash(&index).to_hex().as_str() == expected,
        "package index changed, run prepare-pnpm"
    );
    let entries: Index = serde_json::from_slice(&index)?;
    drop(index);
    validate_layout(&entries, files)?;
    let image = Image::new(open_regular(&dir.join("packages.bin"))?);
    let end = image.file.metadata()?.len();
    let mut input = BufReader::with_capacity(256 * 1024, &image.file);
    let mut layer = Layer::new();
    let mut offset = 0;
    let mut bodies = HashMap::<blake3::Hash, Arc<ImageFile>>::new();
    for (path, entry) in entries {
        let value = match entry {
            Member::Link(target) => DeltaEntry::Symlink { target },
            Member::File {
                len,
                executable,
                digest,
            } => {
                let expected = blake3::Hash::from_hex(&digest)?;
                let file = if let Some(existing) = bodies.get(&expected) {
                    ensure!(existing.len == len, "inconsistent package length at {path}");
                    Arc::clone(existing)
                } else {
                    ensure!(
                        len as u64 <= end - offset,
                        "truncated package {path}, run prepare-pnpm"
                    );

                    let mut hash = blake3::Hasher::new();
                    let n = std::io::copy(&mut input.by_ref().take(len as u64), &mut hash)?;
                    ensure!(
                        n == len as u64 && hash.finalize() == expected,
                        "package contents changed at {path}, run prepare-pnpm"
                    );
                    let file = Arc::new(ImageFile::new(&image, offset, len, expected));
                    offset += n;
                    bodies.insert(expected, Arc::clone(&file));
                    file
                };
                DeltaEntry::Packed { file, executable }
            }
        };
        layer.insert(path, value);
    }
    ensure!(
        offset == end && image.file.metadata()?.len() == end,
        "package image size changed, run prepare-pnpm"
    );
    Ok((layer, image))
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
    let packages = snapshot(&work, files, temp.path())?;
    fs::remove_dir_all(&work)?;
    let record = Record {
        format: 4,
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
        load(cache, &id, files, tools, false)?;
    }
    Ok(id)
}

pub(super) enum Verified {
    Live([String; 2]),
    #[cfg(target_os = "linux")]
    Pinned(super::pinned::PinnedTools),
}

pub(super) struct Installation {
    pub layer: Layer,
    pub image: Arc<Image>,
    pub verified: Verified,
    pub input_times: BTreeMap<String, std::time::Duration>,
}
pub(super) fn load(
    cache: &Path,
    id: &str,
    files: &Files,
    tools: &Tools,
    pin: bool,
) -> Result<Installation> {
    ensure!(
        id.len() == 64 && id.bytes().all(|c| c.is_ascii_hexdigit()),
        "invalid installation ID"
    );
    let dir = cache.join(id);
    let mut bytes = Vec::new();
    open_regular(&dir.join("record.json"))
        .context("missing installation record, run prepare-pnpm")?
        .read_to_end(&mut bytes)?;
    ensure!(
        blake3::hash(&bytes).to_hex().as_str() == id,
        "damaged installation record"
    );
    let record: Record = serde_json::from_slice(&bytes)?;
    ensure!(
        // Version 3 filtered installs may omit dependencies of a linked
        // workspace. The unfiltered image layout and checks are unchanged.
        (record.format == 4 || (record.format == 3 && record.filter.is_empty()))
            && record.platform == platform(),
        "installation platform or format changed, run prepare-pnpm"
    );
    let wanted = fingerprint(files);
    for path in record.inputs.keys().chain(wanted.keys()) {
        if record.inputs.get(path) != wanted.get(path) {
            bail!("installation input changed: {path}. Run prepare-pnpm");
        }
    }
    let packages = || open_image(&dir, &record.packages, files);
    let (verified, image) = if pin {
        #[cfg(target_os = "linux")]
        {
            let pinned = super::pinned::acquire(tools, &record.tools)?;
            (Verified::Pinned(pinned), packages())
        }
        #[cfg(not(target_os = "linux"))]
        bail!("pinned pnpm tools require Linux FUSE")
    } else {
        let (hashes, image) = rayon::join(|| tools.hashes(), packages);
        ensure!(
            record.tools == hashes?,
            "node or pnpm changed, run prepare-pnpm"
        );
        (Verified::Live(record.tools), image)
    };
    let (layer, image) = image?;
    Ok(Installation {
        layer,
        image,
        verified,
        input_times: record.input_times,
    })
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::os::unix::fs::symlink;

    #[test]
    fn tool_hashes_match_record_order_and_recheck_both_files() -> Result<()> {
        let dir = tempfile::tempdir()?;
        let tools = Tools {
            node: dir.path().join("node"),
            pnpm: dir.path().join("pnpm"),
        };
        let mut bytes = vec![b'X'; 1024 * 1024 + 1];
        fs::write(&tools.node, &bytes)?;
        fs::write(&tools.pnpm, b"old")?;
        let expected = |node: &[u8], pnpm: &[u8]| {
            [
                blake3::hash(node).to_string(),
                blake3::hash(pnpm).to_string(),
            ]
        };
        assert_eq!(tools.hashes()?, expected(&bytes, b"old"));
        *bytes.last_mut().unwrap() = b'Y';
        fs::write(&tools.node, &bytes)?;
        assert_eq!(tools.hashes()?, expected(&bytes, b"old"));
        fs::write(&tools.pnpm, b"new")?;
        assert_eq!(tools.hashes()?, expected(&bytes, b"new"));

        // Paths were canonicalized on selection. Fail closed on substitution.
        fs::remove_file(&tools.node)?;
        assert!(tools.hashes().is_err());
        symlink(&tools.pnpm, &tools.node)?;
        assert!(tools.hashes().is_err());
        Ok(())
    }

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
        let snap = || {
            let dest = tempfile::tempdir()?;
            snapshot(&work, &files, dest.path())
        };
        let hash = snap().unwrap();
        let dest = tempfile::tempdir().unwrap();
        assert_eq!(snapshot(&work, &files, dest.path()).unwrap(), hash);
        let (frozen, _) = open_image(dest.path(), &hash, &files).unwrap();
        let bin = peer.join("bin");
        fs::write(&bin, b"bar").unwrap();
        assert_ne!(hash, snap().unwrap());
        let DeltaEntry::Packed { file, .. } = &frozen["node_modules/pkg@1(peer@2)/bin"] else {
            panic!()
        };
        assert_eq!(file.len, 3);
        fs::write(&bin, b"foo").unwrap();
        assert_eq!(hash, snap().unwrap());
        fs::set_permissions(&bin, fs::Permissions::from_mode(0o755)).unwrap();
        let executable = snap().unwrap();
        assert_ne!(hash, executable);
        fs::rename(&peer, modules.join("pkg@1(peer@3)")).unwrap();
        assert_ne!(executable, snap().unwrap());
        let link = modules.join("pkg");
        symlink("pkg@1(peer@3)", &link).unwrap();
        let linked = snap().unwrap();
        fs::remove_file(&link).unwrap();
        symlink("..", &link).unwrap();
        assert_ne!(linked, snap().unwrap());
        fs::remove_file(&link).unwrap();
        symlink("../..", &link).unwrap();
        assert!(snap().is_err());
    }

    #[test]
    fn identical_files_share_payload_but_not_permissions() {
        let dir = tempfile::tempdir().unwrap();
        let work = dir.path().join("work");
        let modules = work.join("node_modules");
        fs::create_dir_all(&modules).unwrap();
        fs::write(modules.join(".modules.yaml"), b"metadata").unwrap();
        for (name, mode) in [("run", 0o755), ("copy", 0o644)] {
            fs::write(modules.join(name), b"same").unwrap();
            fs::set_permissions(modules.join(name), fs::Permissions::from_mode(mode)).unwrap();
        }
        let files = Files::from([("package.json".into(), vec![])]);
        let hash = snapshot(&work, &files, dir.path()).unwrap();
        assert_eq!(
            fs::read(dir.path().join("packages.bin")).unwrap(),
            b"metadatasame"
        );
        let (layer, _) = open_image(dir.path(), &hash, &files).unwrap();
        let DeltaEntry::Packed {
            file: a,
            executable: true,
        } = &layer["node_modules/run"]
        else {
            panic!()
        };
        let DeltaEntry::Packed {
            file: b,
            executable: false,
        } = &layer["node_modules/copy"]
        else {
            panic!()
        };
        assert!(Arc::ptr_eq(a, b));
    }

    #[test]
    fn preflight_checks_whole_image_including_unused_members() {
        let dir = tempfile::tempdir().unwrap();
        let work = dir.path().join("work");
        let modules = work.join("node_modules");
        fs::create_dir_all(&modules).unwrap();
        fs::write(modules.join(".modules.yaml"), b"installed").unwrap();
        fs::write(modules.join("empty"), []).unwrap();
        fs::write(modules.join("unused"), b"test").unwrap();
        let files = Files::from([("package.json".into(), vec![])]);
        let hash = snapshot(&work, &files, dir.path()).unwrap();
        fs::remove_dir_all(work).unwrap();
        assert_eq!(open_image(dir.path(), &hash, &files).unwrap().0.len(), 3);
        let image = dir.path().join("packages.bin");
        for invalid in [
            b"installedfail".as_slice(),
            b"installedtes",
            b"installedtest!",
        ] {
            fs::write(&image, invalid).unwrap();
            assert!(open_image(dir.path(), &hash, &files).is_err());
        }
        fs::write(&image, b"installedtest").unwrap();
        fs::write(dir.path().join("index.json"), "[]").unwrap();
        assert!(open_image(dir.path(), &hash, &files).is_err());
    }
}
