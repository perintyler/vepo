pub mod query_plan;
mod vsym2;

use globset::{GlobBuilder, GlobSet, GlobSetBuilder};
use ignore::WalkBuilder;
use query_plan::{build_query_plan, FastByteMatcher, QueryPlan};
use rayon::prelude::*;
use serde::{Deserialize, Serialize};
use std::collections::{BTreeMap, BTreeSet, HashMap, HashSet, VecDeque};
use std::fs;
use std::path::{Path, PathBuf};
use std::process::Command;
use std::sync::{Arc, Mutex, OnceLock};
use thiserror::Error;
use vepo_core::{
    validate_rel_path, CasStore, Delta, DeltaOp, HashId, OpKind, PathError, Provenance, StoreError,
    VepoStore,
};
use vepo_lift::ts_lift::{extract_file, LangKind};
use vepo_lift::{project_file, LiftError};
use vsym2::{serialize_vsym2, Vsym2Index};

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

#[derive(Debug, Clone, Default)]
pub struct GrepOptions {
    pub ignore_case: bool,
    pub fixed_strings: bool,
    pub word_regexp: bool,
    pub context_before: usize,
    pub context_after: usize,
    pub files_only: bool,
    pub count_only: bool,
    pub max_matches: usize,
    pub max_per_file: usize,
    pub path_filters: Vec<String>,
    pub globs: Vec<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct GrepFileHit {
    pub path: String,
    pub from_delta: bool,
    pub match_count: usize,
    pub lines: Vec<GrepContextLine>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct GrepContextLine {
    pub line_number: usize,
    pub text: String,
    pub is_match: bool,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct FindFilesResult {
    pub total_matched: usize,
    pub truncated: bool,
    pub files: Vec<(String, bool)>,
}

const MAX_INDEXABLE_TEXT_BYTES: usize = 16 * 1024 * 1024;
const MAX_MINIFIED_LINE_LEN: usize = 1024;
const MINIFIED_WINDOW_BYTES: usize = 512;

fn is_binary_prefix(bytes: &[u8]) -> bool {
    memchr::memchr(0, &bytes[..bytes.len().min(8192)]).is_some()
}

#[inline]
fn fold_tri(w: &[u8]) -> u32 {
    ((w[0].to_ascii_lowercase() as u32) << 16)
        | ((w[1].to_ascii_lowercase() as u32) << 8)
        | (w[2].to_ascii_lowercase() as u32)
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

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct RepoSymbolHit {
    pub path: String,
    pub symbol: String,
    pub kind: String,
    pub start_line: usize,
    pub end_line: usize,
    pub start_byte: usize,
    pub end_byte: usize,
    pub signature: String,
    pub from_delta: bool,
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

type TriEntry = (PathBuf, MappedTrigram);
static TRI_CACHE: OnceLock<Mutex<Option<TriEntry>>> = OnceLock::new();

fn cache_trigram_bytes(idx_path: &Path, raw: MappedTrigram) {
    if parse_vtr7_header(&raw).is_some() {
        let cache = TRI_CACHE.get_or_init(|| Mutex::new(None));
        if let Ok(mut guard) = cache.lock() {
            *guard = Some((idx_path.to_path_buf(), raw));
        }
    }
}

fn read_cached_trigram_bytes(idx_path: &Path) -> Option<MappedTrigram> {
    let cache = TRI_CACHE.get_or_init(|| Mutex::new(None));
    if let Ok(guard) = cache.lock() {
        if let Some((ref p, ref bytes)) = *guard {
            if p == idx_path && parse_vtr7_header(bytes).is_some() {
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
    parse_vtr7_header(&raw)?;
    cache_trigram_bytes(idx_path, raw.clone());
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

/// Resolve the 40-hex Git root tree OID of `commit_oid` in-process via `gix`.
/// Returns `None` if the repo or commit cannot be resolved.
pub fn resolve_commit_tree_oid(repo_root: &Path, commit_oid: &str) -> Option<String> {
    let repo = open_cached_gix_repo(repo_root)?;
    let id = gix::ObjectId::from_hex(commit_oid.as_bytes()).ok()?;
    let tree_id = repo
        .find_object(id)
        .ok()?
        .try_into_commit()
        .ok()?
        .tree_id()
        .ok()?
        .detach();
    Some(tree_id.to_hex().to_string())
}

/// Diff two commit trees completely in-process via `gix`, skipping identical subtree OIDs in
/// O(changed paths) and reading changed blob objects directly by OID (parallelized on large diffs).
/// Returns `None` if either commit cannot be resolved via `gix`.
pub fn diff_git_trees(
    repo_root: &Path,
    prev_oid: &str,
    next_oid: &str,
) -> Option<Vec<(String, Option<GitTreeEntry>)>> {
    Some(
        diff_git_trees_with_oids(repo_root, prev_oid, next_oid)?
            .into_iter()
            .map(|(p, opt)| (p, opt.map(|(_, e)| e)))
            .collect(),
    )
}

type DiffEntryWithOid = (String, Option<(gix::ObjectId, GitTreeEntry)>);

/// Paths only. Callers needing exact link targets can read typed leaves
/// without decoding the targets as strings or fetching blobs twice.
pub fn diff_git_paths(repo_root: &Path, previous: &str, next: &str) -> Option<Vec<String>> {
    let repo = open_cached_gix_repo(repo_root)?;
    Some(
        raw_tree_diff(&repo, previous, next)?
            .into_iter()
            .map(|(path, _)| path)
            .collect(),
    )
}

type RawTreeChange = (String, Option<(gix::ObjectId, gix::objs::tree::EntryMode)>);

fn raw_tree_diff(
    repo: &gix::Repository,
    prev_oid: &str,
    next_oid: &str,
) -> Option<Vec<RawTreeChange>> {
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
    walk_diff_trees(repo, Some(prev_tree), Some(next_tree), "", &mut raw_diffs)?;

    Some(raw_diffs)
}

fn diff_git_trees_with_oids(
    repo_root: &Path,
    prev_oid: &str,
    next_oid: &str,
) -> Option<Vec<DiffEntryWithOid>> {
    if prev_oid == next_oid {
        return Some(Vec::new());
    }
    let repo = open_cached_gix_repo(repo_root)?;
    let raw_diffs = raw_tree_diff(&repo, prev_oid, next_oid)?;

    let decode_entry = |local_repo: &gix::Repository,
                        item: &(String, Option<(gix::ObjectId, gix::objs::tree::EntryMode)>)|
     -> Option<DiffEntryWithOid> {
        let (path, opt) = item;
        let Some((oid, mode)) = *opt else {
            return Some((path.clone(), None));
        };
        if mode.is_link() {
            let blob = local_repo.find_object(oid).ok()?;
            Some((
                path.clone(),
                Some((
                    oid,
                    GitTreeEntry::Symlink {
                        target: String::from_utf8_lossy(&blob.data).to_string(),
                    },
                )),
            ))
        } else if mode.is_blob() {
            let blob = local_repo.find_object(oid).ok()?;
            Some((
                path.clone(),
                Some((
                    oid,
                    GitTreeEntry::File {
                        bytes: blob.data.to_vec(),
                        executable: mode.is_executable(),
                    },
                )),
            ))
        } else if mode.is_commit() {
            Some((path.clone(), Some((oid, GitTreeEntry::Submodule))))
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
    let chunks: Option<Vec<Vec<DiffEntryWithOid>>> = raw_diffs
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

/// Return `true` if `rel` is a tracked directory (tree object) in `base_oid`.
pub fn is_tracked_tree_in_git_oid(repo_root: &Path, base_oid: &str, rel: &str) -> bool {
    if base_oid.len() != 40 || rel.is_empty() {
        return false;
    }
    let check_gix = || -> Option<bool> {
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
        let tree = repo.find_object(tree_id).ok()?.try_into_tree().ok()?;
        Some(
            tree.lookup_entry_by_path(rel)
                .ok()
                .flatten()
                .is_some_and(|e| e.mode().is_tree()),
        )
    };
    if let Some(is_tree) = check_gix() {
        return is_tree;
    }
    let spec = format!("{base_oid}:{rel}");
    std::process::Command::new("git")
        .arg("-C")
        .arg(repo_root)
        .args(["cat-file", "-t", &spec])
        .output()
        .ok()
        .is_some_and(|out| out.status.success() && out.stdout.trim_ascii() == b"tree")
}

/// Return `Some(true)` if `base_oid` tracks any entry (blob, symlink, submodule, or tree) at `rel`,
/// `Some(false)` if it does not, or `None` if `gix` cannot open the repo or commit.
pub fn has_tracked_entry_in_git_oid(repo_root: &Path, base_oid: &str, rel: &str) -> Option<bool> {
    let rel = rel.trim_end_matches('/');
    if base_oid.len() != 40 || rel.is_empty() {
        return Some(false);
    }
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
    let tree = repo.find_object(tree_id).ok()?.try_into_tree().ok()?;
    Some(tree.lookup_entry_by_path(rel).ok()?.is_some())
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
        // LS-tree calls both regular files and symlink targets blobs.
        // Keep the fast path consistent with the git plumbing fallback.
        if mode.is_blob() || mode.is_link() {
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

#[cfg(test)]
fn pop_last_utf8_char(run: &mut Vec<u8>) {
    while let Some(&last) = run.last() {
        run.pop();
        if (last & 0xC0) != 0x80 {
            break;
        }
    }
}

// Extract literal byte runs that MUST appear in any string matched by `pattern`.
// Soundness invariant: every returned run MUST appear verbatim in any match of `pattern`.
#[cfg(test)]
fn extract_required_literal_runs(pattern: &str) -> Vec<Vec<u8>> {
    if pattern.contains("(?") {
        return Vec::new();
    }
    let mut runs: Vec<Vec<u8>> = Vec::new();
    let mut run = Vec::new();
    let mut group_starts: Vec<usize> = Vec::new();
    let bytes = pattern.as_bytes();
    let mut i = 0;

    let flush_run = |run: &mut Vec<u8>, runs: &mut Vec<Vec<u8>>| {
        if !run.is_empty() {
            runs.push(std::mem::take(run));
        }
    };

    while i < bytes.len() {
        let b = bytes[i];
        match b {
            b'|' => {
                // Alternation invalidates single-run required n-grams.
                return Vec::new();
            }
            b'[' => {
                flush_run(&mut run, &mut runs);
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
                // never produce false n-grams.
                flush_run(&mut run, &mut runs);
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
                flush_run(&mut run, &mut runs);
                i += 1;
                continue;
            }
            b'{' => {
                pop_last_utf8_char(&mut run);
                flush_run(&mut run, &mut runs);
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
                flush_run(&mut run, &mut runs);
                group_starts.push(runs.len());
                i += 1;
                continue;
            }
            b')' => {
                flush_run(&mut run, &mut runs);
                if let Some(start) = group_starts.pop() {
                    if matches!(bytes.get(i + 1), Some(b'?') | Some(b'*') | Some(b'{')) {
                        runs.truncate(start);
                    }
                }
                i += 1;
                continue;
            }
            b'.' | b'+' | b'^' | b'$' | b']' | b'}' => {
                flush_run(&mut run, &mut runs);
                i += 1;
                continue;
            }
            _ => {
                run.push(b);
                i += 1;
            }
        }
    }
    flush_run(&mut run, &mut runs);
    runs
}

// Extract literal 3-byte trigrams from a regex pattern for candidate-file pre-filtering.
// Soundness invariant: every returned trigram MUST appear in any string matched by `pattern`.
#[cfg(test)]
fn extract_query_trigrams(pattern: &str) -> Vec<[u8; 3]> {
    let mut trigrams = Vec::new();
    for run in extract_required_literal_runs(pattern) {
        if run.len() >= 3 {
            for w in run.windows(3) {
                trigrams.push([w[0], w[1], w[2]]);
            }
        }
    }
    trigrams.sort_unstable();
    trigrams.dedup();
    trigrams
}

// Extract literal 2-byte bigrams from a regex pattern for 1024-bit Bloom pre-filtering
// (used when `extract_query_trigrams` is empty, e.g. 2-char literals like `"zz"` or `"fn"`).
#[cfg(test)]
fn extract_query_bigrams(pattern: &str) -> Vec<(u8, u8)> {
    let mut bigrams = Vec::new();
    for run in extract_required_literal_runs(pattern) {
        if run.len() >= 2 {
            for w in run.windows(2) {
                bigrams.push((w[0], w[1]));
            }
        }
    }
    bigrams.sort_unstable();
    bigrams.dedup();
    bigrams
}

type BigramBloom = [u64; 16];
const BIGRAM_BLOOM_BYTES: usize = 16 * 8;

#[inline]
fn set_bigram_bloom(bloom: &mut BigramBloom, b0: u8, b1: u8) {
    let a = b0.to_ascii_lowercase() as u32;
    let b = b1.to_ascii_lowercase() as u32;
    let h1 = ((a * 31 + b) & 1023) as usize;
    let h2 = (((a * 131) ^ (b * 17)) & 1023) as usize;
    let h3 = ((a * 257 + b * 65537) & 1023) as usize;
    bloom[h1 >> 6] |= 1u64 << (h1 & 63);
    bloom[h2 >> 6] |= 1u64 << (h2 & 63);
    bloom[h3 >> 6] |= 1u64 << (h3 & 63);
}

fn compute_file_bigram_bloom(bytes: &[u8]) -> BigramBloom {
    let mut bloom = [0u64; 16];
    for w in bytes.windows(2) {
        set_bigram_bloom(&mut bloom, w[0], w[1]);
    }
    bloom
}

fn index_dir_for_repo(repo_root: &Path) -> PathBuf {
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
}

fn trigram_index_path(repo_root: &Path, base_oid: &str) -> PathBuf {
    index_dir_for_repo(repo_root).join(format!("{}.tri", &base_oid[..base_oid.len().min(16)]))
}

fn symbol_index_path(repo_root: &Path, base_oid: &str) -> PathBuf {
    index_dir_for_repo(repo_root).join(format!("{}.vsym2", &base_oid[..base_oid.len().min(16)]))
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
    decode_varint_postings_into(raw, off, cnt, &mut out)?;
    Some(out)
}

fn decode_varint_postings_into(
    raw: &[u8],
    off: usize,
    cnt: usize,
    out: &mut Vec<u32>,
) -> Option<()> {
    out.clear();
    out.reserve(cnt);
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
    Some(())
}

const VTR7_HEADER_SIZE: usize = 64;
const VTR7_TRI_REC_SIZE: usize = 16;

#[derive(Debug, Clone, Copy)]
struct Vtr7Header {
    n_files: usize,
    n_tris: usize,
    n_unindexed: usize,
    file_offsets_off: usize,
    blob_oids_off: usize,
    blooms_off: usize,
    tri_dir_off: usize,
    postings_off: usize,
    unindexed_off: usize,
}

fn parse_vtr7_header(raw: &[u8]) -> Option<Vtr7Header> {
    if raw.len() < VTR7_HEADER_SIZE || &raw[0..4] != b"VTR7" {
        return None;
    }
    let n_files = u32::from_le_bytes(raw[4..8].try_into().ok()?) as usize;
    let n_tris = u32::from_le_bytes(raw[8..12].try_into().ok()?) as usize;
    let n_unindexed = u32::from_le_bytes(raw[12..16].try_into().ok()?) as usize;
    let file_offsets_off =
        usize::try_from(u64::from_le_bytes(raw[16..24].try_into().ok()?)).ok()?;
    let blob_oids_off = usize::try_from(u64::from_le_bytes(raw[24..32].try_into().ok()?)).ok()?;
    let blooms_off = usize::try_from(u64::from_le_bytes(raw[32..40].try_into().ok()?)).ok()?;
    let tri_dir_off = usize::try_from(u64::from_le_bytes(raw[40..48].try_into().ok()?)).ok()?;
    let postings_off = usize::try_from(u64::from_le_bytes(raw[48..56].try_into().ok()?)).ok()?;
    let unindexed_off = usize::try_from(u64::from_le_bytes(raw[56..64].try_into().ok()?)).ok()?;

    if file_offsets_off != VTR7_HEADER_SIZE {
        return None;
    }
    let file_offsets_end = file_offsets_off.checked_add(n_files.checked_mul(8)?)?;
    if file_offsets_end > blob_oids_off {
        return None;
    }
    if blob_oids_off.checked_add(n_files.checked_mul(20)?)? != blooms_off {
        return None;
    }
    if blooms_off.checked_add(n_files.checked_mul(BIGRAM_BLOOM_BYTES)?)? != tri_dir_off {
        return None;
    }
    if tri_dir_off.checked_add(n_tris.checked_mul(VTR7_TRI_REC_SIZE)?)? != postings_off {
        return None;
    }
    if postings_off > unindexed_off {
        return None;
    }
    let end = unindexed_off.checked_add(n_unindexed.checked_mul(4)?)?;
    if end != raw.len() {
        return None;
    }
    Some(Vtr7Header {
        n_files,
        n_tris,
        n_unindexed,
        file_offsets_off,
        blob_oids_off,
        blooms_off,
        tri_dir_off,
        postings_off,
        unindexed_off,
    })
}

#[inline]
fn oid_to_bytes(oid: Option<gix::ObjectId>) -> [u8; 20] {
    if let Some(id) = oid {
        let b = id.as_bytes();
        if b.len() == 20 {
            let mut arr = [0u8; 20];
            arr.copy_from_slice(b);
            return arr;
        }
    }
    [0u8; 20]
}

#[inline]
fn bytes_to_oid(bytes: &[u8]) -> Option<gix::ObjectId> {
    if bytes.len() != 20 || bytes.iter().all(|&b| b == 0) {
        return None;
    }
    gix::ObjectId::try_from(bytes).ok()
}

// VTR7 64-bit-offset delta-varint binary trigram + 1024-bit bigram Bloom + inline blob OID index:
// Header (64B):
//   [magic "VTR7"][n_files u32][n_tris u32][n_unindexed u32]
//   [file_offsets_off u64][blob_oids_off u64][blooms_off u64]
//   [tri_dir_off u64][postings_off u64][unindexed_off u64]
// File table:   [n_files * u64 offsets into file_blob][file_blob: (len u16, utf8)*]
// Blob OIDs:    [n_files * 20B Git SHA-1 blob OIDs (all zeroes if unavailable)]
// Blooms:       [n_files * 16 * u64 little-endian per-file 1024-bit bigram Bloom masks]
// Tri dir:      [n_tris * 16B sorted by tri: (tri 3B, pad 1B, count u32, posting_off u64)]
// Postings:     [delta-varint encoded sorted u32 file IDs...]
// Unindexed:    [n_unindexed * sorted u32 file IDs always unioned into query results]
fn serialize_vtr6(
    paths: &[String],
    blob_oids: &[[u8; 20]],
    blooms: &[BigramBloom],
    tri_entries: &[(u32, u64, u32)],
    postings_blob: &[u8],
    unindexed_file_ids: &[u32],
) -> Vec<u8> {
    let n_files = paths.len() as u32;
    let n_tris = tri_entries.len() as u32;
    let n_unindexed = unindexed_file_ids.len() as u32;
    let file_offsets_off = VTR7_HEADER_SIZE as u64;
    let file_blob_start = file_offsets_off + (paths.len() as u64) * 8;
    let mut file_offsets: Vec<u64> = Vec::with_capacity(paths.len());
    let mut file_blob: Vec<u8> = Vec::with_capacity(paths.len() * 24);
    for p in paths {
        file_offsets.push(file_blob_start + file_blob.len() as u64);
        let pb = p.as_bytes();
        file_blob.extend_from_slice(&(pb.len() as u16).to_le_bytes());
        file_blob.extend_from_slice(pb);
    }
    let blob_oids_off = file_blob_start + file_blob.len() as u64;
    let blooms_off = blob_oids_off + (paths.len() as u64) * 20;
    let tri_dir_off = blooms_off + (paths.len() as u64) * BIGRAM_BLOOM_BYTES as u64;
    let postings_off = tri_dir_off + (tri_entries.len() as u64) * VTR7_TRI_REC_SIZE as u64;
    let unindexed_off = postings_off + postings_blob.len() as u64;

    let mut buf: Vec<u8> =
        Vec::with_capacity(unindexed_off as usize + unindexed_file_ids.len() * 4);
    buf.extend_from_slice(b"VTR7");
    buf.extend_from_slice(&n_files.to_le_bytes());
    buf.extend_from_slice(&n_tris.to_le_bytes());
    buf.extend_from_slice(&n_unindexed.to_le_bytes());
    buf.extend_from_slice(&file_offsets_off.to_le_bytes());
    buf.extend_from_slice(&blob_oids_off.to_le_bytes());
    buf.extend_from_slice(&blooms_off.to_le_bytes());
    buf.extend_from_slice(&tri_dir_off.to_le_bytes());
    buf.extend_from_slice(&postings_off.to_le_bytes());
    buf.extend_from_slice(&unindexed_off.to_le_bytes());
    for off in file_offsets {
        buf.extend_from_slice(&off.to_le_bytes());
    }
    buf.extend_from_slice(&file_blob);
    for idx in 0..paths.len() {
        let oid_bytes = blob_oids.get(idx).copied().unwrap_or([0u8; 20]);
        buf.extend_from_slice(&oid_bytes);
    }
    for bloom in blooms {
        for &word in bloom {
            buf.extend_from_slice(&word.to_le_bytes());
        }
    }
    for &(tri, rel_off, cnt) in tri_entries {
        let b = [(tri >> 16) as u8, (tri >> 8) as u8, tri as u8];
        buf.extend_from_slice(&b);
        buf.push(0);
        buf.extend_from_slice(&cnt.to_le_bytes());
        buf.extend_from_slice(&(postings_off + rel_off).to_le_bytes());
    }
    buf.extend_from_slice(postings_blob);
    for &fid in unindexed_file_ids {
        buf.extend_from_slice(&fid.to_le_bytes());
    }
    buf
}

fn write_index_atomic(idx_path: &Path, buf: &[u8]) {
    if let Some(parent) = idx_path.parent() {
        let _ = fs::create_dir_all(parent);
    }
    let tmp_p = idx_path.with_extension(format!(
        "{}.tmp-{}",
        idx_path
            .extension()
            .and_then(|e| e.to_str())
            .unwrap_or("idx"),
        std::process::id()
    ));
    if fs::write(&tmp_p, buf).is_ok() {
        let _ = fs::rename(&tmp_p, idx_path);
    }
}

fn build_vtr6_cold(repo: &gix::Repository, entries: &[(String, Option<gix::ObjectId>)]) -> Vec<u8> {
    enum IndexedFile {
        Indexed(u32, BigramBloom, Vec<u32>),
        Unindexed(u32),
        Binary,
    }
    // Stream files in chunks and append each file id straight into its trigrams' delta-varint
    // posting lists. Holding every (trigram, file) pair for a whole repository at once peaked at
    // ~4.8 GB on the Linux kernel; this keeps only the encoded postings (~1.5 bytes per pair).
    struct Posting {
        last: u32,
        cnt: u32,
        buf: Vec<u8>,
    }
    const NO_SLOT: u32 = u32::MAX;
    let mut slot_of_tri: Vec<u32> = vec![NO_SLOT; 1 << 24];
    let mut postings: Vec<Posting> = Vec::new();
    let mut blooms: Vec<BigramBloom> = vec![[0u64; 16]; entries.len()];
    let mut unindexed_file_ids: Vec<u32> = Vec::new();
    let ts_repo = repo.clone().into_sync();
    const CHUNK: usize = 2048;
    for (chunk_no, chunk) in entries.chunks(CHUNK).enumerate() {
        let base_idx = chunk_no * CHUNK;
        let file_results: Vec<IndexedFile> = chunk
            .par_iter()
            .enumerate()
            .map_init(
                || {
                    // One pass over every blob: object caches only cost memory here.
                    let mut tl = ts_repo.to_thread_local();
                    tl.object_cache_size(0);
                    tl
                },
                |tl, (off, (_, oid_opt))| {
                    let idx = base_idx + off;
                    let Some(oid) = *oid_opt else {
                        return IndexedFile::Unindexed(idx as u32);
                    };
                    let Ok(obj) = tl.find_object(oid) else {
                        return IndexedFile::Unindexed(idx as u32);
                    };
                    let bytes = obj.data.as_slice();
                    if is_binary_prefix(bytes) {
                        return IndexedFile::Binary;
                    }
                    if bytes.len() > MAX_INDEXABLE_TEXT_BYTES {
                        return IndexedFile::Unindexed(idx as u32);
                    }
                    let bloom = compute_file_bigram_bloom(bytes);
                    let mut tris: Vec<u32> = bytes.windows(3).map(fold_tri).collect();
                    tris.sort_unstable();
                    tris.dedup();
                    IndexedFile::Indexed(idx as u32, bloom, tris)
                },
            )
            .collect();
        // `collect` keeps chunk order, so file ids reach every posting list in ascending order.
        for res in file_results {
            match res {
                IndexedFile::Indexed(fid, bloom, tris) => {
                    blooms[fid as usize] = bloom;
                    for t in tris {
                        let slot = &mut slot_of_tri[t as usize];
                        if *slot == NO_SLOT {
                            *slot = postings.len() as u32;
                            postings.push(Posting {
                                last: 0,
                                cnt: 0,
                                buf: Vec::new(),
                            });
                        }
                        let p = &mut postings[*slot as usize];
                        encode_varint_u32(fid - p.last, &mut p.buf);
                        p.last = fid;
                        p.cnt += 1;
                    }
                }
                IndexedFile::Unindexed(fid) => unindexed_file_ids.push(fid),
                IndexedFile::Binary => {}
            }
        }
    }
    unindexed_file_ids.sort_unstable();

    let total_bytes: usize = postings.iter().map(|p| p.buf.len()).sum();
    let mut postings_blob: Vec<u8> = Vec::with_capacity(total_bytes);
    let mut tri_entries: Vec<(u32, u64, u32)> = Vec::with_capacity(postings.len());
    for (tri, slot) in slot_of_tri.iter().enumerate() {
        if *slot == NO_SLOT {
            continue;
        }
        let p = &mut postings[*slot as usize];
        tri_entries.push((tri as u32, postings_blob.len() as u64, p.cnt));
        postings_blob.extend_from_slice(&p.buf);
        p.buf = Vec::new();
    }
    drop(postings);
    drop(slot_of_tri);

    let paths: Vec<String> = entries.iter().map(|(p, _)| p.clone()).collect();
    let blob_oids: Vec<[u8; 20]> = entries.iter().map(|(_, oid)| oid_to_bytes(*oid)).collect();
    serialize_vtr6(
        &paths,
        &blob_oids,
        &blooms,
        &tri_entries,
        &postings_blob,
        &unindexed_file_ids,
    )
}

fn try_build_vtr6_incremental_inplace(
    repo_root: &Path,
    parent_hex: &str,
    diffs: &[DiffEntryWithOid],
    parent_raw: &[u8],
    hdr: &Vtr7Header,
) -> Option<Vec<u8>> {
    if diffs.len() > 32 || hdr.n_files == 0 {
        return None;
    }

    let read_old_path = |idx: usize| -> Option<&str> {
        let o_pos = hdr.file_offsets_off + idx * 8;
        let f_off = usize::try_from(u64::from_le_bytes(
            parent_raw.get(o_pos..o_pos + 8)?.try_into().ok()?,
        ))
        .ok()?;
        let len = u16::from_le_bytes(parent_raw.get(f_off..f_off + 2)?.try_into().ok()?) as usize;
        std::str::from_utf8(parent_raw.get(f_off + 2..f_off + 2 + len)?).ok()
    };

    // Require every diff to be an in-place modification of an existing file (no adds/deletes/symlinks)
    let mut modified: Vec<(u32, &str, [u8; 20], &[u8])> = Vec::with_capacity(diffs.len());
    for (path, entry) in diffs {
        let Some((new_oid, GitTreeEntry::File { bytes, .. })) = entry else {
            return None;
        };
        let mut lo = 0usize;
        let mut hi = hdr.n_files;
        let mut found_fid: Option<u32> = None;
        while lo < hi {
            let mid = lo + (hi - lo) / 2;
            let p = read_old_path(mid)?;
            match p.cmp(path.as_str()) {
                std::cmp::Ordering::Equal => {
                    found_fid = Some(mid as u32);
                    break;
                }
                std::cmp::Ordering::Less => lo = mid + 1,
                std::cmp::Ordering::Greater => hi = mid,
            }
        }
        modified.push((
            found_fid?,
            path.as_str(),
            oid_to_bytes(Some(*new_oid)),
            bytes.as_slice(),
        ));
    }
    modified.sort_unstable_by_key(|&(fid, _, _, _)| fid);

    let repo = open_cached_gix_repo(repo_root)?;
    let mut parent_tree_opt: Option<gix::Tree<'_>> = None;

    let mut unindexed_set: HashSet<u32> = HashSet::with_capacity(hdr.n_unindexed);
    for k in 0..hdr.n_unindexed {
        let p = hdr.unindexed_off + k * 4;
        let fid = u32::from_le_bytes(parent_raw[p..p + 4].try_into().ok()?);
        if (fid as usize) < hdr.n_files {
            unindexed_set.insert(fid);
        }
    }

    let extract_sorted_tris = |bytes: &[u8]| -> Vec<u32> {
        let mut tris: Vec<u32> = bytes.windows(3).map(fold_tri).collect();
        tris.sort_unstable();
        tris.dedup();
        tris
    };

    // (tri, fid, is_add)
    let mut touched_ops: Vec<(u32, u32, bool)> = Vec::new();
    let mut patched_blooms: Vec<(u32, BigramBloom)> = Vec::with_capacity(modified.len());
    let mut patched_oids: Vec<(u32, [u8; 20])> = Vec::with_capacity(modified.len());

    for &(fid, path, new_oid_bytes, new_bytes) in &modified {
        patched_oids.push((fid, new_oid_bytes));
        let old_tris: Vec<u32> = if unindexed_set.contains(&fid) {
            Vec::new()
        } else {
            let oid_pos = hdr.blob_oids_off + (fid as usize) * 20;
            let old_obj = if let Some(old_oid) = bytes_to_oid(&parent_raw[oid_pos..oid_pos + 20]) {
                let obj = repo.find_object(old_oid).ok()?;
                if obj.kind != gix::object::Kind::Blob {
                    return None;
                }
                obj
            } else {
                if parent_tree_opt.is_none() {
                    let parent_oid = gix::ObjectId::from_hex(parent_hex.as_bytes()).ok()?;
                    let tree = repo
                        .find_object(parent_oid)
                        .ok()?
                        .try_into_commit()
                        .ok()?
                        .tree()
                        .ok()?;
                    parent_tree_opt = Some(tree);
                }
                let entry = parent_tree_opt
                    .as_ref()?
                    .lookup_entry_by_path(path)
                    .ok()??;
                if !entry.mode().is_blob() {
                    return None;
                }
                entry.object().ok()?
            };
            let old_bytes = old_obj.data.as_slice();
            if is_binary_prefix(old_bytes) || old_bytes.len() > MAX_INDEXABLE_TEXT_BYTES {
                Vec::new()
            } else {
                extract_sorted_tris(old_bytes)
            }
        };

        let (new_bloom, new_tris, new_unidx) = if is_binary_prefix(new_bytes) {
            ([0u64; 16], Vec::new(), false)
        } else if new_bytes.len() > MAX_INDEXABLE_TEXT_BYTES {
            ([0u64; 16], Vec::new(), true)
        } else {
            (
                compute_file_bigram_bloom(new_bytes),
                extract_sorted_tris(new_bytes),
                false,
            )
        };
        patched_blooms.push((fid, new_bloom));
        if new_unidx {
            unindexed_set.insert(fid);
        } else {
            unindexed_set.remove(&fid);
        }

        // Symmetric difference of sorted old_tris and new_tris
        let (mut oi, mut ni) = (0usize, 0usize);
        while oi < old_tris.len() || ni < new_tris.len() {
            match (old_tris.get(oi).copied(), new_tris.get(ni).copied()) {
                (Some(ot), Some(nt)) => match ot.cmp(&nt) {
                    std::cmp::Ordering::Less => {
                        touched_ops.push((ot, fid, false));
                        oi += 1;
                    }
                    std::cmp::Ordering::Greater => {
                        touched_ops.push((nt, fid, true));
                        ni += 1;
                    }
                    std::cmp::Ordering::Equal => {
                        oi += 1;
                        ni += 1;
                    }
                },
                (Some(ot), None) => {
                    touched_ops.push((ot, fid, false));
                    oi += 1;
                }
                (None, Some(nt)) => {
                    touched_ops.push((nt, fid, true));
                    ni += 1;
                }
                (None, None) => break,
            }
        }
    }

    touched_ops.sort_unstable_by(|a, b| a.0.cmp(&b.0).then_with(|| a.1.cmp(&b.1)));
    let mut touched_by_tri: Vec<(u32, Vec<u32>, Vec<u32>)> = Vec::new();
    let mut t_i = 0usize;
    while t_i < touched_ops.len() {
        let tri = touched_ops[t_i].0;
        let mut rem_fids = Vec::new();
        let mut add_fids = Vec::new();
        while t_i < touched_ops.len() && touched_ops[t_i].0 == tri {
            if touched_ops[t_i].2 {
                add_fids.push(touched_ops[t_i].1);
            } else {
                rem_fids.push(touched_ops[t_i].1);
            }
            t_i += 1;
        }
        touched_by_tri.push((tri, rem_fids, add_fids));
    }

    let read_old_tri = |idx: usize| -> (u32, usize, usize) {
        let rec = hdr.tri_dir_off + idx * VTR7_TRI_REC_SIZE;
        let tri = ((parent_raw[rec] as u32) << 16)
            | ((parent_raw[rec + 1] as u32) << 8)
            | (parent_raw[rec + 2] as u32);
        let cnt = u32::from_le_bytes(parent_raw[rec + 4..rec + 8].try_into().unwrap()) as usize;
        let p_off = u64::from_le_bytes(parent_raw[rec + 8..rec + 16].try_into().unwrap()) as usize;
        (tri, p_off, cnt)
    };

    let old_postings_len = hdr.unindexed_off.saturating_sub(hdr.postings_off);
    let mut tri_entries: Vec<(u32, u64, u32)> =
        Vec::with_capacity(hdr.n_tris + touched_by_tri.len());
    let mut postings_blob: Vec<u8> = Vec::with_capacity(old_postings_len + 4096);
    let mut decoded: Vec<u32> = Vec::new();

    let copy_untouched_run = |oi_lo: usize,
                              oi_hi: usize,
                              tri_entries: &mut Vec<(u32, u64, u32)>,
                              postings_blob: &mut Vec<u8>|
     -> Option<()> {
        if oi_lo >= oi_hi {
            return Some(());
        }
        let chunk_old_start = read_old_tri(oi_lo).1;
        let chunk_old_end = if oi_hi < hdr.n_tris {
            read_old_tri(oi_hi).1
        } else {
            hdr.unindexed_off
        };
        if chunk_old_start > chunk_old_end || chunk_old_end > hdr.unindexed_off {
            return None;
        }
        let chunk_new_rel = postings_blob.len() as u64;
        postings_blob.extend_from_slice(&parent_raw[chunk_old_start..chunk_old_end]);
        for k in oi_lo..oi_hi {
            let (tri_k, p_off_k, cnt_k) = read_old_tri(k);
            if p_off_k < chunk_old_start || p_off_k > chunk_old_end {
                return None;
            }
            tri_entries.push((
                tri_k,
                chunk_new_rel + (p_off_k - chunk_old_start) as u64,
                cnt_k as u32,
            ));
        }
        Some(())
    };

    let mut oi = 0usize;
    for (target_tri, rem_fids, add_fids) in &touched_by_tri {
        let mut lo = oi;
        let mut hi = hdr.n_tris;
        while lo < hi {
            let mid = lo + (hi - lo) / 2;
            if read_old_tri(mid).0 < *target_tri {
                lo = mid + 1;
            } else {
                hi = mid;
            }
        }
        copy_untouched_run(oi, lo, &mut tri_entries, &mut postings_blob)?;
        oi = lo;

        if oi < hdr.n_tris && read_old_tri(oi).0 == *target_tri {
            let (_, p_off, cnt) = read_old_tri(oi);
            decode_varint_postings_into(parent_raw, p_off, cnt, &mut decoded)?;
            let rel_off = postings_blob.len() as u64;
            let mut prev_fid = 0u32;
            let mut out_cnt = 0u32;
            let mut di = 0usize;
            let mut ri = 0usize;
            let mut ai = 0usize;
            while di < decoded.len() || ai < add_fids.len() {
                let next_old = loop {
                    if di >= decoded.len() {
                        break None;
                    }
                    let d = decoded[di];
                    while ri < rem_fids.len() && rem_fids[ri] < d {
                        ri += 1;
                    }
                    if ri < rem_fids.len() && rem_fids[ri] == d {
                        di += 1;
                        continue;
                    }
                    break Some(d);
                };
                let next_add = add_fids.get(ai).copied();
                let pick = match (next_old, next_add) {
                    (Some(o), Some(a)) => {
                        if o < a {
                            di += 1;
                            o
                        } else if a < o {
                            ai += 1;
                            a
                        } else {
                            di += 1;
                            ai += 1;
                            o
                        }
                    }
                    (Some(o), None) => {
                        di += 1;
                        o
                    }
                    (None, Some(a)) => {
                        ai += 1;
                        a
                    }
                    (None, None) => break,
                };
                encode_varint_u32(pick - prev_fid, &mut postings_blob);
                prev_fid = pick;
                out_cnt += 1;
            }
            if out_cnt > 0 {
                tri_entries.push((*target_tri, rel_off, out_cnt));
            }
            oi += 1;
        } else if !add_fids.is_empty() {
            let rel_off = postings_blob.len() as u64;
            let mut prev_fid = 0u32;
            for &fid in add_fids {
                encode_varint_u32(fid - prev_fid, &mut postings_blob);
                prev_fid = fid;
            }
            tri_entries.push((*target_tri, rel_off, add_fids.len() as u32));
        }
    }
    copy_untouched_run(oi, hdr.n_tris, &mut tri_entries, &mut postings_blob)?;

    let mut new_unindexed: Vec<u32> = unindexed_set.into_iter().collect();
    new_unindexed.sort_unstable();

    let n_files = hdr.n_files as u32;
    let n_tris = tri_entries.len() as u32;
    let n_unindexed = new_unindexed.len() as u32;
    let file_offsets_off = VTR7_HEADER_SIZE as u64;
    let blob_oids_off = hdr.blob_oids_off as u64;
    let blooms_off = hdr.blooms_off as u64;
    let tri_dir_off = hdr.tri_dir_off as u64;
    let postings_off = tri_dir_off + (tri_entries.len() as u64) * VTR7_TRI_REC_SIZE as u64;
    let unindexed_off = postings_off + postings_blob.len() as u64;

    let mut buf: Vec<u8> = Vec::with_capacity(unindexed_off as usize + new_unindexed.len() * 4);
    buf.extend_from_slice(b"VTR7");
    buf.extend_from_slice(&n_files.to_le_bytes());
    buf.extend_from_slice(&n_tris.to_le_bytes());
    buf.extend_from_slice(&n_unindexed.to_le_bytes());
    buf.extend_from_slice(&file_offsets_off.to_le_bytes());
    buf.extend_from_slice(&blob_oids_off.to_le_bytes());
    buf.extend_from_slice(&blooms_off.to_le_bytes());
    buf.extend_from_slice(&tri_dir_off.to_le_bytes());
    buf.extend_from_slice(&postings_off.to_le_bytes());
    buf.extend_from_slice(&unindexed_off.to_le_bytes());
    buf.extend_from_slice(&parent_raw[VTR7_HEADER_SIZE..hdr.blob_oids_off]);
    let blob_oids_start = buf.len();
    buf.extend_from_slice(&parent_raw[hdr.blob_oids_off..hdr.blooms_off]);
    for &(fid, oid_bytes) in &patched_oids {
        let dst = blob_oids_start + (fid as usize) * 20;
        buf[dst..dst + 20].copy_from_slice(&oid_bytes);
    }
    let blooms_start = buf.len();
    buf.extend_from_slice(&parent_raw[hdr.blooms_off..hdr.tri_dir_off]);
    for &(fid, ref bloom) in &patched_blooms {
        let dst = blooms_start + (fid as usize) * BIGRAM_BLOOM_BYTES;
        for (wi, &word) in bloom.iter().enumerate() {
            buf[dst + wi * 8..dst + wi * 8 + 8].copy_from_slice(&word.to_le_bytes());
        }
    }
    for &(tri, rel_off, cnt) in &tri_entries {
        let b = [(tri >> 16) as u8, (tri >> 8) as u8, tri as u8];
        buf.extend_from_slice(&b);
        buf.push(0);
        buf.extend_from_slice(&cnt.to_le_bytes());
        buf.extend_from_slice(&(postings_off + rel_off).to_le_bytes());
    }
    buf.extend_from_slice(&postings_blob);
    for &fid in &new_unindexed {
        buf.extend_from_slice(&fid.to_le_bytes());
    }
    Some(buf)
}

fn build_vtr6_incremental(
    repo_root: &Path,
    parent_hex: &str,
    base_oid: &str,
    parent_raw: &[u8],
) -> Option<Vec<u8>> {
    let hdr = parse_vtr7_header(parent_raw)?;
    let diffs = diff_git_trees_with_oids(repo_root, parent_hex, base_oid)?;
    if diffs.len() > 256 {
        return None;
    }
    if diffs.is_empty() {
        return Some(parent_raw.to_vec());
    }

    // Fast path: <= 32 modified files, no adds/deletes -> copy untouched postings, OIDs & blooms verbatim!
    if let Some(buf) =
        try_build_vtr6_incremental_inplace(repo_root, parent_hex, &diffs, parent_raw, &hdr)
    {
        return Some(buf);
    }

    let mut old_paths: Vec<String> = Vec::with_capacity(hdr.n_files);
    for idx in 0..hdr.n_files {
        let o_pos = hdr.file_offsets_off + idx * 8;
        let f_off = usize::try_from(u64::from_le_bytes(
            parent_raw.get(o_pos..o_pos + 8)?.try_into().ok()?,
        ))
        .ok()?;
        let len = u16::from_le_bytes(parent_raw.get(f_off..f_off + 2)?.try_into().ok()?) as usize;
        let s = std::str::from_utf8(parent_raw.get(f_off + 2..f_off + 2 + len)?).ok()?;
        old_paths.push(s.to_string());
    }

    let mut old_blob_oids: Vec<[u8; 20]> = Vec::with_capacity(hdr.n_files);
    for idx in 0..hdr.n_files {
        let pos = hdr.blob_oids_off + idx * 20;
        let mut arr = [0u8; 20];
        arr.copy_from_slice(&parent_raw[pos..pos + 20]);
        old_blob_oids.push(arr);
    }

    let mut old_blooms: Vec<BigramBloom> = Vec::with_capacity(hdr.n_files);
    for idx in 0..hdr.n_files {
        let b_pos = hdr.blooms_off + idx * BIGRAM_BLOOM_BYTES;
        let mut bloom = [0u64; 16];
        for (wi, slot) in bloom.iter_mut().enumerate() {
            let p = b_pos + wi * 8;
            *slot = u64::from_le_bytes(parent_raw[p..p + 8].try_into().ok()?);
        }
        old_blooms.push(bloom);
    }

    let mut old_unindexed_flags: Vec<bool> = vec![false; hdr.n_files];
    for k in 0..hdr.n_unindexed {
        let p = hdr.unindexed_off + k * 4;
        let fid = u32::from_le_bytes(parent_raw[p..p + 4].try_into().ok()?) as usize;
        if fid < hdr.n_files {
            old_unindexed_flags[fid] = true;
        }
    }

    let diff_paths: HashSet<&str> = diffs.iter().map(|(p, _)| p.as_str()).collect();
    let mut changed_files: Vec<(&str, [u8; 20], &[u8])> = Vec::new();
    for (p, entry) in &diffs {
        if let Some((oid, GitTreeEntry::File { bytes, .. })) = entry {
            changed_files.push((p.as_str(), oid_to_bytes(Some(*oid)), bytes.as_slice()));
        }
    }
    changed_files.sort_unstable_by(|a, b| a.0.cmp(b.0));

    // Merge unchanged sorted `old_paths` with sorted `changed_files` so `new_paths` stays
    // strictly lexicographically sorted and `old_to_new` is strictly monotonic.
    let mut new_paths: Vec<String> = Vec::with_capacity(hdr.n_files + changed_files.len());
    let mut new_blob_oids: Vec<[u8; 20]> = Vec::with_capacity(hdr.n_files + changed_files.len());
    let mut new_blooms: Vec<BigramBloom> = Vec::with_capacity(hdr.n_files + changed_files.len());
    let mut new_unindexed: Vec<u32> = Vec::new();
    let mut old_to_new: Vec<Option<u32>> = vec![None; hdr.n_files];
    let mut added_pairs: Vec<(u32, u32)> = Vec::new();

    let mut oi = 0usize;
    let mut ci = 0usize;
    while oi < hdr.n_files || ci < changed_files.len() {
        if oi < hdr.n_files && diff_paths.contains(old_paths[oi].as_str()) {
            oi += 1;
            continue;
        }
        let take_old = match (oi < hdr.n_files, ci < changed_files.len()) {
            (true, true) => old_paths[oi].as_str() < changed_files[ci].0,
            (true, false) => true,
            (false, true) => false,
            (false, false) => break,
        };
        let new_id = new_paths.len() as u32;
        if take_old {
            old_to_new[oi] = Some(new_id);
            new_paths.push(std::mem::take(&mut old_paths[oi]));
            new_blob_oids.push(old_blob_oids[oi]);
            new_blooms.push(old_blooms[oi]);
            if old_unindexed_flags[oi] {
                new_unindexed.push(new_id);
            }
            oi += 1;
        } else {
            let (path, oid_bytes, bytes) = changed_files[ci];
            new_paths.push(path.to_string());
            new_blob_oids.push(oid_bytes);
            if is_binary_prefix(bytes) {
                new_blooms.push([0u64; 16]);
            } else if bytes.len() > MAX_INDEXABLE_TEXT_BYTES {
                new_blooms.push([0u64; 16]);
                new_unindexed.push(new_id);
            } else {
                new_blooms.push(compute_file_bigram_bloom(bytes));
                let mut tris: Vec<u32> = bytes.windows(3).map(fold_tri).collect();
                tris.sort_unstable();
                tris.dedup();
                for t in tris {
                    added_pairs.push((t, new_id));
                }
            }
            ci += 1;
        }
    }

    added_pairs.sort_unstable();
    let mut added_by_tri: Vec<(u32, Vec<u32>)> = Vec::new();
    let mut ap_i = 0usize;
    while ap_i < added_pairs.len() {
        let tri = added_pairs[ap_i].0;
        let mut fids = Vec::new();
        while ap_i < added_pairs.len() && added_pairs[ap_i].0 == tri {
            fids.push(added_pairs[ap_i].1);
            ap_i += 1;
        }
        added_by_tri.push((tri, fids));
    }

    let read_old_tri = |idx: usize| -> (u32, usize, usize) {
        let rec = hdr.tri_dir_off + idx * VTR7_TRI_REC_SIZE;
        let tri = ((parent_raw[rec] as u32) << 16)
            | ((parent_raw[rec + 1] as u32) << 8)
            | (parent_raw[rec + 2] as u32);
        let cnt = u32::from_le_bytes(parent_raw[rec + 4..rec + 8].try_into().unwrap()) as usize;
        let p_off = u64::from_le_bytes(parent_raw[rec + 8..rec + 16].try_into().unwrap()) as usize;
        (tri, p_off, cnt)
    };

    // Partition old_tri_dir + added_by_tri into disjoint sorted chunks for parallel merge.
    let n_chunks = if hdr.n_tris < 4096 { 1 } else { 8 };
    let mut chunk_bounds: Vec<(usize, usize, usize, usize)> = Vec::with_capacity(n_chunks);
    let mut prev_add_lo = 0usize;
    for c in 0..n_chunks {
        let old_lo = (c * hdr.n_tris) / n_chunks;
        let old_hi = ((c + 1) * hdr.n_tris) / n_chunks;
        let add_hi = if c + 1 == n_chunks || old_hi >= hdr.n_tris {
            added_by_tri.len()
        } else {
            let boundary_tri = read_old_tri(old_hi).0;
            added_by_tri.partition_point(|&(t, _)| t < boundary_tri)
        };
        chunk_bounds.push((old_lo, old_hi, prev_add_lo, add_hi));
        prev_add_lo = add_hi;
    }

    type TriChunk = (Vec<(u32, u64, u32)>, Vec<u8>);
    let merge_chunk =
        |(old_lo, old_hi, add_lo, add_hi): (usize, usize, usize, usize)| -> Option<TriChunk> {
            let mut local_entries: Vec<(u32, u64, u32)> =
                Vec::with_capacity((old_hi - old_lo) + (add_hi - add_lo));
            let mut local_postings: Vec<u8> = Vec::with_capacity((old_hi - old_lo) * 8);
            let mut decoded: Vec<u32> = Vec::new();

            let mut oi = old_lo;
            let mut ai = add_lo;
            while oi < old_hi || ai < add_hi {
                let cmp = match (oi < old_hi, ai < add_hi) {
                    (true, true) => read_old_tri(oi).0.cmp(&added_by_tri[ai].0),
                    (true, false) => std::cmp::Ordering::Less,
                    (false, true) => std::cmp::Ordering::Greater,
                    (false, false) => break,
                };
                match cmp {
                    std::cmp::Ordering::Less => {
                        let (tri, p_off, cnt) = read_old_tri(oi);
                        decode_varint_postings_into(parent_raw, p_off, cnt, &mut decoded)?;
                        let rel_off = local_postings.len() as u64;
                        let mut prev_fid = 0u32;
                        let mut out_cnt = 0u32;
                        for &old_fid in &decoded {
                            if let Some(new_fid) =
                                old_to_new.get(old_fid as usize).copied().flatten()
                            {
                                encode_varint_u32(new_fid - prev_fid, &mut local_postings);
                                prev_fid = new_fid;
                                out_cnt += 1;
                            }
                        }
                        if out_cnt > 0 {
                            local_entries.push((tri, rel_off, out_cnt));
                        }
                        oi += 1;
                    }
                    std::cmp::Ordering::Equal => {
                        let (tri, p_off, cnt) = read_old_tri(oi);
                        decode_varint_postings_into(parent_raw, p_off, cnt, &mut decoded)?;
                        let add_fids = &added_by_tri[ai].1;
                        let rel_off = local_postings.len() as u64;
                        let mut prev_fid = 0u32;
                        let mut out_cnt = 0u32;
                        let mut di = 0usize;
                        let mut aj = 0usize;
                        while di < decoded.len() || aj < add_fids.len() {
                            let next_old = loop {
                                if di >= decoded.len() {
                                    break None;
                                }
                                if let Some(nf) =
                                    old_to_new.get(decoded[di] as usize).copied().flatten()
                                {
                                    break Some(nf);
                                }
                                di += 1;
                            };
                            let next_add = add_fids.get(aj).copied();
                            let pick = match (next_old, next_add) {
                                (Some(o), Some(a)) => {
                                    if o < a {
                                        di += 1;
                                        o
                                    } else if a < o {
                                        aj += 1;
                                        a
                                    } else {
                                        di += 1;
                                        aj += 1;
                                        o
                                    }
                                }
                                (Some(o), None) => {
                                    di += 1;
                                    o
                                }
                                (None, Some(a)) => {
                                    aj += 1;
                                    a
                                }
                                (None, None) => break,
                            };
                            encode_varint_u32(pick - prev_fid, &mut local_postings);
                            prev_fid = pick;
                            out_cnt += 1;
                        }
                        if out_cnt > 0 {
                            local_entries.push((tri, rel_off, out_cnt));
                        }
                        oi += 1;
                        ai += 1;
                    }
                    std::cmp::Ordering::Greater => {
                        let (tri, ref add_fids) = added_by_tri[ai];
                        let rel_off = local_postings.len() as u64;
                        let mut prev_fid = 0u32;
                        for &fid in add_fids {
                            encode_varint_u32(fid - prev_fid, &mut local_postings);
                            prev_fid = fid;
                        }
                        if !add_fids.is_empty() {
                            local_entries.push((tri, rel_off, add_fids.len() as u32));
                        }
                        ai += 1;
                    }
                }
            }
            Some((local_entries, local_postings))
        };

    let chunk_results: Vec<TriChunk> = if n_chunks == 1 {
        vec![merge_chunk(chunk_bounds[0])?]
    } else {
        chunk_bounds
            .into_par_iter()
            .map(merge_chunk)
            .collect::<Option<Vec<_>>>()?
    };

    let total_entries: usize = chunk_results.iter().map(|(e, _)| e.len()).sum();
    let total_postings: usize = chunk_results.iter().map(|(_, p)| p.len()).sum();
    let mut tri_entries: Vec<(u32, u64, u32)> = Vec::with_capacity(total_entries);
    let mut postings_blob: Vec<u8> = Vec::with_capacity(total_postings);
    for (entries, postings) in chunk_results {
        let base_off = postings_blob.len() as u64;
        for (tri, rel_off, cnt) in entries {
            tri_entries.push((tri, base_off + rel_off, cnt));
        }
        postings_blob.extend_from_slice(&postings);
    }

    Some(serialize_vtr6(
        &new_paths,
        &new_blob_oids,
        &new_blooms,
        &tri_entries,
        &postings_blob,
        &new_unindexed,
    ))
}

static DEFER_COLD_INDEX_BUILD: std::sync::atomic::AtomicBool =
    std::sync::atomic::AtomicBool::new(false);
static COLD_INDEX_BUILD_DEFERRED: std::sync::atomic::AtomicBool =
    std::sync::atomic::AtomicBool::new(false);

/// When set, a grep that finds no trigram index for its base scans directly instead of building
/// the index first. Long-lived callers (the MCP server) leave this off and build inline.
pub fn set_defer_cold_index_build(defer: bool) {
    DEFER_COLD_INDEX_BUILD.store(defer, std::sync::atomic::Ordering::Relaxed);
}

/// True once if a grep in this process skipped a cold index build (see
/// [`set_defer_cold_index_build`]); the caller should build it with [`prebuild_trigram_index`].
pub fn take_deferred_cold_index_build() -> bool {
    COLD_INDEX_BUILD_DEFERRED.swap(false, std::sync::atomic::Ordering::Relaxed)
}

/// Build (or load) the trigram index for `base_oid` so later greps are index-assisted.
pub fn prebuild_trigram_index(repo_root: &Path, base_oid: &str) -> bool {
    let Ok(repo) = gix::open(repo_root) else {
        return false;
    };
    build_or_load_trigram_index(repo_root, base_oid, &repo, None).is_some()
}

fn build_or_load_trigram_index(
    repo_root: &Path,
    base_oid: &str,
    repo: &gix::Repository,
    entries_opt: Option<&[(String, Option<gix::ObjectId>)]>,
) -> Option<MappedTrigram> {
    let idx_path = trigram_index_path(repo_root, base_oid);
    if let Some(raw) = read_cached_trigram_bytes(&idx_path) {
        return Some(raw);
    }

    // Try Merkle-incremental update from parent commit's VTR6 index first!
    let parent_hex = gix::ObjectId::from_hex(base_oid.as_bytes())
        .ok()
        .and_then(|oid| repo.find_object(oid).ok())
        .and_then(|obj| obj.try_into_commit().ok())
        .and_then(|c| c.parent_ids().next())
        .map(|pid| pid.to_hex().to_string());

    if let Some(ref p_hex) = parent_hex {
        let parent_idx_path = trigram_index_path(repo_root, p_hex);
        if parent_idx_path.is_file() {
            if let Some(parent_raw) = read_cached_trigram_bytes(&parent_idx_path) {
                if let Some(buf) = build_vtr6_incremental(repo_root, p_hex, base_oid, &parent_raw) {
                    write_index_atomic(&idx_path, &buf);
                    let mapped = MappedTrigram::Heap(Arc::new(buf));
                    cache_trigram_bytes(&idx_path, mapped.clone());
                    return Some(mapped);
                }
            }
        }
    }

    // One-shot CLI callers ask to defer the cold build: the query scans blobs directly (the same
    // reads the build would do, minus building and writing the index) and the CLI builds the
    // index in a detached background process for the next query.
    if DEFER_COLD_INDEX_BUILD.load(std::sync::atomic::Ordering::Relaxed) {
        COLD_INDEX_BUILD_DEFERRED.store(true, std::sync::atomic::Ordering::Relaxed);
        return None;
    }

    // One cold build per index at a time across processes (lease daemons prewarm the same base):
    // if another process holds the build lock, answer without the index for now.
    let lock_path = idx_path.with_extension("building");
    if let Some(parent) = lock_path.parent() {
        let _ = fs::create_dir_all(parent);
    }
    let stale = fs::metadata(&lock_path)
        .and_then(|m| m.modified())
        .ok()
        .and_then(|t| t.elapsed().ok())
        .is_some_and(|age| age > std::time::Duration::from_secs(600));
    if stale {
        let _ = fs::remove_file(&lock_path);
    }
    let Ok(_lock_file) = fs::OpenOptions::new()
        .write(true)
        .create_new(true)
        .open(&lock_path)
    else {
        return None;
    };
    struct RemoveOnDrop(PathBuf);
    impl Drop for RemoveOnDrop {
        fn drop(&mut self) {
            let _ = fs::remove_file(&self.0);
        }
    }
    let _lock_guard = RemoveOnDrop(lock_path);

    // Fall back to parallel cold build
    let owned_entries: Vec<(String, Option<gix::ObjectId>)>;
    let entries: &[(String, Option<gix::ObjectId>)] = match entries_opt {
        Some(e) => e,
        None => {
            let oid = gix::ObjectId::from_hex(base_oid.as_bytes()).ok()?;
            let tree_id = repo
                .find_object(oid)
                .ok()?
                .try_into_commit()
                .ok()?
                .tree_id()
                .ok()?
                .detach();
            let mut map = BTreeMap::new();
            collect_gix_tree_blobs(repo, tree_id, "", &[], &mut map)?;
            owned_entries = map.into_iter().collect();
            &owned_entries
        }
    };

    let buf = build_vtr6_cold(repo, entries);
    write_index_atomic(&idx_path, &buf);
    let mapped = MappedTrigram::Heap(Arc::new(buf));
    cache_trigram_bytes(&idx_path, mapped.clone());
    Some(mapped)
}

#[cfg(test)]
fn decode_vtr_paths(
    raw: &[u8],
    n_files: usize,
    file_offsets_off: usize,
    ids: &[u32],
) -> Option<HashSet<String>> {
    if ids.is_empty() {
        return Some(HashSet::new());
    }
    let mut out = HashSet::with_capacity(ids.len());
    for &id in ids {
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

fn decode_vtr7_paths_with_oids(
    raw: &[u8],
    hdr: &Vtr7Header,
    ids: &[u32],
) -> Option<Vec<(String, Option<gix::ObjectId>)>> {
    if ids.is_empty() {
        return Some(Vec::new());
    }
    let mut out = Vec::with_capacity(ids.len());
    for &id in ids {
        let idx = id as usize;
        if idx >= hdr.n_files {
            continue;
        }
        let o_pos = hdr.file_offsets_off + idx * 8;
        let f_off = usize::try_from(u64::from_le_bytes(
            raw.get(o_pos..o_pos + 8)?.try_into().ok()?,
        ))
        .ok()?;
        let len = u16::from_le_bytes(raw.get(f_off..f_off + 2)?.try_into().ok()?) as usize;
        let oid_pos = hdr.blob_oids_off + idx * 20;
        let oid = bytes_to_oid(raw.get(oid_pos..oid_pos + 20)?);
        if let Ok(s) = std::str::from_utf8(raw.get(f_off + 2..f_off + 2 + len)?) {
            out.push((s.to_string(), oid));
        }
    }
    Some(out)
}

fn intersect_sorted_u32(a: &[u32], b: &[u32]) -> Vec<u32> {
    let mut out = Vec::with_capacity(a.len().min(b.len()));
    let (mut i, mut j) = (0usize, 0usize);
    while i < a.len() && j < b.len() {
        match a[i].cmp(&b[j]) {
            std::cmp::Ordering::Equal => {
                out.push(a[i]);
                i += 1;
                j += 1;
            }
            std::cmp::Ordering::Less => i += 1,
            std::cmp::Ordering::Greater => j += 1,
        }
    }
    out
}

fn union_sorted_u32(a: &[u32], b: &[u32]) -> Vec<u32> {
    let mut out = Vec::with_capacity(a.len() + b.len());
    let (mut i, mut j) = (0usize, 0usize);
    while i < a.len() && j < b.len() {
        match a[i].cmp(&b[j]) {
            std::cmp::Ordering::Equal => {
                out.push(a[i]);
                i += 1;
                j += 1;
            }
            std::cmp::Ordering::Less => {
                out.push(a[i]);
                i += 1;
            }
            std::cmp::Ordering::Greater => {
                out.push(b[j]);
                j += 1;
            }
        }
    }
    if i < a.len() {
        out.extend_from_slice(&a[i..]);
    }
    if j < b.len() {
        out.extend_from_slice(&b[j..]);
    }
    out
}

fn query_trigram_ids_vtr7(
    raw: &[u8],
    hdr: &Vtr7Header,
    query_trigrams: &[[u8; 3]],
) -> Option<Vec<u32>> {
    let mut posting_ranges: Vec<(usize, usize)> = Vec::with_capacity(query_trigrams.len());
    let mut all_found = true;
    for &qt in query_trigrams {
        let mut lo = 0usize;
        let mut hi = hdr.n_tris;
        let mut found: Option<(usize, usize)> = None;
        while lo < hi {
            let mid = lo + (hi - lo) / 2;
            let rec = hdr.tri_dir_off + mid * VTR7_TRI_REC_SIZE;
            let tri = [raw[rec], raw[rec + 1], raw[rec + 2]];
            match tri.cmp(&qt) {
                std::cmp::Ordering::Equal => {
                    let cnt = u32::from_le_bytes(raw[rec + 4..rec + 8].try_into().ok()?) as usize;
                    let p_off = usize::try_from(u64::from_le_bytes(
                        raw[rec + 8..rec + 16].try_into().ok()?,
                    ))
                    .ok()?;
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
        posting_ranges.sort_unstable_by_key(|&(_, cnt)| cnt);
        let mut cur = decode_varint_postings(raw, posting_ranges[0].0, posting_ranges[0].1)?;
        for &(off, cnt) in &posting_ranges[1..] {
            let next = decode_varint_postings(raw, off, cnt)?;
            cur = intersect_sorted_u32(&cur, &next);
            if cur.is_empty() {
                break;
            }
        }
        cur
    } else {
        Vec::new()
    };

    if hdr.n_unindexed > 0 {
        let mut unidx = Vec::with_capacity(hdr.n_unindexed);
        for k in 0..hdr.n_unindexed {
            let p = hdr.unindexed_off + k * 4;
            unidx.push(u32::from_le_bytes(raw[p..p + 4].try_into().ok()?));
        }
        acc = union_sorted_u32(&acc, &unidx);
    }
    Some(acc)
}

fn query_bigram_bloom_ids_vtr7(
    raw: &[u8],
    hdr: &Vtr7Header,
    query_bigrams: &[(u8, u8)],
) -> Option<Vec<u32>> {
    if query_bigrams.is_empty() {
        return None;
    }
    let mut q_bloom: BigramBloom = [0u64; 16];
    for &(b0, b1) in query_bigrams {
        set_bigram_bloom(&mut q_bloom, b0, b1);
    }
    let mut q_words: Vec<(usize, u64)> = Vec::with_capacity(16);
    for (wi, &mask) in q_bloom.iter().enumerate() {
        if mask != 0 {
            q_words.push((wi * 8, mask));
        }
    }

    let mut acc: Vec<u32> = Vec::new();
    for idx in 0..hdr.n_files {
        let base = hdr.blooms_off + idx * BIGRAM_BLOOM_BYTES;
        let mut matched = true;
        for &(w_off, mask) in &q_words {
            let p = base + w_off;
            let word = u64::from_le_bytes(raw[p..p + 8].try_into().ok()?);
            if (word & mask) != mask {
                matched = false;
                break;
            }
        }
        if matched {
            acc.push(idx as u32);
        }
    }
    if hdr.n_unindexed > 0 {
        let mut unidx = Vec::with_capacity(hdr.n_unindexed);
        for k in 0..hdr.n_unindexed {
            let p = hdr.unindexed_off + k * 4;
            unidx.push(u32::from_le_bytes(raw[p..p + 4].try_into().ok()?));
        }
        acc = union_sorted_u32(&acc, &unidx);
    }
    Some(acc)
}

#[cfg(test)]
fn query_trigram_bytes(raw: &[u8], query_trigrams: &[[u8; 3]]) -> Option<HashSet<String>> {
    if let Some(hdr) = parse_vtr7_header(raw) {
        let ids = query_trigram_ids_vtr7(raw, &hdr, query_trigrams)?;
        let decoded = decode_vtr7_paths_with_oids(raw, &hdr, &ids)?;
        return Some(decoded.into_iter().map(|(p, _)| p).collect());
    }
    let (n_files, file_offsets_off, n_tris, tri_dir_off, n_unindexed, unindexed_off) =
        if raw.len() >= 32 && (&raw[0..4] == b"VTR6" || &raw[0..4] == b"VTR5") {
            (
                u32::from_le_bytes(raw[4..8].try_into().ok()?) as usize,
                u32::from_le_bytes(raw[8..12].try_into().ok()?) as usize,
                u32::from_le_bytes(raw[16..20].try_into().ok()?) as usize,
                u32::from_le_bytes(raw[20..24].try_into().ok()?) as usize,
                u32::from_le_bytes(raw[24..28].try_into().ok()?) as usize,
                u32::from_le_bytes(raw[28..32].try_into().ok()?) as usize,
            )
        } else if raw.len() >= 28 && &raw[0..4] == b"VTR4" {
            (
                u32::from_le_bytes(raw[4..8].try_into().ok()?) as usize,
                u32::from_le_bytes(raw[8..12].try_into().ok()?) as usize,
                u32::from_le_bytes(raw[12..16].try_into().ok()?) as usize,
                u32::from_le_bytes(raw[16..20].try_into().ok()?) as usize,
                u32::from_le_bytes(raw[20..24].try_into().ok()?) as usize,
                u32::from_le_bytes(raw[24..28].try_into().ok()?) as usize,
            )
        } else {
            return None;
        };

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
        posting_ranges.sort_unstable_by_key(|&(_, cnt)| cnt);
        let mut cur = decode_varint_postings(raw, posting_ranges[0].0, posting_ranges[0].1)?;
        for &(off, cnt) in &posting_ranges[1..] {
            let next = decode_varint_postings(raw, off, cnt)?;
            cur = intersect_sorted_u32(&cur, &next);
            if cur.is_empty() {
                break;
            }
        }
        cur
    } else {
        Vec::new()
    };

    if n_unindexed > 0 {
        acc.extend(read_u32_list(unindexed_off, n_unindexed)?);
    }
    decode_vtr_paths(raw, n_files, file_offsets_off, &acc)
}

#[cfg(test)]
fn query_bigram_bloom_bytes(raw: &[u8], query_bigrams: &[(u8, u8)]) -> Option<HashSet<String>> {
    if let Some(hdr) = parse_vtr7_header(raw) {
        let ids = query_bigram_bloom_ids_vtr7(raw, &hdr, query_bigrams)?;
        let decoded = decode_vtr7_paths_with_oids(raw, &hdr, &ids)?;
        return Some(decoded.into_iter().map(|(p, _)| p).collect());
    }
    if raw.len() < 32 || &raw[0..4] != b"VTR6" || query_bigrams.is_empty() {
        return None;
    }
    let n_files = u32::from_le_bytes(raw[4..8].try_into().ok()?) as usize;
    let file_offsets_off = u32::from_le_bytes(raw[8..12].try_into().ok()?) as usize;
    let blooms_off = u32::from_le_bytes(raw[12..16].try_into().ok()?) as usize;
    let n_unindexed = u32::from_le_bytes(raw[24..28].try_into().ok()?) as usize;
    let unindexed_off = u32::from_le_bytes(raw[28..32].try_into().ok()?) as usize;
    if blooms_off + n_files * BIGRAM_BLOOM_BYTES > raw.len()
        || unindexed_off + n_unindexed * 4 > raw.len()
    {
        return None;
    }

    let mut q_bloom: BigramBloom = [0u64; 16];
    for &(b0, b1) in query_bigrams {
        set_bigram_bloom(&mut q_bloom, b0, b1);
    }
    let mut q_words: Vec<(usize, u64)> = Vec::with_capacity(16);
    for (wi, &mask) in q_bloom.iter().enumerate() {
        if mask != 0 {
            q_words.push((wi * 8, mask));
        }
    }

    let mut acc: Vec<u32> = Vec::new();
    for idx in 0..n_files {
        let base = blooms_off + idx * BIGRAM_BLOOM_BYTES;
        let mut matched = true;
        for &(w_off, mask) in &q_words {
            let p = base + w_off;
            let word = u64::from_le_bytes(raw[p..p + 8].try_into().ok()?);
            if (word & mask) != mask {
                matched = false;
                break;
            }
        }
        if matched {
            acc.push(idx as u32);
        }
    }
    for k in 0..n_unindexed {
        let p = unindexed_off + k * 4;
        acc.push(u32::from_le_bytes(raw[p..p + 4].try_into().ok()?));
    }
    decode_vtr_paths(raw, n_files, file_offsets_off, &acc)
}

fn query_vtr_plan_ids(raw: &[u8], hdr: &Vtr7Header, plan: &QueryPlan) -> Option<Vec<u32>> {
    match plan {
        QueryPlan::All => None,
        QueryPlan::Trigrams(tris) => {
            if tris.is_empty() {
                None
            } else {
                query_trigram_ids_vtr7(raw, hdr, tris)
            }
        }
        QueryPlan::Bigrams(bigrams) => {
            if bigrams.is_empty() {
                None
            } else {
                query_bigram_bloom_ids_vtr7(raw, hdr, bigrams)
            }
        }
        QueryPlan::And(subplans) => {
            let mut acc: Option<Vec<u32>> = None;
            for sp in subplans {
                if let Some(ids) = query_vtr_plan_ids(raw, hdr, sp) {
                    acc = Some(match acc {
                        None => ids,
                        Some(prev) => intersect_sorted_u32(&prev, &ids),
                    });
                }
            }
            acc
        }
        QueryPlan::Or(branches) => {
            let mut union: Vec<u32> = Vec::new();
            for b in branches {
                let ids = query_vtr_plan_ids(raw, hdr, b)?;
                union = union_sorted_u32(&union, &ids);
            }
            Some(union)
        }
    }
}

/// Evaluate a sound `QueryPlan` (`Trigrams`, `Bigrams`, `And`, `Or`) directly on `VTR7` bytes,
/// returning `(path, Option<gix::ObjectId>)` pairs with inline blob OIDs (zero Git tree walks!).
fn query_vtr_plan_with_oids(
    raw: &[u8],
    plan: &QueryPlan,
) -> Option<Vec<(String, Option<gix::ObjectId>)>> {
    let hdr = parse_vtr7_header(raw)?;
    let ids = query_vtr_plan_ids(raw, &hdr, plan)?;
    decode_vtr7_paths_with_oids(raw, &hdr, &ids)
}

/// Evaluate a sound `QueryPlan` (`Trigrams`, `Bigrams`, `And`, `Or`) directly on `VTR7` bytes.
fn query_vtr_plan(raw: &[u8], plan: &QueryPlan) -> Option<HashSet<String>> {
    Some(
        query_vtr_plan_with_oids(raw, plan)?
            .into_iter()
            .map(|(p, _)| p)
            .collect(),
    )
}

/// Zero-subprocess path listing directly from mmap'd `VTR7`/`VTR6` file table.
fn list_vtr_paths(raw: &[u8]) -> Option<Vec<String>> {
    if let Some(hdr) = parse_vtr7_header(raw) {
        let mut out = Vec::with_capacity(hdr.n_files);
        for idx in 0..hdr.n_files {
            let p = hdr.file_offsets_off + idx * 8;
            let off =
                usize::try_from(u64::from_le_bytes(raw.get(p..p + 8)?.try_into().ok()?)).ok()?;
            if off + 2 > raw.len() {
                return None;
            }
            let plen = u16::from_le_bytes(raw[off..off + 2].try_into().ok()?) as usize;
            if off + 2 + plen > raw.len() {
                return None;
            }
            if let Ok(s) = std::str::from_utf8(&raw[off + 2..off + 2 + plen]) {
                out.push(s.to_string());
            }
        }
        return Some(out);
    }
    if raw.len() < 32 || &raw[0..4] != b"VTR6" {
        return None;
    }
    let n_files = u32::from_le_bytes(raw[4..8].try_into().ok()?) as usize;
    let file_offsets_off = u32::from_le_bytes(raw[8..12].try_into().ok()?) as usize;
    if file_offsets_off + n_files * 4 > raw.len() {
        return None;
    }
    let mut out = Vec::with_capacity(n_files);
    for idx in 0..n_files {
        let p = file_offsets_off + idx * 4;
        let off = u32::from_le_bytes(raw[p..p + 4].try_into().ok()?) as usize;
        if off + 2 > raw.len() {
            return None;
        }
        let plen = u16::from_le_bytes(raw[off..off + 2].try_into().ok()?) as usize;
        if off + 2 + plen > raw.len() {
            return None;
        }
        if let Ok(s) = std::str::from_utf8(&raw[off + 2..off + 2 + plen]) {
            out.push(s.to_string());
        }
    }
    Some(out)
}

// ============================================================================
// VSYM2: Zero-Copy Mmap Repo Symbol & Outline Index
// ============================================================================

#[derive(Debug, Clone)]
pub(crate) struct IndexedSymbol {
    pub(crate) hit: RepoSymbolHit,
    pub(crate) doc_start_byte: Option<usize>,
    pub(crate) doc_start_line: Option<usize>,
}

fn first_decl_line(body_text: &str) -> &str {
    let mut fallback: Option<&str> = None;
    for raw_line in body_text.lines() {
        let trimmed = raw_line.trim();
        if trimmed.is_empty() {
            continue;
        }
        if fallback.is_none() {
            fallback = Some(trimmed);
        }
        // Skip leading Rust attributes (`#[...]`) or Python/TS decorators (`@...`) when possible
        if trimmed.starts_with("#[") || trimmed.starts_with('@') {
            continue;
        }
        return trimmed;
    }
    fallback.unwrap_or("")
}

fn truncate_signature(line: &str, max_bytes: usize) -> String {
    if line.len() <= max_bytes {
        return line.to_string();
    }
    let mut end = max_bytes;
    while end > 0 && !line.is_char_boundary(end) {
        end -= 1;
    }
    line[..end].to_string()
}

fn infer_symbol_kind(_lang: LangKind, decl_line: &str) -> String {
    let mut s = decl_line.trim();
    loop {
        if let Some(rest) = s.strip_prefix("export ") {
            s = rest.trim_start();
        } else if let Some(rest) = s.strip_prefix("default ") {
            s = rest.trim_start();
        } else if let Some(rest) = s.strip_prefix("declare ") {
            s = rest.trim_start();
        } else if let Some(rest) = s.strip_prefix("abstract ") {
            s = rest.trim_start();
        } else if let Some(rest) = s.strip_prefix("async ") {
            s = rest.trim_start();
        } else if let Some(rest) = s.strip_prefix("unsafe ") {
            s = rest.trim_start();
        } else if let Some(rest) = s.strip_prefix("pub(") {
            if let Some(close) = rest.find(')') {
                s = rest[close + 1..].trim_start();
            } else {
                break;
            }
        } else if let Some(rest) = s.strip_prefix("pub ") {
            s = rest.trim_start();
        } else {
            break;
        }
    }
    if s.starts_with("fn ")
        || s.starts_with("function ")
        || s.starts_with("func ")
        || s.starts_with("def ")
    {
        "fn".to_string()
    } else if s.starts_with("class ") {
        "class".to_string()
    } else if s.starts_with("struct ") {
        "struct".to_string()
    } else if s.starts_with("enum ") {
        "enum".to_string()
    } else if s.starts_with("trait ") {
        "trait".to_string()
    } else if s.starts_with("impl ") || s.starts_with("impl<") {
        "impl".to_string()
    } else if s.starts_with("mod ") {
        "mod".to_string()
    } else if s.starts_with("interface ") {
        "interface".to_string()
    } else if s.starts_with("type ") {
        "type".to_string()
    } else if s.starts_with("const ") || s.starts_with("static ") {
        "const".to_string()
    } else if s.starts_with("let ") || s.starts_with("var ") {
        "var".to_string()
    } else {
        "decl".to_string()
    }
}

fn byte_offsets_to_lines(bytes: &[u8], offsets: &[usize]) -> Vec<usize> {
    if offsets.is_empty() {
        return Vec::new();
    }
    let mut indexed: Vec<(usize, usize)> = offsets
        .iter()
        .enumerate()
        .map(|(i, &off)| (off.min(bytes.len()), i))
        .collect();
    indexed.sort_unstable_by_key(|&(off, _)| off);
    let mut out = vec![1usize; offsets.len()];
    let mut pos = 0usize;
    let mut line = 1usize;
    for (target, slot) in indexed {
        while pos < target {
            if bytes[pos] == b'\n' {
                line += 1;
            }
            pos += 1;
        }
        out[slot] = line;
    }
    out
}

fn is_symbol_indexable_path(path: &str) -> bool {
    LangKind::from_path(path).is_some() || path.ends_with(".vue")
}

fn extract_decls_for_path(path: &str, bytes: &[u8]) -> Vec<vepo_lift::ts_lift::ExtractedDecl> {
    if let Some(lang) = LangKind::from_path(path) {
        return extract_file(lang, bytes)
            .map(|e| e.decls.into_values().collect())
            .unwrap_or_default();
    }
    if path.ends_with(".vue") {
        let mut out = Vec::new();
        for blk in vepo_lift::vue_lift::extract_vue_script_blocks(bytes) {
            if let Some(extracted) =
                extract_file(blk.lang, &bytes[blk.content_start..blk.content_end])
            {
                for mut d in extracted.decls.into_values() {
                    d.body.start += blk.content_start;
                    d.body.end += blk.content_start;
                    if let Some(ref mut doc) = d.doc {
                        doc.start += blk.content_start;
                        doc.end += blk.content_start;
                    }
                    out.push(d);
                }
            }
        }
        return out;
    }
    Vec::new()
}

fn extract_file_symbols(path: &str, bytes: &[u8], from_delta: bool) -> Vec<IndexedSymbol> {
    if !is_symbol_indexable_path(path) {
        return Vec::new();
    }
    let lang = LangKind::from_path(path).unwrap_or(LangKind::TypeScript);
    if bytes.is_empty() || bytes.len() > 2 * 1024 * 1024 || is_binary_prefix(bytes) {
        return Vec::new();
    }
    let mut decls = extract_decls_for_path(path, bytes);
    if decls.is_empty() {
        return Vec::new();
    }
    decls.sort_unstable_by_key(|d| d.body.start);

    // Collect all byte offsets (start, end, optional doc_start) for one O(N) line-number pass
    let mut query_offsets: Vec<usize> = Vec::with_capacity(decls.len() * 3);
    for d in &decls {
        let end_adj = if d.body.end > d.body.start && bytes.get(d.body.end - 1) == Some(&b'\n') {
            d.body.end - 1
        } else {
            d.body.end
        };
        query_offsets.push(d.body.start);
        query_offsets.push(end_adj);
        query_offsets.push(d.doc.as_ref().map(|doc| doc.start).unwrap_or(d.body.start));
    }
    let lines = byte_offsets_to_lines(bytes, &query_offsets);

    let mut out = Vec::with_capacity(decls.len());
    for (i, d) in decls.into_iter().enumerate() {
        let start_line = lines[i * 3];
        let end_line = lines[i * 3 + 1].max(start_line);
        let (doc_start_byte, doc_start_line) = match d.doc {
            Some(doc) => (Some(doc.start), Some(lines[i * 3 + 2])),
            None => (None, None),
        };
        let decl_line = first_decl_line(&d.body.text);
        let kind = infer_symbol_kind(lang, decl_line);
        let signature = truncate_signature(decl_line, 200);
        out.push(IndexedSymbol {
            hit: RepoSymbolHit {
                path: path.to_string(),
                symbol: d.symbol,
                kind,
                start_line,
                end_line,
                start_byte: d.body.start,
                end_byte: d.body.end,
                signature,
                from_delta,
            },
            doc_start_byte,
            doc_start_line,
        });
    }
    out
}

static SYMBOL_INDEX_CACHE: OnceLock<Mutex<HashMap<String, Arc<Vsym2Index>>>> = OnceLock::new();

fn symbol_cache_key(repo_root: &Path, base_oid: &str) -> String {
    format!("{}::{}", repo_root.display(), base_oid)
}

fn get_cached_symbol_index(repo_root: &Path, base_oid: &str) -> Option<Arc<Vsym2Index>> {
    let cache = SYMBOL_INDEX_CACHE.get_or_init(|| Mutex::new(HashMap::new()));
    let key = symbol_cache_key(repo_root, base_oid);
    cache.lock().ok()?.get(&key).cloned()
}

fn insert_cached_symbol_index(repo_root: &Path, base_oid: &str, idx: Arc<Vsym2Index>) {
    let cache = SYMBOL_INDEX_CACHE.get_or_init(|| Mutex::new(HashMap::new()));
    if let Ok(mut guard) = cache.lock() {
        if guard.len() >= 16 {
            guard.clear();
        }
        guard.insert(symbol_cache_key(repo_root, base_oid), idx);
    }
}

/// Open an already-built `.vsym2` index via zero-copy mmap (without triggering a cold build).
fn try_open_symbol_index(repo_root: &Path, base_oid: &str) -> Option<Arc<Vsym2Index>> {
    if let Some(idx) = get_cached_symbol_index(repo_root, base_oid) {
        return Some(idx);
    }
    let sym_path = symbol_index_path(repo_root, base_oid);
    if sym_path.is_file() {
        let idx = Arc::new(Vsym2Index::open(&sym_path)?);
        insert_cached_symbol_index(repo_root, base_oid, idx.clone());
        return Some(idx);
    }
    None
}

fn load_or_build_symbol_index(repo_root: &Path, base_oid: &str) -> Option<Arc<Vsym2Index>> {
    if let Some(idx) = try_open_symbol_index(repo_root, base_oid) {
        return Some(idx);
    }
    let sym_path = symbol_index_path(repo_root, base_oid);

    let repo = open_cached_gix_repo(repo_root)?;
    let oid = gix::ObjectId::from_hex(base_oid.as_bytes()).ok()?;
    let commit = repo.find_object(oid).ok()?.try_into_commit().ok()?;

    // Try Merkle-incremental symbol index update from parent commit's `.vsym2`
    if let Some(parent_id) = commit.parent_ids().next() {
        let parent_hex = parent_id.to_hex().to_string();
        if let Some(parent_sym) = try_open_symbol_index(repo_root, &parent_hex) {
            if let Some(diffs) = diff_git_trees(repo_root, &parent_hex, base_oid) {
                if diffs.len() <= 256 {
                    let mut by_path = parent_sym.to_by_path();
                    let mut to_parse: Vec<(String, Vec<u8>)> = Vec::new();
                    for (path, entry) in diffs {
                        by_path.remove(&path);
                        if let Some(GitTreeEntry::File { bytes, .. }) = entry {
                            if is_symbol_indexable_path(&path) {
                                to_parse.push((path, bytes));
                            }
                        }
                    }
                    let parsed: Vec<(String, Vec<IndexedSymbol>)> = to_parse
                        .par_iter()
                        .map(|(p, b)| (p.clone(), extract_file_symbols(p, b, false)))
                        .collect();
                    for (p, syms) in parsed {
                        if !syms.is_empty() {
                            by_path.insert(p, syms);
                        }
                    }
                    let buf = serialize_vsym2(&by_path);
                    write_index_atomic(&sym_path, &buf);
                    let arc = Arc::new(
                        Vsym2Index::open(&sym_path).or_else(|| Vsym2Index::from_bytes(buf))?,
                    );
                    insert_cached_symbol_index(repo_root, base_oid, arc.clone());
                    return Some(arc);
                }
            }
        }
    }

    // Parallel cold build across all supported language files (including `.vue`) in the pinned commit tree
    let tree_id = commit.tree_id().ok()?.detach();
    drop(commit);
    let mut tree_entries: BTreeMap<String, Option<gix::ObjectId>> = BTreeMap::new();
    collect_gix_tree_blobs(&repo, tree_id, "", &[], &mut tree_entries)?;

    let lang_entries: Vec<(String, gix::ObjectId)> = tree_entries
        .into_iter()
        .filter_map(|(p, oid_opt)| {
            if is_symbol_indexable_path(&p) {
                oid_opt.map(|oid| (p, oid))
            } else {
                None
            }
        })
        .collect();

    let sync_repo = repo.into_sync();
    let parsed: Vec<(String, Vec<IndexedSymbol>)> = lang_entries
        .par_iter()
        .map_init(
            || sync_repo.to_thread_local(),
            |tl, (path, blob_oid)| {
                let Ok(obj) = tl.find_object(*blob_oid) else {
                    return (path.clone(), Vec::new());
                };
                (
                    path.clone(),
                    extract_file_symbols(path, obj.data.as_slice(), false),
                )
            },
        )
        .filter(|(_, syms)| !syms.is_empty())
        .collect();

    let by_path: HashMap<String, Vec<IndexedSymbol>> = parsed.into_iter().collect();
    let buf = serialize_vsym2(&by_path);
    write_index_atomic(&sym_path, &buf);
    let arc = Arc::new(Vsym2Index::open(&sym_path).or_else(|| Vsym2Index::from_bytes(buf))?);
    insert_cached_symbol_index(repo_root, base_oid, arc.clone());
    Some(arc)
}

// ============================================================================
// Sparse Line-Offset Checkpoint Cache (O(1) Line-Range Reads)
// ============================================================================

const LINE_CHECKPOINT_STRIDE: usize = 64;
const LINE_CHECKPOINT_CACHE_CAP: usize = 512;

struct LineCheckpointEntry {
    checkpoints: Vec<usize>,
    total_lines: usize,
}

struct LineCheckpointCache {
    map: HashMap<String, Arc<LineCheckpointEntry>>,
    order: VecDeque<String>,
}

impl LineCheckpointCache {
    fn new() -> Self {
        Self {
            map: HashMap::with_capacity(64),
            order: VecDeque::with_capacity(64),
        }
    }

    fn get(&self, key: &str) -> Option<Arc<LineCheckpointEntry>> {
        self.map.get(key).cloned()
    }

    fn insert(&mut self, key: String, val: Arc<LineCheckpointEntry>) {
        if let Some(existing) = self.map.get_mut(&key) {
            *existing = val;
            return;
        }
        while self.map.len() >= LINE_CHECKPOINT_CACHE_CAP {
            if let Some(old) = self.order.pop_front() {
                self.map.remove(&old);
            } else {
                break;
            }
        }
        self.order.push_back(key.clone());
        self.map.insert(key, val);
    }
}

static LINE_CHECKPOINT_CACHE: OnceLock<Mutex<LineCheckpointCache>> = OnceLock::new();

fn build_line_checkpoints(bytes: &[u8]) -> LineCheckpointEntry {
    let mut checkpoints = vec![0usize];
    if bytes.is_empty() {
        return LineCheckpointEntry {
            checkpoints,
            total_lines: 0,
        };
    }
    let mut line_idx = 0usize;
    for i in memchr::memchr_iter(b'\n', bytes) {
        line_idx += 1;
        if i + 1 < bytes.len() && line_idx.is_multiple_of(LINE_CHECKPOINT_STRIDE) {
            checkpoints.push(i + 1);
        }
    }
    let total_lines = if bytes.last() == Some(&b'\n') {
        line_idx
    } else {
        line_idx + 1
    };
    LineCheckpointEntry {
        checkpoints,
        total_lines,
    }
}

fn line_byte_offset(bytes: &[u8], checkpoints: &[usize], target_line: usize) -> usize {
    let cp_idx =
        ((target_line - 1) / LINE_CHECKPOINT_STRIDE).min(checkpoints.len().saturating_sub(1));
    let mut cur_line = cp_idx * LINE_CHECKPOINT_STRIDE + 1;
    let mut pos = checkpoints[cp_idx];
    if cur_line >= target_line {
        return pos;
    }
    for nl in memchr::memchr_iter(b'\n', &bytes[pos..]) {
        cur_line += 1;
        if cur_line == target_line {
            return pos + nl + 1;
        }
    }
    pos = bytes.len();
    pos
}

fn slice_lines_with_checkpoints(
    bytes: &[u8],
    entry: &LineCheckpointEntry,
    start_line: usize,
    end_line: usize,
) -> (String, usize) {
    let total = entry.total_lines;
    let eff_start = start_line.max(1);
    if bytes.is_empty() || total == 0 || eff_start > total || end_line < eff_start {
        return (String::new(), total);
    }
    let eff_end = end_line.min(total);
    let start_byte = line_byte_offset(bytes, &entry.checkpoints, eff_start);
    let end_byte = if eff_end >= total {
        bytes.len()
    } else {
        line_byte_offset(bytes, &entry.checkpoints, eff_end + 1)
    };
    (
        String::from_utf8_lossy(&bytes[start_byte..end_byte]).into_owned(),
        total,
    )
}

/// Read Git link bytes without converting a non-UTF-8 target through text.
pub fn git_link_bytes(
    repo_root: &Path,
    base_oid: &str,
    path: &str,
) -> Result<Option<Vec<u8>>, DirectError> {
    let fast = || -> Option<Option<Vec<u8>>> {
        let repo = open_cached_gix_repo(repo_root)?;
        let oid = gix::ObjectId::from_hex(base_oid.as_bytes()).ok()?;
        let tree = repo
            .find_object(oid)
            .ok()?
            .try_into_commit()
            .ok()?
            .tree()
            .ok()?;
        let Some(entry) = tree.lookup_entry_by_path(path).ok()? else {
            return Some(None);
        };
        if !entry.mode().is_link() {
            return Some(None);
        }
        let object = entry.object().ok()?;
        Some(Some(object.data.to_vec()))
    };
    if let Some(entry) = fast() {
        return Ok(entry);
    }
    let ls = Command::new("git")
        .current_dir(repo_root)
        .args(["--literal-pathspecs", "ls-tree", "-z", base_oid, "--", path])
        .output()?;
    if !ls.status.success() {
        return Err(std::io::Error::other(format!("cannot read Git mode for {path}")).into());
    }
    if !ls.stdout.starts_with(b"120000 ") {
        return Ok(None);
    }
    let oid = ls
        .stdout
        .split(|b| *b == b'\t')
        .next()
        .and_then(|prefix| prefix.split(|b| *b == b' ').next_back())
        .and_then(|id| std::str::from_utf8(id).ok())
        .ok_or_else(|| std::io::Error::other("invalid Git link entry"))?;
    let blob = Command::new("git")
        .current_dir(repo_root)
        .args(["cat-file", "blob", oid])
        .output()?;
    if !blob.status.success() {
        return Err(std::io::Error::other(format!("cannot read Git link {path}")).into());
    }
    Ok(Some(blob.stdout))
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
    symbol_index_cache: OnceLock<Option<Arc<Vsym2Index>>>,
    delta_symbols_cache: OnceLock<Vec<RepoSymbolHit>>,
    /// Base paths whose host working-tree file is known byte-identical to the base blob (see
    /// [`clean_worktree_paths`]); greps read those from disk instead of inflating packed blobs.
    worktree_clean: OnceLock<HashSet<String>>,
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
            symbol_index_cache: OnceLock::new(),
            delta_symbols_cache: OnceLock::new(),
            worktree_clean: OnceLock::new(),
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

    /// Native projection must also preserve a Git link renamed without edits.
    /// Git targets are arbitrary bytes on Unix.
    pub fn projected_link(&self, path: &str) -> Result<Option<PathBuf>, DirectError> {
        if let Some(target) = self.symlink_target(path) {
            return Ok(Some(target.into()));
        }
        let source = match self.ops_by_path.get(path).map(Vec::as_slice) {
            Some([op]) => match &op.op {
                OpKind::RenameFile { from } => from.as_str(),
                _ => return Ok(None),
            },
            None => path,
            _ => return Ok(None),
        };
        let Some(oid) = self.base_oid() else {
            return Ok(None);
        };
        let Some(bytes) = git_link_bytes(&self.repo_root, oid, source)? else {
            return Ok(None);
        };
        #[cfg(unix)]
        {
            use std::os::unix::ffi::OsStringExt;
            Ok(Some(std::ffi::OsString::from_vec(bytes).into()))
        }
        #[cfg(not(unix))]
        {
            Ok(Some(String::from_utf8_lossy(&bytes).into_owned().into()))
        }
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
}

fn format_matched_line(
    bytes: &[u8],
    line_start: usize,
    line_end: usize,
    match_start: usize,
    match_end: usize,
) -> String {
    let line = &bytes[line_start..line_end];
    let trimmed = if line.last() == Some(&b'\r') {
        &line[..line.len() - 1]
    } else {
        line
    };
    if trimmed.len() <= MAX_MINIFIED_LINE_LEN {
        return String::from_utf8_lossy(trimmed).into_owned();
    }
    // Minified-line guard: return a centered 512-byte UTF-8-safe window around the match.
    let rel_m_start = match_start.saturating_sub(line_start).min(trimmed.len());
    let rel_m_end = match_end.saturating_sub(line_start).min(trimmed.len());
    let mut win_start = rel_m_start.saturating_sub(128);
    let mut win_end = (rel_m_end + 384).min(trimmed.len());
    if win_end - win_start > MINIFIED_WINDOW_BYTES {
        win_end = (win_start + MINIFIED_WINDOW_BYTES).min(trimmed.len());
    }
    while win_start > 0 && (trimmed[win_start] & 0b1100_0000) == 0b1000_0000 {
        win_start -= 1;
    }
    while win_end < trimmed.len() && (trimmed[win_end] & 0b1100_0000) == 0b1000_0000 {
        win_end += 1;
    }
    let prefix = if win_start > 0 { "…" } else { "" };
    let suffix = if win_end < trimmed.len() { "…" } else { "" };
    format!(
        "{prefix}{}{suffix}",
        String::from_utf8_lossy(&trimmed[win_start..win_end])
    )
}

fn compile_globset(globs: &[String]) -> Option<(Option<GlobSet>, Option<GlobSet>)> {
    if globs.is_empty() {
        return Some((None, None));
    }
    let mut inc = GlobSetBuilder::new();
    let mut exc = GlobSetBuilder::new();
    let mut has_inc = false;
    let mut has_exc = false;
    for raw in globs {
        let g = raw.trim();
        if g.is_empty() {
            continue;
        }
        let (neg, pat) = if let Some(rest) = g.strip_prefix('!') {
            (true, rest)
        } else {
            (false, g)
        };
        let eff = if !pat.contains('/') && !pat.starts_with("**/") {
            format!("**/{pat}")
        } else {
            pat.to_string()
        };
        let compiled = GlobBuilder::new(&eff)
            .literal_separator(false)
            .build()
            .ok()?;
        if neg {
            exc.add(compiled);
            has_exc = true;
        } else {
            inc.add(compiled);
            has_inc = true;
        }
    }
    let inc_set = if has_inc { inc.build().ok() } else { None };
    let exc_set = if has_exc { exc.build().ok() } else { None };
    Some((inc_set, exc_set))
}

fn path_matches_globset(path: &str, inc: Option<&GlobSet>, exc: Option<&GlobSet>) -> bool {
    if let Some(ex) = exc {
        if ex.is_match(path) {
            return false;
        }
    }
    if let Some(i) = inc {
        if !i.is_match(path) {
            return false;
        }
    }
    true
}

/// Compose `refs` in `store`, verify projection on multi-touched paths, and automatically
/// fall back to lossless, commutative in-process 3-way line merge (`diff3_merge_nway`) and
/// Tree-sitter CST 3-way node merge (`try_cst_merge_3way`) for any file that conflicted or
/// failed to project cleanly.
///
/// Guarantees:
/// - Never worse than plain `git merge-file` on UTF-8 text files.
/// - Order-symmetric (`compose(A, B) == compose(B, A)`).
/// - Zero silent wrong merges (true conflicts remain first-class `Conflict` records).
/// - Preserves delete-vs-edit, rename-vs-edit, and executable-bit conflicts.
pub fn compose_resolved(
    repo_root: &Path,
    store: &VepoStore,
    refs: &[&str],
    as_ref: Option<&str>,
    actor: &str,
) -> Result<Delta, DirectError> {
    let inputs = store.pin_inputs(refs)?;
    compose_pinned(repo_root, store, &inputs, refs, as_ref, actor)
}

/// Use the same immutable inputs for algebra, projection checks and merge repair.
pub fn compose_pinned(
    repo_root: &Path,
    store: &VepoStore,
    input_deltas: &[Delta],
    labels: &[&str],
    as_ref: Option<&str>,
    actor: &str,
) -> Result<Delta, DirectError> {
    let composed = store.compose_pinned(input_deltas, as_ref, actor, labels)?;

    let mut touch_count: BTreeMap<String, usize> = BTreeMap::new();
    for d in input_deltas {
        let unique: std::collections::BTreeSet<&str> =
            d.ops.iter().map(|o| o.path.as_str()).collect();
        for p in unique {
            *touch_count.entry(p.to_string()).or_insert(0) += 1;
        }
    }

    let conflicted_paths: std::collections::BTreeSet<String> =
        composed.conflicts.iter().map(|c| c.path.clone()).collect();

    let view = VirtualView::for_delta(repo_root, &composed, store.cas());
    let mut projection_failures: BTreeMap<String, String> = BTreeMap::new();
    for (path, count) in &touch_count {
        // Disjoint body replacements on the same base each passed the byte-exact lift check
        // against that base and cannot overlap, so re-projecting them proves nothing new.
        if *count >= 2
            && !conflicted_paths.contains(path)
            && !only_disjoint_decl_bodies(input_deltas, &composed.base.git_oid, path)
        {
            if let Err(e) = view.read_file(path) {
                projection_failures.insert(path.clone(), e.to_string());
            }
        }
    }

    // Line-merge floor: for a file every input changed and the algebra composed without a
    // conflict, a clean line-level 3-way merge is what Git would produce. Prefer it whenever the
    // structural projection differs, so composing is never worse than `git merge` where Git is
    // clean (structural ops still decide every file where the line merge conflicts).
    let mut prefer_line_merge: BTreeMap<String, String> = BTreeMap::new();
    if input_deltas.len() == 2 {
        for (path, count) in &touch_count {
            if *count < 2
                || conflicted_paths.contains(path)
                || projection_failures.contains_key(path)
            {
                continue;
            }
            let renamed_or_deleted = input_deltas.iter().any(|d| {
                d.ops.iter().any(|op| {
                    op.path == *path
                        && matches!(
                            op.op,
                            vepo_core::OpKind::DeleteFile | vepo_core::OpKind::RenameFile { .. }
                        )
                })
            });
            if renamed_or_deleted {
                continue;
            }
            // Both sides only replace bodies of different, non-nested declarations: the merge is
            // base with two disjoint replacements, which any clean 3-way merge reproduces exactly.
            if only_disjoint_decl_bodies(input_deltas, &composed.base.git_oid, path) {
                continue;
            }
            let Ok(Some((projected, _))) = view.read_file(path) else {
                continue;
            };
            let base = match store
                .find_lca_id(
                    &input_deltas
                        .iter()
                        .map(|d| d.id.clone())
                        .collect::<Vec<_>>(),
                )?
                .and_then(|id| store.get_delta(&id).ok())
            {
                Some(lca) => VirtualView::for_delta(repo_root, &lca, store.cas())
                    .read_file(path)
                    .ok()
                    .flatten(),
                None => read_base_file(repo_root, Some(&composed.base.git_oid), path)
                    .ok()
                    .flatten(),
            };
            let Some((base, _)) = base else { continue };
            let mut sides = Vec::with_capacity(2);
            for d in input_deltas {
                match VirtualView::for_delta(repo_root, d, store.cas()).read_file(path) {
                    Ok(Some((b, _))) => sides.push(b),
                    _ => break,
                }
            }
            if sides.len() != 2 {
                continue;
            }
            let (Ok(base_s), Ok(l), Ok(r), Ok(proj)) = (
                std::str::from_utf8(&base),
                std::str::from_utf8(&sides[0]),
                std::str::from_utf8(&sides[1]),
                std::str::from_utf8(&projected),
            ) else {
                continue;
            };
            // Fast path: the built-in diff3 agreeing byte-for-byte with the structural result is
            // the common case (edits in different declarations); skip spawning Git for it.
            if vepo_core::diff3_merge_nway(base_s, &[l, r]).as_deref() == Some(proj) {
                continue;
            }
            if let Some(line_merged) = git_merge_file_clean(base_s, l, r) {
                if line_merged != proj {
                    prefer_line_merge.insert(path.clone(), line_merged);
                }
            }
        }
    }

    if conflicted_paths.is_empty() && projection_failures.is_empty() && prefer_line_merge.is_empty()
    {
        return Ok(composed);
    }

    // Determine exact 3-way merge base (LCA delta if shared, else git base OID).
    let input_ids: Vec<vepo_core::DeltaId> = input_deltas.iter().map(|d| d.id.clone()).collect();
    let lca_delta = match store.find_lca_id(&input_ids)? {
        Some(lca_id) => store.get_delta(&lca_id).ok(),
        None => None,
    };
    let lca_view = lca_delta
        .as_ref()
        .map(|d| VirtualView::for_delta(repo_root, d, store.cas()));

    let mut candidate_paths: std::collections::BTreeSet<String> = conflicted_paths.clone();
    for p in projection_failures.keys() {
        candidate_paths.insert(p.clone());
    }
    candidate_paths.extend(prefer_line_merge.keys().cloned());

    // Hold a shared GC publication lock across `lift_file_with_mode` (`cas.put`) through
    // `store.put_delta` / `set_ref` so a concurrent `vepo gc` cannot sweep newly written blobs.
    let _pub_guard = store.acquire_pub_lock()?;
    let mut next_ops = composed.ops.clone();
    let mut next_conflicts = composed.conflicts.clone();
    let mut changed = false;

    for path in candidate_paths {
        // Never attempt text/CST 3-way fallback if any touching input deleted or renamed the path.
        let has_delete_or_rename = input_deltas.iter().any(|d| {
            d.ops.iter().any(|op| {
                op.path == path
                    && matches!(
                        op.op,
                        vepo_core::OpKind::DeleteFile | vepo_core::OpKind::RenameFile { .. }
                    )
            })
        });

        // Semantic conflicts (two Deltas binding the same import local name differently) are
        // detected by the algebra on purpose; a line/CST/external text merge would happily keep
        // both bindings and produce code that no longer compiles. Never auto-resolve them.
        let has_semantic_conflict = composed
            .conflicts
            .iter()
            .any(|c| c.path == path && c.key.starts_with("import:local:"));

        let mut resolved_ops: Option<Vec<DeltaOp>> = None;
        if !has_delete_or_rename && !has_semantic_conflict {
            let git_base_opt = read_base_file(repo_root, Some(&composed.base.git_oid), &path)
                .ok()
                .flatten();
            let merge_base_opt = if let Some(ref lv) = lca_view {
                lv.read_file(&path).ok().flatten()
            } else {
                git_base_opt.clone()
            };

            if let (
                Some((git_base_bytes, git_base_exec)),
                Some((merge_base_bytes, merge_base_exec)),
            ) = (git_base_opt, merge_base_opt)
            {
                if let Ok(merge_base_str) = std::str::from_utf8(&merge_base_bytes) {
                    let mut side_strings: Vec<String> = Vec::new();
                    let mut eligible = true;
                    for d in input_deltas {
                        if !d.ops.iter().any(|o| o.path == path) {
                            continue;
                        }
                        let dview = VirtualView::for_delta(repo_root, d, store.cas());
                        match dview.read_file(&path) {
                            Ok(Some((bytes, exec))) if exec == merge_base_exec => {
                                if let Ok(s) = String::from_utf8(bytes) {
                                    if s != merge_base_str {
                                        side_strings.push(s);
                                    }
                                } else {
                                    eligible = false;
                                    break;
                                }
                            }
                            _ => {
                                eligible = false;
                                break;
                            }
                        }
                    }

                    if eligible && side_strings.len() >= 2 {
                        let side_refs: Vec<&str> =
                            side_strings.iter().map(String::as_str).collect();
                        let cfg = vepo_core::VepoConfig::load(repo_root);
                        let allow_mergiraf = cfg.merge_fallback.as_deref() != Some("off");
                        // Two-way: Git's own line merge first (identical to `git merge` where Git
                        // is clean), then the built-in diff3 (also used for N-way), then CST and
                        // the optional external merger for what line merges cannot resolve.
                        let merged_opt = prefer_line_merge
                            .get(&path)
                            .cloned()
                            .or_else(|| {
                                if side_refs.len() == 2 {
                                    git_merge_file_clean(merge_base_str, side_refs[0], side_refs[1])
                                } else {
                                    None
                                }
                            })
                            .or_else(|| vepo_core::diff3_merge_nway(merge_base_str, &side_refs))
                            .or_else(|| {
                                if side_refs.len() == 2 {
                                    vepo_lift::cst_merge::try_cst_merge_3way(
                                        &path,
                                        merge_base_str,
                                        side_refs[0],
                                        side_refs[1],
                                    )
                                } else {
                                    None
                                }
                            })
                            .or_else(|| {
                                if allow_mergiraf && side_refs.len() == 2 {
                                    try_mergiraf_fallback_3way(
                                        &path,
                                        merge_base_str,
                                        side_refs[0],
                                        side_refs[1],
                                    )
                                } else {
                                    None
                                }
                            });

                        if let Some(merged_str) = merged_opt {
                            if let Ok(lifted) = vepo_lift::lift_file_with_mode(
                                &path,
                                Some(&git_base_bytes),
                                Some(merged_str.as_bytes()),
                                git_base_exec,
                                git_base_exec,
                                store.cas(),
                            ) {
                                resolved_ops = Some(lifted);
                            }
                        }
                    }
                }
            }
        }

        if let Some(lifted) = resolved_ops {
            next_ops.retain(|o| o.path != path);
            next_ops.extend(lifted);
            next_conflicts.retain(|c| c.path != path);
            changed = true;
        } else if let Some(err_msg) = projection_failures.get(&path) {
            next_ops.retain(|o| o.path != path);
            let mut sides = Vec::new();
            for d in input_deltas {
                for op in d.ops.iter().filter(|o| o.path == path) {
                    sides.push(vepo_core::ConflictSide {
                        delta_id: d.id.clone(),
                        op: op.clone(),
                    });
                }
            }
            if !sides.is_empty() {
                next_conflicts.push(vepo_core::Conflict::new(
                    path,
                    "projection:*",
                    format!("composed operations failed to project cleanly: {err_msg}"),
                    sides,
                ));
                changed = true;
            }
        }
    }

    if !changed {
        return Ok(composed);
    }

    let checked = Delta::new(
        composed.parents.clone(),
        composed.base.clone(),
        next_ops,
        next_conflicts,
        composed.provenance.clone(),
    );
    store.put_delta(&checked)?;
    if let Some(r) = as_ref {
        store.set_ref(r, &checked.id)?;
    }
    Ok(checked)
}

/// True when every input Delta touches `path` only with `ReplaceDecl` body replacements of
/// distinct, non-nested symbols, all anchored at `base_oid`.
fn only_disjoint_decl_bodies(inputs: &[Delta], base_oid: &str, path: &str) -> bool {
    let mut symbols: Vec<&str> = Vec::new();
    for d in inputs {
        if d.base.git_oid != base_oid {
            return false;
        }
        for op in d.ops.iter().filter(|op| op.path == path) {
            match &op.op {
                vepo_core::OpKind::ReplaceDecl { symbol, .. } => symbols.push(symbol.as_str()),
                _ => return false,
            }
        }
    }
    !symbols.iter().enumerate().any(|(i, a)| {
        symbols.iter().enumerate().any(|(j, b)| {
            i != j
                && (a == b
                    || b.strip_prefix(a)
                        .is_some_and(|rest| rest.starts_with(['.', ':', '#', '/'])))
        })
    })
}

/// Base paths whose file in the host working tree is byte-identical to the base blob, established
/// the way `git status` does: the host checkout is at `base_oid`, the index entry records exactly
/// the base blob, and the file's stat data still matches the index (and is not racily clean).
/// Returns `None` when content filters (`.gitattributes` filter/eol/text, `core.autocrlf`) could
/// make a working-tree file differ from its blob.
fn clean_worktree_paths(
    repo: &gix::Repository,
    repo_root: &Path,
    base_oid: &str,
    all_base_entries: &[(String, Option<gix::ObjectId>)],
    base_entries: &[(String, Option<gix::ObjectId>)],
) -> Option<HashSet<String>> {
    use gix::index::entry::stat::Options as StatOpts;
    let head = repo.head_id().ok()?.detach().to_string();
    if head != base_oid {
        return None;
    }
    // Content filters can make a clean working-tree file differ byte-wise from its blob.
    let cfg = gix::open(repo_root).ok()?.config_snapshot().clone();
    if cfg.string("core.autocrlf").is_some() || cfg.string("core.eol").is_some() {
        return None;
    }
    for (path, oid) in all_base_entries {
        if path == ".gitattributes" || path.ends_with("/.gitattributes") {
            let data = repo.find_object((*oid)?).ok()?.data.clone();
            if attributes_change_checkout_bytes(&String::from_utf8_lossy(&data)) {
                return None;
            }
        }
    }
    if repo.git_dir().join("info").join("attributes").is_file() {
        return None;
    }
    let index = repo.open_index().ok()?;
    let ts = index.timestamp();
    let opts = StatOpts {
        trust_ctime: true,
        check_stat: true,
        use_nsec: true,
        use_stdev: false,
    };
    let base: HashMap<&str, gix::ObjectId> = base_entries
        .iter()
        .filter_map(|(p, o)| Some((p.as_str(), (*o)?)))
        .collect();
    let candidates: Vec<(String, gix::index::entry::Stat)> = index
        .entries()
        .iter()
        .filter(|e| {
            e.stage_raw() == 0
                && matches!(
                    e.mode,
                    gix::index::entry::Mode::FILE | gix::index::entry::Mode::FILE_EXECUTABLE
                )
                && !e.stat.is_racy(ts, opts)
        })
        .filter_map(|e| {
            let path = e.path(&index).to_string();
            (base.get(path.as_str()) == Some(&e.id)).then_some((path, e.stat))
        })
        .collect();
    let clean: HashSet<String> = candidates
        .into_par_iter()
        .filter_map(|(path, stat)| {
            let md = gix::index::fs::Metadata::from_path_no_follow(&repo_root.join(&path)).ok()?;
            let fs_stat = gix::index::entry::Stat::from_fs(&md).ok()?;
            stat.matches(&fs_stat, opts).then_some(path)
        })
        .collect();
    Some(clean)
}

/// With `core.autocrlf` / `core.eol` unset on Unix, only these attributes make a checked-out file
/// differ byte-wise from its blob: `filter=…`, `ident`, `working-tree-encoding=…`, `eol=crlf`
/// and the legacy `crlf`. (`text`, `-text`, `diff=…`, `merge=…`, `linguist-*` do not.)
fn attributes_change_checkout_bytes(attrs: &str) -> bool {
    attrs.lines().any(|line| {
        let line = line.trim();
        if line.is_empty() || line.starts_with('#') {
            return false;
        }
        line.split_whitespace().skip(1).any(|tok| {
            tok.starts_with("filter=")
                || tok == "ident"
                || tok.starts_with("working-tree-encoding=")
                || tok == "eol=crlf"
                || tok == "crlf"
                || tok == "crlf=input"
        })
    })
}

/// `git merge-file -p` on (base, left, right): `Some(merged)` when Git merges cleanly.
/// The sides are passed in canonical order so the result does not depend on argument order.
fn git_merge_file_clean(base: &str, left: &str, right: &str) -> Option<String> {
    let (s0, s1) = if left <= right {
        (left, right)
    } else {
        (right, left)
    };
    static SEQ: std::sync::atomic::AtomicU64 = std::sync::atomic::AtomicU64::new(0);
    let dir = std::env::temp_dir().join(format!(
        "vepo-mf-{}-{}",
        std::process::id(),
        SEQ.fetch_add(1, std::sync::atomic::Ordering::Relaxed)
    ));
    fs::create_dir_all(&dir).ok()?;
    struct Cleanup(PathBuf);
    impl Drop for Cleanup {
        fn drop(&mut self) {
            let _ = fs::remove_dir_all(&self.0);
        }
    }
    let _guard = Cleanup(dir.clone());
    let (b, l, r) = (dir.join("base"), dir.join("left"), dir.join("right"));
    fs::write(&b, base).ok()?;
    fs::write(&l, s0).ok()?;
    fs::write(&r, s1).ok()?;
    let out = Command::new("git")
        .arg("merge-file")
        .arg("-p")
        .arg(&l)
        .arg(&b)
        .arg(&r)
        .output()
        .ok()?;
    if out.status.success() {
        String::from_utf8(out.stdout).ok()
    } else {
        None
    }
}

/// Optional order-symmetric fallback to `mergiraf merge` (when installed on PATH) for
/// unresolved 2-way conflicts that algebraic + diff3 + built-in CST merge could not resolve.
/// Returns `None` if `mergiraf` is not installed or reports a conflict.
fn try_mergiraf_fallback_3way(path: &str, base: &str, left: &str, right: &str) -> Option<String> {
    let ext = Path::new(path)
        .extension()
        .and_then(|e| e.to_str())
        .filter(|e| e.chars().all(|c| c.is_ascii_alphanumeric()))
        .unwrap_or("txt");
    let nanos = std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .ok()?
        .as_nanos();
    let dir = std::env::temp_dir().join(format!("vepo-mg-{}-{nanos}", std::process::id()));
    fs::create_dir_all(&dir).ok()?;
    struct Cleanup(PathBuf);
    impl Drop for Cleanup {
        fn drop(&mut self) {
            let _ = fs::remove_dir_all(&self.0);
        }
    }
    let _guard = Cleanup(dir.clone());
    let b_path = dir.join(format!("base.{ext}"));
    let l_path = dir.join(format!("left.{ext}"));
    let r_path = dir.join(format!("right.{ext}"));
    // Canonical order ensures `compose(A, B) == compose(B, A)` even for external fallback.
    let (s0, s1) = if left <= right {
        (left, right)
    } else {
        (right, left)
    };
    fs::write(&b_path, base).ok()?;
    fs::write(&l_path, s0).ok()?;
    fs::write(&r_path, s1).ok()?;
    let out = Command::new("mergiraf")
        .arg("merge")
        .arg(&b_path)
        .arg(&l_path)
        .arg(&r_path)
        .output()
        .ok()?;
    if !out.status.success() {
        return None;
    }
    let merged = String::from_utf8(out.stdout).ok()?;
    if external_merge_preserves_both_sides(base, s0, s1, &merged) {
        Some(merged)
    } else {
        None
    }
}

/// Conservative acceptance check for an external structural merge result.
///
/// Structured mergers can combine two edits of the same expression into code neither side wrote
/// (e.g. `a + b + 2` and `a * b` merged into `a * b + 2`). Accept the result only if
/// (1) every line either side added or changed appears verbatim in the result, and
/// (2) every line of the result exists in the base or one of the sides.
/// Whitespace-only differences are ignored. Anything else stays a first-class conflict.
pub(crate) fn external_merge_preserves_both_sides(
    base: &str,
    left: &str,
    right: &str,
    merged: &str,
) -> bool {
    use std::collections::HashMap;
    let norm = |l: &str| l.split_whitespace().collect::<Vec<_>>().join(" ");
    let count = |text: &str| {
        let mut m: HashMap<String, usize> = HashMap::new();
        for l in text.lines() {
            let n = norm(l);
            if !n.is_empty() {
                *m.entry(n).or_default() += 1;
            }
        }
        m
    };
    let base_c = count(base);
    let merged_c = count(merged);
    for side in [left, right] {
        for (line, n) in count(side) {
            let added = n.saturating_sub(base_c.get(&line).copied().unwrap_or(0));
            if added > 0 && merged_c.get(&line).copied().unwrap_or(0) < added {
                return false;
            }
        }
    }
    let left_c = count(left);
    let right_c = count(right);
    merged_c
        .keys()
        .all(|l| base_c.contains_key(l) || left_c.contains_key(l) || right_c.contains_key(l))
}

/// Check whether a repo-relative path matches ripgrep-style include/exclude glob patterns.
pub fn path_matches_globs(path: &str, globs: &[String]) -> bool {
    let (inc, exc) = compile_globset(globs).unwrap_or((None, None));
    path_matches_globset(path, inc.as_ref(), exc.as_ref())
}

/// Pre-compiled byte matcher + path/glob filter for scanning live dirty files with exact
/// `VirtualView::grep_with_options` semantics.
pub struct CompiledGrep {
    matcher: FastByteMatcher,
    inc_glob: Option<GlobSet>,
    exc_glob: Option<GlobSet>,
    norm_filters: Vec<String>,
}

impl CompiledGrep {
    pub fn new(pattern: &str, opts: &GrepOptions) -> Result<Self, DirectError> {
        let eff_pattern = if opts.word_regexp {
            let inner = if opts.fixed_strings {
                regex::escape(pattern)
            } else {
                pattern.to_string()
            };
            format!(r"\b(?:{inner})\b")
        } else {
            pattern.to_string()
        };
        let eff_fixed = opts.fixed_strings && !opts.word_regexp;
        let matcher = FastByteMatcher::build(&eff_pattern, opts.ignore_case, eff_fixed)?;
        let (inc_glob, exc_glob) = compile_globset(&opts.globs).unwrap_or((None, None));
        let norm_filters = opts
            .path_filters
            .iter()
            .map(|f| f.trim_start_matches("./").trim_end_matches('/').to_string())
            .filter(|f| !f.is_empty())
            .collect();
        Ok(Self {
            matcher,
            inc_glob,
            exc_glob,
            norm_filters,
        })
    }

    pub fn matches_path(&self, rel: &str) -> bool {
        path_matches_filters(rel, &self.norm_filters)
            && path_matches_globset(rel, self.inc_glob.as_ref(), self.exc_glob.as_ref())
    }

    pub fn scan_bytes(&self, rel: &str, bytes: &[u8], opts: &GrepOptions) -> Option<GrepFileHit> {
        let (match_count, lines) = scan_bytes_with_context(bytes, &self.matcher, opts)?;
        Some(GrepFileHit {
            path: rel.to_string(),
            from_delta: true,
            match_count,
            lines,
        })
    }
}

fn scan_bytes_with_matcher(
    bytes: &[u8],
    rel: &str,
    from_delta: bool,
    matcher: &FastByteMatcher,
    max_per_file: usize,
) -> Vec<GrepMatch> {
    if bytes.is_empty() || is_binary_prefix(bytes) {
        return Vec::new();
    }
    let mut out = Vec::new();
    let mut search_from = 0usize;
    let mut prev_pos = 0usize;
    let mut cur_line = 1usize;

    while let Some((m_start, m_end)) = matcher.find_line_match(bytes, search_from) {
        let line_start = memchr::memrchr(b'\n', &bytes[..m_start])
            .map(|p| p + 1)
            .unwrap_or(0);
        let line_end = memchr::memchr(b'\n', &bytes[m_start..])
            .map(|rel_p| m_start + rel_p)
            .unwrap_or(bytes.len());
        cur_line += memchr::memchr_iter(b'\n', &bytes[prev_pos..line_start]).count();
        prev_pos = line_start;

        out.push(GrepMatch {
            path: rel.to_string(),
            line_number: cur_line,
            line: format_matched_line(bytes, line_start, line_end, m_start, m_end),
            from_delta,
        });
        if max_per_file > 0 && out.len() >= max_per_file {
            break;
        }
        search_from = (line_end + 1).min(bytes.len());
        if search_from >= bytes.len() {
            break;
        }
    }
    out
}

fn scan_bytes_with_context(
    bytes: &[u8],
    matcher: &FastByteMatcher,
    opts: &GrepOptions,
) -> Option<(usize, Vec<GrepContextLine>)> {
    if bytes.is_empty() || is_binary_prefix(bytes) {
        return None;
    }
    let mut match_lines: Vec<(usize, usize, usize, usize, usize)> = Vec::new();
    let mut search_from = 0usize;
    let mut prev_pos = 0usize;
    let mut cur_line = 1usize;
    let cap = if opts.files_only {
        1
    } else if opts.max_per_file > 0 {
        opts.max_per_file
    } else {
        usize::MAX
    };

    while let Some((m_start, m_end)) = matcher.find_line_match(bytes, search_from) {
        let line_start = memchr::memrchr(b'\n', &bytes[..m_start])
            .map(|p| p + 1)
            .unwrap_or(0);
        let line_end = memchr::memchr(b'\n', &bytes[m_start..])
            .map(|rel_p| m_start + rel_p)
            .unwrap_or(bytes.len());
        cur_line += memchr::memchr_iter(b'\n', &bytes[prev_pos..line_start]).count();
        prev_pos = line_start;
        match_lines.push((cur_line, line_start, line_end, m_start, m_end));
        if !opts.count_only && match_lines.len() >= cap {
            break;
        }
        search_from = (line_end + 1).min(bytes.len());
        if search_from >= bytes.len() {
            break;
        }
    }
    if match_lines.is_empty() {
        return None;
    }
    let total_matches = match_lines.len();
    if opts.files_only || opts.count_only {
        return Some((total_matches, Vec::new()));
    }
    if opts.context_before == 0 && opts.context_after == 0 {
        let lines = match_lines
            .into_iter()
            .map(|(ln, ls, le, ms, me)| GrepContextLine {
                line_number: ln,
                text: format_matched_line(bytes, ls, le, ms, me),
                is_match: true,
            })
            .collect();
        return Some((total_matches, lines));
    }

    // Collect line ranges around matches using SIMD checkpoints
    let cp = build_line_checkpoints(bytes);
    let match_set: BTreeSet<usize> = match_lines.iter().map(|m| m.0).collect();
    let mut wanted_lines: BTreeSet<usize> = BTreeSet::new();
    for &(ln, _, _, _, _) in &match_lines {
        let lo = ln.saturating_sub(opts.context_before).max(1);
        let hi = (ln + opts.context_after).min(cp.total_lines);
        for l in lo..=hi {
            wanted_lines.insert(l);
        }
    }
    let mut out = Vec::with_capacity(wanted_lines.len());
    for ln in wanted_lines {
        let ls = line_byte_offset(bytes, &cp.checkpoints, ln);
        let le = memchr::memchr(b'\n', &bytes[ls..])
            .map(|p| ls + p)
            .unwrap_or(bytes.len());
        let text = if let Some(&(_, _, _, ms, me)) = match_lines.iter().find(|m| m.0 == ln) {
            format_matched_line(bytes, ls, le, ms, me)
        } else {
            format_matched_line(bytes, ls, le, ls, ls)
        };
        out.push(GrepContextLine {
            line_number: ln,
            text,
            is_match: match_set.contains(&ln),
        });
    }
    Some((total_matches, out))
}

impl<'a> VirtualView<'a> {
    fn scan_grep_entry(
        &self,
        repo: Option<&gix::Repository>,
        rel: &str,
        blob_oid: Option<gix::ObjectId>,
        matcher: &FastByteMatcher,
        max_per_file: usize,
    ) -> Option<Vec<GrepMatch>> {
        let from_delta = self.ops_by_path.contains_key(rel);
        let local = if from_delta {
            let bytes = self.read_file_with_repo(repo, rel).ok()??.0;
            scan_bytes_with_matcher(&bytes, rel, true, matcher, max_per_file)
        } else if let Some(bytes) = self.read_clean_worktree_file(rel) {
            scan_bytes_with_matcher(&bytes, rel, false, matcher, max_per_file)
        } else if let (Some(r), Some(oid)) = (repo, blob_oid) {
            let obj = r.find_object(oid).ok()?;
            scan_bytes_with_matcher(obj.data.as_slice(), rel, false, matcher, max_per_file)
        } else {
            let bytes = self.read_file_with_repo(repo, rel).ok()??.0;
            scan_bytes_with_matcher(&bytes, rel, false, matcher, max_per_file)
        };
        if local.is_empty() {
            None
        } else {
            Some(local)
        }
    }

    fn read_clean_worktree_file(&self, rel: &str) -> Option<Vec<u8>> {
        if !self.worktree_clean.get()?.contains(rel) {
            return None;
        }
        fs::read(self.repo_root.join(rel)).ok()
    }

    fn scan_grep_entry_with_opts(
        &self,
        repo: Option<&gix::Repository>,
        rel: &str,
        blob_oid: Option<gix::ObjectId>,
        matcher: &FastByteMatcher,
        opts: &GrepOptions,
    ) -> Option<GrepFileHit> {
        let from_delta = self.ops_by_path.contains_key(rel);
        let (match_count, lines) = if from_delta {
            let bytes = self.read_file_with_repo(repo, rel).ok()??.0;
            scan_bytes_with_context(&bytes, matcher, opts)?
        } else if let (Some(r), Some(oid)) = (repo, blob_oid) {
            let obj = r.find_object(oid).ok()?;
            scan_bytes_with_context(obj.data.as_slice(), matcher, opts)?
        } else {
            let bytes = self.read_file_with_repo(repo, rel).ok()??.0;
            scan_bytes_with_context(&bytes, matcher, opts)?
        };
        Some(GrepFileHit {
            path: rel.to_string(),
            from_delta,
            match_count,
            lines,
        })
    }

    /// Fast indexed path listing across `Base ⊕ Δ` (reads mmap'd `VTR7` file table with zero git subprocess).
    pub fn find_files(
        &self,
        glob: Option<&str>,
        query: Option<&str>,
        path_prefix: Option<&str>,
        max_results: usize,
    ) -> Result<FindFilesResult, DirectError> {
        let mut all_paths: BTreeSet<String> = BTreeSet::new();
        let mut loaded_from_vtr = false;
        if let Some(base_oid_str) = self.base_oid.as_deref() {
            if base_oid_str.len() == 40 {
                let idx_path = trigram_index_path(&self.repo_root, base_oid_str);
                if let Some(raw) = read_cached_trigram_bytes(&idx_path) {
                    if let Some(vtr_paths) = list_vtr_paths(&raw) {
                        all_paths.extend(vtr_paths);
                        loaded_from_vtr = true;
                    }
                }
            }
        }
        if !loaded_from_vtr {
            all_paths.extend(self.list_files()?);
        } else {
            for (path, ops) in &self.ops_by_path {
                if ops.iter().any(|o| matches!(o.op, OpKind::DeleteFile)) {
                    all_paths.remove(path);
                } else {
                    all_paths.insert(path.clone());
                }
            }
        }

        let norm_prefix = path_prefix
            .map(|p| p.trim_start_matches("./").trim_end_matches('/'))
            .filter(|p| !p.is_empty());
        let query_lower = query.map(|q| q.to_ascii_lowercase());
        let globs_vec: Vec<String> = glob.map(|g| vec![g.to_string()]).unwrap_or_default();
        let (inc_glob, exc_glob) = compile_globset(&globs_vec).unwrap_or((None, None));

        let mut total_matched = 0usize;
        let mut files = Vec::new();
        let limit = if max_results == 0 {
            usize::MAX
        } else {
            max_results
        };
        for p in all_paths {
            if let Some(pref) = norm_prefix {
                if p != pref && !p.starts_with(&format!("{pref}/")) {
                    continue;
                }
            }
            if !path_matches_globset(&p, inc_glob.as_ref(), exc_glob.as_ref()) {
                continue;
            }
            if let Some(ref ql) = query_lower {
                if !p.to_ascii_lowercase().contains(ql) {
                    continue;
                }
            }
            total_matched += 1;
            if files.len() < limit {
                let from_delta = self.ops_by_path.contains_key(&p);
                files.push((p, from_delta));
            }
        }
        Ok(FindFilesResult {
            truncated: total_matched > files.len(),
            total_matched,
            files,
        })
    }

    /// Rich indexed grep supporting `-i`, `-F`, `-w`, `-C`/`-A`/`-B`, `-l`, `-c`, globs, and per-file caps.
    pub fn grep_with_options(
        &self,
        pattern: &str,
        opts: &GrepOptions,
    ) -> Result<Vec<GrepFileHit>, DirectError> {
        let eff_pattern = if opts.word_regexp {
            let inner = if opts.fixed_strings {
                regex::escape(pattern)
            } else {
                pattern.to_string()
            };
            format!(r"\b(?:{inner})\b")
        } else {
            pattern.to_string()
        };
        let eff_fixed = opts.fixed_strings && !opts.word_regexp;
        let matcher = FastByteMatcher::build(&eff_pattern, opts.ignore_case, eff_fixed)?;
        let plan = build_query_plan(
            if opts.word_regexp {
                pattern
            } else {
                &eff_pattern
            },
            opts.ignore_case,
            opts.fixed_strings,
        );
        let (inc_glob, exc_glob) = compile_globset(&opts.globs).unwrap_or((None, None));
        let norm_filters: Vec<String> = opts
            .path_filters
            .iter()
            .map(|f| f.trim_start_matches("./").trim_end_matches('/').to_string())
            .filter(|f| !f.is_empty())
            .collect();

        // Try warm VTR7 indexed fast path first (inline blob OIDs eliminate 100% of Git tree walks!)
        if let Some(base_oid_str) = self.base_oid.as_deref() {
            if base_oid_str.len() == 40 {
                let idx_path = trigram_index_path(&self.repo_root, base_oid_str);
                if let Some(raw) = read_cached_trigram_bytes(&idx_path) {
                    if let Some(cands) = query_vtr_plan_with_oids(&raw, &plan) {
                        let mut fast_entries: BTreeMap<String, Option<gix::ObjectId>> =
                            BTreeMap::new();
                        for (p, oid) in cands {
                            if path_matches_filters(&p, &norm_filters)
                                && path_matches_globset(&p, inc_glob.as_ref(), exc_glob.as_ref())
                            {
                                fast_entries.insert(p, oid);
                            }
                        }
                        for (path, ops) in &self.ops_by_path {
                            if !path_matches_filters(path, &norm_filters)
                                || !path_matches_globset(path, inc_glob.as_ref(), exc_glob.as_ref())
                            {
                                continue;
                            }
                            if ops.iter().any(|o| matches!(o.op, OpKind::DeleteFile)) {
                                fast_entries.remove(path);
                            } else {
                                fast_entries.insert(path.clone(), None);
                            }
                        }
                        let fast_paths: Vec<(String, Option<gix::ObjectId>)> =
                            fast_entries.into_iter().collect();
                        if fast_paths.is_empty() {
                            return Ok(Vec::new());
                        }
                        let repo = open_cached_gix_repo(&self.repo_root);
                        let mut hits = Vec::new();
                        let mut total_matches = 0usize;
                        let max_total = if opts.max_matches == 0 {
                            usize::MAX
                        } else {
                            opts.max_matches
                        };
                        if fast_paths.len() <= 16 {
                            for (rel, oid) in &fast_paths {
                                if let Some(h) = self.scan_grep_entry_with_opts(
                                    repo.as_ref(),
                                    rel,
                                    *oid,
                                    &matcher,
                                    opts,
                                ) {
                                    total_matches += h.match_count;
                                    hits.push(h);
                                    if total_matches >= max_total {
                                        break;
                                    }
                                }
                            }
                        } else {
                            let sync_repo = repo.map(|r| r.into_sync());
                            const BATCH_SIZE: usize = 128;
                            let mut offset = 0usize;
                            while offset < fast_paths.len() && total_matches < max_total {
                                let end = (offset + BATCH_SIZE).min(fast_paths.len());
                                let slice = &fast_paths[offset..end];
                                let mut batch_hits: Vec<(usize, GrepFileHit)> = slice
                                    .par_iter()
                                    .enumerate()
                                    .map_init(
                                        || sync_repo.as_ref().map(|sr| sr.to_thread_local()),
                                        |worker_repo, (idx, (rel, oid))| {
                                            self.scan_grep_entry_with_opts(
                                                worker_repo.as_ref(),
                                                rel,
                                                *oid,
                                                &matcher,
                                                opts,
                                            )
                                            .map(|h| (idx, h))
                                        },
                                    )
                                    .flatten()
                                    .collect();
                                batch_hits.sort_by_key(|(idx, _)| *idx);
                                for (_, h) in batch_hits {
                                    total_matches += h.match_count;
                                    hits.push(h);
                                    if total_matches >= max_total {
                                        break;
                                    }
                                }
                                offset = end;
                            }
                        }
                        return Ok(hits);
                    }
                }
            }
        }

        // Fallback: resolve base Git blob OIDs in one tree walk + Rayon parallel scan
        let repo = if can_use_git_base(&self.repo_root, self.base_oid.as_deref()) {
            open_cached_gix_repo(&self.repo_root)
        } else {
            None
        };
        let mut tree_entries: BTreeMap<String, Option<gix::ObjectId>> = BTreeMap::new();
        let mut used_gix_tree = false;
        if let (Some(r), Some(base_oid_str)) = (&repo, self.base_oid.as_deref()) {
            if let Ok(oid) = gix::ObjectId::from_hex(base_oid_str.as_bytes()) {
                if let Ok(obj) = r.find_object(oid) {
                    if let Ok(commit) = obj.try_into_commit() {
                        if let Ok(tree_id) = commit.tree_id() {
                            if collect_gix_tree_blobs(
                                r,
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
        if used_gix_tree {
            if inc_glob.is_some() || exc_glob.is_some() {
                tree_entries
                    .retain(|p, _| path_matches_globset(p, inc_glob.as_ref(), exc_glob.as_ref()));
            }
            for (path, ops) in &self.ops_by_path {
                if !path_matches_filters(path, &norm_filters)
                    || !path_matches_globset(path, inc_glob.as_ref(), exc_glob.as_ref())
                {
                    continue;
                }
                if ops.iter().any(|o| matches!(o.op, OpKind::DeleteFile)) {
                    tree_entries.remove(path);
                } else {
                    tree_entries.insert(path.clone(), None);
                }
            }
        } else {
            let all_files = self.find_files(None, None, None, 0)?;
            for (p, _) in all_files.files {
                if path_matches_filters(&p, &norm_filters)
                    && path_matches_globset(&p, inc_glob.as_ref(), exc_glob.as_ref())
                {
                    tree_entries.insert(p, None);
                }
            }
        }
        let entries: Vec<(String, Option<gix::ObjectId>)> = tree_entries.into_iter().collect();
        if entries.is_empty() {
            return Ok(Vec::new());
        }
        let mut hits = Vec::new();
        let mut total_matches = 0usize;
        let max_total = if opts.max_matches == 0 {
            usize::MAX
        } else {
            opts.max_matches
        };
        if entries.len() <= 16 {
            for (rel, oid) in &entries {
                if let Some(h) =
                    self.scan_grep_entry_with_opts(repo.as_ref(), rel, *oid, &matcher, opts)
                {
                    total_matches += h.match_count;
                    hits.push(h);
                    if total_matches >= max_total {
                        break;
                    }
                }
            }
        } else {
            let sync_repo = repo.map(|r| r.into_sync());
            const BATCH_SIZE: usize = 256;
            let mut offset = 0usize;
            while offset < entries.len() && total_matches < max_total {
                let end = (offset + BATCH_SIZE).min(entries.len());
                let slice = &entries[offset..end];
                let mut batch_hits: Vec<(usize, GrepFileHit)> = slice
                    .par_iter()
                    .enumerate()
                    .map_init(
                        || sync_repo.as_ref().map(|sr| sr.to_thread_local()),
                        |worker_repo, (idx, (rel, oid))| {
                            self.scan_grep_entry_with_opts(
                                worker_repo.as_ref(),
                                rel,
                                *oid,
                                &matcher,
                                opts,
                            )
                            .map(|h| (idx, h))
                        },
                    )
                    .flatten()
                    .collect();
                batch_hits.sort_by_key(|(idx, _)| *idx);
                for (_, h) in batch_hits {
                    total_matches += h.match_count;
                    hits.push(h);
                    if total_matches >= max_total {
                        break;
                    }
                }
                offset = end;
            }
        }
        Ok(hits)
    }

    /// Parallel zero-checkout regex grep over `Base(git_oid) ⊕ Δ`.
    /// Walks the pinned Git tree once to obtain `(path, blob_oid)` pairs, reuses one `gix`
    /// reader per worker thread, projects only delta-touched paths, and stops early in
    /// path-ordered batches as soon as `max_matches` is reached.
    pub fn grep(&self, pattern: &str, max_matches: usize) -> Result<Vec<GrepMatch>, DirectError> {
        self.grep_in_paths(pattern, max_matches, &[])
    }

    /// Ensure a `VTR6` trigram + 1024-bit bigram Bloom index exists for `self.base_oid`
    /// (using Merkle-incremental update from the parent commit's `VTR6` index when available).
    pub fn ensure_trigram_index(&self) -> Option<PathBuf> {
        let base_oid_str = self.base_oid.as_deref()?;
        if !can_use_git_base(&self.repo_root, Some(base_oid_str)) || base_oid_str.len() != 40 {
            return None;
        }
        let repo = open_cached_gix_repo(&self.repo_root)?;
        build_or_load_trigram_index(&self.repo_root, base_oid_str, &repo, None)?;
        Some(trigram_index_path(&self.repo_root, base_oid_str))
    }

    /// Spec §3.4 & §9 #2: execute `grep_with_options` and report exact completeness.
    /// Requests `limit + 1` matches internally so truncation is detected deterministically.
    pub fn grep_complete_with_options(
        &self,
        pattern: &str,
        opts: &GrepOptions,
    ) -> Result<(Vec<GrepFileHit>, bool, Option<String>), DirectError> {
        let limit = opts.max_matches;
        let mut probe_opts = opts.clone();
        probe_opts.max_matches = limit.saturating_add(1);
        let mut hits = self.grep_with_options(pattern, &probe_opts)?;
        let total: usize = hits.iter().map(|h| h.match_count).sum();
        if total > limit {
            // Trim excess matches down to `limit` and mark incomplete.
            let mut remaining = limit;
            let mut trimmed = Vec::with_capacity(hits.len());
            for mut h in hits.drain(..) {
                if remaining == 0 {
                    break;
                }
                if h.match_count <= remaining {
                    remaining -= h.match_count;
                    trimmed.push(h);
                } else {
                    let mut kept_lines = Vec::new();
                    let mut kept_matches = 0usize;
                    for line in h.lines {
                        if line.is_match {
                            if kept_matches >= remaining {
                                break;
                            }
                            kept_matches += 1;
                        }
                        kept_lines.push(line);
                    }
                    h.match_count = kept_matches;
                    h.lines = kept_lines;
                    remaining = 0;
                    trimmed.push(h);
                }
            }
            return Ok((trimmed, false, Some("limit_reached".to_string())));
        }
        Ok((hits, true, None))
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
        let matcher = FastByteMatcher::build(pattern, false, false)?;
        let plan = build_query_plan(pattern, false, false);

        let norm_filters: Vec<String> = path_filters
            .iter()
            .map(|f| f.trim_start_matches("./").trim_end_matches('/').to_string())
            .filter(|f| !f.is_empty())
            .collect();

        // Warm VTR7 fast-path: if a `.tri` index already exists for `base_oid`, evaluate the
        // sound `QueryPlan` (case-folded trigrams, `-i`, `|` alternation, or 1024-bit bigram Bloom)
        // and pass inline `blob_oid`s directly to `scan_grep_entry` (zero Git tree walks!).
        let mut main_repo: Option<gix::Repository> = None;
        if let Some(base_oid_str) = self.base_oid.as_deref() {
            if base_oid_str.len() == 40 && !matches!(plan, QueryPlan::All) {
                let idx_path = trigram_index_path(&self.repo_root, base_oid_str);
                if let Some(raw) = read_cached_trigram_bytes(&idx_path) {
                    if let Some(cands) = query_vtr_plan_with_oids(&raw, &plan) {
                        let mut fast_entries: BTreeMap<String, Option<gix::ObjectId>> =
                            BTreeMap::new();
                        for (p, oid) in cands {
                            if path_matches_filters(&p, &norm_filters) {
                                fast_entries.insert(p, oid);
                            }
                        }
                        for (path, ops) in &self.ops_by_path {
                            if !path_matches_filters(path, &norm_filters) {
                                continue;
                            }
                            if ops.iter().any(|o| matches!(o.op, OpKind::DeleteFile)) {
                                fast_entries.remove(path);
                            } else {
                                fast_entries.insert(path.clone(), None);
                            }
                        }
                        let fast_paths: Vec<(String, Option<gix::ObjectId>)> =
                            fast_entries.into_iter().collect();
                        if fast_paths.is_empty() {
                            return Ok(Vec::new());
                        }
                        let repo = open_cached_gix_repo(&self.repo_root);
                        let mut matches = Vec::new();
                        if fast_paths.len() <= 16 {
                            for (rel, oid) in &fast_paths {
                                let rem = max_matches.saturating_sub(matches.len());
                                if rem == 0 {
                                    break;
                                }
                                if let Some(local) =
                                    self.scan_grep_entry(repo.as_ref(), rel, *oid, &matcher, rem)
                                {
                                    matches.extend(local);
                                    if matches.len() >= max_matches {
                                        matches.truncate(max_matches);
                                        return Ok(matches);
                                    }
                                }
                            }
                        } else {
                            let sync_repo = repo.map(|r| r.into_sync());
                            const BATCH_SIZE: usize = 128;
                            let mut offset = 0usize;
                            while offset < fast_paths.len() && matches.len() < max_matches {
                                let end = (offset + BATCH_SIZE).min(fast_paths.len());
                                let slice = &fast_paths[offset..end];
                                let rem = max_matches.saturating_sub(matches.len());
                                let mut batch_hits: Vec<(usize, Vec<GrepMatch>)> = slice
                                    .par_iter()
                                    .enumerate()
                                    .map_init(
                                        || sync_repo.as_ref().map(|sr| sr.to_thread_local()),
                                        |worker_repo, (idx, (rel, oid))| {
                                            self.scan_grep_entry(
                                                worker_repo.as_ref(),
                                                rel,
                                                *oid,
                                                &matcher,
                                                rem,
                                            )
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
                        }
                        return Ok(matches);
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

        // Shared per-base_oid VTR5 trigram + bigram Bloom pre-filter for broad full-repo searches (>= 200 files),
        // always built from the immutable base tree (never filtered by a Delta's deletes).
        if norm_filters.is_empty() && base_tree_entries.len() >= 200 {
            if let (Some(repo), Some(base_oid_str)) = (&main_repo, self.base_oid.as_deref()) {
                if !matches!(plan, QueryPlan::All) {
                    if let Some(raw) = build_or_load_trigram_index(
                        &self.repo_root,
                        base_oid_str,
                        repo,
                        Some(&base_tree_entries),
                    ) {
                        if let Some(cands) = query_vtr_plan(&raw, &plan) {
                            entries.retain(|(p, _)| {
                                cands.contains(p) || self.ops_by_path.contains_key(p)
                            });
                        }
                    }
                }
            }
        }
        // Many blobs to scan: read the ones the host checkout provably has unchanged from disk
        // (like `git grep`) instead of inflating them from packfiles.
        // Opening and stat-ing many small files is cheap on Linux but slower than inflating
        // packed blobs on macOS (APFS), so this is on by default only on Linux.
        let default_min = if cfg!(target_os = "linux") {
            32
        } else {
            usize::MAX
        };
        let min_files = std::env::var("VEPO_WORKTREE_READ_MIN_FILES")
            .ok()
            .and_then(|v| v.parse::<usize>().ok())
            .unwrap_or(default_min);
        if entries.len() >= min_files && self.worktree_clean.get().is_none() {
            if let (Some(repo), Some(base_oid)) = (&main_repo, self.base_oid.as_deref()) {
                if let Some(clean) = clean_worktree_paths(
                    repo,
                    &self.repo_root,
                    base_oid,
                    &base_tree_entries,
                    &entries,
                ) {
                    let _ = self.worktree_clean.set(clean);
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
                let rem = max_matches.saturating_sub(matches.len());
                if rem == 0 {
                    break;
                }
                if let Some(local) =
                    self.scan_grep_entry(main_repo.as_ref(), rel, *oid, &matcher, rem)
                {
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
            let rem = max_matches.saturating_sub(matches.len());
            let mut batch_hits: Vec<(usize, Vec<GrepMatch>)> = slice
                .par_iter()
                .enumerate()
                .map_init(
                    || sync_repo.as_ref().map(|sr| sr.to_thread_local()),
                    |worker_repo, (idx, (rel, oid))| {
                        self.scan_grep_entry(worker_repo.as_ref(), rel, *oid, &matcher, rem)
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
        if !is_symbol_indexable_path(&rel_path) {
            return Ok(Vec::new());
        }
        let Some((bytes, _)) = self.read_file(&rel_path)? else {
            return Ok(Vec::new());
        };
        let decls = extract_decls_for_path(&rel_path, &bytes);
        Ok(decls
            .into_iter()
            .map(|d| SymbolInfo {
                symbol: d.symbol,
                has_doc: d.doc.is_some(),
                start_byte: d.body.start,
                end_byte: d.body.end,
            })
            .collect())
    }

    fn get_or_init_symbol_index(&self) -> Option<&Arc<Vsym2Index>> {
        self.symbol_index_cache
            .get_or_init(|| {
                if can_use_git_base(&self.repo_root, self.base_oid.as_deref()) {
                    load_or_build_symbol_index(&self.repo_root, self.base_oid.as_deref().unwrap())
                } else {
                    None
                }
            })
            .as_ref()
    }

    fn get_or_init_delta_symbols(&self) -> Result<&[RepoSymbolHit], DirectError> {
        if let Some(cached) = self.delta_symbols_cache.get() {
            return Ok(cached.as_slice());
        }
        if self.ops_by_path.is_empty() {
            let _ = self.delta_symbols_cache.set(Vec::new());
            return Ok(&[]);
        }
        let mut delta_syms: Vec<RepoSymbolHit> = Vec::new();
        for (path, ops) in &self.ops_by_path {
            if ops.iter().any(|o| matches!(o.op, OpKind::DeleteFile)) {
                continue;
            }
            if !is_symbol_indexable_path(path) {
                continue;
            }
            if let Some((bytes, _)) = self.read_file(path)? {
                for s in extract_file_symbols(path, &bytes, true) {
                    delta_syms.push(s.hit);
                }
            }
        }
        let _ = self.delta_symbols_cache.set(delta_syms);
        Ok(self
            .delta_symbols_cache
            .get()
            .map(Vec::as_slice)
            .unwrap_or(&[]))
    }

    /// O(log N) repo-wide symbol lookup over the zero-copy mmap'd `VSYM2` index + any delta-touched files.
    /// Exact (case-insensitive) matches are checked first in O(log N); if none are found, checks
    /// O(log N) prefix matches, then falls back to a compact SIMD substring scan over `Name Index`.
    pub fn find_symbols(
        &self,
        query: &str,
        path_filters: &[String],
    ) -> Result<Vec<RepoSymbolHit>, DirectError> {
        let q_lower = query.trim().to_ascii_lowercase();
        let has_filters = !path_filters.is_empty();
        let norm_filters: Vec<String> = if has_filters {
            path_filters
                .iter()
                .map(|f| f.trim_start_matches("./").trim_end_matches('/').to_string())
                .filter(|f| !f.is_empty())
                .collect()
        } else {
            Vec::new()
        };
        let has_delta = !self.ops_by_path.is_empty();

        // Fast-path: no delta ops, no path filters, non-empty query -> straight O(log N) mmap lookup!
        if !has_delta && norm_filters.is_empty() && !q_lower.is_empty() {
            if let Some(idx) = self.get_or_init_symbol_index() {
                let mut results = idx.find_exact(&q_lower, |_| true);
                if results.is_empty() {
                    results = idx.find_prefix(&q_lower, |_| true);
                }
                if results.is_empty() {
                    results = idx.find_substring(&q_lower, |_| true);
                }
                if results.len() > 1 {
                    results.sort_by(|a, b| {
                        a.path
                            .cmp(&b.path)
                            .then_with(|| a.start_line.cmp(&b.start_line))
                            .then_with(|| a.symbol.cmp(&b.symbol))
                    });
                }
                return Ok(results);
            }
        }

        let all_delta_syms = self.get_or_init_delta_symbols()?;

        let mut results: Vec<RepoSymbolHit> = Vec::new();
        if let Some(idx) = self.get_or_init_symbol_index() {
            let allow_base_path = |p: &str| {
                (!has_delta || !self.ops_by_path.contains_key(p))
                    && path_matches_filters(p, &norm_filters)
            };
            if q_lower.is_empty() {
                results.extend(idx.all_symbols(allow_base_path));
                for h in all_delta_syms {
                    if path_matches_filters(&h.path, &norm_filters) {
                        results.push(h.clone());
                    }
                }
            } else {
                // 1. O(log N) exact case-insensitive lookup
                results.extend(idx.find_exact(&q_lower, allow_base_path));
                for h in all_delta_syms {
                    if path_matches_filters(&h.path, &norm_filters)
                        && h.symbol.to_ascii_lowercase() == q_lower
                    {
                        results.push(h.clone());
                    }
                }
                // 2. O(log N) prefix fallback
                if results.is_empty() {
                    results.extend(idx.find_prefix(&q_lower, allow_base_path));
                    for h in all_delta_syms {
                        if path_matches_filters(&h.path, &norm_filters)
                            && h.symbol.to_ascii_lowercase().starts_with(&q_lower)
                        {
                            results.push(h.clone());
                        }
                    }
                }
                // 3. Compact SIMD substring scan fallback
                if results.is_empty() {
                    results.extend(idx.find_substring(&q_lower, allow_base_path));
                    for h in all_delta_syms {
                        if path_matches_filters(&h.path, &norm_filters)
                            && h.symbol.to_ascii_lowercase().contains(&q_lower)
                        {
                            results.push(h.clone());
                        }
                    }
                }
            }
            if results.len() > 1 {
                results.sort_by(|a, b| {
                    a.path
                        .cmp(&b.path)
                        .then_with(|| a.start_line.cmp(&b.start_line))
                        .then_with(|| a.symbol.cmp(&b.symbol))
                });
            }
            return Ok(results);
        }

        // Non-Git / unborn fallback
        let files: Vec<String> = self
            .list_files()?
            .into_iter()
            .filter(|p| {
                !self.ops_by_path.contains_key(p)
                    && path_matches_filters(p, &norm_filters)
                    && is_symbol_indexable_path(p)
            })
            .collect();
        let mut all_hits: Vec<RepoSymbolHit> = files
            .par_iter()
            .filter_map(|p| {
                let (bytes, _) = self.read_file(p).ok()??;
                Some(
                    extract_file_symbols(p, &bytes, false)
                        .into_iter()
                        .map(|s| s.hit)
                        .collect::<Vec<_>>(),
                )
            })
            .flatten()
            .collect();
        for h in all_delta_syms {
            if path_matches_filters(&h.path, &norm_filters) {
                all_hits.push(h.clone());
            }
        }

        if q_lower.is_empty() {
            results = all_hits;
        } else {
            results = all_hits
                .iter()
                .filter(|h| h.symbol.to_ascii_lowercase() == q_lower)
                .cloned()
                .collect();
            if results.is_empty() {
                results = all_hits
                    .into_iter()
                    .filter(|h| h.symbol.to_ascii_lowercase().contains(&q_lower))
                    .collect();
            }
        }
        results.sort_by(|a, b| {
            a.path
                .cmp(&b.path)
                .then_with(|| a.start_line.cmp(&b.start_line))
                .then_with(|| a.symbol.cmp(&b.symbol))
        });
        Ok(results)
    }

    /// Return `(slice_text, start_line, end_line)` for `symbol_name` in `path`, including its
    /// attached doc comment if present. Uses the warm in-memory `VSYM1` cache when available.
    pub fn read_symbol(
        &self,
        path: &str,
        symbol_name: &str,
    ) -> Result<Option<(String, usize, usize)>, DirectError> {
        let rel_path = validate_rel_path(path)?;
        let Some((bytes, _)) = self.read_file(&rel_path)? else {
            return Ok(None);
        };
        self.read_symbol_from_bytes(&rel_path, &bytes, symbol_name)
    }

    /// Like `read_symbol`, but operates on pre-loaded file `bytes` (e.g., from an MCP `file_cache`)
    /// so repeated symbol reads avoid re-reading and decompressing blobs from Git.
    pub fn read_symbol_from_bytes(
        &self,
        path: &str,
        bytes: &[u8],
        symbol_name: &str,
    ) -> Result<Option<(String, usize, usize)>, DirectError> {
        let rel_path = validate_rel_path(path)?;
        let from_delta = self.ops_by_path.contains_key(&rel_path);
        let cached_arc: Option<Arc<Vsym2Index>> = if !from_delta {
            if let Some(opt) = self.symbol_index_cache.get() {
                opt.clone()
            } else if can_use_git_base(&self.repo_root, self.base_oid.as_deref()) {
                let base_oid = self.base_oid.as_deref().unwrap();
                try_open_symbol_index(&self.repo_root, base_oid)
            } else {
                None
            }
        } else {
            None
        };

        let found: Option<IndexedSymbol> = if let Some(ref idx) = cached_arc {
            idx.read_symbol_meta(&rel_path, symbol_name)
        } else {
            let syms = extract_file_symbols(&rel_path, bytes, from_delta);
            syms.iter()
                .find(|s| s.hit.symbol == symbol_name)
                .or_else(|| {
                    let q_lower = symbol_name.to_ascii_lowercase();
                    syms.iter()
                        .find(|s| s.hit.symbol.to_ascii_lowercase() == q_lower)
                })
                .cloned()
        };
        let Some(sym) = found else {
            return Ok(None);
        };
        let start_byte = sym
            .doc_start_byte
            .unwrap_or(sym.hit.start_byte)
            .min(bytes.len());
        let end_byte = sym.hit.end_byte.min(bytes.len());
        if start_byte > end_byte {
            return Ok(None);
        }
        let start_line = sym.doc_start_line.unwrap_or(sym.hit.start_line);
        let end_line = sym.hit.end_line;
        let slice_text = String::from_utf8_lossy(&bytes[start_byte..end_byte]).into_owned();
        Ok(Some((slice_text, start_line, end_line)))
    }

    /// Return the source-ordered outline of all top-level symbols in `path`.
    pub fn read_outline(&self, path: &str) -> Result<Vec<RepoSymbolHit>, DirectError> {
        let rel_path = validate_rel_path(path)?;
        let from_delta = self.ops_by_path.contains_key(&rel_path);
        if !from_delta {
            let cached = if let Some(opt) = self.symbol_index_cache.get() {
                opt.clone()
            } else if can_use_git_base(&self.repo_root, self.base_oid.as_deref()) {
                try_open_symbol_index(&self.repo_root, self.base_oid.as_deref().unwrap())
            } else {
                None
            };
            if let Some(idx) = cached {
                return Ok(idx.read_outline(&rel_path));
            }
        }
        let Some((bytes, _)) = self.read_file(&rel_path)? else {
            return Ok(Vec::new());
        };
        Ok(extract_file_symbols(&rel_path, &bytes, from_delta)
            .into_iter()
            .map(|s| s.hit)
            .collect())
    }

    /// O(1) 1-based inclusive line-range read (`start_line..=end_line`) via cached 64-line-stride
    /// sparse line-offset checkpoints. Returns `Ok(Some((slice, total_lines)))` or `Ok(None)` if absent.
    pub fn read_lines_range(
        &self,
        path: &str,
        start_line: usize,
        end_line: usize,
    ) -> Result<Option<(String, usize)>, DirectError> {
        let rel_path = validate_rel_path(path)?;
        let Some((bytes, _)) = self.read_file(&rel_path)? else {
            return Ok(None);
        };
        Ok(Some(self.read_lines_range_from_bytes(
            &rel_path, &bytes, start_line, end_line,
        )?))
    }

    /// Like `read_lines_range`, but operates on pre-loaded file `bytes` (e.g., from an MCP `file_cache`)
    /// so repeated line-range reads avoid re-reading and decompressing blobs from Git.
    pub fn read_lines_range_from_bytes(
        &self,
        path: &str,
        bytes: &[u8],
        start_line: usize,
        end_line: usize,
    ) -> Result<(String, usize), DirectError> {
        let rel_path = validate_rel_path(path)?;
        let cache_key = if let Some(ops) = self.ops_by_path.get(&rel_path) {
            if let Some(OpKind::PutBlob { blob, .. }) = ops.last().map(|o| &o.op) {
                format!("blob::{}", blob.0)
            } else {
                format!("blob::{}", HashId::from_bytes(bytes).0)
            }
        } else if let Some(base_oid) = self
            .base_oid
            .as_deref()
            .filter(|oid| !oid.is_empty() && *oid != "UNBORN" && *oid != "0000")
        {
            format!(
                "base::{}::{}::{}",
                self.repo_root.display(),
                base_oid,
                rel_path
            )
        } else {
            format!("blob::{}", HashId::from_bytes(bytes).0)
        };

        let cache = LINE_CHECKPOINT_CACHE.get_or_init(|| Mutex::new(LineCheckpointCache::new()));
        let entry = if let Ok(guard) = cache.lock() {
            guard.get(&cache_key)
        } else {
            None
        };
        let entry = match entry {
            Some(e) => e,
            None => {
                let built = Arc::new(build_line_checkpoints(bytes));
                if let Ok(mut guard) = cache.lock() {
                    guard.insert(cache_key, built.clone());
                }
                built
            }
        };
        Ok(slice_lines_with_checkpoints(
            bytes, &entry, start_line, end_line,
        ))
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
        // Hold a shared GC publication lock across `lift_file_with_mode` (`cas.put`) through
        // `store.put_delta_and_set_ref` so a concurrent `vepo gc` cannot sweep newly written blobs.
        let _pub_guard = store.acquire_pub_lock()?;

        let lifted = vepo_lift::lift_file_with_mode(
            &rel_path,
            base_bytes.as_deref(),
            new_content,
            base_exec,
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
        let max_lift_bytes: u64 = if matches!(
            Path::new(rel_path)
                .extension()
                .and_then(|e| e.to_str())
                .map(|s| s.to_ascii_lowercase())
                .as_deref(),
            Some("yaml" | "yml" | "json")
        ) {
            32 * 1024 * 1024
        } else {
            1_048_576
        };
        if meta.len() <= max_lift_bytes {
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
    #[test]
    fn external_merge_guard_rejects_invented_code_and_accepts_interleaving() {
        let base = "fn f() {\n  return a + b;\n}\n";
        let left = "fn f() {\n  return a + b + 2;\n}\n";
        let right = "fn f() {\n  return a * b;\n}\n";
        // Mergiraf 0.20 output for this input: neither side wrote this line.
        let bogus = "fn f() {\n  return  a * b + 2;\n}\n";
        assert!(!super::external_merge_preserves_both_sides(
            base, left, right, bogus
        ));

        // Two methods inserted at the same point: both sides survive verbatim.
        let base = "class A {\n  void x() {}\n}\n";
        let left = "class A {\n  void x() {}\n  void l() {}\n}\n";
        let right = "class A {\n  void x() {}\n  void r() {}\n}\n";
        let merged = "class A {\n  void x() {}\n  void l() {}\n  void r() {}\n}\n";
        assert!(super::external_merge_preserves_both_sides(
            base, left, right, merged
        ));

        // Dropping one side's line is rejected.
        let lossy = "class A {\n  void x() {}\n  void l() {}\n}\n";
        assert!(!super::external_merge_preserves_both_sides(
            base, left, right, lossy
        ));
    }

    use super::*;
    use tempfile::TempDir;
    use vepo_core::BaseRef;

    #[test]
    fn pinned_composition_keeps_order_and_ignores_later_ref_moves() {
        let dir = TempDir::new().unwrap();
        let store = VepoStore::init(dir.path()).unwrap();
        let base = BaseRef {
            repo_root: dir.path().display().to_string(),
            git_oid: "0000".into(),
        };
        let first = store
            .create_delta(
                Some("first"),
                vec![],
                base.clone(),
                vec![],
                Provenance::new("test", "first"),
            )
            .unwrap();
        let other = store
            .create_delta(
                Some("other"),
                vec![first.id.clone()],
                base,
                vec![],
                Provenance::new("test", "other"),
            )
            .unwrap();
        let names = ["first", "first"];
        let inputs = store.pin_inputs(&names).unwrap();
        store.set_ref("first", &other.id).unwrap();
        store.set_ref(first.id.as_str(), &other.id).unwrap();
        assert_ne!(first.id, other.id);
        assert_eq!(inputs.len(), 2);
        let result = compose_pinned(dir.path(), &store, &inputs, &names, None, "test").unwrap();
        assert_eq!(result.id, first.id);
        assert_eq!(store.resolve("first").unwrap().id, other.id);
    }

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

    fn git_cmd(dir: &Path, args: &[&str]) -> String {
        let out = Command::new("git")
            .arg("-C")
            .arg(dir)
            .args(args)
            .env("GIT_AUTHOR_NAME", "Vepo Test")
            .env("GIT_AUTHOR_EMAIL", "test@vepo.dev")
            .env("GIT_COMMITTER_NAME", "Vepo Test")
            .env("GIT_COMMITTER_EMAIL", "test@vepo.dev")
            .output()
            .expect("git command failed to spawn");
        assert!(
            out.status.success(),
            "git {:?} failed: {}",
            args,
            String::from_utf8_lossy(&out.stderr)
        );
        String::from_utf8_lossy(&out.stdout).trim().to_string()
    }

    fn init_git_repo(dir: &Path) {
        git_cmd(dir, &["init", "-b", "main"]);
        git_cmd(dir, &["config", "user.name", "Vepo Test"]);
        git_cmd(dir, &["config", "user.email", "test@vepo.dev"]);
    }

    #[test]
    fn vtr5_bigram_bloom_prefilter_parity_and_fast_prune() {
        assert_eq!(extract_query_bigrams("zz"), vec![(b'z', b'z')]);
        assert_eq!(extract_query_bigrams("fn"), vec![(b'f', b'n')]);
        assert_eq!(extract_query_bigrams("[abc]at"), vec![(b'a', b't')]);
        assert!(extract_query_bigrams("a|b").is_empty());
        assert!(extract_query_bigrams("ab?").is_empty());

        let dir = TempDir::new().unwrap();
        init_git_repo(dir.path());
        fs::create_dir_all(dir.path().join("src")).unwrap();
        for i in 0..40 {
            let content = if i == 17 {
                "pub fn target_zz() -> i32 { 42 }\n".to_string()
            } else {
                format!("let value_{i} = {i};\n")
            };
            fs::write(dir.path().join(format!("src/file_{i:02}.rs")), content).unwrap();
        }
        git_cmd(dir.path(), &["add", "."]);
        git_cmd(dir.path(), &["commit", "-m", "initial"]);
        let head = git_cmd(dir.path(), &["rev-parse", "HEAD"]);

        let store = VepoStore::init(dir.path()).unwrap();
        let d0 = store
            .create_delta(
                Some("agent"),
                vec![],
                BaseRef {
                    repo_root: dir.path().display().to_string(),
                    git_oid: head.clone(),
                },
                vec![],
                Provenance::new("agent", "init"),
            )
            .unwrap();
        let view = VirtualView::for_delta(dir.path(), &d0, store.cas());
        let idx_path = view.ensure_trigram_index().expect("VTR6 index built");
        let raw = fs::read(&idx_path).unwrap();
        assert_eq!(&raw[0..4], b"VTR7");

        // 0-match 2-char bigram prunes non-matching files cleanly
        let miss_cands = query_bigram_bloom_bytes(&raw, &[(b'q', b'q')]).unwrap();
        assert!(
            miss_cands.len() < 20,
            "expected Bloom to prune majority of non-matching files for 'qq', got {} of 40",
            miss_cands.len()
        );
        assert!(view.grep("qq", 10).unwrap().is_empty());

        // True positive 2-char literal 'zz' matches src/file_17.rs
        let hit_cands = query_bigram_bloom_bytes(&raw, &[(b'z', b'z')]).unwrap();
        assert!(hit_cands.contains("src/file_17.rs"));
        assert!(
            hit_cands.len() < 10,
            "expected Bloom to prune most files for 'zz', got {}",
            hit_cands.len()
        );
        let matches = view.grep("zz", 10).unwrap();
        assert_eq!(matches.len(), 1);
        assert_eq!(matches[0].path, "src/file_17.rs");

        // Delta-modified file with 2-char literal 'qq' is STILL found even when base Bloom prunes it
        let d1 = VirtualView::edit_file(
            &store,
            dir.path(),
            &d0,
            Some("agent"),
            "src/file_00.rs",
            Some(b"let qq = 99;\n"),
            None,
            "agent",
            "add qq",
        )
        .unwrap();
        let view1 = VirtualView::for_delta(dir.path(), &d1, store.cas());
        let delta_matches = view1.grep("qq", 10).unwrap();
        assert_eq!(delta_matches.len(), 1);
        assert_eq!(delta_matches[0].path, "src/file_00.rs");
        assert!(delta_matches[0].from_delta);

        // Unindexed files are always unioned into bigram Bloom queries
        let unidx_buf = serialize_vtr6(
            &["small.txt".to_string(), "huge.txt".to_string()],
            &[[0u8; 20], [0u8; 20]],
            &[compute_file_bigram_bloom(b"hello"), [0u64; 16]],
            &[],
            &[],
            &[1],
        );
        let cands = query_bigram_bloom_bytes(&unidx_buf, &[(b'z', b'z')]).unwrap();
        assert!(!cands.contains("small.txt"));
        assert!(cands.contains("huge.txt"));
    }

    #[test]
    fn vtr6_merkle_incremental_update_matches_cold_build() {
        let dir = TempDir::new().unwrap();
        init_git_repo(dir.path());
        fs::create_dir_all(dir.path().join("src")).unwrap();
        fs::write(
            dir.path().join("src/keep.rs"),
            "pub fn unchanged_alpha() {}\n",
        )
        .unwrap();
        fs::write(dir.path().join("src/modify.rs"), "pub fn old_beta() {}\n").unwrap();
        fs::write(
            dir.path().join("src/delete.rs"),
            "pub fn doomed_gamma() {}\n",
        )
        .unwrap();
        git_cmd(dir.path(), &["add", "."]);
        git_cmd(dir.path(), &["commit", "-m", "c1"]);
        let c1 = git_cmd(dir.path(), &["rev-parse", "HEAD"]);

        let store = VepoStore::init(dir.path()).unwrap();
        let d_c1 = store
            .create_delta(
                Some("a"),
                vec![],
                BaseRef {
                    repo_root: dir.path().display().to_string(),
                    git_oid: c1.clone(),
                },
                vec![],
                Provenance::new("a", "c1"),
            )
            .unwrap();
        let view_c1 = VirtualView::for_delta(dir.path(), &d_c1, store.cas());
        let idx_c1 = view_c1.ensure_trigram_index().expect("c1 VTR6 built");
        assert!(idx_c1.is_file());

        // Commit c2: modify, delete, and add files (general incremental path)
        fs::write(
            dir.path().join("src/modify.rs"),
            "pub fn new_delta_fn() {}\n",
        )
        .unwrap();
        fs::remove_file(dir.path().join("src/delete.rs")).unwrap();
        fs::write(
            dir.path().join("src/added.rs"),
            "pub fn brand_new_epsilon() {}\n",
        )
        .unwrap();
        git_cmd(dir.path(), &["add", "-A"]);
        git_cmd(dir.path(), &["commit", "-m", "c2"]);
        let c2 = git_cmd(dir.path(), &["rev-parse", "HEAD"]);

        let d_c2 = store
            .create_delta(
                Some("a"),
                vec![],
                BaseRef {
                    repo_root: dir.path().display().to_string(),
                    git_oid: c2.clone(),
                },
                vec![],
                Provenance::new("a", "c2"),
            )
            .unwrap();
        let view_c2 = VirtualView::for_delta(dir.path(), &d_c2, store.cas());
        let idx_c2 = view_c2
            .ensure_trigram_index()
            .expect("c2 VTR6 built incrementally");
        let inc_bytes = fs::read(&idx_c2).unwrap();

        // Compare byte-for-byte against a fresh cold build on c2
        let repo = open_cached_gix_repo(dir.path()).unwrap();
        let oid = gix::ObjectId::from_hex(c2.as_bytes()).unwrap();
        let tree_id = repo
            .find_object(oid)
            .unwrap()
            .try_into_commit()
            .unwrap()
            .tree_id()
            .unwrap()
            .detach();
        let mut map = BTreeMap::new();
        collect_gix_tree_blobs(&repo, tree_id, "", &[], &mut map).unwrap();
        let entries: Vec<_> = map.into_iter().collect();
        let cold_bytes = build_vtr6_cold(&repo, &entries);
        assert_eq!(
            inc_bytes, cold_bytes,
            "Merkle-incremental VTR6 must be byte-for-byte identical to cold build"
        );

        // Verify grep queries against c2
        assert_eq!(view_c2.grep("unchanged_alpha", 10).unwrap().len(), 1);
        assert_eq!(view_c2.grep("new_delta_fn", 10).unwrap().len(), 1);
        assert_eq!(view_c2.grep("brand_new_epsilon", 10).unwrap().len(), 1);
        assert!(view_c2.grep("old_beta", 10).unwrap().is_empty());
        assert!(view_c2.grep("doomed_gamma", 10).unwrap().is_empty());

        // Commit c3: in-place modifications ONLY (exercises fast-path verbatim copy!)
        fs::write(
            dir.path().join("src/modify.rs"),
            "pub fn inplace_zeta_zz() {}\n",
        )
        .unwrap();
        fs::write(
            dir.path().join("src/added.rs"),
            "pub fn updated_epsilon_qq() {}\n",
        )
        .unwrap();
        git_cmd(dir.path(), &["add", "-A"]);
        git_cmd(dir.path(), &["commit", "-m", "c3"]);
        let c3 = git_cmd(dir.path(), &["rev-parse", "HEAD"]);

        let d_c3 = store
            .create_delta(
                Some("a"),
                vec![],
                BaseRef {
                    repo_root: dir.path().display().to_string(),
                    git_oid: c3.clone(),
                },
                vec![],
                Provenance::new("a", "c3"),
            )
            .unwrap();
        let view_c3 = VirtualView::for_delta(dir.path(), &d_c3, store.cas());
        let idx_c3 = view_c3
            .ensure_trigram_index()
            .expect("c3 VTR6 built via in-place fast path");
        let inc_c3_bytes = fs::read(&idx_c3).unwrap();

        let oid3 = gix::ObjectId::from_hex(c3.as_bytes()).unwrap();
        let tree_id3 = repo
            .find_object(oid3)
            .unwrap()
            .try_into_commit()
            .unwrap()
            .tree_id()
            .unwrap()
            .detach();
        let mut map3 = BTreeMap::new();
        collect_gix_tree_blobs(&repo, tree_id3, "", &[], &mut map3).unwrap();
        let entries3: Vec<_> = map3.into_iter().collect();
        let cold_c3_bytes = build_vtr6_cold(&repo, &entries3);
        assert_eq!(
            inc_c3_bytes, cold_c3_bytes,
            "In-place fast-path VTR6 must be byte-for-byte identical to cold build"
        );

        assert_eq!(view_c3.grep("unchanged_alpha", 10).unwrap().len(), 1);
        assert_eq!(view_c3.grep("inplace_zeta_zz", 10).unwrap().len(), 1);
        assert_eq!(view_c3.grep("zz", 10).unwrap().len(), 1);
        assert_eq!(view_c3.grep("qq", 10).unwrap().len(), 1);
        assert!(view_c3.grep("new_delta_fn", 10).unwrap().is_empty());
    }

    #[test]
    fn symbol_index_find_read_outline_and_delta_overlay() {
        let dir = TempDir::new().unwrap();
        init_git_repo(dir.path());
        fs::create_dir_all(dir.path().join("src")).unwrap();
        fs::write(
            dir.path().join("src/lib.rs"),
            "/// Computes the sum of two numbers.\npub fn compute_sum(a: i32, b: i32) -> i32 {\n    a + b\n}\n\npub struct Widget {\n    pub id: u64,\n}\n",
        )
        .unwrap();
        fs::write(
            dir.path().join("src/app.ts"),
            "export interface Config {\n  port: number;\n}\n\nexport function startServer(cfg: Config) {\n  return cfg.port;\n}\n",
        )
        .unwrap();
        git_cmd(dir.path(), &["add", "."]);
        git_cmd(dir.path(), &["commit", "-m", "c1"]);
        let c1 = git_cmd(dir.path(), &["rev-parse", "HEAD"]);

        let store = VepoStore::init(dir.path()).unwrap();
        let d0 = store
            .create_delta(
                Some("agent"),
                vec![],
                BaseRef {
                    repo_root: dir.path().display().to_string(),
                    git_oid: c1.clone(),
                },
                vec![],
                Provenance::new("agent", "init"),
            )
            .unwrap();
        let view0 = VirtualView::for_delta(dir.path(), &d0, store.cas());

        // Base find_symbols (exact O(1), case-insensitive, substring fallback, path filter)
        let hits = view0.find_symbols("compute_sum", &[]).unwrap();
        assert_eq!(hits.len(), 1);
        assert_eq!(hits[0].path, "src/lib.rs");
        assert_eq!(hits[0].kind, "fn");
        assert_eq!(hits[0].start_line, 2);
        assert_eq!(hits[0].end_line, 4);
        assert!(!hits[0].from_delta);

        let ci_hits = view0.find_symbols("WIDGET", &[]).unwrap();
        assert_eq!(ci_hits.len(), 1);
        assert_eq!(ci_hits[0].kind, "struct");

        let sub_hits = view0
            .find_symbols("startSer", &["src/app.ts".to_string()])
            .unwrap();
        assert_eq!(sub_hits.len(), 1);
        assert_eq!(sub_hits[0].symbol, "startServer");

        // read_symbol includes doc comment and accurate line range!
        let (sym_text, s_line, e_line) = view0
            .read_symbol("src/lib.rs", "compute_sum")
            .unwrap()
            .expect("compute_sum found");
        assert!(sym_text.contains("/// Computes the sum of two numbers."));
        assert!(sym_text.contains("pub fn compute_sum"));
        assert_eq!(s_line, 1);
        assert_eq!(e_line, 4);

        // read_outline returns symbols in source order
        let outline = view0.read_outline("src/lib.rs").unwrap();
        let outline_names: Vec<&str> = outline.iter().map(|s| s.symbol.as_str()).collect();
        assert_eq!(outline_names, vec!["compute_sum", "Widget"]);

        // Delta overlay: edit src/lib.rs to add a new symbol and verify find/read/outline
        let edited = b"/// Computes the sum of two numbers.\npub fn compute_sum(a: i32, b: i32) -> i32 {\n    a + b\n}\n\n/// Multiplies two numbers.\npub fn compute_prod(a: i32, b: i32) -> i32 {\n    a * b\n}\n";
        let d1 = VirtualView::edit_file(
            &store,
            dir.path(),
            &d0,
            Some("agent"),
            "src/lib.rs",
            Some(edited),
            None,
            "agent",
            "add compute_prod",
        )
        .unwrap();
        let view1 = VirtualView::for_delta(dir.path(), &d1, store.cas());

        let prod_hits = view1.find_symbols("compute_prod", &[]).unwrap();
        assert_eq!(prod_hits.len(), 1);
        assert!(prod_hits[0].from_delta);
        assert_eq!(prod_hits[0].kind, "fn");

        // Removed symbol `Widget` from delta-edited file must not appear
        assert!(view1.find_symbols("Widget", &[]).unwrap().is_empty());

        let (prod_src, ps, pe) = view1
            .read_symbol("src/lib.rs", "compute_prod")
            .unwrap()
            .expect("compute_prod found in delta");
        assert!(prod_src.contains("/// Multiplies two numbers."));
        assert_eq!(ps, 6);
        assert_eq!(pe, 9);

        let delta_outline = view1.read_outline("src/lib.rs").unwrap();
        let d_names: Vec<&str> = delta_outline.iter().map(|s| s.symbol.as_str()).collect();
        assert_eq!(d_names, vec!["compute_sum", "compute_prod"]);
        assert!(delta_outline.iter().all(|s| s.from_delta));
    }

    #[test]
    fn read_lines_range_sparse_checkpoints_and_delta() {
        let dir = TempDir::new().unwrap();
        init_git_repo(dir.path());
        let mut content = String::new();
        for i in 1..=500 {
            content.push_str(&format!("line-{i:04}\n"));
        }
        fs::write(dir.path().join("big.txt"), &content).unwrap();
        git_cmd(dir.path(), &["add", "."]);
        git_cmd(dir.path(), &["commit", "-m", "add big.txt"]);
        let head = git_cmd(dir.path(), &["rev-parse", "HEAD"]);

        let store = VepoStore::init(dir.path()).unwrap();
        let d0 = store
            .create_delta(
                Some("agent"),
                vec![],
                BaseRef {
                    repo_root: dir.path().display().to_string(),
                    git_oid: head,
                },
                vec![],
                Provenance::new("agent", "init"),
            )
            .unwrap();
        let view = VirtualView::for_delta(dir.path(), &d0, store.cas());

        // Start of file
        let (s1, total) = view.read_lines_range("big.txt", 1, 3).unwrap().unwrap();
        assert_eq!(total, 500);
        assert_eq!(s1, "line-0001\nline-0002\nline-0003\n");

        // Across 64-line checkpoint boundary (lines 63..=66)
        let (s2, total2) = view.read_lines_range("big.txt", 63, 66).unwrap().unwrap();
        assert_eq!(total2, 500);
        assert_eq!(s2, "line-0063\nline-0064\nline-0065\nline-0066\n");

        // Deep inside file (lines 400..=402) — exercises cached sparse checkpoints
        let (s3, total3) = view.read_lines_range("big.txt", 400, 402).unwrap().unwrap();
        assert_eq!(total3, 500);
        assert_eq!(s3, "line-0400\nline-0401\nline-0402\n");

        // End of file clamped
        let (s4, total4) = view.read_lines_range("big.txt", 499, 600).unwrap().unwrap();
        assert_eq!(total4, 500);
        assert_eq!(s4, "line-0499\nline-0500\n");

        // Out-of-range returns empty string with total_lines
        let (s5, total5) = view.read_lines_range("big.txt", 600, 610).unwrap().unwrap();
        assert_eq!(total5, 500);
        assert!(s5.is_empty());

        // Missing file returns None
        assert!(view.read_lines_range("nope.txt", 1, 5).unwrap().is_none());

        // Delta-modified file uses content hash key and reflects updated lines
        let d1 = VirtualView::edit_file(
            &store,
            dir.path(),
            &d0,
            Some("agent"),
            "big.txt",
            Some(b"alpha\nbeta\ngamma"),
            None,
            "agent",
            "replace big.txt",
        )
        .unwrap();
        let view1 = VirtualView::for_delta(dir.path(), &d1, store.cas());
        let (sd, td) = view1.read_lines_range("big.txt", 2, 3).unwrap().unwrap();
        assert_eq!(td, 3);
        assert_eq!(sd, "beta\ngamma");
    }

    #[test]
    fn vtr7_inline_blob_oids_u64_header_and_parallel_warm_grep() {
        let dir = TempDir::new().unwrap();
        init_git_repo(dir.path());
        fs::create_dir_all(dir.path().join("src")).unwrap();
        // Create 24 files (> 16) so warm grep exercises the parallel Rayon candidate verification path
        for i in 0..24 {
            fs::write(
                dir.path().join(format!("src/mod_{i:02}.rs")),
                format!("pub fn shared_token_{i:02}() -> usize {{ {i} }}\n"),
            )
            .unwrap();
        }
        git_cmd(dir.path(), &["add", "."]);
        git_cmd(dir.path(), &["commit", "-m", "add 24 files"]);
        let head = git_cmd(dir.path(), &["rev-parse", "HEAD"]);

        let store = VepoStore::init(dir.path()).unwrap();
        let d0 = store
            .create_delta(
                Some("agent"),
                vec![],
                BaseRef {
                    repo_root: dir.path().display().to_string(),
                    git_oid: head.clone(),
                },
                vec![],
                Provenance::new("agent", "init"),
            )
            .unwrap();
        let view = VirtualView::for_delta(dir.path(), &d0, store.cas());
        let idx_path = view.ensure_trigram_index().expect("VTR7 index built");
        let raw = fs::read(&idx_path).unwrap();

        // Verify 64-byte VTR7 header with u64 section offsets
        let hdr = parse_vtr7_header(&raw).expect("valid 64B VTR7 header");
        assert_eq!(hdr.n_files, 24);
        assert_eq!(hdr.file_offsets_off, 64);
        assert_eq!(hdr.blooms_off - hdr.blob_oids_off, 24 * 20);
        assert_eq!(hdr.tri_dir_off - hdr.blooms_off, 24 * BIGRAM_BLOOM_BYTES);
        assert_eq!(hdr.postings_off - hdr.tri_dir_off, hdr.n_tris * 16);

        // Verify query_vtr_plan_with_oids returns exact 20-byte Git SHA-1 blob OIDs
        let plan = build_query_plan("shared_token_", false, true);
        let cands = query_vtr_plan_with_oids(&raw, &plan).expect("plan candidates");
        assert_eq!(cands.len(), 24);

        let repo = open_cached_gix_repo(dir.path()).unwrap();
        let commit_oid = gix::ObjectId::from_hex(head.as_bytes()).unwrap();
        let tree_id = repo
            .find_object(commit_oid)
            .unwrap()
            .try_into_commit()
            .unwrap()
            .tree_id()
            .unwrap()
            .detach();
        let mut expected_oids = BTreeMap::new();
        collect_gix_tree_blobs(&repo, tree_id, "", &[], &mut expected_oids).unwrap();

        for (path, oid_opt) in &cands {
            assert!(
                oid_opt.is_some(),
                "expected inline blob_oid for {path} in VTR7"
            );
            assert_eq!(
                *oid_opt, expected_oids[path],
                "inline blob_oid for {path} must match Git tree blob OID"
            );
        }

        // Verify warm grep_in_paths and grep_with_options return deterministic path-ordered hits
        // through the > 16 candidate Rayon parallel verification path
        let hits = view.grep("shared_token_", 100).unwrap();
        assert_eq!(hits.len(), 24);
        for (i, h) in hits.iter().enumerate() {
            assert_eq!(h.path, format!("src/mod_{i:02}.rs"));
            assert!(!h.from_delta);
        }

        let opt_hits = view
            .grep_with_options("shared_token_", &GrepOptions::default())
            .unwrap();
        assert_eq!(opt_hits.len(), 24);
        for (i, h) in opt_hits.iter().enumerate() {
            assert_eq!(h.path, format!("src/mod_{i:02}.rs"));
            assert_eq!(h.match_count, 1);
        }
    }

    #[test]
    fn vsym2_zero_copy_mmap_exact_prefix_substring_and_outline() {
        let dir = TempDir::new().unwrap();
        init_git_repo(dir.path());
        fs::create_dir_all(dir.path().join("src")).unwrap();
        fs::write(
            dir.path().join("src/auth.rs"),
            "/// Authenticates a user token.\npub fn authenticate_user(tok: &str) -> bool {\n    !tok.is_empty()\n}\n\npub fn authenticate_admin(tok: &str) -> bool {\n    tok == \"admin\"\n}\n\npub struct SessionManager {\n    pub active: usize,\n}\n",
        )
        .unwrap();
        fs::write(
            dir.path().join("src/billing.ts"),
            "export interface InvoiceRecord {\n  id: string;\n}\n\nexport function calculateInvoiceTotal(inv: InvoiceRecord) {\n  return inv.id.length;\n}\n",
        )
        .unwrap();
        git_cmd(dir.path(), &["add", "."]);
        git_cmd(dir.path(), &["commit", "-m", "c1"]);
        let c1 = git_cmd(dir.path(), &["rev-parse", "HEAD"]);

        let store = VepoStore::init(dir.path()).unwrap();
        let d0 = store
            .create_delta(
                Some("agent"),
                vec![],
                BaseRef {
                    repo_root: dir.path().display().to_string(),
                    git_oid: c1.clone(),
                },
                vec![],
                Provenance::new("agent", "init"),
            )
            .unwrap();
        let view0 = VirtualView::for_delta(dir.path(), &d0, store.cas());

        // Trigger build of `<oid16>.vsym2`
        let exact = view0.find_symbols("authenticate_user", &[]).unwrap();
        assert_eq!(exact.len(), 1);
        assert_eq!(exact[0].path, "src/auth.rs");

        // Verify `.vsym2` file exists on disk with VSYM2 magic and mmaps cleanly
        let sym_path = symbol_index_path(dir.path(), &c1);
        assert!(sym_path.is_file(), "expected .vsym2 index at {sym_path:?}");
        let raw = fs::read(&sym_path).unwrap();
        assert_eq!(&raw[0..8], b"VSYM2\0\0\0");

        let mmap_idx = Vsym2Index::open(&sym_path).expect("mmap VSYM2 index");
        assert_eq!(mmap_idx.n_files(), 2);
        assert_eq!(mmap_idx.n_syms(), 5);

        // O(log N) exact lookup
        let m_exact = mmap_idx.find_exact("sessionmanager", |_| true);
        assert_eq!(m_exact.len(), 1);
        assert_eq!(m_exact[0].symbol, "SessionManager");
        assert_eq!(m_exact[0].kind, "struct");

        // O(log N) prefix lookup
        let m_prefix = mmap_idx.find_prefix("authenticate_", |_| true);
        assert_eq!(m_prefix.len(), 2);
        let prefix_names: BTreeSet<&str> = m_prefix.iter().map(|h| h.symbol.as_str()).collect();
        assert!(prefix_names.contains("authenticate_user"));
        assert!(prefix_names.contains("authenticate_admin"));

        // Compact Name Index SIMD substring lookup
        let m_sub = mmap_idx.find_substring("invoicetotal", |_| true);
        assert_eq!(m_sub.len(), 1);
        assert_eq!(m_sub[0].symbol, "calculateInvoiceTotal");
        assert_eq!(m_sub[0].path, "src/billing.ts");

        // O(log N) File Dir outline lookup
        let outline = mmap_idx.read_outline("src/auth.rs");
        let outline_names: Vec<&str> = outline.iter().map(|h| h.symbol.as_str()).collect();
        assert_eq!(
            outline_names,
            vec!["authenticate_user", "authenticate_admin", "SessionManager"]
        );

        // VirtualView prefix & substring queries work end-to-end
        let v_prefix = view0.find_symbols("authenticate_", &[]).unwrap();
        assert_eq!(v_prefix.len(), 2);
        let v_sub = view0.find_symbols("InvoiceTotal", &[]).unwrap();
        assert_eq!(v_sub.len(), 1);
        assert_eq!(v_sub[0].symbol, "calculateInvoiceTotal");

        // Cold VirtualView (clearing in-memory SYMBOL_INDEX_CACHE) mmaps `.vsym2` directly for read_outline & read_symbol
        if let Some(cache) = SYMBOL_INDEX_CACHE.get() {
            if let Ok(mut guard) = cache.lock() {
                guard.clear();
            }
        }
        let cold_view = VirtualView::for_delta(dir.path(), &d0, store.cas());
        let cold_outline = cold_view.read_outline("src/auth.rs").unwrap();
        assert_eq!(cold_outline.len(), 3);
        let (sym_src, s_line, e_line) = cold_view
            .read_symbol("src/auth.rs", "authenticate_user")
            .unwrap()
            .expect("cold mmap read_symbol");
        assert!(sym_src.contains("/// Authenticates a user token."));
        assert_eq!(s_line, 1);
        assert_eq!(e_line, 4);
    }

    #[test]
    fn vsym2_indexes_vue_script_setup_ts_symbols() {
        let dir = TempDir::new().unwrap();
        init_git_repo(dir.path());
        fs::create_dir_all(dir.path().join("src/components")).unwrap();
        let vue_src = r#"<template>
  <button @click="handleSubmit">{{ label }}</button>
</template>

<script setup lang="ts">
export interface SubmitPayload {
  id: number;
  label: string;
}

/** Handles form submission in Vue SFC. */
export function handleSubmit(payload: SubmitPayload): string {
  return `${payload.id}:${payload.label}`;
}
</script>
"#;
        fs::write(dir.path().join("src/components/SubmitBtn.vue"), vue_src).unwrap();
        git_cmd(dir.path(), &["add", "."]);
        git_cmd(dir.path(), &["commit", "-m", "add vue sfc"]);
        let head = git_cmd(dir.path(), &["rev-parse", "HEAD"]);

        let store = VepoStore::init(dir.path()).unwrap();
        let d0 = store
            .create_delta(
                Some("agent"),
                vec![],
                BaseRef {
                    repo_root: dir.path().display().to_string(),
                    git_oid: head.clone(),
                },
                vec![],
                Provenance::new("agent", "init"),
            )
            .unwrap();
        let view = VirtualView::for_delta(dir.path(), &d0, store.cas());

        // Find symbols inside `.vue` `<script setup lang="ts">` via VSYM2
        let fn_hits = view.find_symbols("handleSubmit", &[]).unwrap();
        assert_eq!(fn_hits.len(), 1);
        assert_eq!(fn_hits[0].path, "src/components/SubmitBtn.vue");
        assert_eq!(fn_hits[0].kind, "fn");
        assert_eq!(fn_hits[0].start_line, 12);

        let iface_hits = view.find_symbols("SubmitPayload", &[]).unwrap();
        assert_eq!(iface_hits.len(), 1);
        assert_eq!(iface_hits[0].kind, "interface");
        assert_eq!(iface_hits[0].start_line, 6);

        // Outline of `.vue` served via VSYM2
        let outline = view.read_outline("src/components/SubmitBtn.vue").unwrap();
        let names: Vec<&str> = outline.iter().map(|s| s.symbol.as_str()).collect();
        assert_eq!(names, vec!["SubmitPayload", "handleSubmit"]);

        // read_symbol returns exact doc comment + function body with accurate SFC line numbers
        let (src, s_line, e_line) = view
            .read_symbol("src/components/SubmitBtn.vue", "handleSubmit")
            .unwrap()
            .expect("handleSubmit in vue SFC");
        assert!(src.contains("Handles form submission in Vue SFC."));
        assert!(src.contains("export function handleSubmit"));
        assert_eq!(s_line, 11);
        assert_eq!(e_line, 14);
    }

    #[test]
    fn grep_with_options_parallel_fallback_parity_and_sorted_output() {
        let dir = TempDir::new().unwrap();
        init_git_repo(dir.path());
        fs::create_dir_all(dir.path().join("src")).unwrap();

        // Create >16 files so the Rayon parallel batch path in `grep_with_options` is exercised
        // on a cold repo (and with a `QueryPlan::All` regex `[a-z]{2}.*marker`).
        for i in 0..24 {
            let body = if i % 4 == 0 {
                format!("// file {i:02}\nlet ab_value = \"hit_marker_{i:02}\";\n")
            } else {
                format!("// file {i:02}\nlet plain = {i};\n")
            };
            fs::write(dir.path().join(format!("src/mod_{i:02}.ts")), body).unwrap();
        }
        git_cmd(dir.path(), &["add", "."]);
        git_cmd(dir.path(), &["commit", "-m", "seed 24 files"]);
        let head = git_cmd(dir.path(), &["rev-parse", "HEAD"]);

        let store = VepoStore::init(dir.path()).unwrap();
        let d0 = store
            .create_delta(
                Some("agent"),
                vec![],
                BaseRef {
                    repo_root: dir.path().display().to_string(),
                    git_oid: head.clone(),
                },
                vec![],
                Provenance::new("agent", "init"),
            )
            .unwrap();

        // Apply a delta edit: add a matching line to `src/mod_03.ts`, remove match from `src/mod_04.ts`,
        // and add a brand-new matching file `src/mod_99.ts`.
        let edit_ops_03 = vepo_lift::lift_file(
            "src/mod_03.ts",
            Some(b"// file 03\nlet plain = 3;\n"),
            Some(b"// file 03\nlet xy_delta = \"delta_marker_03\";\n"),
            false,
            store.cas(),
        )
        .unwrap();
        let edit_ops_04 = vepo_lift::lift_file(
            "src/mod_04.ts",
            Some(b"// file 04\nlet ab_value = \"hit_marker_04\";\n"),
            Some(b"// file 04\nlet cleared = 4;\n"),
            false,
            store.cas(),
        )
        .unwrap();
        let new_ops_99 = vepo_lift::lift_file(
            "src/mod_99.ts",
            None,
            Some(b"// file 99\nlet zz_new = \"new_marker_99\";\n"),
            false,
            store.cas(),
        )
        .unwrap();
        let mut all_ops = Vec::new();
        all_ops.extend(edit_ops_03);
        all_ops.extend(edit_ops_04);
        all_ops.extend(new_ops_99);
        let d1 = store
            .create_delta(
                Some("agent"),
                vec![d0.id.clone()],
                BaseRef {
                    repo_root: dir.path().display().to_string(),
                    git_oid: head,
                },
                all_ops,
                Provenance::new("agent", "edits"),
            )
            .unwrap();
        let view = VirtualView::for_delta(dir.path(), &d1, store.cas());

        // Verify `grep_with_options` with `[a-z]{2}.*marker` (cold, unindexed fallback -> Rayon par_iter)
        let opts = GrepOptions::default();
        let hits = view.grep_with_options("[a-z]{2}.*marker", &opts).unwrap();
        let paths: Vec<String> = hits.iter().map(|h| h.path.clone()).collect();
        let expected_paths = vec![
            "src/mod_00.ts".to_string(),
            "src/mod_03.ts".to_string(),
            "src/mod_08.ts".to_string(),
            "src/mod_12.ts".to_string(),
            "src/mod_16.ts".to_string(),
            "src/mod_20.ts".to_string(),
            "src/mod_99.ts".to_string(),
        ];
        assert_eq!(paths, expected_paths, "expected sorted parity hits");
        assert!(
            hits.iter()
                .find(|h| h.path == "src/mod_03.ts")
                .unwrap()
                .from_delta
        );
        assert!(
            hits.iter()
                .find(|h| h.path == "src/mod_99.ts")
                .unwrap()
                .from_delta
        );
        assert!(
            !hits
                .iter()
                .find(|h| h.path == "src/mod_00.ts")
                .unwrap()
                .from_delta
        );

        // Verify parity against `grep`
        let plain_hits = view.grep("[a-z]{2}.*marker", 100).unwrap();
        let plain_paths: Vec<String> = plain_hits.iter().map(|m| m.path.clone()).collect();
        assert_eq!(plain_paths, expected_paths);

        // Verify deterministic `max_matches` truncation
        let capped_opts = GrepOptions {
            max_matches: 3,
            ..GrepOptions::default()
        };
        let capped_hits = view
            .grep_with_options("[a-z]{2}.*marker", &capped_opts)
            .unwrap();
        let capped_paths: Vec<String> = capped_hits.iter().map(|h| h.path.clone()).collect();
        assert_eq!(
            capped_paths,
            vec!["src/mod_00.ts", "src/mod_03.ts", "src/mod_08.ts"]
        );
    }

    /// Small differential test against ripgrep's line-oriented semantics (no `--multiline`,
    /// no `--crlf`). The expected `path:line` sets were produced by running ripgrep
    /// (`rg --no-config -n --no-heading -H -e <pattern> -- <files>`) over exactly this corpus.
    const LINE_SEMANTICS_CORPUS: &[(&str, &[u8])] = &[
        ("blank.txt", b"alpha\n\nbeta\n"),
        ("crlf.txt", b"foo\r\n\r\nbar\r\nZat\r\n"),
        ("dense.txt", b"one\ntwo\nthree\n"),
        ("nonl.txt", b"first\nX\nat end"),
        ("readme.md", b"Sample:\nat least one line\n(that) is fine\n"),
        ("ws.txt", b"trailing  \n  leading\nword\nnext\nend.\nx\n"),
    ];

    const ALL_LINES: &[&str] = &[
        "blank.txt:1",
        "blank.txt:2",
        "blank.txt:3",
        "crlf.txt:1",
        "crlf.txt:2",
        "crlf.txt:3",
        "crlf.txt:4",
        "dense.txt:1",
        "dense.txt:2",
        "dense.txt:3",
        "nonl.txt:1",
        "nonl.txt:2",
        "nonl.txt:3",
        "readme.md:1",
        "readme.md:2",
        "readme.md:3",
        "ws.txt:1",
        "ws.txt:2",
        "ws.txt:3",
        "ws.txt:4",
        "ws.txt:5",
        "ws.txt:6",
    ];

    const LINE_SEMANTICS_CASES: &[(&str, &[&str])] = &[
        // Regression: no phantom empty line after the final newline.
        (r"^$", &["blank.txt:2"]),
        (r"^", ALL_LINES),
        (r"$", ALL_LINES),
        (
            r"[^x]",
            &[
                "blank.txt:1",
                "blank.txt:3",
                "crlf.txt:1",
                "crlf.txt:2",
                "crlf.txt:3",
                "crlf.txt:4",
                "dense.txt:1",
                "dense.txt:2",
                "dense.txt:3",
                "nonl.txt:1",
                "nonl.txt:2",
                "nonl.txt:3",
                "readme.md:1",
                "readme.md:2",
                "readme.md:3",
                "ws.txt:1",
                "ws.txt:2",
                "ws.txt:3",
                "ws.txt:4",
                "ws.txt:5",
            ],
        ),
        (
            r"\s",
            &[
                "crlf.txt:1",
                "crlf.txt:2",
                "crlf.txt:3",
                "crlf.txt:4",
                "nonl.txt:3",
                "readme.md:2",
                "readme.md:3",
                "ws.txt:1",
                "ws.txt:2",
            ],
        ),
        (
            r"\s$",
            &[
                "crlf.txt:1",
                "crlf.txt:2",
                "crlf.txt:3",
                "crlf.txt:4",
                "ws.txt:1",
            ],
        ),
        (r"^\s", &["crlf.txt:2", "ws.txt:2"]),
        (
            r"\W$",
            &[
                "crlf.txt:1",
                "crlf.txt:2",
                "crlf.txt:3",
                "crlf.txt:4",
                "readme.md:1",
                "ws.txt:1",
                "ws.txt:5",
            ],
        ),
        (
            r"[a-z]\W",
            &[
                "crlf.txt:1",
                "crlf.txt:3",
                "crlf.txt:4",
                "nonl.txt:3",
                "readme.md:1",
                "readme.md:2",
                "readme.md:3",
                "ws.txt:1",
                "ws.txt:5",
            ],
        ),
        (
            r"\W[a-z]",
            &["nonl.txt:3", "readme.md:2", "readme.md:3", "ws.txt:2"],
        ),
        (r"d\sn", &[]),
        // Regression: a negated class must not match the `\n` before a line starting with `at`.
        (r"[^a-z ]at", &["crlf.txt:4"]),
        (r"[^\w]at", &[]),
        (r"x$", &["ws.txt:6"]),
        (r"^x", &["ws.txt:6"]),
    ];

    fn sorted_hits(mut v: Vec<String>) -> Vec<String> {
        v.sort_by(|a, b| {
            let (pa, la) = a.rsplit_once(':').unwrap();
            let (pb, lb) = b.rsplit_once(':').unwrap();
            (pa, la.parse::<usize>().unwrap()).cmp(&(pb, lb.parse::<usize>().unwrap()))
        });
        v
    }

    fn assert_line_semantics(view: &VirtualView<'_>, label: &str) {
        for &(pattern, expected) in LINE_SEMANTICS_CASES {
            let expected: Vec<String> = expected.iter().map(|s| s.to_string()).collect();

            let plain = view.grep(pattern, 100_000).unwrap();
            let got = sorted_hits(
                plain
                    .iter()
                    .map(|m| format!("{}:{}", m.path, m.line_number))
                    .collect(),
            );
            assert_eq!(got, expected, "{label} grep {pattern:?}");

            let rich = view
                .grep_with_options(pattern, &GrepOptions::default())
                .unwrap();
            let got = sorted_hits(
                rich.iter()
                    .flat_map(|h| {
                        h.lines
                            .iter()
                            .filter(|l| l.is_match)
                            .map(move |l| format!("{}:{}", h.path, l.line_number))
                    })
                    .collect(),
            );
            assert_eq!(got, expected, "{label} grep_with_options {pattern:?}");
            for h in &rich {
                assert_eq!(
                    h.match_count,
                    h.lines.len(),
                    "{label} {pattern:?} {}",
                    h.path
                );
            }

            // Live-file scanner used for dirty worktree files.
            let compiled = CompiledGrep::new(pattern, &GrepOptions::default()).unwrap();
            let got = sorted_hits(
                LINE_SEMANTICS_CORPUS
                    .iter()
                    .filter_map(|(p, b)| compiled.scan_bytes(p, b, &GrepOptions::default()))
                    .flat_map(|h| {
                        h.lines
                            .into_iter()
                            .map(move |l| format!("{}:{}", h.path, l.line_number))
                    })
                    .collect(),
            );
            assert_eq!(got, expected, "{label} CompiledGrep {pattern:?}");
        }
    }

    #[test]
    fn grep_line_semantics_match_ripgrep_cold_and_indexed() {
        let dir = TempDir::new().unwrap();
        init_git_repo(dir.path());
        git_cmd(dir.path(), &["config", "core.autocrlf", "false"]);
        for (path, bytes) in LINE_SEMANTICS_CORPUS {
            fs::write(dir.path().join(path), bytes).unwrap();
        }
        git_cmd(dir.path(), &["add", "."]);
        git_cmd(dir.path(), &["commit", "-m", "line semantics corpus"]);
        let head = git_cmd(dir.path(), &["rev-parse", "HEAD"]);

        let store = VepoStore::init(dir.path()).unwrap();
        let d0 = store
            .create_delta(
                Some("agent"),
                vec![],
                BaseRef {
                    repo_root: dir.path().display().to_string(),
                    git_oid: head.clone(),
                },
                vec![],
                Provenance::new("agent", "init"),
            )
            .unwrap();
        let view = VirtualView::for_delta(dir.path(), &d0, store.cas());

        let idx_path = trigram_index_path(dir.path(), &head);
        assert!(!idx_path.exists(), "cold pass must run without an index");
        assert_line_semantics(&view, "cold");

        let built = view.ensure_trigram_index().expect("trigram index built");
        assert!(built.exists());
        let view = VirtualView::for_delta(dir.path(), &d0, store.cas());
        assert_line_semantics(&view, "indexed");
    }

    #[test]
    fn grep_context_lines_unaffected_by_line_semantics() {
        // `-C` output still uses the corrected match lines (no phantom trailing line).
        let compiled = CompiledGrep::new("^$", &GrepOptions::default()).unwrap();
        let opts = GrepOptions {
            context_after: 5,
            ..GrepOptions::default()
        };
        assert!(compiled
            .scan_bytes("dense.txt", b"one\ntwo\nthree\n", &opts)
            .is_none());
        let hit = compiled
            .scan_bytes("blank.txt", b"alpha\n\nbeta\n", &opts)
            .unwrap();
        assert_eq!(hit.match_count, 1);
        let lines: Vec<(usize, bool)> = hit
            .lines
            .iter()
            .map(|l| (l.line_number, l.is_match))
            .collect();
        assert_eq!(lines, vec![(2, true), (3, false)]);
    }

    /// Regression for a quadratic scan: patterns whose greedy class used to admit `\n`
    /// (`[^"]*`, `\s*`, `\W*`, `[^;]*`) must stay one linear pass per file. With per-line
    /// restarts these inputs cost about lines * bytes (tens of GB here) and never finish.
    #[test]
    fn grep_scan_is_linear_for_classes_that_used_to_cross_newlines() {
        const LINES: usize = 60_000;
        let mut log = Vec::new();
        for i in 0..LINES {
            log.extend_from_slice(format!("info request {i} served in 3ms\n").as_bytes());
        }
        log.extend_from_slice(b"ERROR at the end\n");
        let mut blanks = vec![b'\n'; LINES];
        blanks.extend_from_slice(b"  x\n");
        let mut semis = Vec::new();
        for i in 0..LINES {
            semis.extend_from_slice(format!("let v{i} = {i}\n").as_bytes());
        }
        semis.extend_from_slice(b"end;\n");

        let cases: [(&str, &[u8], usize); 5] = [
            (r#"[^"]*ERROR"#, &log, LINES + 1),
            (r"\s*x", &blanks, LINES + 1),
            (r"\W*x", &blanks, LINES + 1),
            (r"[^;]*;", &semis, LINES + 1),
            (r#"[^"]*NOWHERE"#, &log, 0),
        ];
        let start = std::time::Instant::now();
        for (pattern, bytes, line) in cases {
            let compiled = CompiledGrep::new(pattern, &GrepOptions::default()).unwrap();
            let got: Vec<usize> = compiled
                .scan_bytes("f", bytes, &GrepOptions::default())
                .map(|h| h.lines.iter().map(|l| l.line_number).collect())
                .unwrap_or_default();
            let want = if line == 0 { vec![] } else { vec![line] };
            assert_eq!(got, want, "{pattern:?}");
        }
        // Linear scans of ~5 MB take well under a second even in a debug build; the old
        // quadratic behaviour needed minutes. The bound is generous for loaded CI machines.
        assert!(
            start.elapsed() < std::time::Duration::from_secs(20),
            "line-oriented scan took {:?}",
            start.elapsed()
        );
    }

    #[test]
    fn newline_pattern_is_an_error_in_every_grep_entry_point() {
        let dir = TempDir::new().unwrap();
        init_git_repo(dir.path());
        fs::write(dir.path().join("a.txt"), "alpha\nbeta\n").unwrap();
        git_cmd(dir.path(), &["add", "."]);
        git_cmd(dir.path(), &["commit", "-m", "seed"]);
        let head = git_cmd(dir.path(), &["rev-parse", "HEAD"]);
        let store = VepoStore::init(dir.path()).unwrap();
        let d0 = store
            .create_delta(
                Some("agent"),
                vec![],
                BaseRef {
                    repo_root: dir.path().display().to_string(),
                    git_oid: head,
                },
                vec![],
                Provenance::new("agent", "init"),
            )
            .unwrap();
        let view = VirtualView::for_delta(dir.path(), &d0, store.cas());

        let check = |r: Result<(), DirectError>, what: &str| {
            let err = r.err().unwrap_or_else(|| panic!("{what} must be rejected"));
            assert!(
                err.to_string().contains("is not allowed in a regex"),
                "{what}: {err}"
            );
        };
        for indexed in [false, true] {
            if indexed {
                view.ensure_trigram_index().expect("trigram index built");
            }
            for (pat, fixed) in [
                ("alpha\\nbeta", false),
                ("alpha\nbeta", false),
                ("alpha\nbeta", true),
            ] {
                let opts = GrepOptions {
                    fixed_strings: fixed,
                    ..GrepOptions::default()
                };
                let label = format!("{pat:?} fixed={fixed} indexed={indexed}");
                if !fixed {
                    check(view.grep(pat, 10).map(|_| ()), &format!("grep {label}"));
                    check(
                        view.grep_in_paths(pat, 10, &["a.txt".to_string()])
                            .map(|_| ()),
                        &format!("grep_in_paths {label}"),
                    );
                }
                check(
                    view.grep_with_options(pat, &opts).map(|_| ()),
                    &format!("grep_with_options {label}"),
                );
                check(
                    view.grep_complete_with_options(pat, &opts).map(|_| ()),
                    &format!("grep_complete_with_options {label}"),
                );
                check(
                    CompiledGrep::new(pat, &opts).map(|_| ()),
                    &format!("CompiledGrep {label}"),
                );
            }
        }
    }

    #[test]
    fn has_tracked_entry_in_git_oid_matches_tracked_files_and_trees() {
        let dir = TempDir::new().unwrap();
        git_cmd(dir.path(), &["init"]);
        git_cmd(dir.path(), &["config", "user.email", "t@e.com"]);
        git_cmd(dir.path(), &["config", "user.name", "t"]);
        fs::create_dir_all(dir.path().join("packages/a/src")).unwrap();
        fs::write(dir.path().join("packages/a/src/index.ts"), "export {};\n").unwrap();
        git_cmd(dir.path(), &["add", "."]);
        git_cmd(dir.path(), &["commit", "-m", "seed"]);
        let head = git_cmd(dir.path(), &["rev-parse", "HEAD"]);

        // Untracked workspace node_modules on disk must report false.
        fs::create_dir_all(dir.path().join("packages/a/node_modules/pkg")).unwrap();
        fs::write(
            dir.path().join("packages/a/node_modules/pkg/index.js"),
            "module.exports = 1;\n",
        )
        .unwrap();

        assert_eq!(
            has_tracked_entry_in_git_oid(dir.path(), &head, "packages/a/src/index.ts"),
            Some(true)
        );
        assert_eq!(
            has_tracked_entry_in_git_oid(dir.path(), &head, "packages/a"),
            Some(true)
        );
        assert_eq!(
            has_tracked_entry_in_git_oid(dir.path(), &head, "packages/a/"),
            Some(true)
        );
        assert_eq!(
            has_tracked_entry_in_git_oid(dir.path(), &head, "packages/a/node_modules"),
            Some(false)
        );
        assert_eq!(
            has_tracked_entry_in_git_oid(dir.path(), &head, "node_modules"),
            Some(false)
        );
        assert_eq!(
            has_tracked_entry_in_git_oid(dir.path(), &head, "packages/a/src/index.ts/nested"),
            Some(false)
        );
        assert_eq!(
            has_tracked_entry_in_git_oid(dir.path(), "not-a-sha", "packages/a"),
            Some(false)
        );
    }
}
