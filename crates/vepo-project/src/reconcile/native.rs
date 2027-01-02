//! Native directory leases use a write-ahead intent and an exchange directory
//! on the same filesystem as the Slot. Each leaf is either in the before
//! configuration (old in Slot, new in staging), or the after configuration
//! (new in Slot, old in staging). Atomic exchange makes these distinguishable
//! after a crash, even if the user restores the old bytes in the meantime.
//! A third state is never overwritten. The Git index is only observed.

use super::{valid_path, Entry, Plan};
use crate::reconcile::source::LeafEntry as _;
use crate::{CaptureStamp, MountedCheckout, ProjectError};
use serde::{Deserialize, Serialize};
use std::collections::{BTreeMap, BTreeSet};
use std::ffi::{CStr, CString, OsStr};
use std::fs::{self, File, OpenOptions};
use std::io::{self, Read, Write};
use std::os::fd::{AsRawFd, FromRawFd};
use std::os::unix::ffi::OsStrExt;
use std::os::unix::fs::{symlink, MetadataExt, OpenOptionsExt, PermissionsExt};
use std::path::{Path, PathBuf};
#[cfg(test)]
use std::process::Command;

type Result<T> = std::result::Result<T, ProjectError>;
fn refuse(s: impl Into<String>) -> ProjectError {
    ProjectError::Backend(s.into())
}

pub use super::source::{open_repo, Base, Leaf};

/// Exclusive creation. Disposable jobs need no durable journal entry.
pub(crate) fn create(leaf: &Leaf, path: &Path, durable: bool) -> Result<()> {
    match leaf {
        Leaf::Absent => (),
        Leaf::File(bytes, executable) => {
            let mut f = OpenOptions::new().write(true).create_new(true).open(path)?;
            f.write_all(bytes)?;
            if *executable {
                f.set_permissions(fs::Permissions::from_mode(0o755))?;
            }
            if durable {
                f.sync_all()?;
            }
        }
        Leaf::Link(target) => symlink(OsStr::from_bytes(target), path)?,
    }
    Ok(())
}

fn name(s: &str) -> Result<CString> {
    CString::new(s).map_err(|_| refuse("invalid path in Slot transition"))
}

fn directory(path: &Path) -> io::Result<File> {
    OpenOptions::new()
        .read(true)
        .custom_flags(libc::O_NOFOLLOW | libc::O_DIRECTORY)
        .open(path)
}

fn at(dir: &File, part: &CStr, flags: i32) -> io::Result<File> {
    // SAFETY: both handles are live and the name has a terminating NUL.
    let fd = unsafe {
        libc::openat(
            dir.as_raw_fd(),
            part.as_ptr(),
            libc::O_RDONLY | libc::O_NOFOLLOW | libc::O_CLOEXEC | flags,
        )
    };
    if fd < 0 {
        return Err(io::Error::last_os_error());
    }
    // SAFETY: openat returned a new, owned descriptor.
    Ok(unsafe { File::from_raw_fd(fd) })
}

/// Resolve each directory independently. A symlink in any parent is fatal,
/// including one installed between the planning and writing passes.
fn parent(slot: &Path, path: &str, create: bool) -> Result<Option<(File, CString)>> {
    if !valid_path(path) {
        return Err(refuse(format!("invalid Slot path {path:?}")));
    }
    let mut dir = directory(slot)?;
    let mut parts = path.split('/').peekable();
    while let Some(part) = parts.next() {
        let c = name(part)?;
        if parts.peek().is_none() {
            return Ok(Some((dir, c)));
        }
        dir = match at(&dir, &c, libc::O_DIRECTORY) {
            Ok(dir) => dir,
            Err(e) if e.kind() == io::ErrorKind::NotFound => {
                if !create {
                    return Ok(None);
                }
                // SAFETY: the descriptor points to the pinned parent directory.
                if unsafe { libc::mkdirat(dir.as_raw_fd(), c.as_ptr(), 0o755) } != 0 {
                    return Err(io::Error::last_os_error().into());
                }
                dir.sync_all()?;
                at(&dir, &c, libc::O_DIRECTORY)?
            }
            Err(e) => return Err(e.into()),
        };
    }
    Err(refuse("empty Slot path"))
}

fn observe(dir: &File, leaf: &CStr) -> Result<Entry> {
    observe_hint(dir, leaf)?.ok_or_else(|| refuse("refusing Slot directory replacement"))
}

// A previous stat or snapshot established that the leaf existed. An editor
// can remove it before openat/readlinkat. Discard the observation and let
// the next scan establish absence. Other I/O errors must still surface.
fn reopen_error(path: &str, error: io::Error) -> ProjectError {
    if error.kind() == io::ErrorKind::NotFound {
        ProjectError::ObservationChanged(path.to_owned())
    } else {
        error.into()
    }
}

fn observe_hint(dir: &File, leaf: &CStr) -> Result<Option<Entry>> {
    let mut stat = std::mem::MaybeUninit::<libc::stat>::uninit();
    // SAFETY: the stat buffer is initialized by fstatat on success.
    if unsafe {
        libc::fstatat(
            dir.as_raw_fd(),
            leaf.as_ptr(),
            stat.as_mut_ptr(),
            libc::AT_SYMLINK_NOFOLLOW,
        )
    } != 0
    {
        let err = io::Error::last_os_error();
        return if err.kind() == io::ErrorKind::NotFound {
            Ok(Some(Entry::Absent))
        } else {
            Err(err.into())
        };
    }
    // SAFETY: the preceding fstatat succeeded.
    let stat = unsafe { stat.assume_init() };
    match stat.st_mode & libc::S_IFMT {
        libc::S_IFREG => {
            let mut f = at(dir, leaf, libc::O_NONBLOCK)
                .map_err(|e| reopen_error(&leaf.to_string_lossy(), e))?;
            let meta = f.metadata()?;
            if !meta.is_file() {
                return Err(refuse("changed file type during Slot sync"));
            }
            let mut hash = blake3::Hasher::new();
            io::copy(&mut f, &mut hash)?;
            Ok(Some(Entry::File {
                content: hash.finalize(),
                executable: meta.mode() & 0o111 != 0,
            }))
        }
        libc::S_IFLNK => Ok(Some(Entry::Symlink {
            target: blake3::hash(&link_bytes(dir, leaf, &leaf.to_string_lossy())?),
        })),
        libc::S_IFDIR => Ok(None),
        _ => Err(refuse(
            "unsupported Slot leaf type, refusing directory or special file replacement",
        )),
    }
}

fn link_bytes(dir: &File, leaf: &CStr, path: &str) -> Result<Vec<u8>> {
    let mut bytes = [0u8; 8192];
    // SAFETY: bytes is writable for the full supplied length.
    let n = unsafe {
        libc::readlinkat(
            dir.as_raw_fd(),
            leaf.as_ptr(),
            bytes.as_mut_ptr().cast(),
            bytes.len(),
        )
    };
    if n < 0 {
        return Err(reopen_error(path, io::Error::last_os_error()));
    }
    if n as usize == bytes.len() {
        return Err(refuse("truncated symlink target"));
    }
    Ok(bytes[..n as usize].to_vec())
}

/// Reopen without following replaced parents or blocking on a substituted
/// FIFO. Only lift bytes and executable mode that match the observation.
pub fn read_captured(slot: &Path, path: &str, expected: Entry) -> Result<Leaf> {
    let changed = || ProjectError::ObservationChanged(path.to_owned());
    if expected == Entry::Absent {
        return if working(slot, path)? == Entry::Absent {
            Ok(Leaf::Absent)
        } else {
            Err(changed())
        };
    }
    let (dir, name) = parent(slot, path, false)?.ok_or_else(changed)?;
    let leaf = if matches!(expected, Entry::Symlink { .. }) {
        Leaf::Link(link_bytes(&dir, &name, path)?)
    } else {
        let mut file = at(&dir, &name, libc::O_NONBLOCK).map_err(|e| reopen_error(path, e))?;
        let meta = file.metadata()?;
        if !meta.is_file() {
            return Err(changed());
        }
        let mut bytes = Vec::new();
        file.read_to_end(&mut bytes)?;
        Leaf::File(bytes, meta.mode() & 0o111 != 0)
    };
    if leaf.entry() != expected {
        return Err(changed());
    }
    Ok(leaf)
}

pub fn working(slot: &Path, path: &str) -> Result<Entry> {
    match parent(slot, path, false)? {
        Some((dir, leaf)) => observe(&dir, &leaf),
        None => Ok(Entry::Absent),
    }
}

// Resolve the parent again from the Slot while the original descriptor is
// still open. Reject a parent that is missing, redirected or replaced at this point.
fn verify_parent(slot: &Path, path: &str, pinned: &File) -> Result<()> {
    let changed = || ProjectError::ObservationChanged(path.to_owned());
    let (current, _) = parent(slot, path, false)?.ok_or_else(changed)?;
    let before = pinned.metadata()?;
    let after = current.metadata()?;
    if (before.dev(), before.ino()) != (after.dev(), after.ino()) {
        return Err(changed());
    }
    Ok(())
}

fn split_leaf(path: &str) -> (&str, &str) {
    path.rsplit_once('/').unwrap_or(("", path))
}

/// Compare only declared inputs. Deleted paths can legitimately be absent,
/// including their parents. Never cache a missing directory across siblings.
pub(crate) fn inputs_changed_chunk(slot: &Path, chunk: &[(&String, &Entry)]) -> Result<bool> {
    for siblings in chunk.chunk_by(|a, b| split_leaf(a.0).0 == split_leaf(b.0).0) {
        let first = siblings[0].0;
        // Sharing only saves traversals when the final recheck costs less
        // than resolving the remaining siblings individually.
        if siblings.len() > 2 {
            if let Some((dir, leaf)) = parent(slot, first, false)? {
                if observe(&dir, &leaf)? != *siblings[0].1 {
                    return Ok(true);
                }
                for &(path, expected) in &siblings[1..] {
                    if !valid_path(path) {
                        return Err(refuse(format!("invalid Slot path {path:?}")));
                    }
                    if observe(&dir, &name(split_leaf(path).1)?)? != *expected {
                        return Ok(true);
                    }
                }
                verify_parent(slot, first, &dir)?;
                continue;
            }
        }
        for &(path, expected) in siblings {
            if working(slot, path)? != *expected {
                return Ok(true);
            }
        }
    }
    Ok(false)
}

/// Reuse a directory descriptor only for adjacent siblings in this scan.
/// The caller discards the entire snapshot on any error.
pub(crate) fn snapshot_chunk(slot: &Path, chunk: &mut [(String, Entry)]) -> Result<()> {
    for siblings in chunk.chunk_by_mut(|a, b| split_leaf(&a.0).0 == split_leaf(&b.0).0) {
        let shared = siblings.len() > 1;
        let ((first, entry), rest) = siblings.split_first_mut().expect("nonempty group");
        let first = first.as_str();
        let changed = || ProjectError::ObservationChanged(first.to_owned());
        let (dir, leaf) = parent(slot, first, false)?.ok_or_else(changed)?;
        *entry = observe(&dir, &leaf)?;
        if *entry == Entry::Absent {
            return Err(changed());
        }
        for (path, entry) in rest {
            if !valid_path(path) {
                return Err(refuse(format!("invalid Slot path {path:?}")));
            }
            *entry = observe(&dir, &name(split_leaf(path).1)?)?;
            if *entry == Entry::Absent {
                return Err(ProjectError::ObservationChanged(path.clone()));
            }
        }
        if shared {
            verify_parent(slot, first, &dir)?;
        }
    }
    Ok(())
}

/// A recursive watcher also reports existing directories. Only those hints
/// return None. Never treat an unreadable file or a symlink as a directory.
pub fn watch_entry(slot: &Path, path: &str) -> Result<Option<Entry>> {
    match parent(slot, path, false)? {
        Some((dir, leaf)) => observe_hint(&dir, &leaf),
        None => Ok(Some(Entry::Absent)),
    }
}

// Linux and macOS both provide a no-clobber rename and an atomic exchange.
// Do not fall back to remove + write on an unsupported filesystem.
fn exchange(src: &File, from: &CStr, dst: &File, to: &CStr, swap: bool) -> io::Result<()> {
    #[cfg(target_os = "linux")]
    // SAFETY: both filenames and directory descriptors live through the syscall.
    let rc = unsafe {
        libc::syscall(
            libc::SYS_renameat2,
            src.as_raw_fd(),
            from.as_ptr(),
            dst.as_raw_fd(),
            to.as_ptr(),
            if swap {
                libc::RENAME_EXCHANGE
            } else {
                libc::RENAME_NOREPLACE
            },
        )
    };
    #[cfg(target_os = "macos")]
    // SAFETY: as above, both NUL-terminated names are relative to live FDs.
    let rc = unsafe {
        libc::renameatx_np(
            src.as_raw_fd(),
            from.as_ptr(),
            dst.as_raw_fd(),
            to.as_ptr(),
            if swap {
                libc::RENAME_SWAP
            } else {
                libc::RENAME_EXCL
            },
        )
    };
    if rc != 0 {
        return Err(io::Error::last_os_error());
    }
    Ok(())
}

/// An idle Slot has no live lease to resume. The caller keeps it dirty
/// until setup succeeds. Preserve any displaced racing write in scratch.
pub(crate) fn replace_idle(slot: &Path, path: &str, old: Entry, target: &Leaf) -> Result<()> {
    let tmp = tempfile::Builder::new()
        .prefix("roll-")
        .tempdir_in(slot_scratch(slot)?)?;
    let stage = directory(tmp.path())?;
    let key = name("leaf")?;
    create(target, &tmp.path().join("leaf"), false)?;
    let (dir, leaf) = parent(slot, path, true)?.ok_or_else(|| refuse("missing Slot parent"))?;
    if observe(&dir, &leaf)? != old {
        return Err(refuse(format!("Slot entry changed: {path}")));
    }
    if matches!(target, Leaf::Absent) {
        exchange(&dir, &leaf, &stage, &key, false)?;
    } else {
        exchange(&stage, &key, &dir, &leaf, old != Entry::Absent)?;
    }
    if !matches!(observe(&stage, &key), Ok(entry) if entry == old) {
        let saved = tmp.keep();
        return Err(refuse(format!(
            "unexpected displaced entry at {path}, preserved in {}",
            saved.display()
        )));
    }
    tmp.close()?;
    Ok(())
}

/// Exclude Vepo's intent-to-add records. A staged deletion, rename, unmerged
/// entry, or staged change hidden by an unstaged reversal still counts.
pub fn staged(slot: &Path) -> Result<BTreeSet<String>> {
    let dir = crate::slot_git_dir(slot).ok_or_else(|| refuse("missing Slot Git directory"))?;
    if !dir.symlink_metadata()?.is_dir() || !dir.join("index").symlink_metadata()?.is_file() {
        return Err(refuse("missing or invalid Slot Git index"));
    }
    if dir.join("index.lock").try_exists()? || dir.join("HEAD.lock").try_exists()? {
        return Err(refuse("Git update in progress during Slot transition"));
    }
    let out = crate::slot_head::git_command()
        .current_dir(slot)
        .arg("--git-dir=.git")
        .arg("--work-tree=.")
        .env("GIT_OPTIONAL_LOCKS", "0")
        .args([
            "diff",
            "--cached",
            "--no-renames",
            "--ita-invisible-in-index",
            "--name-only",
            "-z",
            "--no-ext-diff",
            "--ignore-submodules=none",
            "--no-textconv",
            "HEAD",
            "--",
        ])
        .output()?;
    if !out.status.success() {
        return Err(refuse("cannot inspect staged paths in Slot index"));
    }
    let mut result = BTreeSet::new();
    for raw in out.stdout.split(|b| *b == 0).filter(|p| !p.is_empty()) {
        let path = std::str::from_utf8(raw).map_err(|_| refuse("unrepresentable staged path"))?;
        result.insert(path.to_owned());
    }
    Ok(result)
}

/// A staged file can block an entire directory and a staged child can
/// prevent replacing the directory with a leaf. Match complete components.
pub fn overlaps_index(staged: &BTreeSet<String>, path: &str) -> bool {
    if staged.is_empty() {
        return false;
    }
    if staged.contains(path)
        || path
            .match_indices('/')
            .any(|(i, _)| staged.contains(&path[..i]))
    {
        return true;
    }
    let children = format!("{path}/");
    staged
        .range(children.clone()..)
        .next()
        .is_some_and(|p| p.starts_with(&children))
}

/// Probe the actual filesystem rather than guessing whether the volume
/// folds case or normalizes Unicode. Probe directories are disposable and
/// outside the Slot. Refuse differently spelled aliases of existing paths.
pub fn check_names<'a>(
    slot: &Path,
    paths: impl Iterator<Item = &'a String>,
    staged: &'a BTreeSet<String>,
) -> Result<()> {
    let temp = tempfile::Builder::new()
        .prefix(".vepo-names-")
        .tempdir_in(stage_parent(slot)?)?;
    if temp.path().metadata()?.dev() != slot.metadata()?.dev() {
        return Err(refuse(
            "Slot and transition staging are on different filesystems",
        ));
    }
    let mut dirs = BTreeSet::new();
    // List each real directory at most once, even for large flat diffs.
    let mut spellings = BTreeMap::new();
    for marker in vepo_core::types::SLOT_MARKER_FILES {
        File::create_new(temp.path().join(marker))?;
    }
    // Include index-only names in the same probe. A staged deletion can
    // conflict with a create even when no corresponding file exists on disk.
    // Exact staged overlaps are decided separately by the planner.
    let mut incoming = BTreeSet::new();
    for (path, index_only) in paths
        .map(|p| (p, false))
        .chain(staged.iter().map(|p| (p, true)))
    {
        if index_only && incoming.contains(path) {
            continue;
        }
        if !index_only {
            incoming.insert(path);
        }
        if !valid_path(path) {
            return Err(refuse("invalid Slot path"));
        }
        let mut relative = PathBuf::new();
        let mut parts = path.split('/').peekable();
        while let Some(part) = parts.next() {
            let base = temp.path().join(&relative);
            if dirs.insert(relative.clone()) {
                File::create_new(base.join(".git"))?;
                File::create_new(base.join(".vepo"))?;
            }
            relative.push(part);
            let probe = temp.path().join(&relative);
            if index_only {
                // Probe the incoming set without adding staged paths to it. A
                // valid staged file/directory conversion has overlapping names.
                if !probe.try_exists()? {
                    break;
                }
                if parts.peek().is_none() || !dirs.contains(&relative) {
                    return Err(refuse(format!("overlapping or aliased Slot path {path}")));
                }
                continue;
            }
            if parts.peek().is_none() {
                File::create_new(probe)
                    .map_err(|e| refuse(format!("unrepresentable Slot name {path}: {e}")))?;
            } else if !dirs.contains(&relative) {
                fs::create_dir(probe)
                    .map_err(|e| refuse(format!("overlapping Slot directory {path}: {e}")))?;
            }
            // Only aliases where the original spelling is absent are rejected.
            let actual = slot.join(&relative);
            match actual.symlink_metadata() {
                Ok(meta) => {
                    if parts.peek().is_some() && !meta.is_dir() {
                        return Err(refuse(format!("unsafe Slot ancestor {path}")));
                    }
                    let parent = actual.parent().unwrap();
                    if !spellings.contains_key(parent) {
                        let names = fs::read_dir(parent)?
                            .map(|e| e.map(|e| e.file_name()))
                            .collect::<io::Result<BTreeSet<_>>>()?;
                        spellings.insert(parent.to_owned(), names);
                    }
                    if !spellings[parent].contains(OsStr::new(part)) {
                        return Err(refuse(format!("aliased Slot path {path}")));
                    }
                }
                Err(e) if e.kind() == io::ErrorKind::NotFound => (),
                Err(e) => return Err(e.into()),
            }
        }
    }
    Ok(())
}

/// Reserved per-Slot scratch. A btrfs snapshot cannot exchange names with
/// its parent subvolume. macOS also uses the directory for watcher cookies.
pub fn slot_scratch(slot: &Path) -> Result<PathBuf> {
    let dir = slot.join(".vepo-slot-exchange");
    match fs::create_dir(&dir) {
        Ok(()) => sync_parent(&dir)?,
        Err(e) if e.kind() == io::ErrorKind::AlreadyExists => (),
        Err(e) => return Err(e.into()),
    }
    directory(&dir)?;
    Ok(dir)
}

fn stage_parent(slot: &Path) -> Result<PathBuf> {
    let outer = slot
        .parent()
        .and_then(Path::parent)
        .ok_or_else(|| refuse("Slot has no staging parent"))?;
    if slot.metadata()?.dev() != outer.metadata()?.dev()
        || slot
            .join(crate::btrfs_snapshot::SLOT_BTRFS_MARKER)
            .try_exists()?
    {
        return slot_scratch(slot);
    }
    Ok(outer.to_path_buf())
}

#[derive(Serialize, Deserialize, Debug)]
#[serde(deny_unknown_fields)]
pub struct Intent {
    version: u8,
    pub lease: String,
    pub previous: String,
    pub overlays: crate::mac_skeleton::SlotOverlays,
    pub delta: String,
    pub base: String,
    pub slot_index: usize,
    pub slot: PathBuf,
    identity: (u64, u64),
    stage: String,
    in_slot: bool,
    stage_identity: (u64, u64),
    // Only changed leaves. Source bytes are outside the serialized journal.
    changes: BTreeMap<String, (Entry, Entry)>,
}

fn identity(dir: &Path) -> Result<(u64, u64)> {
    let m = directory(dir)?.metadata()?;
    Ok((m.dev(), m.ino()))
}

fn sync_parent(path: &Path) -> Result<()> {
    directory(
        path.parent()
            .ok_or_else(|| refuse("no transition parent"))?,
    )?
    .sync_all()?;
    Ok(())
}

impl Intent {
    pub fn read(path: &Path) -> Result<Option<Self>> {
        let mut f = match OpenOptions::new()
            .read(true)
            .custom_flags(libc::O_NOFOLLOW | libc::O_NONBLOCK)
            .open(path)
        {
            Ok(f) => f,
            Err(e) if e.kind() == io::ErrorKind::NotFound => return Ok(None),
            Err(e) => return Err(e.into()),
        };
        if !f.metadata()?.is_file() {
            return Err(refuse("invalid transition journal type"));
        }
        let mut raw = Vec::new();
        f.read_to_end(&mut raw)?;
        if raw.len() < 32 || raw[..32] != blake3::hash(&raw[32..]).as_bytes()[..] {
            return Err(refuse(format!(
                "damaged Slot transition at {}",
                path.display()
            )));
        }
        let intent: Self = serde_json::from_slice(&raw[32..]).map_err(|e| refuse(e.to_string()))?;
        if intent.version != 1
            || intent.changes.is_empty()
            || !intent.stage.starts_with(".vepo-exchange-")
            || intent.stage.contains('/')
            || intent.changes.keys().any(|s| !valid_path(s))
        {
            return Err(refuse("invalid Slot transition"));
        }
        Ok(Some(intent))
    }

    #[allow(clippy::too_many_arguments)]
    pub fn prepare(
        journal: &Path,
        checkout: &MountedCheckout,
        lease: &str,
        previous: &vepo_core::DeltaId,
        overlays: &crate::mac_skeleton::SlotOverlays,
        delta: &vepo_core::Delta,
        plan: &Plan<'_>,
        targets: &BTreeMap<String, Leaf>,
    ) -> Result<Self> {
        let slot = &checkout.mount_path;
        if plan.updates.is_empty() {
            return Err(refuse("empty Slot transition"));
        }
        let tmp = tempfile::Builder::new()
            .prefix(".vepo-exchange-")
            .tempdir_in(stage_parent(slot)?)?;
        fs::set_permissions(tmp.path(), fs::Permissions::from_mode(0o700))?;
        // A delete-only plan starts empty and a create-only plan ends empty.
        // Keep the exchange directory out of gc --all's empty-directory sweep
        // until its journal has been retired.
        File::create_new(tmp.path().join(".pending"))?.sync_all()?;
        // Some filesystems accept ordinary renames but lack exchange or
        // no-replace. Find that out before publishing an unreplayable intent.
        let probe = directory(tmp.path())?;
        let left = name("probe-left")?;
        let right = name("probe-right")?;
        File::create_new(tmp.path().join("probe-left"))?;
        if plan
            .updates
            .values()
            .any(|u| u.expected != Entry::Absent && u.target != Entry::Absent)
        {
            File::create_new(tmp.path().join("probe-right"))?;
            exchange(&probe, &left, &probe, &right, true)?;
            fs::remove_file(tmp.path().join("probe-right"))?;
        }
        if plan
            .updates
            .values()
            .any(|u| u.expected == Entry::Absent || u.target == Entry::Absent)
        {
            exchange(&probe, &left, &probe, &right, false)?;
            fs::remove_file(tmp.path().join("probe-right"))?;
        } else {
            fs::remove_file(tmp.path().join("probe-left"))?;
        }
        let mut changes = BTreeMap::new();
        for (&path, replacement) in &plan.updates {
            let target = targets
                .get(path)
                .ok_or_else(|| refuse("missing transition target"))?;
            if target.entry() != replacement.target {
                return Err(refuse("inconsistent transition target"));
            }
            create(
                target,
                &tmp.path()
                    .join(blake3::hash(path.as_bytes()).to_hex().as_str()),
                true,
            )?;
            changes.insert(path.to_owned(), (replacement.expected, replacement.target));
        }
        directory(tmp.path())?.sync_all()?;
        sync_parent(tmp.path())?;
        let intent = Self {
            version: 1,
            lease: lease.to_owned(),
            previous: previous.0.clone(),
            overlays: overlays.clone(),
            delta: delta.id.0.clone(),
            base: delta.base.git_oid.clone(),
            slot_index: checkout.slot_index,
            slot: slot.clone(),
            identity: identity(slot)?,
            in_slot: tmp.path().parent() == Some(slot.join(".vepo-slot-exchange").as_path()),
            stage: tmp
                .path()
                .file_name()
                .unwrap()
                .to_string_lossy()
                .into_owned(),
            stage_identity: identity(tmp.path())?,
            changes,
        };
        let bytes = serde_json::to_vec(&intent).map_err(|e| refuse(e.to_string()))?;
        let mut f = tempfile::NamedTempFile::new_in(
            journal
                .parent()
                .ok_or_else(|| refuse("no journal parent"))?,
        )?;
        f.write_all(blake3::hash(&bytes).as_bytes())?;
        f.write_all(&bytes)?;
        f.as_file().sync_all()?;
        f.persist_noclobber(journal).map_err(|e| e.error)?;
        let _ = tmp.keep();
        sync_parent(journal)?;
        Ok(intent)
    }

    fn stage_path(&self) -> PathBuf {
        if self.in_slot {
            self.slot.join(".vepo-slot-exchange").join(&self.stage)
        } else {
            self.slot
                .parent()
                .unwrap()
                .parent()
                .unwrap()
                .join(&self.stage)
        }
    }

    fn verify_pair(&self, stage: &File, path: &str) -> Result<bool> {
        let (old, new) = self.changes[path];
        let disk = working(&self.slot, path)?;
        let staged = observe(
            stage,
            &name(blake3::hash(path.as_bytes()).to_hex().as_str())?,
        )?;
        if (disk, staged) == (new, old) {
            return Ok(true);
        }
        if (disk, staged) == (old, new) {
            return Ok(false);
        }
        Err(refuse(format!(
            "Slot changed during sync at {path}; files preserved at {} and {}",
            self.slot.display(),
            self.stage_path().display()
        )))
    }

    pub fn verify_slot(
        &self,
        checkout: &MountedCheckout,
        lease: &str,
        delta: &vepo_core::Delta,
    ) -> Result<()> {
        if self.delta != delta.id.0 {
            return Err(refuse(format!(
                "Pending transition for {lease} was pinned to {} but the current Delta is {}. Recovery stopped to preserve local work at {}. Keep the journal and Slot intact and inspect both versions before retrying.",
                self.delta, delta.id.0, self.slot.display()
            )));
        }
        if self.lease != lease
            || self.base != delta.base.git_oid
            || self.slot_index != checkout.slot_index
            || self.slot != checkout.mount_path
            || self.identity != identity(&self.slot)?
            || (self.in_slot
                && !self
                    .slot
                    .join(".vepo-slot-exchange")
                    .symlink_metadata()?
                    .is_dir())
            || self.stage_identity != identity(&self.stage_path())?
            || !self
                .slot
                .join(".vepo-slot-dirty")
                .symlink_metadata()?
                .is_file()
        {
            return Err(refuse("Slot, lease or destination changed during recovery"));
        }
        Ok(())
    }

    pub fn paths(&self) -> impl Iterator<Item = &String> {
        self.changes.keys()
    }

    /// Recheck the entire batch before resuming any individual operation.
    /// This also detects edits to a previously completed path.
    pub fn apply(
        &self,
        checkout: &MountedCheckout,
        lease: &str,
        delta: &vepo_core::Delta,
    ) -> Result<()> {
        self.verify_slot(checkout, lease, delta)?;
        let stamp =
            CaptureStamp::begin(checkout, &self.base).map_err(|_| refuse("Slot HEAD moved"))?;
        let git_dir =
            crate::slot_git_dir(&self.slot).ok_or_else(|| refuse("missing Slot Git directory"))?;
        let staged = staged(&self.slot)?;
        // Repeat after a crash. A new index entry or a renamed parent can
        // introduce a filesystem alias even if every content hash matches.
        check_names(&self.slot, self.paths(), &staged)?;
        let stage = directory(&self.stage_path())?;
        for path in self.paths() {
            if overlaps_index(&staged, path) {
                return Err(refuse(format!("staged change at {path} blocks Slot sync")));
            }
            self.verify_pair(&stage, path)?;
        }
        let verify_git = || {
            stamp
                .verify(checkout, &self.base)
                .map_err(|_| refuse("Slot index or HEAD changed during sync"))
        };
        verify_git()?;
        for (path, &(old, new)) in &self.changes {
            if self.verify_pair(&stage, path)? {
                // The previous attempt may have stopped between rename and fsync.
                let (dir, _) = parent(&self.slot, path, false)?
                    .ok_or_else(|| refuse("missing Slot parent"))?;
                dir.sync_all()?;
                stage.sync_all()?;
                continue;
            }
            let (dir, leaf) =
                parent(&self.slot, path, true)?.ok_or_else(|| refuse("missing Slot parent"))?;
            let key = name(blake3::hash(path.as_bytes()).to_hex().as_str())?;
            if observe(&dir, &leaf)? != old {
                return Err(refuse(format!("Slot entry changed: {path}")));
            }
            if git_dir.join("index.lock").try_exists()? || git_dir.join("HEAD.lock").try_exists()? {
                return Err(refuse("Git update in progress during Slot transition"));
            }
            if new == Entry::Absent {
                exchange(&dir, &leaf, &stage, &key, false)?;
            } else {
                exchange(&stage, &key, &dir, &leaf, old != Entry::Absent)?;
            }
            dir.sync_all()?;
            stage.sync_all()?;
            // Even a write racing the rename is retained in the exchange
            // directory. Do not discard the conflict or continue the batch.
            if !self.verify_pair(&stage, path)? {
                return Err(refuse("unapplied Slot update"));
            }
            #[cfg(debug_assertions)]
            if std::env::var("VEPO_TEST_HOOKS").as_deref() == Ok("1")
                && std::env::var("VEPO_TEST_CRASH_SYNC_AFTER").as_deref() == Ok("1")
            {
                std::process::exit(86);
            }
        }
        for path in self.paths() {
            if !self.verify_pair(&stage, path)? {
                return Err(refuse("incomplete Slot transition"));
            }
        }
        verify_git()
    }

    pub fn finish(&self, journal: &Path) -> Result<()> {
        let stage = directory(&self.stage_path())?;
        for path in self.paths() {
            if !self.verify_pair(&stage, path)? {
                return Err(refuse("incomplete Slot transition"));
            }
        }
        fs::remove_file(journal)?;
        sync_parent(journal)?;
        // Remove only validated old entries. Never recursively delete a
        // directory or an unexpected file left by another writer.
        let dir = self.stage_path();
        if let Ok(stage) = directory(&dir) {
            for (path, &(old, _)) in &self.changes {
                let hash = blake3::hash(path.as_bytes()).to_hex();
                if old != Entry::Absent && observe(&stage, &name(hash.as_str())?).ok() == Some(old)
                {
                    let _ = fs::remove_file(dir.join(hash.as_str()));
                }
            }
            let _ = fs::remove_file(dir.join(".pending"));
            let _ = fs::remove_dir(dir);
        }
        Ok(())
    }
}

/// A live mount stores the transition beside the checkout it identifies.
/// Even an unreadable or invalid journal blocks relocation and cleanup.
pub fn mount_transition_pending(slot: &Path) -> bool {
    let scratch = slot.join(".vepo-slot-exchange");
    match scratch.symlink_metadata() {
        Ok(meta) if meta.is_dir() => scratch
            .join("mount.transition")
            .symlink_metadata()
            .map_or_else(|e| e.kind() != io::ErrorKind::NotFound, |_| true),
        Ok(_) => true,
        Err(e) => e.kind() != io::ErrorKind::NotFound,
    }
}

/// A daemon can die after journaling and release flock. Until recovery,
/// protect dirty Slots in that repository from cache reclamation.
pub(crate) fn recovery_pending(slot: &Path) -> bool {
    if mount_transition_pending(slot) {
        return true;
    }
    if !slot.join(".vepo-slot-dirty").try_exists().unwrap_or(true) {
        return false;
    }
    let Some(pool) = slot.parent() else {
        return false;
    };
    let owner = match fs::read_to_string(pool.join(".vepo-repo-root")) {
        Ok(path) if !path.trim().is_empty() => path,
        Err(e) if e.kind() == io::ErrorKind::NotFound => return false,
        _ => return true,
    };
    match fs::read_dir(Path::new(owner.trim()).join(".vepo/leases")) {
        Ok(mut entries) => entries.any(|e| {
            e.map_or(true, |e| {
                e.path().extension() == Some(OsStr::new("transition"))
            })
        }),
        Err(e) => e.kind() != io::ErrorKind::NotFound,
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn dirty_slot_with_pending_journal_is_not_reclaimed_after_flock_release() {
        let tmp = tempfile::tempdir().unwrap();
        let pool = tmp.path().join("pool");
        let slot = pool.join("slot-0");
        let leases = tmp.path().join(".vepo/leases");
        fs::create_dir_all(&slot).unwrap();
        fs::create_dir_all(&leases).unwrap();
        fs::write(pool.join(".vepo-repo-root"), tmp.path().to_str().unwrap()).unwrap();
        fs::write(slot.join(".vepo-slot-dirty"), b"dirty").unwrap();
        assert!(!crate::is_skeleton_pool_busy(&slot));
        fs::write(leases.join("x.transition"), b"journal").unwrap();
        assert!(crate::is_skeleton_pool_busy(&slot));
        fs::remove_file(leases.join("x.transition")).unwrap();
        assert!(!crate::is_skeleton_pool_busy(&slot));
        let mount = slot_scratch(&slot).unwrap().join("mount.transition");
        fs::write(&mount, b"interrupted").unwrap();
        assert!(crate::is_skeleton_pool_busy(&slot));
        fs::remove_file(&mount).unwrap();
        assert!(!crate::is_skeleton_pool_busy(&slot));
        symlink("missing", &mount).unwrap();
        assert!(crate::is_skeleton_pool_busy(&slot));
    }

    #[test]
    fn staged_paths_use_component_boundaries() {
        let index = BTreeSet::from(["tree/child".to_owned(), "tree-other".to_owned()]);
        for name in ["tree", "tree/child", "tree/child/leaf"] {
            assert!(overlaps_index(&index, name));
        }
        for name in ["tre", "tree/ch", "tree/child2", "tree/sibling"] {
            assert!(!overlaps_index(&index, name));
        }
    }

    #[test]
    fn name_collisions_follow_the_volume_instead_of_an_os_guess() {
        let tmp = tempfile::tempdir().unwrap();
        let root = tmp.path().join("pool/slot-0");
        fs::create_dir_all(&root).unwrap();
        for (a, b) in [("Case", "case"), ("é", "e\u{301}")] {
            fs::write(root.join(a), "a").unwrap();
            let aliased = root.join(b).exists();
            fs::remove_file(root.join(a)).unwrap();
            let names = [a.to_owned(), b.to_owned()];
            assert_eq!(
                check_names(&root, names.iter(), &BTreeSet::new()).is_err(),
                aliased
            );
            let unrelated = BTreeSet::from(["unrelated".to_owned(), "unrelated/file".to_owned()]);
            check_names(&root, names[..1].iter(), &unrelated).unwrap();
            let staged = BTreeSet::from([b.to_owned()]);
            assert_eq!(
                check_names(&root, names[..1].iter(), &staged).is_err(),
                aliased
            );
            let dirs = [format!("{a}/x"), format!("{b}/y")];
            assert_eq!(
                check_names(&root, dirs.iter(), &BTreeSet::new()).is_err(),
                aliased
            );
        }
    }

    #[test]
    fn captured_leaf_removed_before_reopen_restarts_observation() {
        let tmp = tempfile::tempdir().unwrap();
        let root = tmp.path();
        fs::create_dir(root.join("src")).unwrap();
        fs::write(root.join("src/file"), b"changed").unwrap();
        symlink("file", root.join("src/link")).unwrap();
        for path in ["src/file", "src/link"] {
            let seen = working(root, path).unwrap();
            fs::remove_file(root.join(path)).unwrap();
            assert!(matches!(
                read_captured(root, path, seen),
                Err(ProjectError::ObservationChanged(p)) if p == path
            ));
            assert_eq!(working(root, path).unwrap(), Entry::Absent);
            assert_eq!(
                read_captured(root, path, Entry::Absent).unwrap(),
                Leaf::Absent
            );
        }
    }

    #[test]
    fn captured_leaf_reopen_preserves_other_io_errors() {
        let tmp = tempfile::tempdir().unwrap();
        let root = tmp.path();
        symlink("target", root.join("link")).unwrap();
        let seen = working(root, "link").unwrap();
        fs::remove_file(root.join("link")).unwrap();
        fs::write(root.join("link"), b"regular").unwrap();
        // readlinkat on a regular file is EINVAL, not a disappeared leaf.
        assert!(matches!(
            read_captured(root, "link", seen),
            Err(ProjectError::Io(err)) if err.raw_os_error() == Some(libc::EINVAL)
        ));
    }

    #[test]
    fn directory_hints_never_hide_links_or_errors() {
        let tmp = tempfile::tempdir().unwrap();
        let root = tmp.path();
        fs::create_dir(root.join("dir")).unwrap();
        symlink("dir", root.join("alias")).unwrap();
        assert_eq!(watch_entry(root, "dir").unwrap(), None);
        assert!(working(root, "dir").is_err());
        assert_eq!(watch_entry(root, "missing").unwrap(), Some(Entry::Absent));
        assert_eq!(
            watch_entry(root, "alias").unwrap(),
            Some(Leaf::Link(b"dir".to_vec()).entry())
        );
        assert!(watch_entry(root, "alias/child").is_err());
    }

    #[test]
    fn parents_are_never_followed_and_link_targets_are_bytes() {
        let tmp = tempfile::tempdir().unwrap();
        let root = tmp.path();
        symlink(root, root.join("elsewhere")).unwrap();
        symlink(OsStr::from_bytes(&[0xfe, 0xff]), root.join("raw")).unwrap();
        fs::write(root.join("untouched"), b"ours").unwrap();
        assert!(working(root, "elsewhere/untouched").is_err());
        assert!(parent(root, "elsewhere/new/file", true).is_err());
        assert!(!root.join("new").exists());
        assert_eq!(
            working(root, "raw").unwrap(),
            Leaf::Link(vec![0xfe, 0xff]).entry()
        );
        assert!(working(root, ".vepo-slot-dirty").is_err());
    }

    #[test]
    fn snapshot_batch_matches_individual_reads_and_rejects_invalid_siblings() {
        let tmp = tempfile::tempdir().unwrap();
        let root = tmp.path();
        fs::create_dir_all(root.join("a/b")).unwrap();
        fs::write(root.join("a/b/file"), b"hello").unwrap();
        fs::write(root.join("top"), b"world").unwrap();
        symlink(OsStr::from_bytes(&[0xff]), root.join("a/b/raw")).unwrap();
        let mut batch = ["a/b/raw", "a/b/file", "top"].map(|p| (p.to_owned(), Entry::Absent));
        snapshot_chunk(root, &mut batch).unwrap();
        for (path, entry) in batch {
            assert_eq!(entry, working(root, &path).unwrap());
        }
        fs::write(root.join(".vepo-slot-dirty"), b"metadata").unwrap();
        for invalid in ["missing", ".vepo-slot-dirty"] {
            let mut pair = ["top", invalid].map(|p| (p.to_owned(), Entry::Absent));
            assert!(snapshot_chunk(root, &mut pair).is_err());
        }
    }

    #[test]
    fn diagnostic_siblings_check_content_modes_links_and_absence() {
        let tmp = tempfile::tempdir().unwrap();
        let root = tmp.path();
        fs::create_dir(root.join("src")).unwrap();
        let file = root.join("src/b");
        let link = root.join("src/c");
        fs::write(&file, b"one").unwrap();
        symlink("b", &link).unwrap();
        let paths = ["src/a", "src/b", "src/c"].map(String::from);
        let expected = paths.each_ref().map(|p| working(root, p).unwrap());
        let inputs = paths.iter().zip(&expected).collect::<Vec<_>>();
        let changed = || inputs_changed_chunk(root, &inputs).unwrap();
        assert!(!changed());
        let invalid = String::from("src/..");
        assert!(
            inputs_changed_chunk(root, &[inputs[0], inputs[1], (&invalid, &Entry::Absent)])
                .is_err()
        );
        fs::write(&file, b"two").unwrap();
        assert!(changed());
        fs::write(&file, b"one").unwrap();
        fs::set_permissions(&file, fs::Permissions::from_mode(0o755)).unwrap();
        assert!(changed());
        fs::set_permissions(&file, fs::Permissions::from_mode(0o644)).unwrap();
        assert!(!changed());
        fs::remove_file(&link).unwrap();
        symlink("a", &link).unwrap();
        assert!(changed());
        fs::rename(root.join("src"), root.join("old")).unwrap();
        assert!(changed());
        let deleted = paths
            .iter()
            .map(|p| (p, &Entry::Absent))
            .collect::<Vec<_>>();
        assert!(!inputs_changed_chunk(root, &deleted).unwrap());
        symlink("old", root.join("src")).unwrap();
        assert!(inputs_changed_chunk(root, &deleted).is_err());
    }

    #[test]
    fn snapshot_parent_must_be_reachable_without_aliases_after_the_group() {
        let tmp = tempfile::tempdir().unwrap();
        let root = tmp.path();
        let path = "a/b/file";
        fs::create_dir_all(root.join("a/b")).unwrap();
        let (pinned, _) = parent(root, path, false).unwrap().unwrap();
        verify_parent(root, path, &pinned).unwrap();
        fs::rename(root.join("a"), root.join("saved")).unwrap();
        assert!(verify_parent(root, path, &pinned).is_err());
        symlink("saved", root.join("a")).unwrap();
        assert!(verify_parent(root, path, &pinned).is_err());
        fs::remove_file(root.join("a")).unwrap();
        fs::create_dir_all(root.join("a/b")).unwrap();
        assert!(verify_parent(root, path, &pinned).is_err());
    }

    #[test]
    fn exchange_never_overwrites_a_racing_create() {
        let tmp = tempfile::tempdir().unwrap();
        let dir = directory(tmp.path()).unwrap();
        fs::write(tmp.path().join("new"), b"incoming").unwrap();
        fs::write(tmp.path().join("path"), b"mine").unwrap();
        assert!(exchange(
            &dir,
            &name("new").unwrap(),
            &dir,
            &name("path").unwrap(),
            false
        )
        .is_err());
        assert_eq!(fs::read(tmp.path().join("path")).unwrap(), b"mine");
        assert_eq!(fs::read(tmp.path().join("new")).unwrap(), b"incoming");
    }

    #[test]
    fn recover_only_exact_pairs_and_refuse_a_damaged_journal() {
        use crate::reconcile::Replacement;
        let tmp = tempfile::tempdir().unwrap();
        let root = tmp.path().join("repo/slot-0");
        fs::create_dir_all(&root).unwrap();
        let checkout = MountedCheckout {
            mount_path: root.clone(),
            canonical_path: root.clone(),
            applied_paths: Vec::new(),
            deleted_paths: Vec::new(),
            pre_snapshot: BTreeMap::new(),
            upper_dir: None,
            work_dir: None,
            cold_ms: 0,
            mount_ms: 0,
            warmth: vepo_core::events::RunWarmth::Unknown,
            slot_index: 0,
            readonly_slot: false,
            slot_lock: None,
            captured_changed_paths: Default::default(),
            stream_output: false,
            pty: false,
            net_isolate: false,
            no_sandbox: false,
            direct_seatbelt: false,
        };
        let git = |args: &[&str]| {
            let out = Command::new("git")
                .arg("-C")
                .arg(&root)
                .args([
                    "-c",
                    "user.name=Fixture",
                    "-c",
                    "user.email=fixture@example.invalid",
                    "-c",
                    "commit.gpgSign=false",
                ])
                .args(args)
                .env_remove("GIT_DIR")
                .env_remove("GIT_WORK_TREE")
                .env_remove("GIT_INDEX_FILE")
                .output()
                .unwrap();
            assert!(
                out.status.success(),
                "{}",
                String::from_utf8_lossy(&out.stderr)
            );
            String::from_utf8(out.stdout).unwrap().trim().to_owned()
        };
        git(&["init", "-q"]);
        fs::write(root.join("a"), b"old").unwrap();
        fs::write(root.join("remove"), b"gone").unwrap();
        git(&["add", "a", "remove"]);
        git(&["commit", "-q", "-m", "fixture"]);
        fs::write(root.join(".vepo-slot-dirty"), b"dirty").unwrap();
        let delta = vepo_core::Delta::new(
            vec![],
            vepo_core::BaseRef {
                git_oid: git(&["rev-parse", "HEAD"]),
                repo_root: root.display().to_string(),
            },
            vec![],
            vec![],
            vepo_core::Provenance::new("test", "test"),
        );
        let targets = BTreeMap::from([
            ("a".to_string(), Leaf::Link(b"dir/script".to_vec())),
            (
                "dir/script".to_string(),
                Leaf::File(b"script".to_vec(), true),
            ),
            ("remove".to_string(), Leaf::Absent),
        ]);
        let mut plan = Plan::default();
        for (p, leaf) in &targets {
            plan.updates.insert(
                p,
                Replacement {
                    expected: working(&root, p).unwrap(),
                    target: leaf.entry(),
                },
            );
        }
        // Snapshot Slots need their own exchange area even if the test
        // volume does not support creating btrfs subvolumes.
        fs::write(root.join(crate::btrfs_snapshot::SLOT_BTRFS_MARKER), b"test").unwrap();
        let journal = tmp.path().join("test.transition");
        let tx = Intent::prepare(
            &journal,
            &checkout,
            "w",
            &delta.id,
            &Default::default(),
            &delta,
            &plan,
            &targets,
        )
        .unwrap();
        let saved = fs::read(&journal).unwrap();
        assert_eq!(fs::read(root.join("a")).unwrap(), b"old");
        fs::write(&journal, &saved[..saved.len() - 1]).unwrap();
        assert!(Intent::read(&journal).is_err());
        fs::write(&journal, &saved).unwrap();
        // Interrupt immediately after a single exchange.
        let stage = directory(&tx.stage_path()).unwrap();
        let key = name(blake3::hash(b"a").to_hex().as_str()).unwrap();
        exchange(
            &stage,
            &key,
            &directory(&root).unwrap(),
            &name("a").unwrap(),
            true,
        )
        .unwrap();
        let tx = Intent::read(&journal).unwrap().unwrap();
        fs::write(root.join("remove"), b"mine").unwrap();
        assert!(tx.apply(&checkout, "w", &delta).is_err());
        assert!(!root.join("dir").exists());
        assert_eq!(fs::read(root.join("remove")).unwrap(), b"mine");
        fs::write(root.join("remove"), b"gone").unwrap();
        tx.apply(&checkout, "w", &delta).unwrap();
        tx.apply(&checkout, "w", &delta).unwrap();
        for (p, leaf) in &targets {
            assert_eq!(working(&root, p).unwrap(), leaf.entry());
        }
        fs::remove_file(root.join("a")).unwrap();
        fs::write(root.join("a"), b"old").unwrap();
        assert!(tx.apply(&checkout, "w", &delta).is_err());
        fs::remove_file(root.join("a")).unwrap();
        symlink("dir/script", root.join("a")).unwrap();
        tx.apply(&checkout, "w", &delta).unwrap();
        tx.finish(&journal).unwrap();
        assert!(!journal.exists());
        assert!(!tx.stage_path().exists());
    }
}
