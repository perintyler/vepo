//! Refresh a Slot's `.git/index` stat cache after projection, without ever recording a file as
//! clean unless its content is known to equal the entry's blob.
//!
//! A freshly projected Slot has files whose inodes and ctimes differ from the stat data cached in
//! its index (or `git read-tree` zeroed that data), so Git would re-read and re-hash every tracked
//! file on the first `git status`. Writing fresh stat data for an entry tells Git "this file
//! matches the blob", so it is only done when that can be justified per entry:
//!
//! 1. **Trusted stat source.** Another index (the host's, a sibling Slot's, or this Slot's own
//!    index from before `git read-tree`) has an entry for the same path with the same blob and
//!    mode, that entry is not racy, and the source file's current `lstat` still equals the stat
//!    data recorded there. Git only records stat data for content it has verified, and any later
//!    write changes the ctime, so the source file still holds that blob. When the source is a
//!    different directory, the Slot file must also have the source file's size and mtime (it is
//!    the clone of that file, not something written afterwards).
//! 2. **Content check.** Otherwise the Slot file is hashed as a Git blob and compared to the entry,
//!    with its `lstat` taken before and after hashing to rule out concurrent writes. This is only
//!    used when no clean/smudge filter, end-of-line conversion or attribute file could make Git's
//!    own hash differ from the raw content hash.
//!
//! Everything else (excluded paths, entries whose paths resolve to the same file, conflicts,
//! gitlinks, sparse directories, skip-worktree / intent-to-add / assume-valid entries, anything
//! that fails a check) gets zeroed stat data, which makes Git re-hash it: a slower `git status`
//! is acceptable, a wrong one is not.

use rayon::prelude::*;
use std::collections::{HashMap, HashSet};
use std::path::{Path, PathBuf};
use std::time::Instant;

use gix::index::entry::{Flags, Mode, Stage, Stat};

/// Present in a Slot's `.git` when every stat entry in its index was recorded by Git or by this
/// verified sync. Indexes without it (written by older vepo builds that stamped stat data
/// without verification) are never used as a stat source.
pub(crate) const STAT_TRUST_MARKER: &str = "vepo-index-stats-verified";

/// An index whose stat data was recorded against the files under `dir`.
pub(crate) struct StatSource {
    index: gix::index::File,
    dir: PathBuf,
    /// Paths whose Slot file was not copied from `dir` (never vouched for by this source).
    skip: HashSet<String>,
}

impl StatSource {
    /// Load `index_path` (verifying its checksum) as a stat source for files under `dir`.
    pub(crate) fn load(index_path: &Path, dir: &Path) -> Option<Self> {
        let index =
            gix::index::File::at(index_path, gix::hash::Kind::Sha1, false, Default::default())
                .ok()?;
        Some(Self {
            index,
            dir: dir.to_path_buf(),
            skip: HashSet::new(),
        })
    }

    /// This source, never vouching for `paths`.
    pub(crate) fn without_paths(mut self, paths: HashSet<String>) -> Self {
        self.skip.extend(paths);
        self
    }

    /// Load a Slot's index as a stat source only if its `.git` carries [`STAT_TRUST_MARKER`].
    /// Used by the macOS-only sibling Slot clone.
    #[cfg(target_os = "macos")]
    pub(crate) fn load_trusted_slot(
        slot_git: &Path,
        index_path: &Path,
        dir: &Path,
    ) -> Option<Self> {
        if !slot_git.join(STAT_TRUST_MARKER).is_file() {
            return None;
        }
        Self::load(index_path, dir)
    }
}

/// What a sync did, for tracing and tests.
#[derive(Debug, Default, Clone, Copy, PartialEq, Eq)]
pub(crate) struct SyncReport {
    pub from_source: usize,
    pub from_hash: usize,
    pub invalidated: usize,
}

#[derive(Clone, Copy)]
enum Decision {
    /// Not a working-tree entry we manage (conflict, gitlink, sparse dir, ...): keep as is.
    Keep,
    Stamp(Stat),
    NeedHash(Stat),
    Invalidate,
}

fn rel_path(bytes: &[u8]) -> Option<&Path> {
    #[cfg(unix)]
    {
        use std::os::unix::ffi::OsStrExt;
        Some(Path::new(std::ffi::OsStr::from_bytes(bytes)))
    }
    #[cfg(not(unix))]
    {
        std::str::from_utf8(bytes).ok().map(Path::new)
    }
}

fn lstat(path: &Path) -> Option<(Stat, gix::index::fs::Metadata)> {
    let meta = gix::index::fs::Metadata::from_path_no_follow(path).ok()?;
    let stat = Stat::from_fs(&meta).ok()?;
    Some((stat, meta))
}

fn kind_matches(mode: Mode, meta: &gix::index::fs::Metadata) -> bool {
    if mode == Mode::SYMLINK {
        meta.is_symlink()
    } else if mode == Mode::FILE || mode == Mode::FILE_EXECUTABLE {
        meta.is_file()
    } else {
        false
    }
}

fn stat_options(recorded: &Stat) -> gix::index::entry::stat::Options {
    gix::index::entry::stat::Options {
        trust_ctime: true,
        check_stat: true,
        // Git records nanoseconds unless built with NO_NSEC; compare them whenever present.
        use_nsec: recorded.mtime.nsecs != 0 || recorded.ctime.nsecs != 0,
        use_stdev: false,
    }
}

/// The entry in `source` justifies `slot_stat` as clean content for `(id, mode)` at `path`.
fn source_vouches(
    source: &StatSource,
    same_dir: bool,
    path: &gix::bstr::BStr,
    id: &gix::hash::ObjectId,
    mode: Mode,
    slot_stat: &Stat,
) -> bool {
    if std::str::from_utf8(path).is_ok_and(|p| source.skip.contains(p)) {
        return false;
    }
    let Some(src) = source
        .index
        .entry_by_path_and_stage(path, Stage::Unconflicted)
    else {
        return false;
    };
    if src.id != *id
        || src.mode != mode
        || src
            .flags
            .intersects(Flags::SKIP_WORKTREE | Flags::INTENT_TO_ADD | Flags::ASSUME_VALID)
    {
        return false;
    }
    // A zero size is how Git smudges racily-clean entries; it is never evidence of clean content
    // (except for the empty blob).
    if src.stat.size == 0 && *id != gix::hash::ObjectId::empty_blob(gix::hash::Kind::Sha1) {
        return false;
    }
    // Same-second entries are racy for Git builds that compare whole seconds: never trust them.
    let racy_opts = gix::index::entry::stat::Options {
        use_nsec: false,
        ..Default::default()
    };
    if src.stat.is_racy(source.index.timestamp(), racy_opts) {
        return false;
    }
    let Some(rel) = rel_path(path) else {
        return false;
    };
    let Some((src_now, src_meta)) = lstat(&source.dir.join(rel)) else {
        return false;
    };
    if !kind_matches(mode, &src_meta) || !src.stat.matches(&src_now, stat_options(&src.stat)) {
        return false;
    }
    if same_dir {
        // The Slot file is the very file the source index describes.
        return src_now == *slot_stat;
    }
    // The Slot file must be the clone of that source file, not something written later.
    src_now.size == slot_stat.size && src_now.mtime == slot_stat.mtime
}

/// Git blob id of the file (or symlink) at `path`, or `None` if it cannot be read in full.
fn worktree_blob_id(path: &Path, symlink: bool, size: u64) -> Option<gix::hash::ObjectId> {
    let mut hasher = gix::features::hash::hasher(gix::hash::Kind::Sha1);
    if symlink {
        let target = std::fs::read_link(path).ok()?;
        #[cfg(unix)]
        let bytes = {
            use std::os::unix::ffi::OsStrExt;
            target.as_os_str().as_bytes().to_vec()
        };
        #[cfg(not(unix))]
        let bytes = target.to_string_lossy().as_bytes().to_vec();
        hasher.update(format!("blob {}\0", bytes.len()).as_bytes());
        hasher.update(&bytes);
        return Some(gix::hash::ObjectId::from_bytes_or_panic(&hasher.digest()));
    }
    let mut file = std::fs::File::open(path).ok()?;
    if file.metadata().ok()?.len() != size {
        return None;
    }
    hasher.update(format!("blob {size}\0").as_bytes());
    gix::features::hash::bytes_with_hasher(
        &mut file,
        size,
        hasher,
        &mut gix::progress::Discard,
        &std::sync::atomic::AtomicBool::new(false),
    )
    .ok()
}

/// True when hashing the raw bytes of a working-tree file gives the same id Git computes for it,
/// i.e. no attribute file, end-of-line conversion or filter driver can apply in this Slot.
fn raw_hash_is_gits_hash(slot_dir: &Path, index: &gix::index::File) -> bool {
    let tracked_attributes = index.entries().iter().any(|e| {
        let p = e.path(index);
        p == ".gitattributes" || p.ends_with(b"/.gitattributes")
    });
    if tracked_attributes || slot_dir.join(".gitattributes").exists() {
        return false;
    }
    if crate::slot_git_dir(slot_dir).is_some_and(|g| g.join("info/attributes").exists()) {
        return false;
    }
    let xdg = std::env::var_os("XDG_CONFIG_HOME")
        .map(PathBuf::from)
        .or_else(|| std::env::var_os("HOME").map(|h| PathBuf::from(h).join(".config")));
    if xdg.is_some_and(|d| d.join("git/attributes").exists()) {
        return false;
    }
    // Without attributes, filter drivers and `core.eol` never apply; only `core.autocrlf` (or an
    // attributes file named in config) can make Git's view of a file differ from its raw bytes.
    // Exit status 1 means neither is set; errors are treated as "maybe".
    match std::process::Command::new("git")
        .arg("-C")
        .arg(slot_dir)
        .args([
            "config",
            "--get-regexp",
            r"^core\.(autocrlf|attributesfile)$",
        ])
        .stdin(std::process::Stdio::null())
        .stderr(std::process::Stdio::null())
        .output()
    {
        Ok(out) if out.status.code() == Some(1) => true,
        Ok(out) if out.status.success() => {
            let text = String::from_utf8_lossy(&out.stdout);
            let mut autocrlf_off = true;
            for line in text.lines() {
                let (key, value) = line.split_once(' ').unwrap_or((line, ""));
                match key {
                    "core.attributesfile" => return false,
                    // The last value wins; only an explicit "false" is safe.
                    _ => autocrlf_off = value.trim().eq_ignore_ascii_case("false"),
                }
            }
            autocrlf_off
        }
        Ok(_) => false,
        Err(_) => false,
    }
}

/// Refresh the stat cache of `<slot_dir>/.git/index` for every entry whose Slot file can be shown
/// to hold the entry's blob (see the module docs), zeroing the stat data of every other
/// working-tree entry. `exclude` lists repository-relative paths that were written from
/// something other than the index blob; they are never stamped.
///
/// The index is locked (`index.lock`) before it is read and replaced atomically, its checksum is
/// verified, and nothing is written if any step fails. On success, marks the Slot's `.git` with
/// [`STAT_TRUST_MARKER`].
pub(crate) fn sync_slot_index_stats(
    slot_dir: &Path,
    source: Option<&StatSource>,
    exclude: &HashSet<String>,
) -> Option<SyncReport> {
    let t0 = Instant::now();
    let slot_git = crate::slot_git_dir(slot_dir)?;
    let index_path = slot_git.join("index");
    if !index_path.is_file() {
        return None;
    }
    let lock = gix::lock::File::acquire_to_update_resource(
        &index_path,
        gix::lock::acquire::Fail::Immediately,
        None,
    )
    .ok()?;
    let mut index = gix::index::File::at(
        &index_path,
        gix::hash::Kind::Sha1,
        false,
        Default::default(),
    )
    .ok()?;
    let same_dir = source.is_some_and(|s| {
        std::fs::canonicalize(&s.dir).ok() == std::fs::canonicalize(slot_dir).ok()
    });

    // Pass 1: classify every entry using the stat source; collect inode identities.
    let decisions: Vec<(Decision, Option<(u64, u64)>)> = {
        let backing = index.path_backing();
        index
            .entries()
            .par_iter()
            .map(|entry| {
                if entry.stage() != Stage::Unconflicted
                    || entry.mode == Mode::COMMIT
                    || entry.mode == Mode::DIR
                    || entry.flags.intersects(
                        Flags::SKIP_WORKTREE | Flags::INTENT_TO_ADD | Flags::ASSUME_VALID,
                    )
                {
                    return (Decision::Keep, None);
                }
                let path = entry.path_in(backing);
                if std::str::from_utf8(path).is_ok_and(|p| exclude.contains(p)) {
                    return (Decision::Invalidate, None);
                }
                let Some(rel) = rel_path(path) else {
                    return (Decision::Invalidate, None);
                };
                let Some((slot_stat, meta)) = lstat(&slot_dir.join(rel)) else {
                    return (Decision::Invalidate, None);
                };
                if !kind_matches(entry.mode, &meta) {
                    return (Decision::Invalidate, None);
                }
                let identity = Some((meta.dev(), meta.ino()));
                let vouched = source.is_some_and(|s| {
                    source_vouches(s, same_dir, path, &entry.id, entry.mode, &slot_stat)
                });
                if vouched {
                    (Decision::Stamp(slot_stat), identity)
                } else {
                    (Decision::NeedHash(slot_stat), identity)
                }
            })
            .collect()
    };

    // Two entries resolving to one file (case-insensitive or normalizing file systems, hard
    // links) cannot both match their blobs by stat alone: never stamp either of them.
    let mut seen: HashMap<(u64, u64), u32> = HashMap::new();
    for (_, id) in &decisions {
        if let Some(id) = id {
            *seen.entry(*id).or_default() += 1;
        }
    }
    let collides = |id: &Option<(u64, u64)>| id.is_some_and(|id| seen.get(&id).copied() > Some(1));

    let needs_hash = decisions
        .iter()
        .any(|(d, id)| matches!(d, Decision::NeedHash(_)) && !collides(id));
    let hash_ok = needs_hash && raw_hash_is_gits_hash(slot_dir, &index);

    // Pass 2: content-check what the source could not vouch for.
    let finals: Vec<Decision> = {
        let backing = index.path_backing();
        index
            .entries()
            .par_iter()
            .zip(decisions.par_iter())
            .map(|(entry, (decision, id))| match *decision {
                Decision::Keep => Decision::Keep,
                _ if collides(id) => Decision::Invalidate,
                Decision::NeedHash(before) if hash_ok => {
                    let Some(full) = rel_path(entry.path_in(backing)).map(|r| slot_dir.join(r))
                    else {
                        return Decision::Invalidate;
                    };
                    let symlink = entry.mode == Mode::SYMLINK;
                    let matches = worktree_blob_id(&full, symlink, u64::from(before.size))
                        .is_some_and(|oid| oid == entry.id);
                    let unchanged = lstat(&full).is_some_and(|(after, _)| after == before);
                    if matches && unchanged {
                        Decision::Stamp(before)
                    } else {
                        Decision::Invalidate
                    }
                }
                Decision::NeedHash(_) => Decision::Invalidate,
                d => d,
            })
            .collect()
    };

    let mut report = SyncReport::default();
    for ((entry, decision), (first, _)) in index
        .entries_mut()
        .iter_mut()
        .zip(finals)
        .zip(decisions.iter())
    {
        match decision {
            Decision::Keep => {}
            Decision::Stamp(stat) => {
                entry.stat = stat;
                if matches!(first, Decision::Stamp(_)) {
                    report.from_source += 1;
                } else {
                    report.from_hash += 1;
                }
            }
            Decision::NeedHash(_) | Decision::Invalidate => {
                entry.stat = Stat::default();
                report.invalidated += 1;
            }
        }
    }

    let mut out = std::io::BufWriter::new(lock);
    index
        .write_to(&mut out, gix::index::write::Options::default())
        .ok()?;
    let lock = out.into_inner().ok()?;
    lock.commit().ok()?;
    let _ = std::fs::write(slot_git.join(STAT_TRUST_MARKER), b"1\n");
    crate::trace_slot_phase("index_stat_sync", t0);
    if std::env::var("VEPO_SLOT_TRACE").as_deref() == Ok("1") {
        eprintln!(
            "vepo-slot-index-stat-sync source={} hash={} invalidated={}",
            report.from_source, report.from_hash, report.invalidated
        );
    }
    Some(report)
}
