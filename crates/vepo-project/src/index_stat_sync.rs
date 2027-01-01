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
        let index = read_index(index_path)?;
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
    /// Used by base changes and the macOS sibling Slot clone.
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

/// gix File::at slices off a checksum before checking the length. Validate the very
/// bytes we decode, even if Git replaces the index while we're reading it.
fn read_index(path: &Path) -> Option<gix::index::File> {
    use std::io::Read;
    let mut file = std::fs::File::open(path).ok()?;
    let meta = file.metadata().ok()?;
    let kind = gix::hash::Kind::Sha1;
    if !meta.is_file() || meta.len() < 12 + kind.len_in_bytes() as u64 {
        return None;
    }
    let mut bytes = Vec::new();
    file.read_to_end(&mut bytes).ok()?;
    let (body, checksum) = bytes.split_at(bytes.len().checked_sub(kind.len_in_bytes())?);
    if body.len() < 12 {
        return None;
    }
    let mut hasher = gix::features::hash::hasher(kind);
    hasher.update(body);
    if hasher.digest().as_slice() != checksum {
        return None;
    }
    let (state, _) = gix::index::State::from_bytes(
        &bytes,
        meta.modified().ok()?.into(),
        kind,
        Default::default(),
    )
    .ok()?;
    // A split index would require opening another potentially truncated file.
    if state.link().is_some() {
        return None;
    }
    Some(gix::index::File::from_state(state, path))
}

/// Validate raw bytes before Path can normalize repeated separators and dot components.
fn valid_index_path(path: &[u8]) -> bool {
    path.split(|&b| b == b'/').all(|part| {
        !matches!(part, b"" | b"." | b"..")
            && !part.eq_ignore_ascii_case(b".git")
            && !part.contains(&0)
            && (!cfg!(windows) || !part.iter().any(|&b| matches!(b, b'\\' | b':')))
    })
}

/// Under the Slot reservation check each ancestor once, from the root down. Include
/// excluded and skipped entries because even those contribute attribute lookups.
fn checked_dirs<'a>(root: &Path, index: &'a gix::index::File) -> Option<HashSet<&'a Path>> {
    let mut dirs = HashSet::from([Path::new("")]);
    let mut pending = Vec::new();
    for entry in index.entries() {
        let path = entry.path(index);
        if !valid_index_path(path) {
            return None;
        }
        for dir in rel_path(path)?.ancestors().skip(1) {
            if !dirs.insert(dir) {
                break;
            }
            pending.push(dir);
        }
        for dir in pending.drain(..).rev() {
            match std::fs::symlink_metadata(root.join(dir)) {
                Ok(meta) if meta.is_dir() => {}
                Err(e) if e.kind() == std::io::ErrorKind::NotFound => {}
                _ => return None,
            }
        }
    }
    Some(dirs)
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

/// Format `"blob {size}\0"` into a stack buffer without heap allocation.
fn write_blob_header(out: &mut [u8; 32], size: u64) -> Option<usize> {
    use std::io::Write;
    let mut cursor = std::io::Cursor::new(&mut out[..]);
    write!(cursor, "blob {size}\0").ok()?;
    Some(cursor.position() as usize)
}

/// Git blob id of the file (or symlink) at `path`, or `None` if it cannot be read in full or its
/// byte length does not equal `size`.
fn worktree_blob_id(
    path: &Path,
    symlink: bool,
    size: u64,
    buf: &mut [u8],
) -> Option<gix::hash::ObjectId> {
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
        let mut hdr = [0u8; 32];
        let hdr_len = write_blob_header(&mut hdr, bytes.len() as u64)?;
        hasher.update(&hdr[..hdr_len]);
        hasher.update(&bytes);
        return Some(gix::hash::ObjectId::from_bytes_or_panic(&hasher.digest()));
    }
    let mut file = std::fs::File::open(path).ok()?;
    let mut hdr = [0u8; 32];
    let hdr_len = write_blob_header(&mut hdr, size)?;
    hasher.update(&hdr[..hdr_len]);
    let mut total: u64 = 0;
    loop {
        match std::io::Read::read(&mut file, buf) {
            Ok(0) => break,
            Ok(n) => {
                total = total.checked_add(n as u64)?;
                if total > size {
                    return None;
                }
                hasher.update(&buf[..n]);
            }
            Err(e) if e.kind() == std::io::ErrorKind::Interrupted => continue,
            Err(_) => return None,
        }
    }
    if total != size {
        return None;
    }
    Some(gix::hash::ObjectId::from_bytes_or_panic(&hasher.digest()))
}

/// True when a single `.gitattributes` attribute token can never cause Git's `convert_to_git()`
/// to transform working-tree bytes before hashing (e.g. `diff=cpp`, `binary`, `linguist-*`, or
/// explicitly unsetting `-text`/`-filter`). Any unknown attribute or content-transforming
/// attribute returns `false`.
fn attr_token_is_raw_safe(token: &str) -> bool {
    let (unset_or_unspec, rest) = if let Some(r) = token.strip_prefix('-') {
        (true, r)
    } else if let Some(r) = token.strip_prefix('!') {
        (true, r)
    } else {
        (false, token)
    };
    let (name, has_value) = match rest.split_once('=') {
        Some((n, _)) => (n, true),
        None => (rest, false),
    };
    if name.is_empty() {
        return false;
    }
    // Always harmless metadata / diff / merge attributes (never affect `convert_to_git()`).
    if matches!(
        name,
        "diff"
            | "merge"
            | "whitespace"
            | "export-ignore"
            | "export-subst"
            | "delta"
            | "encoding"
            | "conflict-marker-size"
    ) || name.starts_with("linguist-")
        || name.starts_with("gitlab-")
    {
        return true;
    }
    // Built-in Git macro `binary` expands to `-diff -merge -text`, which never transforms bytes.
    if name == "binary" && !unset_or_unspec && !has_value {
        return true;
    }
    // Explicitly unsetting or unspecifying a content-transforming attribute is safe when
    // `core.autocrlf` is off (checked separately).
    if unset_or_unspec
        && !has_value
        && matches!(
            name,
            "text" | "crlf" | "eol" | "ident" | "filter" | "working-tree-encoding"
        )
    {
        return true;
    }
    false
}

/// True when every non-comment line in a `.gitattributes` file contains only attributes that
/// cannot make Git's blob hash differ from the raw file bytes. Macro definitions (`[attr]...`),
/// quoted/escaped patterns, or any unknown attribute conservatively return `false`.
fn attributes_content_is_raw_safe(content: &str) -> bool {
    for raw_line in content.lines() {
        let stripped = raw_line.strip_suffix('\r').unwrap_or(raw_line);
        // Bare CR inside a line is treated as whitespace by Git's attribute parser; reject
        // conservatively rather than risking token-splitting divergence.
        if stripped.contains('\r') {
            return false;
        }
        let line = stripped.trim_start_matches([' ', '\t']);
        if line.is_empty() || line.starts_with('#') {
            continue;
        }
        if line.starts_with("[attr]") || line.starts_with('"') {
            return false;
        }
        let mut parts = line.split([' ', '\t']).filter(|s| !s.is_empty());
        let Some(pattern) = parts.next() else {
            continue;
        };
        if pattern.contains('\\') {
            return false;
        }
        for token in parts {
            if !attr_token_is_raw_safe(token) {
                return false;
            }
        }
    }
    true
}

/// Inspect an attributes file at `path`. If `must_exist` is `false`, a missing file is safe;
/// otherwise a missing file returns `false` (e.g. a tracked `.gitattributes` deleted on disk
/// causes Git to fall back to the index blob). Symlinks, non-regular files, files over 1 MiB, or
/// non-UTF-8 files conservatively return `false`.
fn attributes_file_is_raw_safe(path: &Path, must_exist: bool) -> bool {
    const MAX_ATTR_FILE_BYTES: u64 = 1024 * 1024;
    let meta = match std::fs::symlink_metadata(path) {
        Ok(m) => m,
        Err(e) if e.kind() == std::io::ErrorKind::NotFound => return !must_exist,
        Err(_) => return false,
    };
    if !meta.file_type().is_file() || meta.len() > MAX_ATTR_FILE_BYTES {
        return false;
    }
    let Ok(content) = std::fs::read_to_string(path) else {
        return false;
    };
    attributes_content_is_raw_safe(&content)
}

/// True when hashing the raw bytes of a working-tree file gives the same id Git computes for it,
/// i.e. no attribute file, end-of-line conversion or filter driver can apply in this Slot.
fn raw_hash_is_gits_hash(
    slot_dir: &Path,
    slot_git: &Path,
    index: &gix::index::File,
    attr_dirs: &HashSet<&Path>,
) -> bool {
    // Tracked .gitattributes must exist on disk or Git falls back to the index blob.
    for e in index.entries() {
        let p = e.path(index);
        let is_tracked_attr = p.eq_ignore_ascii_case(b".gitattributes")
            || (p.len() > 15 && p[p.len() - 15..].eq_ignore_ascii_case(b"/.gitattributes"));
        if is_tracked_attr {
            let Some(rel) = rel_path(p) else {
                return false;
            };
            if !attributes_file_is_raw_safe(&slot_dir.join(rel), true) {
                return false;
            }
        }
    }
    for dir in attr_dirs {
        let attr_path = slot_dir.join(dir).join(".gitattributes");
        if !attributes_file_is_raw_safe(&attr_path, false) {
            return false;
        }
    }
    if !attributes_file_is_raw_safe(&slot_git.join("info/attributes"), false) {
        return false;
    }
    let commondir_file = slot_git.join("commondir");
    if commondir_file.exists() {
        let Ok(raw) = std::fs::read_to_string(&commondir_file) else {
            return false;
        };
        let trimmed = raw.trim();
        if trimmed.is_empty() {
            return false;
        }
        let common_path = Path::new(trimmed);
        let common_git = if common_path.is_absolute() {
            common_path.to_path_buf()
        } else {
            slot_git.join(common_path)
        };
        if !attributes_file_is_raw_safe(&common_git.join("info/attributes"), false) {
            return false;
        }
    }
    let xdg = std::env::var_os("XDG_CONFIG_HOME")
        .filter(|v| !v.is_empty())
        .map(PathBuf::from)
        .or_else(|| {
            std::env::var_os("HOME")
                .filter(|v| !v.is_empty())
                .map(|h| PathBuf::from(h).join(".config"))
        });
    if xdg.is_some_and(|d| !attributes_file_is_raw_safe(&d.join("git/attributes"), false)) {
        return false;
    }
    // Without content-transforming attributes, filter drivers and `core.eol` never apply; only
    // `core.autocrlf` (or an attributes file named in config) can make Git's view of a file differ
    // from its raw bytes. Exit status 1 means neither is set; errors are treated as "maybe".
    match crate::slot_head::git_command()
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
    let mut index = read_index(&index_path)?;
    let attr_dirs = checked_dirs(slot_dir, &index)?;
    let same_dir = source.is_some_and(|s| {
        std::fs::canonicalize(&s.dir)
            .ok()
            .zip(std::fs::canonicalize(slot_dir).ok())
            .is_some_and(|(a, b)| a == b)
    });

    let source = source.filter(|s| same_dir || checked_dirs(&s.dir, &index).is_some());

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
    let hash_ok = needs_hash && raw_hash_is_gits_hash(slot_dir, &slot_git, &index, &attr_dirs);

    // Pass 2: content-check what the source could not vouch for.
    let finals: Vec<Decision> = {
        let backing = index.path_backing();
        index
            .entries()
            .par_iter()
            .zip(decisions.par_iter())
            .map_init(
                || vec![0u8; 64 * 1024],
                |buf, (entry, (decision, id))| match *decision {
                    Decision::Keep => Decision::Keep,
                    _ if collides(id) => Decision::Invalidate,
                    Decision::NeedHash(before) if hash_ok => {
                        let Some(full) = rel_path(entry.path_in(backing)).map(|r| slot_dir.join(r))
                        else {
                            return Decision::Invalidate;
                        };
                        let symlink = entry.mode == Mode::SYMLINK;
                        let matches = worktree_blob_id(&full, symlink, u64::from(before.size), buf)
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
                },
            )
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

#[cfg(test)]
mod tests {
    use super::*;
    use std::fs;
    use std::process::Command;

    fn git_ok(dir: &Path, args: &[&str]) -> String {
        let out = Command::new("git")
            .arg("-C")
            .arg(dir)
            .args(args)
            .output()
            .expect("git failed to spawn");
        assert!(
            out.status.success(),
            "git {:?} failed: {}",
            args,
            String::from_utf8_lossy(&out.stderr)
        );
        String::from_utf8_lossy(&out.stdout).into_owned()
    }

    fn init_repo(dir: &Path) {
        fs::create_dir_all(dir).unwrap();
        git_ok(dir, &["init", "-q", "-b", "main"]);
        git_ok(dir, &["config", "user.name", "Test"]);
        git_ok(dir, &["config", "user.email", "test@example.com"]);
        git_ok(dir, &["config", "core.autocrlf", "false"]);
    }

    #[test]
    fn truncated_index_never_panics_or_leaves_a_lock() {
        let tmp = tempfile::tempdir().unwrap();
        let slot = tmp.path();
        init_repo(slot);
        let path = slot.join(".git/index");
        for len in 0..32 {
            fs::write(&path, vec![1; len]).unwrap();
            assert!(StatSource::load(&path, slot).is_none());
            assert!(sync_slot_index_stats(slot, None, &HashSet::new()).is_none());
            assert!(!slot.join(".git/index.lock").exists());
            assert_eq!(fs::read(&path).unwrap(), vec![1; len]);
        }
    }

    #[test]
    fn reject_unsafe_components_before_path_normalization() {
        for path in [
            "",
            ".",
            "..",
            "/x",
            "a/../x",
            "a/./x",
            "a//x",
            "a/",
            "a/.GiT/config",
            "a\0b",
        ] {
            assert!(!valid_index_path(path.as_bytes()), "{path:?}");
        }
        assert!(valid_index_path(b".github/dir/.../a"));
    }

    #[test]
    fn checksummed_traversal_entry_cannot_escape_via_attribute_scan() {
        let tmp = tempfile::tempdir().unwrap();
        let slot = tmp.path().join("slot");
        init_repo(&slot);
        fs::create_dir(slot.join("ok")).unwrap();
        fs::write(slot.join("ok/file"), "data").unwrap();
        fs::write(slot.join("other"), "data").unwrap();
        git_ok(&slot, &["add", "-A"]);
        let path = slot.join(".git/index");
        let mut bytes = fs::read(&path).unwrap();
        let offset = bytes.windows(7).position(|w| w == b"ok/file").unwrap();
        bytes[offset..offset + 2].copy_from_slice(b"..");
        let cut = bytes.len() - 20;
        let (body, checksum) = bytes.split_at_mut(cut);
        let mut hasher = gix::features::hash::hasher(gix::hash::Kind::Sha1);
        hasher.update(body);
        checksum.copy_from_slice(&hasher.digest());
        fs::write(&path, &bytes).unwrap();
        assert!(read_index(&path).is_some());
        let exclude = HashSet::from(["../file".to_owned()]);
        assert!(sync_slot_index_stats(&slot, None, &exclude).is_none());
        assert_eq!(fs::read(path).unwrap(), bytes);
    }

    #[cfg(unix)]
    #[test]
    fn symlink_ancestor_blocks_sync_even_for_excluded_attribute_paths() {
        let tmp = tempfile::tempdir().unwrap();
        let slot = tmp.path().join("slot");
        init_repo(&slot);
        fs::create_dir_all(slot.join("a/b")).unwrap();
        fs::write(slot.join("a/b/.gitattributes"), "* diff=cpp\n").unwrap();
        fs::write(slot.join("file"), "content").unwrap();
        git_ok(&slot, &["add", "-A"]);
        let outside = tmp.path().join("outside");
        fs::rename(slot.join("a"), &outside).unwrap();
        std::os::unix::fs::symlink(&outside, slot.join("a")).unwrap();
        let index = slot.join(".git/index");
        let before = fs::read(&index).unwrap();
        for exclude in [
            HashSet::new(),
            HashSet::from(["a/b/.gitattributes".to_owned()]),
        ] {
            assert!(sync_slot_index_stats(&slot, None, &exclude).is_none());
            assert_eq!(fs::read(&index).unwrap(), before);
            assert!(!slot.join(".git/index.lock").exists());
        }
    }

    /// Reproduces the fresh-clone / invalid-host-index cliff on repos like the Linux kernel:
    /// when host `.git/index` has racy timestamps (mtime == index mtime) and the repo has a
    /// benign `.gitattributes` (e.g. `*.[ch] diff=cpp`, `*.rs diff=rust`), `sync_slot_index_stats`
    /// must verify and stamp the entries via parallel content hashing instead of invalidating all
    /// of them.
    #[test]
    fn fresh_clone_racy_host_index_with_benign_gitattributes_is_not_invalidated() {
        let tmp = tempfile::tempdir().unwrap();
        let host = tmp.path().join("host");
        let slot = tmp.path().join("slot");
        init_repo(&host);

        fs::write(
            host.join(".gitattributes"),
            "# SPDX-License-Identifier: GPL-2.0-only\n*.[ch] diff=cpp\n*.rs diff=rust\n*.png binary\n",
        )
        .unwrap();
        fs::write(host.join("main.c"), "int main(void) { return 0; }\n").unwrap();
        fs::write(host.join("lib.rs"), "pub fn f() -> i32 { 42 }\n").unwrap();
        git_ok(&host, &["add", "-A"]);
        git_ok(&host, &["commit", "-q", "-m", "init"]);

        // Simulate a fresh clone where host `.git/index` entries have racy timestamps equal to
        // the index mtime.
        let host_index_path = host.join(".git/index");
        let mut host_idx = gix::index::File::at(
            &host_index_path,
            gix::hash::Kind::Sha1,
            false,
            Default::default(),
        )
        .unwrap();
        let idx_ts = host_idx.timestamp();
        for entry in host_idx.entries_mut() {
            entry.stat.mtime = idx_ts.into();
            entry.stat.ctime = idx_ts.into();
        }
        host_idx
            .write(gix::index::write::Options::default())
            .unwrap();

        // Clone host into slot and initialize slot index via `git read-tree HEAD` (zeroed stats).
        init_repo(&slot);
        fs::copy(host.join(".gitattributes"), slot.join(".gitattributes")).unwrap();
        fs::copy(host.join("main.c"), slot.join("main.c")).unwrap();
        fs::copy(host.join("lib.rs"), slot.join("lib.rs")).unwrap();
        git_ok(&slot, &["add", "-A"]);
        git_ok(&slot, &["commit", "-q", "-m", "init"]);
        let head = git_ok(&slot, &["rev-parse", "HEAD"]);
        git_ok(&slot, &["read-tree", head.trim()]);

        let source = StatSource::load(&host_index_path, &host).unwrap();
        let report = sync_slot_index_stats(&slot, Some(&source), &HashSet::new()).unwrap();

        assert_eq!(
            report.invalidated, 0,
            "fresh clone with benign .gitattributes must not invalidate all entries: {report:?}"
        );
        assert_eq!(
            report.from_hash, 3,
            "racy host entries should be verified via content hash: {report:?}"
        );
        assert_eq!(git_ok(&slot, &["status", "--porcelain"]).trim(), "");
    }

    #[test]
    fn zeroed_host_index_with_benign_gitattributes_stamps_all_clean_entries() {
        let tmp = tempfile::tempdir().unwrap();
        let host = tmp.path().join("host");
        let slot = tmp.path().join("slot");
        init_repo(&host);

        fs::write(
            host.join(".gitattributes"),
            "*.c diff=cpp\n*.lock linguist-generated=true\n*.dat -text -filter\n",
        )
        .unwrap();
        fs::write(host.join("a.c"), "int a = 1;\n").unwrap();
        fs::write(host.join("b.dat"), "raw\r\nbytes\n").unwrap();
        git_ok(&host, &["add", "-A"]);
        git_ok(&host, &["commit", "-q", "-m", "init"]);

        // Zero all stat entries in host `.git/index` (invalid timestamps).
        let host_index_path = host.join(".git/index");
        let mut host_idx = gix::index::File::at(
            &host_index_path,
            gix::hash::Kind::Sha1,
            false,
            Default::default(),
        )
        .unwrap();
        for entry in host_idx.entries_mut() {
            entry.stat = Stat::default();
        }
        host_idx
            .write(gix::index::write::Options::default())
            .unwrap();

        init_repo(&slot);
        fs::copy(host.join(".gitattributes"), slot.join(".gitattributes")).unwrap();
        fs::copy(host.join("a.c"), slot.join("a.c")).unwrap();
        fs::copy(host.join("b.dat"), slot.join("b.dat")).unwrap();
        git_ok(&slot, &["add", "-A"]);
        git_ok(&slot, &["commit", "-q", "-m", "init"]);
        let head = git_ok(&slot, &["rev-parse", "HEAD"]);
        git_ok(&slot, &["read-tree", head.trim()]);

        let source = StatSource::load(&host_index_path, &host).unwrap();
        let report = sync_slot_index_stats(&slot, Some(&source), &HashSet::new()).unwrap();

        assert_eq!(report.from_source, 0);
        assert_eq!(report.from_hash, 3);
        assert_eq!(report.invalidated, 0);
        assert_eq!(git_ok(&slot, &["status", "--porcelain"]).trim(), "");
    }

    #[test]
    fn modified_slot_file_with_racy_host_index_and_benign_gitattributes_is_invalidated() {
        let tmp = tempfile::tempdir().unwrap();
        let slot = tmp.path().join("slot");
        init_repo(&slot);

        fs::write(slot.join(".gitattributes"), "*.c diff=cpp\n").unwrap();
        fs::write(slot.join("clean.c"), "int clean = 1;\n").unwrap();
        fs::write(slot.join("dirty.c"), "int dirty = 1;\n").unwrap();
        git_ok(&slot, &["add", "-A"]);
        git_ok(&slot, &["commit", "-q", "-m", "init"]);
        let head = git_ok(&slot, &["rev-parse", "HEAD"]);
        git_ok(&slot, &["read-tree", head.trim()]);

        // Overwrite `dirty.c` with same-length modified bytes.
        fs::write(slot.join("dirty.c"), "int dirty = 9;\n").unwrap();

        let report = sync_slot_index_stats(&slot, None, &HashSet::new()).unwrap();
        assert_eq!(report.from_hash, 2, "only clean files may be stamped");
        assert_eq!(report.invalidated, 1, "modified file must be invalidated");
        assert_eq!(
            git_ok(&slot, &["status", "--porcelain"]).trim(),
            "M dirty.c"
        );
    }

    #[test]
    fn content_transforming_gitattributes_disables_raw_hashing() {
        let unsafe_cases = [
            "*.txt text\n",
            "*.txt text=auto\n",
            "*.sh eol=lf\n",
            "*.bat eol=crlf\n",
            "*.txt crlf\n",
            "*.c ident\n",
            "*.bin filter=lfs\n",
            "*.txt working-tree-encoding=UTF-16\n",
            "[attr]mytext text\n*.txt mytext\n",
            "*.txt unknown-custom-attr\n",
            "\"a b.txt\" diff=cpp\n",
            "a\\ b.txt diff=cpp\n",
            "*.txt\rtext\n",
            "*.c diff=cpp\rtext\n",
            "*.png -binary\n",
            "*.png !binary\n",
        ];

        for content in unsafe_cases {
            assert!(
                !attributes_content_is_raw_safe(content),
                "must reject unsafe .gitattributes content: {content:?}"
            );
        }

        // End-to-end check: a repo with `*.txt text` must invalidate instead of raw-hashing.
        let tmp = tempfile::tempdir().unwrap();
        let slot = tmp.path().join("slot");
        init_repo(&slot);
        fs::write(slot.join(".gitattributes"), "*.txt text\n").unwrap();
        fs::write(slot.join("a.txt"), "hello\n").unwrap();
        git_ok(&slot, &["add", "-A"]);
        git_ok(&slot, &["commit", "-q", "-m", "init"]);
        let head = git_ok(&slot, &["rev-parse", "HEAD"]);
        git_ok(&slot, &["read-tree", head.trim()]);

        let report = sync_slot_index_stats(&slot, None, &HashSet::new()).unwrap();
        assert_eq!(
            report.from_hash, 0,
            "content-transforming .gitattributes must disable raw hashing: {report:?}"
        );
        assert_eq!(report.invalidated, 2);
    }

    #[test]
    fn nested_gitattributes_info_attributes_and_missing_tracked_are_checked() {
        let tmp = tempfile::tempdir().unwrap();
        let slot = tmp.path().join("slot");
        init_repo(&slot);
        fs::create_dir_all(slot.join("sub")).unwrap();
        fs::write(slot.join("sub/.gitattributes"), "*.c diff=cpp\n").unwrap();
        fs::write(slot.join("sub/a.c"), "int x;\n").unwrap();
        git_ok(&slot, &["add", "-A"]);
        git_ok(&slot, &["commit", "-q", "-m", "init"]);
        let head = git_ok(&slot, &["rev-parse", "HEAD"]);

        // 1. Benign nested `.gitattributes` allows raw hashing.
        git_ok(&slot, &["read-tree", head.trim()]);
        let report = sync_slot_index_stats(&slot, None, &HashSet::new()).unwrap();
        assert_eq!(report.from_hash, 2);
        assert_eq!(report.invalidated, 0);

        // 2. Content-transforming `.git/info/attributes` disables raw hashing.
        fs::create_dir_all(slot.join(".git/info")).unwrap();
        fs::write(slot.join(".git/info/attributes"), "*.c filter=custom\n").unwrap();
        git_ok(&slot, &["read-tree", head.trim()]);
        let report = sync_slot_index_stats(&slot, None, &HashSet::new()).unwrap();
        assert_eq!(report.from_hash, 0);
        assert_eq!(report.invalidated, 2);

        // 3. Benign `.git/info/attributes` allows raw hashing again.
        fs::write(
            slot.join(".git/info/attributes"),
            "# comment\n*.c diff=cpp\n",
        )
        .unwrap();
        git_ok(&slot, &["read-tree", head.trim()]);
        let report = sync_slot_index_stats(&slot, None, &HashSet::new()).unwrap();
        assert_eq!(report.from_hash, 2);
        assert_eq!(report.invalidated, 0);

        // 4. Missing tracked `sub/.gitattributes` on disk conservatively disables raw hashing.
        fs::remove_file(slot.join("sub/.gitattributes")).unwrap();
        git_ok(&slot, &["read-tree", head.trim()]);
        let report = sync_slot_index_stats(&slot, None, &HashSet::new()).unwrap();
        assert_eq!(report.from_hash, 0);
        assert_eq!(report.invalidated, 2);
    }

    #[test]
    fn untracked_nested_gitattributes_is_checked() {
        let tmp = tempfile::tempdir().unwrap();
        let slot = tmp.path().join("slot");
        init_repo(&slot);
        fs::create_dir_all(slot.join("a/b")).unwrap();
        fs::write(slot.join("a/b/file.txt"), "hello\n").unwrap();
        git_ok(&slot, &["add", "-A"]);
        git_ok(&slot, &["commit", "-q", "-m", "init"]);
        let head = git_ok(&slot, &["rev-parse", "HEAD"]);

        // Untracked nested `a/.gitattributes` with content-transforming attribute must disable
        // raw hashing even though it is not in the index.
        fs::write(slot.join("a/.gitattributes"), "*.txt text\n").unwrap();
        git_ok(&slot, &["read-tree", head.trim()]);
        let report = sync_slot_index_stats(&slot, None, &HashSet::new()).unwrap();
        assert_eq!(
            report.from_hash, 0,
            "untracked nested transforming .gitattributes must disable raw hashing: {report:?}"
        );
        assert_eq!(report.invalidated, 1);

        // Replacing it with benign attributes allows raw hashing.
        fs::write(slot.join("a/.gitattributes"), "*.txt diff=cpp\n").unwrap();
        git_ok(&slot, &["read-tree", head.trim()]);
        let report = sync_slot_index_stats(&slot, None, &HashSet::new()).unwrap();
        assert_eq!(report.from_hash, 1);
        assert_eq!(report.invalidated, 0);
    }
}
