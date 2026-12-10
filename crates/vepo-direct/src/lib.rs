use ignore::WalkBuilder;
use rayon::prelude::*;
use regex::Regex;
use serde::{Deserialize, Serialize};
use std::collections::{BTreeMap, BTreeSet};
use std::fs;
use std::path::{Path, PathBuf};
use thiserror::Error;
use vepo_core::{CasStore, Delta, DeltaOp, OpKind, Provenance, StoreError, VepoStore};
use vepo_lift::ts_lift::{extract_file, LangKind};
use vepo_lift::{lift_file, project_file, LiftError};

#[derive(Debug, Error)]
pub enum DirectError {
    #[error("I/O error: {0}")]
    Io(#[from] std::io::Error),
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

/// Zero-checkout virtual view over `Base ⊕ Δ`.
/// Reads, greps, globs, and symbol-queries run directly in memory without creating a working tree.
pub struct VirtualView<'a> {
    repo_root: PathBuf,
    ops_by_path: BTreeMap<String, Vec<DeltaOp>>,
    cas: &'a CasStore,
}

impl<'a> VirtualView<'a> {
    pub fn new(repo_root: impl AsRef<Path>, ops: &[DeltaOp], cas: &'a CasStore) -> Self {
        let mut ops_by_path: BTreeMap<String, Vec<DeltaOp>> = BTreeMap::new();
        for op in ops {
            ops_by_path
                .entry(op.path.clone())
                .or_default()
                .push(op.clone());
        }
        Self {
            repo_root: repo_root.as_ref().to_path_buf(),
            ops_by_path,
            cas,
        }
    }

    pub fn repo_root(&self) -> &Path {
        &self.repo_root
    }

    pub fn touched_paths(&self) -> Vec<String> {
        self.ops_by_path.keys().cloned().collect()
    }

    /// Read a file as seen in `Base ⊕ Δ`. Returns `Ok(None)` if absent or deleted.
    pub fn read_file(&self, rel_path: &str) -> Result<Option<(Vec<u8>, bool)>, DirectError> {
        let full = self.repo_root.join(rel_path);
        let base_bytes = if full.is_file() {
            Some(fs::read(&full)?)
        } else {
            None
        };

        if let Some(ops) = self.ops_by_path.get(rel_path) {
            return Ok(project_file(rel_path, base_bytes.as_deref(), ops, self.cas)?);
        }

        match base_bytes {
            Some(b) => Ok(Some((b, is_executable(&full)))),
            None => Ok(None),
        }
    }

    /// List all files in `Base ⊕ Δ` (respecting `.gitignore`, overlaying creates/deletes from `Δ`).
    pub fn list_files(&self) -> Result<Vec<String>, DirectError> {
        let mut files = BTreeSet::new();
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

    /// Parallel zero-checkout regex grep over `Base ⊕ Δ`.
    pub fn grep(&self, pattern: &str, max_matches: usize) -> Result<Vec<GrepMatch>, DirectError> {
        let re = Regex::new(pattern)?;
        let files = self.list_files()?;

        let mut matches: Vec<GrepMatch> = files
            .par_iter()
            .filter_map(|rel| {
                let from_delta = self.ops_by_path.contains_key(rel);
                let (bytes, _) = self.read_file(rel).ok()??;
                let text = std::str::from_utf8(&bytes).ok()?;
                let mut local = Vec::new();
                for (idx, line) in text.lines().enumerate() {
                    if re.is_match(line) {
                        local.push(GrepMatch {
                            path: rel.clone(),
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
            })
            .flatten()
            .collect();

        matches.sort_by(|a, b| a.path.cmp(&b.path).then_with(|| a.line_number.cmp(&b.line_number)));
        matches.truncate(max_matches);
        Ok(matches)
    }

    /// Extract top-level symbols for a virtual file using Tree-sitter.
    pub fn symbols(&self, rel_path: &str) -> Result<Vec<SymbolInfo>, DirectError> {
        let Some(lang) = LangKind::from_path(rel_path) else {
            return Ok(Vec::new());
        };
        let Some((bytes, _)) = self.read_file(rel_path)? else {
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

    /// Apply a zero-checkout direct file edit onto a Delta, automatically lifting into Tier-1 semantic ops!
    pub fn edit_file(
        store: &VepoStore,
        repo_root: &Path,
        parent: &Delta,
        ref_to_update: Option<&str>,
        rel_path: &str,
        new_content: Option<&[u8]>,
        executable: bool,
        author: &str,
        message: &str,
    ) -> Result<Delta, DirectError> {
        let full = repo_root.join(rel_path);
        let base_bytes = if full.is_file() {
            Some(fs::read(&full)?)
        } else {
            None
        };

        let lifted = lift_file(rel_path, base_bytes.as_deref(), new_content, executable, store.cas())?;

        // Replace prior ops for `rel_path` in parent with the newly lifted ops against Base
        let mut next_ops: Vec<DeltaOp> = parent
            .ops
            .iter()
            .filter(|op| op.path != rel_path)
            .cloned()
            .collect();
        next_ops.extend(lifted);

        let delta = store.create_delta(
            ref_to_update,
            vec![parent.id.clone()],
            parent.base.clone(),
            next_ops,
            Provenance::new(author, message),
        )?;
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
            false,
            "agent-1",
            "add multiply",
        )
        .unwrap();

        // Host file on disk MUST still be untouched!
        let host_txt = fs::read_to_string(src.join("math.ts")).unwrap();
        assert!(!host_txt.contains("multiply"));

        // Direct virtual view sees `multiply` in read, grep, and symbols!
        let view = VirtualView::new(dir.path(), &d1.ops, store.cas());
        let matches = view.grep("multiply", 10).unwrap();
        assert_eq!(matches.len(), 1);
        assert!(matches[0].from_delta);

        let syms = view.symbols("src/math.ts").unwrap();
        let names: Vec<&str> = syms.iter().map(|s| s.symbol.as_str()).collect();
        assert!(names.contains(&"add") && names.contains(&"multiply"));
    }
}
