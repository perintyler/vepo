use ignore::WalkBuilder;
use rayon::prelude::*;
use regex::Regex;
use serde::{Deserialize, Serialize};
use std::collections::{BTreeMap, BTreeSet};
use std::fs;
use std::path::{Path, PathBuf};
use std::process::Command;
use thiserror::Error;
use vepo_core::{
    validate_rel_path, CasStore, Delta, DeltaOp, OpKind, PathError, Provenance, StoreError,
    VepoStore,
};
use vepo_lift::ts_lift::{extract_file, LangKind};
use vepo_lift::{lift_file, project_file, LiftError};

#[derive(Debug, Error)]
pub enum DirectError {
    #[error("I/O error: {0}")]
    Io(#[from] std::io::Error),
    #[error("invalid path: {0}")]
    InvalidPath(#[from] PathError),
    #[error("lift error: {0}")]
    Lift(#[from] LiftError),
    #[error("store error: {0}")]
    Store(#[from] StoreError),
    #[error("invalid regex: {0}")]
    Regex(#[from] regex::Error),
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct GrepMatch {
    pub path: String,
    pub line_number: usize,
    pub line: String,
    pub from_delta: bool,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SymbolInfo {
    pub symbol: String,
    pub has_doc: bool,
    pub start_byte: usize,
    pub end_byte: usize,
}

/// A typed entry read from a Git commit tree (supports regular files, symlinks, and submodules).
#[derive(Debug, Clone)]
pub enum GitTreeEntry {
    File { bytes: Vec<u8>, executable: bool },
    Symlink { target: String },
    Submodule,
}

/// Read a batch of paths from `base_oid` through ONE in-process `gix` tree handle (zero subprocesses).
/// Returns `None` if the repo/commit cannot be opened via `gix`.
fn open_cached_gix_repo(repo_root: &Path) -> Option<gix::Repository> {
    use std::sync::{Mutex, OnceLock};
    static CACHE: OnceLock<Mutex<Option<(PathBuf, gix::ThreadSafeRepository)>>> = OnceLock::new();
    let cache = CACHE.get_or_init(|| Mutex::new(None));
    if let Ok(guard) = cache.lock() {
        if let Some((ref p, ref sync_repo)) = *guard {
            if p == repo_root {
                return Some(sync_repo.to_thread_local());
            }
        }
    }
    let repo = gix::open_opts(repo_root, gix::open::Options::isolated())
        .ok()
        .or_else(|| gix::open(repo_root).ok())?;
    let sync = repo.clone().into_sync();
    if let Ok(mut guard) = cache.lock() {
        *guard = Some((repo_root.to_path_buf(), sync));
    }
    Some(repo)
}

#[derive(Clone)]
enum MappedTrigram {
    Mmap(std::sync::Arc<memmap2::Mmap>),
    Heap(std::sync::Arc<Vec<u8>>),
}

impl std::ops::Deref for MappedTrigram {
    type Target = [u8];
    fn deref(&self) -> &[u8] {
        match self {
            Self::Mmap(m) => m,
            Self::Heap(v) => v,
        }
    }
}

fn read_cached_trigram_bytes(idx_path: &Path) -> Option<MappedTrigram> {
    use std::sync::{Arc, Mutex, OnceLock};
    type TriEntry = (PathBuf, MappedTrigram);
    static TRI_CACHE: OnceLock<Mutex<Option<TriEntry>>> = OnceLock::new();
    let cache = TRI_CACHE.get_or_init(|| Mutex::new(None));
    if let Ok(guard) = cache.lock() {
        if let Some((ref p, ref bytes)) = *guard {
            if p == idx_path && bytes.len() >= 4 && &bytes[0..4] == b"VTR4" {
                return Some(bytes.clone());
            }
        }
    }
    let mut file = fs::File::open(idx_path).ok()?;
    let len = file.metadata().ok()?.len();
    let raw = if len < 4 * 1024 * 1024 {
        use std::io::Read;
        let mut buf = Vec::with_capacity(len as usize);
        file.read_to_end(&mut buf).ok()?;
        MappedTrigram::Heap(Arc::new(buf))
    } else {
        // Safety: `.tri` files are written atomically via temp file + rename and never mutated in place.
        match unsafe { memmap2::Mmap::map(&file) } {
            Ok(m) => MappedTrigram::Mmap(Arc::new(m)),
            Err(_) => {
                use std::io::Read;
                let mut buf = Vec::with_capacity(len as usize);
                file.read_to_end(&mut buf).ok()?;
                MappedTrigram::Heap(Arc::new(buf))
            }
        }
    };
    if raw.len() >= 4 && &raw[0..4] == b"VTR4" {
        if let Ok(mut guard) = cache.lock() {
            *guard = Some((idx_path.to_path_buf(), raw.clone()));
        }
    }
    Some(raw)
}

fn walk_diff_trees(
    repo: &gix::Repository,
    prev_tree_id: Option<gix::ObjectId>,
    next_tree_id: Option<gix::ObjectId>,
    prefix: &str,
    out: &mut Vec<(String, Option<(gix::ObjectId, gix::objs::tree::EntryMode)>)>,
) -> Option<()> {
    if prev_tree_id == next_tree_id {
        return Some(());
    }
    let mut prev_map: BTreeMap<String, (gix::ObjectId, gix::objs::tree::EntryMode)> =
        BTreeMap::new();
    if let Some(pid) = prev_tree_id {
        let tree = repo.find_object(pid).ok()?.try_into_tree().ok()?;
        for entry_res in tree.iter() {
            let entry = entry_res.ok()?;
            let name = std::str::from_utf8(entry.filename()).ok()?.to_string();
            prev_map.insert(name, (entry.oid().to_owned(), entry.mode()));
        }
    }
    let mut next_map: BTreeMap<String, (gix::ObjectId, gix::objs::tree::EntryMode)> =
        BTreeMap::new();
    if let Some(nid) = next_tree_id {
        let tree = repo.find_object(nid).ok()?.try_into_tree().ok()?;
        for entry_res in tree.iter() {
            let entry = entry_res.ok()?;
            let name = std::str::from_utf8(entry.filename()).ok()?.to_string();
            next_map.insert(name, (entry.oid().to_owned(), entry.mode()));
        }
    }

    let mut all_names: BTreeSet<String> = BTreeSet::new();
    all_names.extend(prev_map.keys().cloned());
    all_names.extend(next_map.keys().cloned());

    for name in all_names {
        let path = if prefix.is_empty() {
            name.clone()
        } else {
            format!("{prefix}/{name}")
        };
        match (prev_map.get(&name).copied(), next_map.get(&name).copied()) {
            (Some((p_oid, p_mode)), None) => {
                if p_mode.is_tree() {
                    walk_diff_trees(repo, Some(p_oid), None, &path, out)?;
                } else {
                    out.push((path, None));
                }
            }
            (None, Some((n_oid, n_mode))) => {
                if n_mode.is_tree() {
                    walk_diff_trees(repo, None, Some(n_oid), &path, out)?;
                } else {
                    out.push((path, Some((n_oid, n_mode))));
                }
            }
            (Some((p_oid, p_mode)), Some((n_oid, n_mode))) => {
                if p_oid == n_oid && p_mode == n_mode {
                    continue;
                }
                match (p_mode.is_tree(), n_mode.is_tree()) {
                    (true, true) => {
                        walk_diff_trees(repo, Some(p_oid), Some(n_oid), &path, out)?;
                    }
                    (true, false) => {
                        walk_diff_trees(repo, Some(p_oid), None, &path, out)?;
                        out.push((path, Some((n_oid, n_mode))));
                    }
                    (false, true) => {
                        out.push((path.clone(), None));
                        walk_diff_trees(repo, None, Some(n_oid), &path, out)?;
                    }
                    (false, false) => {
                        out.push((path, Some((n_oid, n_mode))));
                    }
                }
            }
            (None, None) => {}
        }
    }
    Some(())
}

/// Diff two commit trees completely in-process via `gix`, skipping identical subtree OIDs in
/// O(changed paths) and reading changed blob objects directly by OID (parallelized on large diffs).
/// Returns `None` if either commit cannot be resolved via `gix`.
pub fn diff_git_trees(
    repo_root: &Path,
    prev_oid: &str,
    next_oid: &str,
) -> Option<Vec<(String, Option<GitTreeEntry>)>> {
    if prev_oid == next_oid {
        return Some(Vec::new());
    }
    let repo = open_cached_gix_repo(repo_root)?;
    let prev_id = gix::ObjectId::from_hex(prev_oid.as_bytes()).ok()?;
    let next_id = gix::ObjectId::from_hex(next_oid.as_bytes()).ok()?;
    let prev_tree = repo
        .find_object(prev_id)
        .ok()?
        .try_into_commit()
        .ok()?
        .tree_id()
        .ok()?
        .detach();
    let next_tree = repo
        .find_object(next_id)
        .ok()?
        .try_into_commit()
        .ok()?
        .tree_id()
        .ok()?
        .detach();

    let mut raw_diffs = Vec::new();
    walk_diff_trees(&repo, Some(prev_tree), Some(next_tree), "", &mut raw_diffs)?;

    let decode_entry = |local_repo: &gix::Repository,
                        item: &(String, Option<(gix::ObjectId, gix::objs::tree::EntryMode)>)|
     -> Option<(String, Option<GitTreeEntry>)> {
        let (path, opt) = item;
        let Some((oid, mode)) = *opt else {
            return Some((path.clone(), None));
        };
        if mode.is_link() {
            let blob = local_repo.find_object(oid).ok()?;
            Some((
                path.clone(),
                Some(GitTreeEntry::Symlink {
                    target: String::from_utf8_lossy(&blob.data).to_string(),
                }),
            ))
        } else if mode.is_blob() {
            let blob = local_repo.find_object(oid).ok()?;
            Some((
                path.clone(),
                Some(GitTreeEntry::File {
                    bytes: blob.data.to_vec(),
                    executable: mode.is_executable(),
                }),
            ))
        } else if mode.is_commit() {
            Some((path.clone(), Some(GitTreeEntry::Submodule)))
        } else {
            Some((path.clone(), None))
        }
    };

    if raw_diffs.len() < 64 {
        let mut out = Vec::with_capacity(raw_diffs.len());
        for item in &raw_diffs {
            out.push(decode_entry(&repo, item)?);
        }
        return Some(out);
    }

    let sync_repo = repo.into_sync();
    type DiffEntry = (String, Option<GitTreeEntry>);
    let chunks: Option<Vec<Vec<DiffEntry>>> = raw_diffs
        .par_chunks(64)
        .map(|chunk| {
            let local_repo = sync_repo.to_thread_local();
            let mut part = Vec::with_capacity(chunk.len());
            for item in chunk {
                part.push(decode_entry(&local_repo, item)?);
            }
            Some(part)
        })
        .collect();
    Some(chunks?.into_iter().flatten().collect())
}

pub fn read_entries_from_git_oid(
    repo_root: &Path,
    base_oid: &str,
    paths: &[String],
) -> Option<Vec<Option<GitTreeEntry>>> {
    let repo = open_cached_gix_repo(repo_root)?;
    let oid = gix::ObjectId::from_hex(base_oid.as_bytes()).ok()?;
    let tree_id = repo
        .find_object(oid)
        .ok()?
        .try_into_commit()
        .ok()?
        .tree_id()
        .ok()?
        .detach();
    if paths.len() < 64 {
        let tree = repo.find_object(tree_id).ok()?.try_into_tree().ok()?;
        let mut out = Vec::with_capacity(paths.len());
        for rel in paths {
            let entry = match tree.lookup_entry_by_path(rel).ok().flatten() {
                None => None,
                Some(e) => {
                    let mode = e.mode();
                    if mode.is_link() {
                        let blob = e.object().ok()?;
                        Some(GitTreeEntry::Symlink {
                            target: String::from_utf8_lossy(&blob.data).to_string(),
                        })
                    } else if mode.is_blob() {
                        let blob = e.object().ok()?;
                        Some(GitTreeEntry::File {
                            bytes: blob.data.to_vec(),
                            executable: mode.is_executable(),
                        })
                    } else if mode.is_commit() {
                        Some(GitTreeEntry::Submodule)
                    } else {
                        None
                    }
                }
            };
            out.push(entry);
        }
        return Some(out);
    }
    let sync_repo = repo.into_sync();
    let chunks: Option<Vec<Vec<Option<GitTreeEntry>>>> = paths
        .par_chunks(64)
        .map(|chunk| {
            let local_repo = sync_repo.to_thread_local();
            let tree = local_repo.find_object(tree_id).ok()?.try_into_tree().ok()?;
            let mut part = Vec::with_capacity(chunk.len());
            for rel in chunk {
                let entry = match tree.lookup_entry_by_path(rel).ok().flatten() {
                    None => None,
                    Some(e) => {
                        let mode = e.mode();
                        if mode.is_link() {
                            let blob = e.object().ok()?;
                            Some(GitTreeEntry::Symlink {
                                target: String::from_utf8_lossy(&blob.data).to_string(),
                            })
                        } else if mode.is_blob() {
                            let blob = e.object().ok()?;
                            Some(GitTreeEntry::File {
                                bytes: blob.data.to_vec(),
                                executable: mode.is_executable(),
                            })
                        } else if mode.is_commit() {
                            Some(GitTreeEntry::Submodule)
                        } else {
                            None
                        }
                    }
                };
                part.push(entry);
            }
            Some(part)
        })
        .collect();
    Some(chunks?.into_iter().flatten().collect())
}

/// Read a single file's exact bytes and executable bit from a Git commit OID (`base_oid`)
/// completely in-process via `gix` (zero subprocess spawns!), ignoring any uncommitted working-tree edits.
/// Returns `Ok(None)` if the path does not exist at `base_oid`.
fn read_file_from_gix_repo(
    repo: &gix::Repository,
    base_oid: &str,
    rel_path: &str,
) -> Option<Option<(Vec<u8>, bool)>> {
    let oid = gix::ObjectId::from_hex(base_oid.as_bytes()).ok()?;
    let obj = repo.find_object(oid).ok()?;
    let commit = obj.try_into_commit().ok()?;
    let tree = commit.tree().ok()?;
    if let Some(entry) = tree.lookup_entry_by_path(rel_path).ok().flatten() {
        let mode = entry.mode();
        if mode.is_blob() {
            let executable = mode.is_executable();
            let blob = entry.object().ok()?;
            return Some(Some((blob.data.to_vec(), executable)));
        }
        return Some(None);
    }
    // Check for mode-160000 gitlink (Git submodule) along any path prefix
    let parts: Vec<&str> = rel_path.split('/').collect();
    if parts.len() >= 2 {
        for split in 1..parts.len() {
            let sub_prefix = parts[..split].join("/");
            let sub_rest = parts[split..].join("/");
            if let Ok(Some(entry)) = tree.lookup_entry_by_path(&sub_prefix) {
                if entry.mode().is_commit() {
                    let sub_oid = entry.oid().to_hex().to_string();
                    let workdir = repo.work_dir().map(Path::to_path_buf);
                    let git_dir = repo.git_dir().to_path_buf();
                    let candidates = [
                        workdir.map(|w| w.join(&sub_prefix)),
                        Some(git_dir.join("modules").join(&sub_prefix)),
                    ];
                    for cand in candidates.into_iter().flatten() {
                        if let Some(sub_repo) =
                            gix::open_opts(&cand, gix::open::Options::isolated())
                                .ok()
                                .or_else(|| gix::open(&cand).ok())
                        {
                            if let Some(res) =
                                read_file_from_gix_repo(&sub_repo, &sub_oid, &sub_rest)
                            {
                                return Some(res);
                            }
                        }
                    }
                    return Some(None);
                }
            }
        }
    }
    Some(None)
}

fn path_matches_filters(path: &str, filters: &[String]) -> bool {
    if filters.is_empty() {
        return true;
    }
    filters.iter().any(|f| {
        path == f || (path.starts_with(f.as_str()) && path.as_bytes().get(f.len()) == Some(&b'/'))
    })
}

fn dir_may_match_filters(dir: &str, filters: &[String]) -> bool {
    if filters.is_empty() {
        return true;
    }
    filters.iter().any(|f| {
        f == dir
            || (f.starts_with(dir) && f.as_bytes().get(dir.len()) == Some(&b'/'))
            || (dir.starts_with(f.as_str()) && dir.as_bytes().get(f.len()) == Some(&b'/'))
    })
}

fn collect_gix_tree_blobs(
    repo: &gix::Repository,
    tree_id: gix::ObjectId,
    prefix: &str,
    filters: &[String],
    out: &mut BTreeMap<String, Option<gix::ObjectId>>,
) -> Option<()> {
    let tree = repo.find_object(tree_id).ok()?.try_into_tree().ok()?;
    for entry_res in tree.iter() {
        let entry = entry_res.ok()?;
        let name = std::str::from_utf8(entry.filename()).ok()?;
        let path = if prefix.is_empty() {
            name.to_string()
        } else {
            format!("{prefix}/{name}")
        };
        let mode = entry.mode();
        if mode.is_tree() {
            if dir_may_match_filters(&path, filters) {
                collect_gix_tree_blobs(repo, entry.oid().to_owned(), &path, filters, out)?;
            }
        } else if mode.is_blob() && path_matches_filters(&path, filters) {
            out.insert(path, Some(entry.oid().to_owned()));
        }
    }
    Some(())
}

fn pop_last_utf8_char(run: &mut Vec<u8>) {
    while let Some(&last) = run.last() {
        run.pop();
        if (last & 0xC0) != 0x80 {
            break;
        }
    }
}

// Extract literal 3-byte trigrams from a regex pattern for candidate-file pre-filtering.
// Soundness invariant: every returned trigram MUST appear in any string matched by `pattern`.
fn extract_query_trigrams(pattern: &str) -> Vec<[u8; 3]> {
    if pattern.contains("(?") {
        return Vec::new();
    }
    let mut trigrams = Vec::new();
    let mut run = Vec::new();
    let mut group_starts: Vec<usize> = Vec::new();
    let bytes = pattern.as_bytes();
    let mut i = 0;

    let flush_run = |run: &mut Vec<u8>, trigrams: &mut Vec<[u8; 3]>| {
        if run.len() >= 3 {
            for w in run.windows(3) {
                trigrams.push([w[0], w[1], w[2]]);
            }
        }
        run.clear();
    };

    while i < bytes.len() {
        let b = bytes[i];
        match b {
            b'|' => {
                // Alternation invalidates single-run required trigrams.
                return Vec::new();
            }
            b'[' => {
                flush_run(&mut run, &mut trigrams);
                i += 1;
                let mut depth = 1usize;
                if i < bytes.len() && bytes[i] == b'^' {
                    i += 1;
                }
                if i < bytes.len() && bytes[i] == b']' {
                    i += 1;
                }
                while i < bytes.len() && depth > 0 {
                    match bytes[i] {
                        b'\\' => {
                            i += 2;
                        }
                        b'[' => {
                            depth += 1;
                            i += 1;
                        }
                        b']' => {
                            depth -= 1;
                            i += 1;
                        }
                        _ => {
                            i += 1;
                        }
                    }
                }
                continue;
            }
            b'\\' => {
                // Conservatively flush `run` on any escape so regex escapes (\d, \w, \s, \b, \xNN, etc.)
                // never produce false trigrams.
                flush_run(&mut run, &mut trigrams);
                i += 1;
                if i < bytes.len() {
                    let esc = bytes[i];
                    i += 1;
                    if matches!(esc, b'x' | b'u' | b'U' | b'p' | b'P') {
                        if i < bytes.len() && bytes[i] == b'{' {
                            while i < bytes.len() && bytes[i] != b'}' {
                                i += 1;
                            }
                            if i < bytes.len() {
                                i += 1;
                            }
                        } else if esc == b'x' {
                            for _ in 0..2 {
                                if i < bytes.len() && bytes[i].is_ascii_hexdigit() {
                                    i += 1;
                                }
                            }
                        } else if esc == b'u' {
                            for _ in 0..4 {
                                if i < bytes.len() && bytes[i].is_ascii_hexdigit() {
                                    i += 1;
                                }
                            }
                        } else if esc == b'U' {
                            for _ in 0..8 {
                                if i < bytes.len() && bytes[i].is_ascii_hexdigit() {
                                    i += 1;
                                }
                            }
                        }
                    }
                }
                continue;
            }
            b'?' | b'*' => {
                pop_last_utf8_char(&mut run);
                flush_run(&mut run, &mut trigrams);
                i += 1;
                continue;
            }
            b'{' => {
                pop_last_utf8_char(&mut run);
                flush_run(&mut run, &mut trigrams);
                i += 1;
                while i < bytes.len() && bytes[i] != b'}' {
                    i += 1;
                }
                if i < bytes.len() {
                    i += 1;
                }
                continue;
            }
            b'(' => {
                flush_run(&mut run, &mut trigrams);
                group_starts.push(trigrams.len());
                i += 1;
                continue;
            }
            b')' => {
                flush_run(&mut run, &mut trigrams);
                if let Some(start) = group_starts.pop() {
                    if matches!(bytes.get(i + 1), Some(b'?') | Some(b'*') | Some(b'{')) {
                        trigrams.truncate(start);
                    }
                }
                i += 1;
                continue;
            }
            b'.' | b'+' | b'^' | b'$' | b']' | b'}' => {
                flush_run(&mut run, &mut trigrams);
                i += 1;
                continue;
            }
            _ => {
                run.push(b);
                i += 1;
            }
        }
    }
    flush_run(&mut run, &mut trigrams);
    trigrams.sort_unstable();
    trigrams.dedup();
    trigrams
}

fn trigram_index_path(repo_root: &Path, base_oid: &str) -> PathBuf {
    let canon = fs::canonicalize(repo_root).unwrap_or_else(|_| repo_root.to_path_buf());
    let mut h: u64 = 0xcbf29ce484222325;
    for b in canon.to_string_lossy().as_bytes() {
        h ^= *b as u64;
        h = h.wrapping_mul(0x100000001b3);
    }
    let repo_hash = format!("{h:016x}");
    let base = std::env::var_os("VEPO_INDEX_DIR")
        .map(PathBuf::from)
        .or_else(|| {
            std::env::var_os("HOME").map(|home| {
                PathBuf::from(home)
                    .join(".cache")
                    .join("vepo")
                    .join("indexes")
            })
        })
        .unwrap_or_else(|| std::env::temp_dir().join("vepo-indexes"));
    base.join(repo_hash)
        .join(format!("{}.tri", &base_oid[..base_oid.len().min(16)]))
}

#[inline]
fn encode_varint_u32(mut v: u32, out: &mut Vec<u8>) {
    while v >= 0x80 {
        out.push(((v as u8) & 0x7F) | 0x80);
        v >>= 7;
    }
    out.push(v as u8);
}

fn decode_varint_postings(raw: &[u8], off: usize, cnt: usize) -> Option<Vec<u32>> {
    let mut out = Vec::with_capacity(cnt);
    let mut pos = off;
    let mut acc: u32 = 0;
    for _ in 0..cnt {
        let mut shift = 0u32;
        let mut delta: u32 = 0;
        loop {
            let b = *raw.get(pos)?;
            pos += 1;
            delta |= ((b & 0x7F) as u32) << shift;
            if (b & 0x80) == 0 {
                break;
            }
            shift += 7;
            if shift >= 35 {
                return None;
            }
        }
        acc = acc.checked_add(delta)?;
        out.push(acc);
    }
    Some(out)
}

fn query_or_build_trigram_candidates(
    repo_root: &Path,
    base_oid: &str,
    repo: &gix::Repository,
    entries: &[(String, Option<gix::ObjectId>)],
    query_trigrams: &[[u8; 3]],
) -> Option<std::collections::HashSet<String>> {
    let idx_path = trigram_index_path(repo_root, base_oid);
    let need_build = !idx_path.is_file()
        || fs::File::open(&idx_path)
            .and_then(|mut f| {
                use std::io::Read;
                let mut magic = [0u8; 4];
                f.read_exact(&mut magic)?;
                Ok(magic != *b"VTR4")
            })
            .unwrap_or(true);
    if need_build {
        // VTR4 compact delta-varint binary trigram index (O(log N) binary-search directory, zero path decoding on miss):
        // Header (28B): [magic "VTR4"][n_files u32][file_offsets_off u32][n_tris u32][tri_dir_off u32][n_unindexed u32][unindexed_off u32]
        // File table:   [n_files * u32 offsets into file_blob][file_blob: (len u16, utf8)*]
        // Tri dir:      [n_tris * 12B sorted by tri: (tri 3B, pad 1B, posting_off u32, count u32)]
        // Postings:     [delta-varint encoded sorted u32 file IDs...]
        // Unindexed:    [n_unindexed * sorted u32 file IDs always unioned into query results]
        enum IndexedFile {
            Indexed(u32, Vec<u32>),
            Unindexed(u32),
            Binary,
        }
        let ts_repo = repo.clone().into_sync();
        let file_results: Vec<IndexedFile> = entries
            .par_iter()
            .enumerate()
            .map(|(idx, (_, oid_opt))| {
                let Some(oid) = *oid_opt else {
                    return IndexedFile::Unindexed(idx as u32);
                };
                let tl = ts_repo.to_thread_local();
                let Ok(obj) = tl.find_object(oid) else {
                    return IndexedFile::Unindexed(idx as u32);
                };
                let bytes = obj.data.as_slice();
                if bytes.contains(&0) {
                    return IndexedFile::Binary;
                }
                if bytes.len() > 2 * 1024 * 1024 {
                    return IndexedFile::Unindexed(idx as u32);
                }
                let mut tris: Vec<u32> = bytes
                    .windows(3)
                    .map(|w| ((w[0] as u32) << 16) | ((w[1] as u32) << 8) | (w[2] as u32))
                    .collect();
                tris.sort_unstable();
                tris.dedup();
                IndexedFile::Indexed(idx as u32, tris)
            })
            .collect();

        let total_pairs: usize = file_results
            .iter()
            .map(|r| match r {
                IndexedFile::Indexed(_, tris) => tris.len(),
                _ => 0,
            })
            .sum();
        let mut pairs: Vec<u64> = Vec::with_capacity(total_pairs);
        let mut unindexed_file_ids: Vec<u32> = Vec::new();
        for res in file_results {
            match res {
                IndexedFile::Indexed(fid, tris) => {
                    let fid64 = fid as u64;
                    for t in tris {
                        pairs.push(((t as u64) << 32) | fid64);
                    }
                }
                IndexedFile::Unindexed(fid) => {
                    unindexed_file_ids.push(fid);
                }
                IndexedFile::Binary => {}
            }
        }
        unindexed_file_ids.sort_unstable();
        pairs.par_sort_unstable();

        let n_files = entries.len() as u32;
        let n_unindexed = unindexed_file_ids.len() as u32;
        let file_offsets_off = 28u32;
        let file_blob_start = file_offsets_off + n_files * 4;
        let mut file_offsets: Vec<u32> = Vec::with_capacity(entries.len());
        let mut file_blob: Vec<u8> = Vec::with_capacity(entries.len() * 24);
        for (p, _) in entries {
            file_offsets.push(file_blob_start + file_blob.len() as u32);
            let pb = p.as_bytes();
            file_blob.extend_from_slice(&(pb.len() as u16).to_le_bytes());
            file_blob.extend_from_slice(pb);
        }
        let tri_dir_off = file_blob_start + file_blob.len() as u32;

        // Single linear pass over sorted (tri, fid) pairs to delta-varint encode postings
        let mut postings_blob: Vec<u8> = Vec::with_capacity(pairs.len() + pairs.len() / 4);
        let mut tri_entries: Vec<(u32, u32, u32)> = Vec::new();
        let mut i = 0usize;
        while i < pairs.len() {
            let tri = (pairs[i] >> 32) as u32;
            let rel_off = postings_blob.len() as u32;
            let mut prev_fid = 0u32;
            let mut cnt = 0u32;
            while i < pairs.len() && (pairs[i] >> 32) as u32 == tri {
                let fid = pairs[i] as u32;
                let delta = fid - prev_fid;
                encode_varint_u32(delta, &mut postings_blob);
                prev_fid = fid;
                cnt += 1;
                i += 1;
            }
            tri_entries.push((tri, rel_off, cnt));
        }
        drop(pairs);

        let n_tris = tri_entries.len() as u32;
        let postings_start = tri_dir_off + n_tris * 12;
        let unindexed_off = postings_start + postings_blob.len() as u32;

        let mut buf: Vec<u8> =
            Vec::with_capacity(unindexed_off as usize + unindexed_file_ids.len() * 4);
        buf.extend_from_slice(b"VTR4");
        buf.extend_from_slice(&n_files.to_le_bytes());
        buf.extend_from_slice(&file_offsets_off.to_le_bytes());
        buf.extend_from_slice(&n_tris.to_le_bytes());
        buf.extend_from_slice(&tri_dir_off.to_le_bytes());
        buf.extend_from_slice(&n_unindexed.to_le_bytes());
        buf.extend_from_slice(&unindexed_off.to_le_bytes());
        for off in file_offsets {
            buf.extend_from_slice(&off.to_le_bytes());
        }
        buf.extend_from_slice(&file_blob);
        for (tri, rel_off, cnt) in tri_entries {
            let b = [(tri >> 16) as u8, (tri >> 8) as u8, tri as u8];
            buf.extend_from_slice(&b);
            buf.push(0);
            buf.extend_from_slice(&(postings_start + rel_off).to_le_bytes());
            buf.extend_from_slice(&cnt.to_le_bytes());
        }
        buf.extend_from_slice(&postings_blob);
        for fid in unindexed_file_ids {
            buf.extend_from_slice(&fid.to_le_bytes());
        }

        if let Some(parent) = idx_path.parent() {
            let _ = fs::create_dir_all(parent);
        }
        let tmp_p = idx_path.with_extension(format!("tri.tmp-{}", std::process::id()));
        if fs::write(&tmp_p, &buf).is_ok() {
            let _ = fs::rename(&tmp_p, &idx_path);
        }
        return query_trigram_bytes(&buf, query_trigrams);
    }

    let raw = read_cached_trigram_bytes(&idx_path)?;
    query_trigram_bytes(&raw, query_trigrams)
}

fn query_trigram_bytes(
    raw: &[u8],
    query_trigrams: &[[u8; 3]],
) -> Option<std::collections::HashSet<String>> {
    if raw.len() < 28 || &raw[0..4] != b"VTR4" {
        return None;
    }
    let n_files = u32::from_le_bytes(raw[4..8].try_into().ok()?) as usize;
    let file_offsets_off = u32::from_le_bytes(raw[8..12].try_into().ok()?) as usize;
    let n_tris = u32::from_le_bytes(raw[12..16].try_into().ok()?) as usize;
    let tri_dir_off = u32::from_le_bytes(raw[16..20].try_into().ok()?) as usize;
    let n_unindexed = u32::from_le_bytes(raw[20..24].try_into().ok()?) as usize;
    let unindexed_off = u32::from_le_bytes(raw[24..28].try_into().ok()?) as usize;
    if tri_dir_off + n_tris * 12 > raw.len() || unindexed_off + n_unindexed * 4 > raw.len() {
        return None;
    }

    let read_u32_list = |off: usize, cnt: usize| -> Option<Vec<u32>> {
        if off + cnt * 4 > raw.len() {
            return None;
        }
        let mut out = Vec::with_capacity(cnt);
        for k in 0..cnt {
            let p = off + k * 4;
            out.push(u32::from_le_bytes(raw[p..p + 4].try_into().ok()?));
        }
        Some(out)
    };

    // O(log N) binary search per query trigram directly on raw bytes — 0 file strings decoded on miss!
    let mut posting_ranges: Vec<(usize, usize)> = Vec::with_capacity(query_trigrams.len());
    let mut all_found = true;
    for &qt in query_trigrams {
        let mut lo = 0usize;
        let mut hi = n_tris;
        let mut found: Option<(usize, usize)> = None;
        while lo < hi {
            let mid = lo + (hi - lo) / 2;
            let rec = tri_dir_off + mid * 12;
            let tri = [raw[rec], raw[rec + 1], raw[rec + 2]];
            match tri.cmp(&qt) {
                std::cmp::Ordering::Equal => {
                    let p_off = u32::from_le_bytes(raw[rec + 4..rec + 8].try_into().ok()?) as usize;
                    let cnt = u32::from_le_bytes(raw[rec + 8..rec + 12].try_into().ok()?) as usize;
                    found = Some((p_off, cnt));
                    break;
                }
                std::cmp::Ordering::Less => lo = mid + 1,
                std::cmp::Ordering::Greater => hi = mid,
            }
        }
        if let Some(range) = found {
            posting_ranges.push(range);
        } else {
            all_found = false;
            break;
        }
    }

    let mut acc: Vec<u32> = if all_found && !posting_ranges.is_empty() {
        // Intersect smallest posting list first (decoding only matched query trigram lists)
        posting_ranges.sort_unstable_by_key(|&(_, cnt)| cnt);
        let mut cur = decode_varint_postings(raw, posting_ranges[0].0, posting_ranges[0].1)?;
        for &(off, cnt) in &posting_ranges[1..] {
            let next = decode_varint_postings(raw, off, cnt)?;
            let mut merged = Vec::with_capacity(cur.len().min(next.len()));
            let (mut i, mut j) = (0usize, 0usize);
            while i < cur.len() && j < next.len() {
                match cur[i].cmp(&next[j]) {
                    std::cmp::Ordering::Equal => {
                        merged.push(cur[i]);
                        i += 1;
                        j += 1;
                    }
                    std::cmp::Ordering::Less => i += 1,
                    std::cmp::Ordering::Greater => j += 1,
                }
            }
            cur = merged;
            if cur.is_empty() {
                break;
            }
        }
        cur
    } else {
        Vec::new()
    };

    // Always union unindexed file IDs (e.g. > 2 MiB text files) so they are never dropped.
    if n_unindexed > 0 {
        acc.extend(read_u32_list(unindexed_off, n_unindexed)?);
    }
    if acc.is_empty() {
        return Some(std::collections::HashSet::new());
    }

    // Decode ONLY the surviving candidate file paths in O(1) each
    let mut out = std::collections::HashSet::with_capacity(acc.len());
    for id in acc {
        let idx = id as usize;
        if idx >= n_files {
            continue;
        }
        let o_pos = file_offsets_off + idx * 4;
        let f_off = u32::from_le_bytes(raw.get(o_pos..o_pos + 4)?.try_into().ok()?) as usize;
        let len = u16::from_le_bytes(raw.get(f_off..f_off + 2)?.try_into().ok()?) as usize;
        if let Ok(s) = std::str::from_utf8(raw.get(f_off + 2..f_off + 2 + len)?) {
            out.insert(s.to_string());
        }
    }
    Some(out)
}

pub fn read_file_from_git_oid(
    repo_root: &Path,
    base_oid: &str,
    rel_path: &str,
) -> Result<Option<(Vec<u8>, bool)>, DirectError> {
    if let Some(repo) = open_cached_gix_repo(repo_root) {
        if let Some(res) = read_file_from_gix_repo(&repo, base_oid, rel_path) {
            return Ok(res);
        }
    }

    // Fallback to `git` plumbing if `gix` cannot open an exotic repo layout
    let ls = Command::new("git")
        .arg("-C")
        .arg(repo_root)
        .args(["ls-tree", base_oid, "--", rel_path])
        .output()?;
    if !ls.status.success() {
        return Ok(None);
    }
    let line = String::from_utf8_lossy(&ls.stdout);
    let line = line.trim();
    if line.is_empty() {
        return Ok(None);
    }
    let meta_part = line.split('\t').next().unwrap_or("");
    let mut parts = meta_part.split_whitespace();
    let mode = parts.next().unwrap_or("");
    let kind = parts.next().unwrap_or("");
    let blob_oid = parts.next().unwrap_or("");
    if kind != "blob" || blob_oid.is_empty() {
        return Ok(None);
    }
    let executable = mode == "100755";
    let cat = Command::new("git")
        .arg("-C")
        .arg(repo_root)
        .args(["cat-file", "blob", blob_oid])
        .output()?;
    if !cat.status.success() {
        return Ok(None);
    }
    Ok(Some((cat.stdout, executable)))
}

fn can_use_git_base(repo_root: &Path, base_oid: Option<&str>) -> bool {
    matches!(
        base_oid,
        Some(oid) if !oid.is_empty() && oid != "UNBORN" && oid != "0000" && repo_root.join(".git").exists()
    )
}

/// Read the authoritative Base version of `rel_path` (from `base_oid` in Git if available,
/// otherwise falling back to the filesystem for non-Git / unborn repos).
pub fn read_base_file(
    repo_root: &Path,
    base_oid: Option<&str>,
    rel_path: &str,
) -> Result<Option<(Vec<u8>, bool)>, DirectError> {
    let rel_path = validate_rel_path(rel_path)?;
    if can_use_git_base(repo_root, base_oid) {
        return read_file_from_git_oid(repo_root, base_oid.unwrap(), &rel_path);
    }
    let full = repo_root.join(&rel_path);
    if full.is_file() {
        Ok(Some((fs::read(&full)?, is_executable(&full))))
    } else {
        Ok(None)
    }
}

/// Zero-checkout virtual view over `Base(git_oid) ⊕ Δ`.
/// Reads, greps, globs, and symbol-queries run directly in memory without touching or reading
/// uncommitted local edits in the host working tree.
pub struct VirtualView<'a> {
    repo_root: PathBuf,
    base_oid: Option<String>,
    ops_by_path: BTreeMap<String, Vec<DeltaOp>>,
    cas: &'a CasStore,
}

impl<'a> VirtualView<'a> {
    pub fn for_delta(repo_root: impl AsRef<Path>, delta: &Delta, cas: &'a CasStore) -> Self {
        Self::new_with_base(repo_root, Some(delta.base.git_oid.clone()), &delta.ops, cas)
    }

    pub fn new(repo_root: impl AsRef<Path>, ops: &[DeltaOp], cas: &'a CasStore) -> Self {
        Self::new_with_base(repo_root, None, ops, cas)
    }

    pub fn new_with_base(
        repo_root: impl AsRef<Path>,
        base_oid: Option<String>,
        ops: &[DeltaOp],
        cas: &'a CasStore,
    ) -> Self {
        let mut ops_by_path: BTreeMap<String, Vec<DeltaOp>> = BTreeMap::new();
        for op in ops {
            ops_by_path
                .entry(op.path.clone())
                .or_default()
                .push(op.clone());
        }
        Self {
            repo_root: repo_root.as_ref().to_path_buf(),
            base_oid,
            ops_by_path,
            cas,
        }
    }

    pub fn repo_root(&self) -> &Path {
        &self.repo_root
    }

    pub fn base_oid(&self) -> Option<&str> {
        self.base_oid.as_deref()
    }

    /// Returns `Some(target)` if `rel_path` is projected as a symlink (`OpKind::PutSymlink`) in this view.
    pub fn symlink_target(&self, rel_path: &str) -> Option<String> {
        let ops = self.ops_by_path.get(rel_path)?;
        let mut target: Option<String> = None;
        for op in ops {
            match &op.op {
                vepo_core::OpKind::PutSymlink { target: t } => target = Some(t.clone()),
                vepo_core::OpKind::DeleteFile | vepo_core::OpKind::PutBlob { .. } => target = None,
                _ => {}
            }
        }
        target
    }

    pub fn touched_paths(&self) -> Vec<String> {
        self.ops_by_path.keys().cloned().collect()
    }

    /// Read a file as seen in `Base(git_oid) ⊕ Δ` (following `RenameFile { from }` ops!).
    /// Returns `Ok(None)` if absent or deleted.
    pub fn read_file(&self, rel_path: &str) -> Result<Option<(Vec<u8>, bool)>, DirectError> {
        let rel_path = validate_rel_path(rel_path)?;

        if let Some(ops) = self.ops_by_path.get(&rel_path) {
            // Check if this path is the destination of a `RenameFile { from }`
            let mut source_path = rel_path.as_str();
            let mut remaining_ops: Vec<DeltaOp> = Vec::new();
            for op in ops {
                if let OpKind::RenameFile { from } = &op.op {
                    source_path = from.as_str();
                } else {
                    remaining_ops.push(op.clone());
                }
            }
            let base_entry =
                read_base_file(&self.repo_root, self.base_oid.as_deref(), source_path)?;
            let (base_bytes, base_exec) = match base_entry {
                Some((b, e)) => (Some(b), e),
                None => (None, false),
            };
            if remaining_ops.is_empty() {
                return Ok(base_bytes.map(|b| (b, base_exec)));
            }
            return Ok(project_file(
                &rel_path,
                base_bytes.as_deref(),
                base_exec,
                &remaining_ops,
                self.cas,
            )?);
        }

        let base_entry = read_base_file(&self.repo_root, self.base_oid.as_deref(), &rel_path)?;
        Ok(base_entry)
    }

    /// List all files in `Base(git_oid) ⊕ Δ` (overlaying creates/deletes from `Δ`).
    pub fn list_files(&self) -> Result<Vec<String>, DirectError> {
        let mut files = BTreeSet::new();

        if can_use_git_base(&self.repo_root, self.base_oid.as_deref()) {
            let out = Command::new("git")
                .arg("-C")
                .arg(&self.repo_root)
                .args([
                    "ls-tree",
                    "-r",
                    "--name-only",
                    self.base_oid.as_deref().unwrap(),
                ])
                .output()?;
            if out.status.success() {
                for line in String::from_utf8_lossy(&out.stdout).lines() {
                    if !line.is_empty() {
                        files.insert(line.to_string());
                    }
                }
            }
        } else {
            let walker = WalkBuilder::new(&self.repo_root)
                .hidden(false)
                .git_ignore(true)
                .git_global(false)
                .filter_entry(|e| {
                    let name = e.file_name().to_string_lossy();
                    name != ".git" && name != ".vepo" && name != "node_modules" && name != "target"
                })
                .build();

            for entry in walker.flatten() {
                if entry.file_type().map(|t| t.is_file()).unwrap_or(false) {
                    if let Ok(rel) = entry.path().strip_prefix(&self.repo_root) {
                        files.insert(rel.to_string_lossy().replace('\\', "/"));
                    }
                }
            }
        }

        // Overlay Delta creates and deletes
        for (path, ops) in &self.ops_by_path {
            if ops.iter().any(|o| matches!(o.op, OpKind::DeleteFile)) {
                files.remove(path);
            } else {
                files.insert(path.clone());
            }
        }

        Ok(files.into_iter().collect())
    }

    fn read_file_with_repo(
        &self,
        repo: Option<&gix::Repository>,
        rel_path: &str,
    ) -> Result<Option<(Vec<u8>, bool)>, DirectError> {
        let rel_path = validate_rel_path(rel_path)?;
        if let Some(ops) = self.ops_by_path.get(&rel_path) {
            let mut source_path = rel_path.as_str();
            let mut remaining_ops: Vec<DeltaOp> = Vec::new();
            for op in ops {
                if let OpKind::RenameFile { from } = &op.op {
                    source_path = from.as_str();
                } else {
                    remaining_ops.push(op.clone());
                }
            }
            let base_entry = if let (Some(r), Some(oid)) = (repo, self.base_oid.as_deref()) {
                match read_file_from_gix_repo(r, oid, source_path) {
                    Some(res) => res,
                    None => read_base_file(&self.repo_root, self.base_oid.as_deref(), source_path)?,
                }
            } else {
                read_base_file(&self.repo_root, self.base_oid.as_deref(), source_path)?
            };
            let (base_bytes, base_exec) = match base_entry {
                Some((b, e)) => (Some(b), e),
                None => (None, false),
            };
            if remaining_ops.is_empty() {
                return Ok(base_bytes.map(|b| (b, base_exec)));
            }
            return Ok(project_file(
                &rel_path,
                base_bytes.as_deref(),
                base_exec,
                &remaining_ops,
                self.cas,
            )?);
        }
        if let (Some(r), Some(oid)) = (repo, self.base_oid.as_deref()) {
            if let Some(res) = read_file_from_gix_repo(r, oid, &rel_path) {
                return Ok(res);
            }
        }
        read_base_file(&self.repo_root, self.base_oid.as_deref(), &rel_path)
    }

    fn scan_grep_entry(
        &self,
        repo: Option<&gix::Repository>,
        rel: &str,
        blob_oid: Option<gix::ObjectId>,
        re: &Regex,
    ) -> Option<Vec<GrepMatch>> {
        let from_delta = self.ops_by_path.contains_key(rel);
        let bytes = if from_delta {
            self.read_file_with_repo(repo, rel).ok()??.0
        } else if let (Some(r), Some(oid)) = (repo, blob_oid) {
            r.find_object(oid).ok()?.data.to_vec()
        } else {
            self.read_file_with_repo(repo, rel).ok()??.0
        };
        let text = std::str::from_utf8(&bytes).ok()?;
        let mut local = Vec::new();
        for (idx, line) in text.lines().enumerate() {
            if re.is_match(line) {
                local.push(GrepMatch {
                    path: rel.to_string(),
                    line_number: idx + 1,
                    line: line.to_string(),
                    from_delta,
                });
            }
        }
        if local.is_empty() {
            None
        } else {
            Some(local)
        }
    }

    /// Parallel zero-checkout regex grep over `Base(git_oid) ⊕ Δ`.
    /// Walks the pinned Git tree once to obtain `(path, blob_oid)` pairs, reuses one `gix`
    /// reader per worker thread, projects only delta-touched paths, and stops early in
    /// path-ordered batches as soon as `max_matches` is reached.
    pub fn grep(&self, pattern: &str, max_matches: usize) -> Result<Vec<GrepMatch>, DirectError> {
        self.grep_in_paths(pattern, max_matches, &[])
    }

    pub fn grep_in_paths(
        &self,
        pattern: &str,
        max_matches: usize,
        path_filters: &[String],
    ) -> Result<Vec<GrepMatch>, DirectError> {
        if max_matches == 0 {
            return Ok(Vec::new());
        }
        let re = Regex::new(pattern)?;

        let norm_filters: Vec<String> = path_filters
            .iter()
            .map(|f| f.trim_start_matches("./").trim_end_matches('/').to_string())
            .filter(|f| !f.is_empty())
            .collect();

        // Warm trigram fast-path: if a `.tri` index already exists for `base_oid`, intersect
        // postings BEFORE opening `gix` or walking the Git tree (works for broad & scoped grep!).
        let mut main_repo: Option<gix::Repository> = None;
        if let Some(base_oid_str) = self.base_oid.as_deref() {
            if base_oid_str.len() == 40 {
                let q_tris = extract_query_trigrams(pattern);
                if !q_tris.is_empty() {
                    let idx_path = trigram_index_path(&self.repo_root, base_oid_str);
                    if let Some(raw) = read_cached_trigram_bytes(&idx_path) {
                        if let Some(cands) = query_trigram_bytes(&raw, &q_tris) {
                            let mut fast_paths: BTreeSet<String> = BTreeSet::new();
                            for p in cands {
                                if path_matches_filters(&p, &norm_filters) {
                                    fast_paths.insert(p);
                                }
                            }
                            for (path, ops) in &self.ops_by_path {
                                if !path_matches_filters(path, &norm_filters) {
                                    continue;
                                }
                                if ops.iter().any(|o| matches!(o.op, OpKind::DeleteFile)) {
                                    fast_paths.remove(path);
                                } else {
                                    fast_paths.insert(path.clone());
                                }
                            }
                            if fast_paths.is_empty() {
                                return Ok(Vec::new());
                            }
                            let repo = open_cached_gix_repo(&self.repo_root);
                            let mut matches = Vec::new();
                            for rel in fast_paths {
                                if let Some(local) =
                                    self.scan_grep_entry(repo.as_ref(), &rel, None, &re)
                                {
                                    matches.extend(local);
                                    if matches.len() >= max_matches {
                                        matches.truncate(max_matches);
                                        return Ok(matches);
                                    }
                                }
                            }
                            return Ok(matches);
                        }
                    }
                }
            }
        }
        if can_use_git_base(&self.repo_root, self.base_oid.as_deref()) {
            main_repo = open_cached_gix_repo(&self.repo_root);
        }

        let mut tree_entries: BTreeMap<String, Option<gix::ObjectId>> = BTreeMap::new();
        let mut used_gix_tree = false;
        if let (Some(repo), Some(base_oid_str)) = (&main_repo, self.base_oid.as_deref()) {
            if let Ok(oid) = gix::ObjectId::from_hex(base_oid_str.as_bytes()) {
                if let Ok(obj) = repo.find_object(oid) {
                    if let Ok(commit) = obj.try_into_commit() {
                        if let Ok(tree_id) = commit.tree_id() {
                            if collect_gix_tree_blobs(
                                repo,
                                tree_id.detach(),
                                "",
                                &norm_filters,
                                &mut tree_entries,
                            )
                            .is_some()
                            {
                                used_gix_tree = true;
                            }
                        }
                    }
                }
            }
        }

        let base_tree_entries: Vec<(String, Option<gix::ObjectId>)> =
            if used_gix_tree && norm_filters.is_empty() {
                tree_entries.iter().map(|(k, v)| (k.clone(), *v)).collect()
            } else {
                Vec::new()
            };

        if used_gix_tree {
            for (path, ops) in &self.ops_by_path {
                if !path_matches_filters(path, &norm_filters) {
                    continue;
                }
                if ops.iter().any(|o| matches!(o.op, OpKind::DeleteFile)) {
                    tree_entries.remove(path);
                } else {
                    tree_entries.entry(path.clone()).or_insert(None);
                }
            }
        } else {
            for p in self.list_files()? {
                if path_matches_filters(&p, &norm_filters) {
                    tree_entries.insert(p, None);
                }
            }
        }

        let mut entries: Vec<(String, Option<gix::ObjectId>)> = tree_entries.into_iter().collect();

        // Shared per-base_oid trigram pre-filter for broad full-repo searches (>= 200 files),
        // always built from the immutable base tree (never filtered by a Delta's deletes).
        if norm_filters.is_empty() && base_tree_entries.len() >= 200 {
            if let (Some(repo), Some(base_oid_str)) = (&main_repo, self.base_oid.as_deref()) {
                let q_tris = extract_query_trigrams(pattern);
                if !q_tris.is_empty() {
                    if let Some(cands) = query_or_build_trigram_candidates(
                        &self.repo_root,
                        base_oid_str,
                        repo,
                        &base_tree_entries,
                        &q_tris,
                    ) {
                        entries
                            .retain(|(p, _)| cands.contains(p) || self.ops_by_path.contains_key(p));
                    }
                }
            }
        }
        let mut matches: Vec<GrepMatch> = Vec::new();
        let mut offset = 0usize;

        // Fast path for small `--max` (e.g. `--max 1`): scan a small prefix sequentially using
        // the already-open `gix` handle so early hits finish in 1 blob read without Rayon overhead.
        if max_matches <= 32 {
            let prefix_end = entries.len().min(16);
            for (rel, oid) in &entries[..prefix_end] {
                if let Some(local) = self.scan_grep_entry(main_repo.as_ref(), rel, *oid, &re) {
                    matches.extend(local);
                    if matches.len() >= max_matches {
                        matches.truncate(max_matches);
                        return Ok(matches);
                    }
                }
            }
            offset = prefix_end;
        }

        // Share one memory-mapped packfile ODB across all Rayon worker threads.
        let sync_repo = main_repo.map(|r| r.into_sync());
        const BATCH_SIZE: usize = 256;
        while offset < entries.len() && matches.len() < max_matches {
            let end = (offset + BATCH_SIZE).min(entries.len());
            let slice = &entries[offset..end];
            let mut batch_hits: Vec<(usize, Vec<GrepMatch>)> = slice
                .par_iter()
                .enumerate()
                .map_init(
                    || sync_repo.as_ref().map(|sr| sr.to_thread_local()),
                    |worker_repo, (idx, (rel, oid))| {
                        self.scan_grep_entry(worker_repo.as_ref(), rel, *oid, &re)
                            .map(|local| (idx, local))
                    },
                )
                .flatten()
                .collect();
            batch_hits.sort_by_key(|(idx, _)| *idx);
            for (_, local) in batch_hits {
                matches.extend(local);
                if matches.len() >= max_matches {
                    matches.truncate(max_matches);
                    return Ok(matches);
                }
            }
            offset = end;
        }

        matches.truncate(max_matches);
        Ok(matches)
    }

    /// Extract top-level symbols for a virtual file using Tree-sitter.
    pub fn symbols(&self, rel_path: &str) -> Result<Vec<SymbolInfo>, DirectError> {
        let rel_path = validate_rel_path(rel_path)?;
        let Some(lang) = LangKind::from_path(&rel_path) else {
            return Ok(Vec::new());
        };
        let Some((bytes, _)) = self.read_file(&rel_path)? else {
            return Ok(Vec::new());
        };
        let Some(extracted) = extract_file(lang, &bytes) else {
            return Ok(Vec::new());
        };
        Ok(extracted
            .decls
            .into_values()
            .map(|d| SymbolInfo {
                symbol: d.symbol,
                has_doc: d.doc.is_some(),
                start_byte: d.body.start,
                end_byte: d.body.end,
            })
            .collect())
    }

    /// Apply a zero-checkout direct file edit onto a Delta, lifting against `parent.base.git_oid`
    /// and advancing `ref_to_update` via compare-and-swap (CAS) to prevent lost concurrent updates.
    #[allow(clippy::too_many_arguments)]
    pub fn edit_file(
        store: &VepoStore,
        repo_root: &Path,
        parent: &Delta,
        ref_to_update: Option<&str>,
        rel_path: &str,
        new_content: Option<&[u8]>,
        executable: Option<bool>,
        author: &str,
        message: &str,
    ) -> Result<Delta, DirectError> {
        let rel_path = validate_rel_path(rel_path)?;
        // Preserve any existing `RenameFile { from }` op on `rel_path` (editing after `vepo mv`).
        let existing_rename: Option<DeltaOp> = parent
            .ops
            .iter()
            .find(|op| op.path == rel_path && matches!(op.op, OpKind::RenameFile { .. }))
            .cloned();
        let base_lookup_path = match existing_rename.as_ref().map(|o| &o.op) {
            Some(OpKind::RenameFile { from }) => from.as_str(),
            _ => rel_path.as_str(),
        };
        let base_entry = read_base_file(repo_root, Some(&parent.base.git_oid), base_lookup_path)?;
        let (base_bytes, base_exec) = match base_entry {
            Some((b, e)) => (Some(b), e),
            None => (None, false),
        };
        let eff_exec = executable.unwrap_or(base_exec);

        let lifted = lift_file(
            &rel_path,
            base_bytes.as_deref(),
            new_content,
            eff_exec,
            store.cas(),
        )?;

        let mut next_ops: Vec<DeltaOp> = parent
            .ops
            .iter()
            .filter(|op| op.path != rel_path)
            .cloned()
            .collect();
        if let Some(ren) = existing_rename {
            if new_content.is_some() {
                next_ops.push(ren);
            }
        }
        next_ops.extend(lifted);

        let delta = Delta::new(
            vec![parent.id.clone()],
            parent.base.clone(),
            next_ops,
            parent.conflicts.clone(),
            Provenance::new(author, message),
        );
        if let Some(r) = ref_to_update {
            // Single-transaction atomic persist + compare-and-swap!
            store.put_delta_and_cas_ref(&delta, r, &parent.id)?;
        } else {
            store.put_delta(&delta)?;
        }
        Ok(delta)
    }

    /// Zero-copy large-file edit path: for source files `> 1 MiB`, ingests directly via
    /// `CasStore::put_file` (mmap + APFS `clonefile` or multi-threaded zstd) without reading
    /// `base_bytes` into RAM, recording a single Tier-3 `OpKind::PutBlob` op.
    /// For files `<= 1 MiB`, delegates to `VirtualView::edit_file` for full semantic lifting.
    #[allow(clippy::too_many_arguments)]
    pub fn edit_file_from_path(
        store: &VepoStore,
        repo_root: &Path,
        parent: &Delta,
        ref_to_update: Option<&str>,
        rel_path: &str,
        src_path: &Path,
        executable: Option<bool>,
        author: &str,
        message: &str,
    ) -> Result<Delta, DirectError> {
        let meta = fs::metadata(src_path)?;
        if meta.len() <= 1_048_576 {
            let bytes = fs::read(src_path)?;
            return Self::edit_file(
                store,
                repo_root,
                parent,
                ref_to_update,
                rel_path,
                Some(&bytes),
                executable,
                author,
                message,
            );
        }

        let rel_path = validate_rel_path(rel_path)?;
        let existing_rename: Option<DeltaOp> = parent
            .ops
            .iter()
            .find(|op| op.path == rel_path && matches!(op.op, OpKind::RenameFile { .. }))
            .cloned();
        let eff_exec = executable.unwrap_or_else(|| is_executable(src_path));
        let blob = store.cas().put_file(src_path).map_err(StoreError::from)?;

        let mut next_ops: Vec<DeltaOp> = parent
            .ops
            .iter()
            .filter(|op| op.path != rel_path)
            .cloned()
            .collect();
        if let Some(ren) = existing_rename {
            next_ops.push(ren);
        }
        next_ops.push(DeltaOp {
            path: rel_path,
            tier: vepo_core::OpTier::Blob,
            key: "file:*".to_string(),
            op: OpKind::PutBlob {
                blob,
                executable: eff_exec,
                base_hash: None,
            },
        });

        let delta = Delta::new(
            vec![parent.id.clone()],
            parent.base.clone(),
            next_ops,
            parent.conflicts.clone(),
            Provenance::new(author, message),
        );
        if let Some(r) = ref_to_update {
            store.put_delta_and_cas_ref(&delta, r, &parent.id)?;
        } else {
            store.put_delta(&delta)?;
        }
        Ok(delta)
    }

    /// Record a first-class zero-checkout file rename (`from -> to`) in a Delta.
    /// Any concurrent edits to `from` from other Deltas will automatically follow the rename on `compose`!
    #[allow(clippy::too_many_arguments)]
    pub fn rename_file(
        store: &VepoStore,
        parent: &Delta,
        ref_to_update: Option<&str>,
        from_path: &str,
        to_path: &str,
        author: &str,
        message: &str,
    ) -> Result<Delta, DirectError> {
        let from = validate_rel_path(from_path)?;
        let to = validate_rel_path(to_path)?;
        if from == to {
            return Err(DirectError::Io(std::io::Error::new(
                std::io::ErrorKind::InvalidInput,
                format!("cannot rename `{from}` onto itself"),
            )));
        }
        let view = VirtualView::for_delta(&parent.base.repo_root, parent, store.cas());
        if view.read_file(&from)?.is_none() && view.symlink_target(&from).is_none() {
            return Err(DirectError::Io(std::io::Error::new(
                std::io::ErrorKind::NotFound,
                format!("cannot rename missing source `{from}`"),
            )));
        }

        let existing_orig = parent.ops.iter().find_map(|op| {
            if op.path == from {
                if let OpKind::RenameFile { from: orig } = &op.op {
                    return Some(orig.clone());
                }
            }
            None
        });
        let orig_from = existing_orig.unwrap_or_else(|| from.clone());

        let mut next_ops: Vec<DeltaOp> = parent
            .ops
            .iter()
            .filter(|op| !(op.path == from && matches!(op.op, OpKind::RenameFile { .. })))
            .map(|op| {
                if op.path == from {
                    let mut moved = op.clone();
                    moved.path = to.clone();
                    moved
                } else {
                    op.clone()
                }
            })
            .collect();

        if !next_ops
            .iter()
            .any(|op| op.path == orig_from && matches!(op.op, OpKind::DeleteFile))
        {
            next_ops.push(DeltaOp {
                path: orig_from.clone(),
                tier: vepo_core::OpTier::Blob,
                key: "file:*".to_string(),
                op: OpKind::DeleteFile,
            });
        }
        if orig_from != to {
            next_ops.push(DeltaOp {
                path: to,
                tier: vepo_core::OpTier::Structural,
                key: format!("file:rename:{orig_from}"),
                op: OpKind::RenameFile { from: orig_from },
            });
        }

        let delta = Delta::new(
            vec![parent.id.clone()],
            parent.base.clone(),
            next_ops,
            parent.conflicts.clone(),
            Provenance::new(author, message),
        );
        store.put_delta(&delta)?;
        if let Some(r) = ref_to_update {
            store.cas_ref(r, &parent.id, &delta.id)?;
        }
        Ok(delta)
    }
}

#[cfg(unix)]
fn is_executable(path: &Path) -> bool {
    use std::os::unix::fs::PermissionsExt;
    fs::metadata(path)
        .map(|m| m.permissions().mode() & 0o111 != 0)
        .unwrap_or(false)
}

#[cfg(not(unix))]
fn is_executable(_path: &Path) -> bool {
    false
}

#[cfg(test)]
mod tests {
    use super::*;
    use tempfile::TempDir;
    use vepo_core::BaseRef;

    #[test]
    fn zero_checkout_read_grep_symbols_and_edit() {
        let dir = TempDir::new().unwrap();
        let src = dir.path().join("src");
        fs::create_dir_all(&src).unwrap();
        fs::write(
            src.join("math.ts"),
            "export function add(a: number, b: number) { return a + b; }\n",
        )
        .unwrap();

        let store = VepoStore::init(dir.path()).unwrap();
        let d0 = store
            .create_delta(
                Some("agent-1"),
                vec![],
                BaseRef {
                    repo_root: dir.path().display().to_string(),
                    git_oid: "0000".into(),
                },
                vec![],
                Provenance::new("agent-1", "init"),
            )
            .unwrap();

        let edited = b"export function add(a: number, b: number) { return a + b; }\n\nexport function multiply(a: number, b: number) { return a * b; }\n";
        let d1 = VirtualView::edit_file(
            &store,
            dir.path(),
            &d0,
            Some("agent-1"),
            "src/math.ts",
            Some(edited),
            None,
            "agent-1",
            "add multiply",
        )
        .unwrap();

        let host_txt = fs::read_to_string(src.join("math.ts")).unwrap();
        assert!(!host_txt.contains("multiply"));

        let view = VirtualView::for_delta(dir.path(), &d1, store.cas());
        let matches = view.grep("multiply", 10).unwrap();
        assert_eq!(matches.len(), 1);
        assert!(matches[0].from_delta);

        let syms = view.symbols("src/math.ts").unwrap();
        let names: Vec<&str> = syms.iter().map(|s| s.symbol.as_str()).collect();
        assert!(names.contains(&"add") && names.contains(&"multiply"));
    }

    #[test]
    fn rejects_absolute_and_traversal_paths() {
        let dir = TempDir::new().unwrap();
        let store = VepoStore::init(dir.path()).unwrap();
        let d0 = store
            .create_delta(
                Some("a"),
                vec![],
                BaseRef {
                    repo_root: dir.path().display().to_string(),
                    git_oid: "0000".into(),
                },
                vec![],
                Provenance::new("a", "init"),
            )
            .unwrap();

        assert!(VirtualView::edit_file(
            &store,
            dir.path(),
            &d0,
            Some("a"),
            "/tmp/evil.txt",
            Some(b"pwned"),
            None,
            "a",
            "bad"
        )
        .is_err());

        assert!(VirtualView::edit_file(
            &store,
            dir.path(),
            &d0,
            Some("a"),
            "../outside.txt",
            Some(b"pwned"),
            None,
            "a",
            "bad"
        )
        .is_err());
    }

    #[test]
    fn extract_query_trigrams_handles_char_classes_quantifiers_and_escapes() {
        // Character class `[abc]at` must NOT require `abc`, `bca`, or `cat`
        let tris = extract_query_trigrams("[abc]at");
        assert!(
            tris.is_empty(),
            "expected empty trigrams for [abc]at, got {tris:?}"
        );

        // Leading `]` / `^]` and escaped `\]` inside `[...]`
        assert_eq!(extract_query_trigrams("foo[]a]bar"), vec![*b"bar", *b"foo"]);
        assert_eq!(
            extract_query_trigrams("foo[^]a]bar"),
            vec![*b"bar", *b"foo"]
        );
        assert_eq!(
            extract_query_trigrams(r"foo[a\]b]bar"),
            vec![*b"bar", *b"foo"]
        );

        // `foo[abc]bar` only extracts `foo` and `bar`
        assert_eq!(
            extract_query_trigrams("foo[abc]bar"),
            vec![*b"bar", *b"foo"]
        );

        // `ab?cde` pops optional `b` and only extracts `cde`
        assert_eq!(extract_query_trigrams("ab?cde"), vec![*b"cde"]);
        assert_eq!(extract_query_trigrams("ab*cde"), vec![*b"cde"]);
        assert_eq!(extract_query_trigrams("ab{0,2}cde"), vec![*b"cde"]);
        assert_eq!(extract_query_trigrams("abcd?efg"), vec![*b"abc", *b"efg"]);

        // Optional group `(foo)?bar` must not require `foo`
        assert_eq!(extract_query_trigrams("(foo)?bar"), vec![*b"bar"]);

        // Escapes never produce false trigrams
        assert_eq!(extract_query_trigrams(r"foo\dbar"), vec![*b"bar", *b"foo"]);
        assert_eq!(extract_query_trigrams(r"\x41foo"), vec![*b"foo"]);

        // Top-level alternation falls back to exhaustive scan
        assert!(extract_query_trigrams("foo|bar").is_empty());
    }

    #[test]
    fn vtr3_query_always_unions_unindexed_files() {
        // Build a minimal VTR4 delta-varint index with 2 files:
        //   0: "small.txt" (indexed with trigram "foo")
        //   1: "huge.txt"  (unindexed, e.g. > 2 MiB)
        let files = ["small.txt", "huge.txt"];
        let n_files = files.len() as u32;
        let file_offsets_off = 28u32;
        let file_blob_start = file_offsets_off + n_files * 4;
        let mut file_offsets = Vec::new();
        let mut file_blob = Vec::new();
        for p in files {
            file_offsets.push(file_blob_start + file_blob.len() as u32);
            let pb = p.as_bytes();
            file_blob.extend_from_slice(&(pb.len() as u16).to_le_bytes());
            file_blob.extend_from_slice(pb);
        }
        let tri_dir_off = file_blob_start + file_blob.len() as u32;
        let n_tris = 1u32;
        let postings_start = tri_dir_off + n_tris * 12;
        let mut tri_dir = Vec::new();
        tri_dir.extend_from_slice(b"foo");
        tri_dir.push(0);
        tri_dir.extend_from_slice(&postings_start.to_le_bytes());
        tri_dir.extend_from_slice(&1u32.to_le_bytes());
        let mut postings_blob = Vec::new();
        encode_varint_u32(0, &mut postings_blob);
        let unindexed_off = postings_start + postings_blob.len() as u32;
        let n_unindexed = 1u32;

        let mut buf = Vec::new();
        buf.extend_from_slice(b"VTR4");
        buf.extend_from_slice(&n_files.to_le_bytes());
        buf.extend_from_slice(&file_offsets_off.to_le_bytes());
        buf.extend_from_slice(&n_tris.to_le_bytes());
        buf.extend_from_slice(&tri_dir_off.to_le_bytes());
        buf.extend_from_slice(&n_unindexed.to_le_bytes());
        buf.extend_from_slice(&unindexed_off.to_le_bytes());
        for off in file_offsets {
            buf.extend_from_slice(&off.to_le_bytes());
        }
        buf.extend_from_slice(&file_blob);
        buf.extend_from_slice(&tri_dir);
        buf.extend_from_slice(&postings_blob);
        buf.extend_from_slice(&1u32.to_le_bytes()); // huge.txt

        // Query matching "foo" returns both small.txt and huge.txt
        let hit = query_trigram_bytes(&buf, &[*b"foo"]).unwrap();
        assert!(hit.contains("small.txt"));
        assert!(hit.contains("huge.txt"));

        // Query missing from trigram directory STILL returns huge.txt
        let miss = query_trigram_bytes(&buf, &[*b"zzz"]).unwrap();
        assert!(!miss.contains("small.txt"));
        assert!(miss.contains("huge.txt"));

        // Old VTR3 and VTR2 magics are rejected so caller rebuilds cleanly
        let mut vtr3 = buf.clone();
        vtr3[0..4].copy_from_slice(b"VTR3");
        assert!(query_trigram_bytes(&vtr3, &[*b"foo"]).is_none());
        let mut vtr2 = buf.clone();
        vtr2[0..4].copy_from_slice(b"VTR2");
        assert!(query_trigram_bytes(&vtr2, &[*b"foo"]).is_none());
    }

    #[test]
    fn vtr4_delta_varint_roundtrip_multi_byte_deltas() {
        let fids: Vec<u32> = vec![0, 1, 2, 127, 128, 300, 16384, 50000, 50001];
        let mut encoded = Vec::new();
        let mut prev = 0u32;
        for &fid in &fids {
            encode_varint_u32(fid - prev, &mut encoded);
            prev = fid;
        }
        // Compact: 9 postings take far less than 9 * 4 = 36 bytes
        assert!(
            encoded.len() < fids.len() * 2,
            "expected compact varint encoding, got {} bytes for {} postings",
            encoded.len(),
            fids.len()
        );
        let decoded = decode_varint_postings(&encoded, 0, fids.len()).unwrap();
        assert_eq!(decoded, fids);
    }
}
