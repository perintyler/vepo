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
    match tree.lookup_entry_by_path(rel_path).ok()? {
        Some(entry) => {
            let mode = entry.mode();
            if mode.is_blob() {
                let executable = mode.is_executable();
                let blob = entry.object().ok()?;
                Some(Some((blob.data.to_vec(), executable)))
            } else {
                Some(None)
            }
        }
        None => Some(None),
    }
}

fn collect_gix_tree_blobs(
    repo: &gix::Repository,
    tree_id: gix::ObjectId,
    prefix: &str,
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
            collect_gix_tree_blobs(repo, entry.oid().to_owned(), &path, out)?;
        } else if mode.is_blob() {
            out.insert(path, Some(entry.oid().to_owned()));
        }
    }
    Some(())
}

pub fn read_file_from_git_oid(
    repo_root: &Path,
    base_oid: &str,
    rel_path: &str,
) -> Result<Option<(Vec<u8>, bool)>, DirectError> {
    if let Ok(repo) = gix::open(repo_root) {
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

        let main_repo = if can_use_git_base(&self.repo_root, self.base_oid.as_deref()) {
            gix::open(&self.repo_root).ok()
        } else {
            None
        };

        let mut tree_entries: BTreeMap<String, Option<gix::ObjectId>> = BTreeMap::new();
        let mut used_gix_tree = false;
        if let (Some(repo), Some(base_oid_str)) = (&main_repo, self.base_oid.as_deref()) {
            if let Ok(oid) = gix::ObjectId::from_hex(base_oid_str.as_bytes()) {
                if let Ok(obj) = repo.find_object(oid) {
                    if let Ok(commit) = obj.try_into_commit() {
                        if let Ok(tree_id) = commit.tree_id() {
                            if collect_gix_tree_blobs(repo, tree_id.detach(), "", &mut tree_entries)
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
            for (path, ops) in &self.ops_by_path {
                if ops.iter().any(|o| matches!(o.op, OpKind::DeleteFile)) {
                    tree_entries.remove(path);
                } else {
                    tree_entries.entry(path.clone()).or_insert(None);
                }
            }
        } else {
            for p in self.list_files()? {
                tree_entries.insert(p, None);
            }
        }

        let norm_filters: Vec<String> = path_filters
            .iter()
            .map(|f| f.trim_start_matches("./").trim_end_matches('/').to_string())
            .filter(|f| !f.is_empty())
            .collect();
        let entries: Vec<(String, Option<gix::ObjectId>)> = tree_entries
            .into_iter()
            .filter(|(p, _)| {
                if norm_filters.is_empty() {
                    return true;
                }
                norm_filters.iter().any(|f| {
                    p == f
                        || (p.starts_with(f.as_str()) && p.as_bytes().get(f.len()) == Some(&b'/'))
                })
            })
            .collect();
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
        store.put_delta(&delta)?;
        if let Some(r) = ref_to_update {
            // Use compare-and-swap so concurrent writers on the same ref never silently clobber!
            store.cas_ref(r, &parent.id, &delta.id)?;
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

        let mut next_ops: Vec<DeltaOp> = parent
            .ops
            .iter()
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

        next_ops.push(DeltaOp {
            path: from.clone(),
            tier: vepo_core::OpTier::Blob,
            key: "file:*".to_string(),
            op: OpKind::DeleteFile,
        });
        next_ops.push(DeltaOp {
            path: to,
            tier: vepo_core::OpTier::Structural,
            key: format!("file:rename:{from}"),
            op: OpKind::RenameFile { from },
        });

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
}
