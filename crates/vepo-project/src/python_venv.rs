//! Per-Slot isolation for Python virtual environments (`.venv`, `venv`).
//!
//! Previously, Slots symlinked `slot_dir/.venv -> repo_root/.venv`. That leaked
//! in both directions:
//! - Writes inside a Slot (`pip install`, `uv pip install`, `pytest` bytecode)
//!   mutated the host repository's `.venv` directly.
//! - Absolute paths baked into the host `.venv` (editable `.pth` files,
//!   PEP 660 `__editable__*.py` finders, `*.dist-info/direct_url.json`,
//!   `bin/*` script shebangs, `activate` scripts, `pyvenv.cfg`, and internal
//!   symlinks) pointed back to `repo_root`, causing imports and console scripts
//!   to load host code instead of the Slot's edited code.
//!
//! This module clones `.venv` / `venv` into the Slot using copy-on-write
//! (`clonefile(2)` on macOS APFS, `FICLONE` with `fs::copy` fallback on Linux)
//! via an atomic staging directory while preserving external/broken symlinks as
//! symlinks, and rewrites embedded `repo_root` (or sibling-slot) paths to
//! `slot_dir`.

use std::collections::BTreeMap;
use std::fs;
use std::io;
use std::path::{Path, PathBuf};
use std::sync::atomic::{AtomicU64, Ordering};

/// Virtual environment directory names isolated per Slot.
pub const VENV_DIR_NAMES: &[&str] = &[".venv", "venv"];

/// Compare these inputs before reusing an active Python environment.
pub const MANIFESTS: &[&str] = &[
    "uv.lock",
    "poetry.lock",
    "pyproject.toml",
    "requirements.txt",
];

/// Maximum size of a file in `bin/` that we inspect for shebang / path rewriting.
/// Console scripts and `activate*` scripts are a few kilobytes; compiled binaries
/// are skipped immediately.
const MAX_BIN_SCRIPT_BYTES: u64 = 256 * 1024;

static STAGING_SEQ: AtomicU64 = AtomicU64::new(0);

/// Isolate any host `.venv` / `venv` directories into `slot_dir` via CoW clone
/// and rewrite embedded host paths to `slot_dir`.
///
/// Missing `.venv` / `venv` directories are a fast no-op.
pub fn isolate_slot_venvs(repo_root: &Path, slot_dir: &Path) -> io::Result<()> {
    isolate_slot_venvs_filtered(repo_root, slot_dir, |_| false)
}

/// Same as [`isolate_slot_venvs`], skipping any venv directory name for which
/// `should_skip(venv_name)` returns `true` (e.g. a directory tracked in Git).
pub fn isolate_slot_venvs_filtered(
    repo_root: &Path,
    slot_dir: &Path,
    should_skip: impl Fn(&str) -> bool,
) -> io::Result<()> {
    for venv_name in VENV_DIR_NAMES {
        let src = repo_root.join(venv_name);
        if !src.is_dir() || should_skip(venv_name) {
            continue;
        }
        let dst = slot_dir.join(venv_name);
        isolate_single_venv(repo_root, &src, slot_dir, &dst)?;
    }
    Ok(())
}

/// Fast warm-hit check: upgrade any legacy symlinked `.venv` / `venv` (or
/// newly-created host venv missing from the warm Slot) into an isolated copy.
/// When the Slot already has a real `.venv` / `venv` directory, this is O(1).
pub fn ensure_slot_venvs_isolated(repo_root: &Path, slot_dir: &Path) -> io::Result<()> {
    ensure_slot_venvs_isolated_filtered(repo_root, slot_dir, |_| false)
}

/// Same as [`ensure_slot_venvs_isolated`], calling `should_skip(venv_name)`
/// only on the symlink-upgrade or missing-venv branches so warm hits on real
/// directories remain O(1).
pub fn ensure_slot_venvs_isolated_filtered(
    repo_root: &Path,
    slot_dir: &Path,
    should_skip: impl Fn(&str) -> bool,
) -> io::Result<()> {
    for venv_name in VENV_DIR_NAMES {
        let dst = slot_dir.join(venv_name);
        match fs::symlink_metadata(&dst) {
            Ok(meta) if meta.file_type().is_symlink() => {
                if should_skip(venv_name) {
                    continue;
                }
                let src = repo_root.join(venv_name);
                let _ = fs::remove_file(&dst);
                if src.is_dir() {
                    isolate_single_venv(repo_root, &src, slot_dir, &dst)?;
                }
            }
            Ok(_) => {}
            Err(e) if e.kind() == io::ErrorKind::NotFound => {
                let src = repo_root.join(venv_name);
                if src.is_dir() && !should_skip(venv_name) {
                    isolate_single_venv(repo_root, &src, slot_dir, &dst)?;
                }
            }
            Err(e) => return Err(e),
        }
    }
    Ok(())
}

/// Retarget `.venv` / `venv` inside `slot_dir` after cloning `slot_dir` from a
/// sibling Slot (`prev_slot_root`).
pub fn retarget_or_isolate_slot_venvs(
    repo_root: &Path,
    prev_slot_root: &Path,
    slot_dir: &Path,
) -> io::Result<()> {
    retarget_or_isolate_slot_venvs_filtered(repo_root, prev_slot_root, slot_dir, |_| false)
}

/// Same as [`retarget_or_isolate_slot_venvs`], skipping any venv directory
/// name for which `should_skip(venv_name)` returns `true`.
pub fn retarget_or_isolate_slot_venvs_filtered(
    repo_root: &Path,
    prev_slot_root: &Path,
    slot_dir: &Path,
    should_skip: impl Fn(&str) -> bool,
) -> io::Result<()> {
    for venv_name in VENV_DIR_NAMES {
        let dst = slot_dir.join(venv_name);
        match fs::symlink_metadata(&dst) {
            Ok(meta) if meta.file_type().is_symlink() => {
                if should_skip(venv_name) {
                    continue;
                }
                let src = repo_root.join(venv_name);
                let _ = fs::remove_file(&dst);
                if src.is_dir() {
                    isolate_single_venv(repo_root, &src, slot_dir, &dst)?;
                }
            }
            Ok(meta) if meta.file_type().is_dir() => {
                if should_skip(venv_name) {
                    continue;
                }
                rewrite_venv_paths(&dst, &[prev_slot_root, repo_root], slot_dir)?;
            }
            Err(e) if e.kind() == io::ErrorKind::NotFound => {
                let src = repo_root.join(venv_name);
                if src.is_dir() && !should_skip(venv_name) {
                    isolate_single_venv(repo_root, &src, slot_dir, &dst)?;
                }
            }
            Ok(_) => {}
            Err(e) => return Err(e),
        }
    }
    Ok(())
}

/// Rewrite `VIRTUAL_ENV` and `PATH` entries that point into `repo_root/.venv`
/// (or `repo_root/venv`) so child processes inside the Slot use `slot_dir`'s
/// isolated virtual environment instead of the host checkout's.
pub fn isolate_venv_env(repo_root: &Path, slot_dir: &Path, eff_env: &mut BTreeMap<String, String>) {
    let has_slot_venv = VENV_DIR_NAMES
        .iter()
        .any(|name| slot_dir.join(name).is_dir());
    if !has_slot_venv {
        return;
    }

    let replacements = build_replacements(&[(repo_root, slot_dir)]);
    if replacements.is_empty() {
        return;
    }

    if let Some(venv_val) = eff_env
        .get("VIRTUAL_ENV")
        .cloned()
        .or_else(|| std::env::var("VIRTUAL_ENV").ok())
    {
        if let Some(rewritten) = rewrite_env_path(&venv_val, &replacements) {
            if Path::new(&rewritten).is_dir() {
                eff_env.insert("VIRTUAL_ENV".to_string(), rewritten);
            }
        }
    }

    if let Some(path_val) = eff_env
        .get("PATH")
        .cloned()
        .or_else(|| std::env::var("PATH").ok())
    {
        let mut changed = false;
        let new_entries: Vec<PathBuf> = std::env::split_paths(&path_val)
            .map(|entry| {
                if let Some(s) = entry.to_str() {
                    if let Some(rewritten) = rewrite_env_path(s, &replacements) {
                        let candidate = PathBuf::from(&rewritten);
                        if candidate.is_dir() {
                            changed = true;
                            return candidate;
                        }
                    }
                }
                entry
            })
            .collect();
        if changed {
            if let Ok(joined) = std::env::join_paths(new_entries) {
                if let Some(s) = joined.to_str() {
                    eff_env.insert("PATH".to_string(), s.to_string());
                }
            }
        }
    }
}

fn rewrite_env_path(value: &str, replacements: &[(String, String)]) -> Option<String> {
    for (old, new) in replacements {
        if let Some(rest) = value.strip_prefix(old.as_str()) {
            let is_venv_subpath = VENV_DIR_NAMES.iter().any(|name| {
                let prefix = format!("/{name}");
                rest == prefix || rest.starts_with(&format!("{prefix}/"))
            });
            if is_venv_subpath {
                return Some(format!("{new}{rest}"));
            }
        }
    }
    None
}

fn isolate_single_venv(
    repo_root: &Path,
    src: &Path,
    slot_dir: &Path,
    dst: &Path,
) -> io::Result<()> {
    // If the host's `.venv` itself is a symlink to an external directory, clone
    // the target directory tree into `dst` (without following symlinks *inside*
    // it) and also rewrite embedded `src_real` paths to `dst`.
    let src_is_symlink = fs::symlink_metadata(src)?.file_type().is_symlink();
    let src_real = if src_is_symlink {
        fs::canonicalize(src)?
    } else {
        src.to_path_buf()
    };

    // Stage into a sibling temporary directory so a partial clone/rewrite is
    // never left behind at `dst`.
    let dst_parent = dst.parent().unwrap_or(slot_dir);
    let dst_name = dst
        .file_name()
        .map(|n| n.to_string_lossy().into_owned())
        .unwrap_or_else(|| ".venv".to_string());
    let seq = STAGING_SEQ.fetch_add(1, Ordering::Relaxed);
    let staging = dst_parent.join(format!("{dst_name}.vepo-tmp-{}-{seq}", std::process::id()));
    let _ = remove_path_if_exists(&staging);

    let res = (|| -> io::Result<()> {
        clone_venv_tree(&src_real, &staging)?;

        let mut pair_refs: Vec<(&Path, &Path)> = vec![(repo_root, slot_dir)];
        if src_is_symlink && src_real != src {
            pair_refs.push((src_real.as_path(), dst));
        }
        let replacements = build_replacements(&pair_refs);
        if !replacements.is_empty() {
            rewrite_venv_paths_with_replacements(&staging, &replacements)?;
        }

        remove_path_if_exists(dst)?;
        fs::rename(&staging, dst)?;
        Ok(())
    })();

    if res.is_err() {
        let _ = remove_path_if_exists(&staging);
    }
    res
}

fn remove_path_if_exists(path: &Path) -> io::Result<()> {
    match fs::symlink_metadata(path) {
        Ok(meta) => {
            if meta.file_type().is_dir() {
                fs::remove_dir_all(path)
            } else {
                fs::remove_file(path)
            }
        }
        Err(e) if e.kind() == io::ErrorKind::NotFound => Ok(()),
        Err(e) => Err(e),
    }
}

/// Clone a venv directory tree from `src` to `dst` with private file identities.
/// Never follows symlinks inside `src` (broken or external symlinks are preserved
/// as symlinks).
fn clone_venv_tree(src: &Path, dst: &Path) -> io::Result<()> {
    #[cfg(target_os = "macos")]
    {
        if macos_clonefile(src, dst).is_ok() {
            return Ok(());
        }
        // Clean up any partial destination before falling back.
        let _ = remove_path_if_exists(dst);
    }

    clone_dir_tree_recursive(src, dst)
}

#[cfg(target_os = "macos")]
fn macos_clonefile(src: &Path, dst: &Path) -> io::Result<()> {
    use std::ffi::CString;
    use std::os::unix::ffi::OsStrExt;

    extern "C" {
        fn clonefile(src: *const libc::c_char, dst: *const libc::c_char, flags: u32)
            -> libc::c_int;
    }

    let c_src = CString::new(src.as_os_str().as_bytes())
        .map_err(|e| io::Error::new(io::ErrorKind::InvalidInput, e))?;
    let c_dst = CString::new(dst.as_os_str().as_bytes())
        .map_err(|e| io::Error::new(io::ErrorKind::InvalidInput, e))?;
    let rc = unsafe { clonefile(c_src.as_ptr(), c_dst.as_ptr(), 0) };
    if rc == 0 {
        Ok(())
    } else {
        Err(io::Error::last_os_error())
    }
}

fn clone_dir_tree_recursive(src: &Path, dst: &Path) -> io::Result<()> {
    let src_meta = fs::symlink_metadata(src)?;
    fs::create_dir_all(dst)?;

    for entry in fs::read_dir(src)? {
        let entry = entry?;
        let ft = entry.file_type()?;
        let src_child = entry.path();
        let dst_child = dst.join(entry.file_name());

        if ft.is_symlink() {
            #[cfg(unix)]
            {
                let target = fs::read_link(&src_child)?;
                std::os::unix::fs::symlink(target, &dst_child)?;
            }
        } else if ft.is_dir() {
            clone_dir_tree_recursive(&src_child, &dst_child)?;
        } else if ft.is_file() {
            cow_copy_file(&src_child, &dst_child)?;
        }
        // Special files (FIFOs, sockets, device nodes) are skipped safely.
    }

    let _ = fs::set_permissions(dst, src_meta.permissions());
    Ok(())
}

fn cow_copy_file(src: &Path, dst: &Path) -> io::Result<()> {
    #[cfg(target_os = "macos")]
    {
        if macos_clonefile(src, dst).is_ok() {
            return Ok(());
        }
    }

    #[cfg(target_os = "linux")]
    {
        use std::os::unix::io::AsRawFd;
        const FICLONE: libc::c_ulong = 0x4004_9409;

        let meta = fs::symlink_metadata(src)?;
        let src_f = fs::File::open(src)?;
        let dst_f = fs::OpenOptions::new()
            .write(true)
            .create(true)
            .truncate(true)
            .open(dst)?;
        let rc = unsafe { libc::ioctl(dst_f.as_raw_fd(), FICLONE as _, src_f.as_raw_fd()) };
        if rc == 0 {
            let _ = fs::set_permissions(dst, meta.permissions());
            return Ok(());
        }
        drop(dst_f);
        let _ = fs::remove_file(dst);
    }

    let meta = fs::symlink_metadata(src)?;
    fs::copy(src, dst)?;
    let _ = fs::set_permissions(dst, meta.permissions());
    Ok(())
}

/// Reports a failed Slot venv isolation on stderr, for Slot setup paths that carry on without
/// an isolated venv (a Slot is still usable for everything but Python). Without this the failure
/// is invisible and Python run in the Slot can import the host checkout's sources.
pub fn warn_if_not_isolated(slot_dir: &Path, res: io::Result<()>) {
    if let Err(e) = res {
        eprintln!("{}", not_isolated_warning(slot_dir, &e));
    }
}

fn not_isolated_warning(slot_dir: &Path, err: &io::Error) -> String {
    format!(
        "[vepo] warning: could not isolate the Python virtual environment of Slot {}: {err}. \
         Python run in this Slot may import the host checkout's sources. Recreate the virtual \
         environment inside the Slot before trusting Python results.",
        slot_dir.display()
    )
}

/// Rewrite embedded `old_roots` references inside `venv_dir` to `new_root`.
///
/// Returns an error naming each file that could not be rewritten.
pub fn rewrite_venv_paths(venv_dir: &Path, old_roots: &[&Path], new_root: &Path) -> io::Result<()> {
    let pairs: Vec<(&Path, &Path)> = old_roots.iter().map(|old| (*old, new_root)).collect();
    let replacements = build_replacements(&pairs);
    if replacements.is_empty() {
        return Ok(());
    }
    rewrite_venv_paths_with_replacements(venv_dir, &replacements)
}

/// Paths under a venv that could not be rewritten, with the reason for each.
#[derive(Default)]
struct RewriteFailures(Vec<String>);

impl RewriteFailures {
    /// Records a failed step on `path` and carries on, so that one bad file does not leave the
    /// rest of the venv pointing at the old root as well.
    fn check<T>(&mut self, path: &Path, res: io::Result<T>) -> Option<T> {
        match res {
            Ok(v) => Some(v),
            Err(e) => {
                self.0.push(format!("{}: {e}", path.display()));
                None
            }
        }
    }

    fn into_result(self, venv_dir: &Path) -> io::Result<()> {
        const SHOWN: usize = 5;
        if self.0.is_empty() {
            return Ok(());
        }
        let more = match self.0.len().saturating_sub(SHOWN) {
            0 => String::new(),
            n => format!("; and {n} more"),
        };
        let shown = self.0[..self.0.len().min(SHOWN)].join("; ");
        Err(io::Error::other(format!(
            "could not rewrite {} path(s) in virtual environment {} (it may still import \
                 sources from the checkout it was copied from): {shown}{more}",
            self.0.len(),
            venv_dir.display()
        )))
    }
}

/// Rewrites every path-bearing file of `venv_dir`. A file that cannot be read or replaced is an
/// error: an editable install or `pyvenv.cfg` left as it was keeps resolving to the old root, so
/// code run in the Slot would silently import the host checkout's sources. Every file is still
/// attempted, and the error names the ones that failed.
fn rewrite_venv_paths_with_replacements(
    venv_dir: &Path,
    replacements: &[(String, String)],
) -> io::Result<()> {
    let mut failed = RewriteFailures::default();

    // 1. `pyvenv.cfg`
    let pyvenv_cfg = venv_dir.join("pyvenv.cfg");
    if is_real_file(&pyvenv_cfg) {
        failed.check(&pyvenv_cfg, rewrite_text_file(&pyvenv_cfg, replacements));
    }

    // 2. `bin/` (and `Scripts/` if present): console script shebangs, `activate*` scripts,
    //    and internal symlinks.
    for bin_name in ["bin", "Scripts"] {
        let bin_dir = venv_dir.join(bin_name);
        if !is_real_dir(&bin_dir) {
            continue;
        }
        let Some(rd) = failed.check(&bin_dir, fs::read_dir(&bin_dir)) else {
            continue;
        };
        for entry in rd {
            let Some(entry) = failed.check(&bin_dir, entry) else {
                continue;
            };
            let path = entry.path();
            let Some(ft) = failed.check(&path, entry.file_type()) else {
                continue;
            };
            if ft.is_symlink() {
                failed.check(&path, rewrite_internal_symlink(&path, replacements));
            } else if ft.is_file() {
                if let Some(meta) = failed.check(&path, entry.metadata()) {
                    if meta.len() <= MAX_BIN_SCRIPT_BYTES {
                        failed.check(&path, rewrite_text_file(&path, replacements));
                    }
                }
            }
        }
    }

    // 3. `lib/python*/site-packages` (and `lib64/python*/site-packages` if `lib64` is a real dir).
    for lib_name in ["lib", "lib64"] {
        let lib_dir = venv_dir.join(lib_name);
        if !is_real_dir(&lib_dir) {
            continue;
        }
        let Some(rd) = failed.check(&lib_dir, fs::read_dir(&lib_dir)) else {
            continue;
        };
        for py_entry in rd {
            let Some(py_entry) = failed.check(&lib_dir, py_entry) else {
                continue;
            };
            let Some(ft) = failed.check(&py_entry.path(), py_entry.file_type()) else {
                continue;
            };
            if !ft.is_dir() {
                continue;
            }
            let py_name = py_entry.file_name();
            let py_name_str = py_name.to_string_lossy();
            if !py_name_str.starts_with("python") && !py_name_str.starts_with("pypy") {
                continue;
            }
            let site_packages = py_entry.path().join("site-packages");
            if is_real_dir(&site_packages) {
                rewrite_site_packages(&site_packages, replacements, &mut failed);
            }
        }
    }

    failed.into_result(venv_dir)
}

fn rewrite_site_packages(
    site_packages: &Path,
    replacements: &[(String, String)],
    failed: &mut RewriteFailures,
) {
    let Some(rd) = failed.check(site_packages, fs::read_dir(site_packages)) else {
        return;
    };
    for entry in rd {
        let Some(entry) = failed.check(site_packages, entry) else {
            continue;
        };
        let path = entry.path();
        let Some(ft) = failed.check(&path, entry.file_type()) else {
            continue;
        };
        let name = entry.file_name();
        let name_str = name.to_string_lossy();

        if ft.is_symlink() {
            failed.check(&path, rewrite_internal_symlink(&path, replacements));
        } else if ft.is_file() {
            let is_editable_file = name_str.ends_with(".pth")
                || name_str.ends_with(".egg-link")
                || (name_str.starts_with("__editable__") && name_str.ends_with(".py"));
            if is_editable_file {
                failed.check(&path, rewrite_text_file(&path, replacements));
            }
        } else if ft.is_dir()
            && (name_str.ends_with(".dist-info") || name_str.ends_with(".egg-info"))
        {
            let direct_url = path.join("direct_url.json");
            if is_real_file(&direct_url) {
                failed.check(
                    &direct_url,
                    rewrite_direct_url_json(&direct_url, replacements),
                );
            }
        }
    }
}

fn is_real_dir(path: &Path) -> bool {
    fs::symlink_metadata(path)
        .map(|m| m.file_type().is_dir())
        .unwrap_or(false)
}

fn is_real_file(path: &Path) -> bool {
    fs::symlink_metadata(path)
        .map(|m| m.file_type().is_file())
        .unwrap_or(false)
}

fn canonicalize_or_normalize(path: &Path) -> PathBuf {
    if let Ok(canon) = fs::canonicalize(path) {
        return canon;
    }
    if let (Some(parent), Some(name)) = (path.parent(), path.file_name()) {
        if let Ok(canon_parent) = fs::canonicalize(parent) {
            return canon_parent.join(name);
        }
    }
    path.to_path_buf()
}

fn build_replacements(root_pairs: &[(&Path, &Path)]) -> Vec<(String, String)> {
    let mut pairs: Vec<(String, String)> = Vec::new();
    for (old_root, new_root) in root_pairs {
        let new_canon = canonicalize_or_normalize(new_root);
        let new_str = strip_trailing_slash(&new_canon.to_string_lossy());
        if new_str.is_empty() {
            continue;
        }
        let mut candidates = vec![strip_trailing_slash(&old_root.to_string_lossy())];
        if let Ok(canon) = fs::canonicalize(old_root) {
            candidates.push(strip_trailing_slash(&canon.to_string_lossy()));
        }
        for old_str in candidates {
            if !old_str.is_empty()
                && old_str != new_str
                && !pairs.iter().any(|(o, _)| o == &old_str)
            {
                pairs.push((old_str, new_str.clone()));
            }
        }
    }

    // Longest prefix first so `/private/var/...` (or a nested sibling slot) is
    // matched before `/var/...` (or a parent repo root).
    pairs.sort_by_key(|a| std::cmp::Reverse(a.0.len()));
    pairs
}

fn strip_trailing_slash(s: &str) -> String {
    if s.len() > 1 {
        s.trim_end_matches('/').to_string()
    } else {
        s.to_string()
    }
}

/// Replace `old` root prefixes with `new` root prefixes in a single left-to-right
/// scan at path boundaries.
///
/// Testing `replacements` (sorted longest-first) at each position and advancing
/// `cursor = end` on match guarantees substituted spans are never re-scanned
/// (preventing double-replacement when `slot_dir` is nested inside `repo_root`),
/// and advancing non-matching positions by `char::len_utf8` preserves valid UTF-8.
fn replace_root_prefixes(text: &str, replacements: &[(String, String)]) -> Option<String> {
    if replacements.is_empty() || text.is_empty() {
        return None;
    }

    let bytes = text.as_bytes();
    let mut out = String::with_capacity(text.len());
    let mut cursor = 0;
    let mut changed = false;

    while cursor < bytes.len() {
        let prev_ok = cursor == 0 || !is_path_word_char(bytes[cursor - 1]);
        if prev_ok {
            let tail = &text[cursor..];
            let mut matched = false;
            for (old, new) in replacements {
                // If `new` is nested under `old` and `tail` already starts with
                // `new` at a path boundary, keep `new` intact rather than
                // re-expanding `old` inside it.
                if new.starts_with(old.as_str()) && tail.starts_with(new.as_str()) {
                    let end_new = cursor + new.len();
                    if end_new == bytes.len() || is_path_end_boundary(bytes[end_new]) {
                        out.push_str(new);
                        cursor = end_new;
                        matched = true;
                        break;
                    }
                }
                if tail.starts_with(old.as_str()) {
                    let end = cursor + old.len();
                    if end == bytes.len() || is_path_end_boundary(bytes[end]) {
                        out.push_str(new);
                        cursor = end;
                        changed = true;
                        matched = true;
                        break;
                    }
                }
            }
            if matched {
                continue;
            }
        }

        let ch = text[cursor..].chars().next().expect("cursor < len");
        let len = ch.len_utf8();
        out.push_str(&text[cursor..cursor + len]);
        cursor += len;
    }

    changed.then_some(out)
}

fn is_path_word_char(b: u8) -> bool {
    b.is_ascii_alphanumeric() || b == b'_' || b == b'-'
}

fn is_path_end_boundary(b: u8) -> bool {
    matches!(
        b,
        b'/' | b'\n'
            | b'\r'
            | b'\t'
            | b' '
            | b'\''
            | b'"'
            | b':'
            | b';'
            | b','
            | b')'
            | b']'
            | b'}'
    )
}

fn rewrite_text_file(path: &Path, replacements: &[(String, String)]) -> io::Result<()> {
    let meta = fs::symlink_metadata(path)?;
    if !meta.file_type().is_file() {
        return Ok(());
    }
    let bytes = fs::read(path)?;
    // Skip binary files.
    if bytes.contains(&0) {
        return Ok(());
    }
    let Ok(text) = std::str::from_utf8(&bytes) else {
        return Ok(());
    };
    let Some(updated) = replace_root_prefixes(text, replacements) else {
        return Ok(());
    };

    let perms = meta.permissions();
    // Unlink before writing so we never mutate a shared/hardlinked inode or
    // fail on a read-only file.
    fs::remove_file(path)?;
    fs::write(path, updated.as_bytes())?;
    let _ = fs::set_permissions(path, perms);
    Ok(())
}

/// Parse `direct_url.json` with `serde_json` to safely rewrite `file://` URLs
/// (including percent-encoded spaces or special characters) while guaranteeing
/// valid JSON output.
fn rewrite_direct_url_json(path: &Path, replacements: &[(String, String)]) -> io::Result<()> {
    let meta = fs::symlink_metadata(path)?;
    if !meta.file_type().is_file() {
        return Ok(());
    }
    let raw = fs::read_to_string(path)?;
    let Ok(mut val) = serde_json::from_str::<serde_json::Value>(&raw) else {
        return Ok(());
    };
    let Some(url_str) = val.get("url").and_then(|u| u.as_str()) else {
        return Ok(());
    };
    let Some(path_part) = url_str.strip_prefix("file://") else {
        return Ok(());
    };
    let decoded = percent_decode_path(path_part);
    let Some(rewritten_path) = replace_root_prefixes(&decoded, replacements) else {
        return Ok(());
    };
    let new_url = format!("file://{}", percent_encode_path(&rewritten_path));
    if new_url == url_str {
        return Ok(());
    }
    val["url"] = serde_json::Value::String(new_url);

    let mut serialized = if raw.trim_end().contains('\n') {
        serde_json::to_string_pretty(&val)
            .map_err(|e| io::Error::new(io::ErrorKind::InvalidData, e))?
    } else {
        serde_json::to_string(&val).map_err(|e| io::Error::new(io::ErrorKind::InvalidData, e))?
    };
    if raw.ends_with('\n') {
        serialized.push('\n');
    }

    let perms = meta.permissions();
    fs::remove_file(path)?;
    fs::write(path, serialized.as_bytes())?;
    let _ = fs::set_permissions(path, perms);
    Ok(())
}

fn percent_decode_path(s: &str) -> String {
    let bytes = s.as_bytes();
    let mut out = Vec::with_capacity(bytes.len());
    let mut i = 0;
    while i < bytes.len() {
        if bytes[i] == b'%' && i + 2 < bytes.len() {
            if let (Some(hi), Some(lo)) = (hex_val(bytes[i + 1]), hex_val(bytes[i + 2])) {
                out.push((hi << 4) | lo);
                i += 3;
                continue;
            }
        }
        out.push(bytes[i]);
        i += 1;
    }
    String::from_utf8(out).unwrap_or_else(|_| s.to_string())
}

fn percent_encode_path(s: &str) -> String {
    let mut out = String::with_capacity(s.len());
    for &b in s.as_bytes() {
        let unreserved_or_slash = b.is_ascii_alphanumeric()
            || matches!(b, b'/' | b'-' | b'.' | b'_' | b'~' | b':' | b'@');
        if unreserved_or_slash {
            out.push(b as char);
        } else {
            out.push_str(&format!("%{b:02X}"));
        }
    }
    out
}

fn hex_val(b: u8) -> Option<u8> {
    match b {
        b'0'..=b'9' => Some(b - b'0'),
        b'a'..=b'f' => Some(b - b'a' + 10),
        b'A'..=b'F' => Some(b - b'A' + 10),
        _ => None,
    }
}

#[cfg(unix)]
fn rewrite_internal_symlink(path: &Path, replacements: &[(String, String)]) -> io::Result<()> {
    let target = fs::read_link(path)?;
    let Some(target_str) = target.to_str() else {
        return Ok(());
    };
    let Some(updated) = replace_root_prefixes(target_str, replacements) else {
        return Ok(());
    };
    if updated == target_str {
        return Ok(());
    }
    fs::remove_file(path)?;
    std::os::unix::fs::symlink(&updated, path)?;
    Ok(())
}

#[cfg(not(unix))]
fn rewrite_internal_symlink(_path: &Path, _replacements: &[(String, String)]) -> io::Result<()> {
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    use tempfile::TempDir;

    #[test]
    fn replace_root_prefixes_respects_path_boundaries() {
        let replacements = vec![("/tmp/repo".to_string(), "/tmp/slot-0".to_string())];

        assert_eq!(
            replace_root_prefixes("/tmp/repo/src\n", &replacements).as_deref(),
            Some("/tmp/slot-0/src\n")
        );
        assert_eq!(
            replace_root_prefixes("file:///tmp/repo", &replacements).as_deref(),
            Some("file:///tmp/slot-0")
        );
        assert_eq!(
            replace_root_prefixes("#!/tmp/repo/.venv/bin/python\n", &replacements).as_deref(),
            Some("#!/tmp/slot-0/.venv/bin/python\n")
        );
        assert_eq!(
            replace_root_prefixes("/tmp/repo-other/src\n", &replacements),
            None
        );
    }

    #[test]
    fn replace_root_prefixes_nested_slot_inside_repo_no_double_replace() {
        let replacements = vec![
            (
                "/private/tmp/repo".to_string(),
                "/private/tmp/repo/.vepo/slot-0".to_string(),
            ),
            (
                "/tmp/repo".to_string(),
                "/private/tmp/repo/.vepo/slot-0".to_string(),
            ),
        ];

        // Single-pass scan must not re-scan the substituted span.
        let once = replace_root_prefixes("/tmp/repo/packages\n", &replacements).unwrap();
        assert_eq!(once, "/private/tmp/repo/.vepo/slot-0/packages\n");

        // Running a second time on already-rewritten text is a no-op.
        assert_eq!(replace_root_prefixes(&once, &replacements), None);

        // Multi-byte UTF-8 characters before/after a path are preserved cleanly.
        let utf8 = replace_root_prefixes("# café /tmp/repo/pkg — end\n", &replacements).unwrap();
        assert_eq!(utf8, "# café /private/tmp/repo/.vepo/slot-0/pkg — end\n");
    }

    #[test]
    fn rewrite_direct_url_json_handles_percent_encoded_spaces() {
        let tmp = TempDir::new().unwrap();
        let root = tmp.path().canonicalize().unwrap();
        let repo = root.join("my repo");
        let slot = root.join("my slot");
        fs::create_dir_all(&repo).unwrap();
        fs::create_dir_all(&slot).unwrap();

        let direct_url = slot.join("direct_url.json");
        let encoded_repo = percent_encode_path(&repo.to_string_lossy());
        fs::write(
            &direct_url,
            format!("{{\"dir_info\":{{\"editable\":true}},\"url\":\"file://{encoded_repo}\"}}\n"),
        )
        .unwrap();

        let replacements = build_replacements(&[(&repo, &slot)]);
        rewrite_direct_url_json(&direct_url, &replacements).unwrap();

        let updated: serde_json::Value =
            serde_json::from_str(&fs::read_to_string(&direct_url).unwrap()).unwrap();
        let expected_url = format!("file://{}", percent_encode_path(&slot.to_string_lossy()));
        assert_eq!(updated["url"].as_str(), Some(expected_url.as_str()));
        assert_eq!(updated["dir_info"]["editable"], serde_json::json!(true));
    }

    /// An editable install's `.pth` that cannot be rewritten still names the old root, so the
    /// venv keeps importing sources from there. That must be reported, not swallowed.
    #[cfg(unix)]
    #[test]
    fn rewrite_venv_paths_reports_files_it_could_not_rewrite() {
        use std::os::unix::fs::PermissionsExt;
        if unsafe { libc::geteuid() } == 0 {
            eprintln!("skipping: root can read files of any mode");
            return;
        }
        let tmp = TempDir::new().unwrap();
        let root = tmp.path().canonicalize().unwrap();
        let (repo, slot) = (root.join("repo"), root.join("slot"));
        let venv = slot.join(".venv");
        let site = venv.join("lib/python3.12/site-packages");
        fs::create_dir_all(&site).unwrap();
        fs::create_dir_all(&repo).unwrap();
        let old_line = format!("{}/src\n", repo.display());
        fs::write(site.join("a_good.pth"), &old_line).unwrap();
        fs::write(site.join("b_unreadable.pth"), &old_line).unwrap();
        fs::write(site.join("c_good.pth"), &old_line).unwrap();
        fs::set_permissions(
            site.join("b_unreadable.pth"),
            fs::Permissions::from_mode(0o000),
        )
        .unwrap();

        let err = rewrite_venv_paths(&venv, &[&repo], &slot).unwrap_err();
        let msg = err.to_string();
        assert!(msg.contains("b_unreadable.pth"), "{msg}");
        assert!(msg.contains("1 path(s)"), "{msg}");
        // Files around the failing one are still rewritten.
        let new_line = format!("{}/src\n", slot.display());
        for good in ["a_good.pth", "c_good.pth"] {
            assert_eq!(fs::read_to_string(site.join(good)).unwrap(), new_line);
        }
        let warning = not_isolated_warning(&slot, &err);
        assert!(warning.contains("b_unreadable.pth"), "{warning}");
        assert!(warning.contains("host checkout's sources"), "{warning}");

        // With the file readable again the same call succeeds and leaves no old root behind.
        fs::set_permissions(
            site.join("b_unreadable.pth"),
            fs::Permissions::from_mode(0o644),
        )
        .unwrap();
        rewrite_venv_paths(&venv, &[&repo], &slot).unwrap();
        assert_eq!(
            fs::read_to_string(site.join("b_unreadable.pth")).unwrap(),
            new_line
        );
    }

    #[test]
    fn isolate_handles_missing_venv_broken_symlinks_and_external_venv_symlink() {
        let tmp = TempDir::new().unwrap();
        let root = tmp.path().canonicalize().unwrap();
        let repo = root.join("repo");
        let slot = root.join("slot");
        let ext_venv = root.join("external-venv");
        fs::create_dir_all(&repo).unwrap();
        fs::create_dir_all(&slot).unwrap();

        // Missing `.venv` is a no-op.
        isolate_slot_venvs(&repo, &slot).unwrap();
        assert!(!slot.join(".venv").exists());

        // Host `.venv` is a symlink to an external directory with a script pointing
        // to `ext_venv/bin/python` and a broken symlink.
        fs::create_dir_all(ext_venv.join("bin")).unwrap();
        fs::write(
            ext_venv.join("bin/tool"),
            format!("#!{}/bin/python\nprint('ok')\n", ext_venv.display()),
        )
        .unwrap();
        #[cfg(unix)]
        {
            std::os::unix::fs::symlink("/nonexistent/python3.99", ext_venv.join("bin/broken-py"))
                .unwrap();
            std::os::unix::fs::symlink(&ext_venv, repo.join(".venv")).unwrap();
        }

        isolate_slot_venvs(&repo, &slot).unwrap();

        let slot_broken = slot.join(".venv/bin/broken-py");
        assert!(fs::symlink_metadata(&slot_broken)
            .unwrap()
            .file_type()
            .is_symlink());
        assert_eq!(
            fs::read_link(&slot_broken).unwrap(),
            PathBuf::from("/nonexistent/python3.99")
        );

        let tool_content = fs::read_to_string(slot.join(".venv/bin/tool")).unwrap();
        assert!(
            tool_content.starts_with(&format!("#!{}/.venv/bin/python\n", slot.display())),
            "external symlink target path should be rewritten to slot/.venv: {tool_content}"
        );
    }
}
