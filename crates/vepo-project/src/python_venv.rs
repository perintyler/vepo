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
//! while preserving external/broken symlinks as symlinks, and rewrites embedded
//! `repo_root` (or sibling-slot) paths to `slot_dir`.

use std::collections::BTreeMap;
use std::fs;
use std::io;
use std::path::{Path, PathBuf};

/// Virtual environment directory names isolated per Slot.
pub const VENV_DIR_NAMES: &[&str] = &[".venv", "venv"];

/// Maximum size of a file in `bin/` that we inspect for shebang / path rewriting.
/// Console scripts and `activate*` scripts are a few kilobytes; compiled binaries
/// are skipped immediately.
const MAX_BIN_SCRIPT_BYTES: u64 = 256 * 1024;

/// Isolate any host `.venv` / `venv` directories into `slot_dir` via CoW clone
/// and rewrite embedded host paths to `slot_dir`.
///
/// Missing `.venv` / `venv` directories are a fast no-op.
pub fn isolate_slot_venvs(repo_root: &Path, slot_dir: &Path) -> io::Result<()> {
    for venv_name in VENV_DIR_NAMES {
        let src = repo_root.join(venv_name);
        if !src.is_dir() {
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
    for venv_name in VENV_DIR_NAMES {
        let src = repo_root.join(venv_name);
        let dst = slot_dir.join(venv_name);
        match fs::symlink_metadata(&dst) {
            Ok(meta) if meta.file_type().is_symlink() => {
                let _ = fs::remove_file(&dst);
                if src.is_dir() {
                    isolate_single_venv(repo_root, &src, slot_dir, &dst)?;
                }
            }
            Ok(_) => {}
            Err(e) if e.kind() == io::ErrorKind::NotFound => {
                if src.is_dir() {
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
///
/// - If `slot_dir/.venv` is a legacy symlink, replace it with an isolated clone
///   from `repo_root`.
/// - If `slot_dir/.venv` is already a real CoW-cloned directory, rewrite its
///   embedded `prev_slot_root` / `repo_root` paths to `slot_dir` in place.
/// - If missing in `slot_dir` but present in `repo_root`, isolate from `repo_root`.
pub fn retarget_or_isolate_slot_venvs(
    repo_root: &Path,
    prev_slot_root: &Path,
    slot_dir: &Path,
) -> io::Result<()> {
    for venv_name in VENV_DIR_NAMES {
        let src = repo_root.join(venv_name);
        let dst = slot_dir.join(venv_name);
        match fs::symlink_metadata(&dst) {
            Ok(meta) if meta.file_type().is_symlink() => {
                let _ = fs::remove_file(&dst);
                if src.is_dir() {
                    isolate_single_venv(repo_root, &src, slot_dir, &dst)?;
                }
            }
            Ok(meta) if meta.file_type().is_dir() => {
                rewrite_venv_paths(&dst, &[prev_slot_root, repo_root], slot_dir)?;
            }
            Err(e) if e.kind() == io::ErrorKind::NotFound => {
                if src.is_dir() {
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

    let replacements = build_replacements(&[repo_root], slot_dir);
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
    remove_path_if_exists(dst)?;

    // If the host's `.venv` itself is a symlink to a directory, clone the target
    // directory tree into `dst` (without following symlinks *inside* it).
    let src_real = match fs::symlink_metadata(src) {
        Ok(meta) if meta.file_type().is_symlink() => fs::canonicalize(src)?,
        Ok(_) => src.to_path_buf(),
        Err(e) => return Err(e),
    };

    clone_venv_tree(&src_real, dst)?;
    rewrite_venv_paths(dst, &[repo_root], slot_dir)?;
    Ok(())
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
            let target = fs::read_link(&src_child)?;
            #[cfg(unix)]
            std::os::unix::fs::symlink(target, &dst_child)?;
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

/// Rewrite embedded `old_roots` references inside `venv_dir` to `new_root`.
pub fn rewrite_venv_paths(venv_dir: &Path, old_roots: &[&Path], new_root: &Path) -> io::Result<()> {
    let replacements = build_replacements(old_roots, new_root);
    if replacements.is_empty() {
        return Ok(());
    }

    // 1. `pyvenv.cfg`
    let pyvenv_cfg = venv_dir.join("pyvenv.cfg");
    if is_real_file(&pyvenv_cfg) {
        let _ = rewrite_text_file(&pyvenv_cfg, &replacements);
    }

    // 2. `bin/` (and `Scripts/` if present): console script shebangs, `activate*` scripts,
    //    and internal symlinks.
    for bin_name in ["bin", "Scripts"] {
        let bin_dir = venv_dir.join(bin_name);
        if !is_real_dir(&bin_dir) {
            continue;
        }
        let Ok(rd) = fs::read_dir(&bin_dir) else {
            continue;
        };
        for entry in rd.flatten() {
            let Ok(ft) = entry.file_type() else {
                continue;
            };
            let path = entry.path();
            if ft.is_symlink() {
                let _ = rewrite_internal_symlink(&path, &replacements);
            } else if ft.is_file() {
                if let Ok(meta) = entry.metadata() {
                    if meta.len() <= MAX_BIN_SCRIPT_BYTES {
                        let _ = rewrite_text_file(&path, &replacements);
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
        let Ok(rd) = fs::read_dir(&lib_dir) else {
            continue;
        };
        for py_entry in rd.flatten() {
            let Ok(ft) = py_entry.file_type() else {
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
                rewrite_site_packages(&site_packages, &replacements);
            }
        }
    }

    Ok(())
}

fn rewrite_site_packages(site_packages: &Path, replacements: &[(String, String)]) {
    let Ok(rd) = fs::read_dir(site_packages) else {
        return;
    };
    for entry in rd.flatten() {
        let Ok(ft) = entry.file_type() else {
            continue;
        };
        let path = entry.path();
        let name = entry.file_name();
        let name_str = name.to_string_lossy();

        if ft.is_symlink() {
            let _ = rewrite_internal_symlink(&path, replacements);
        } else if ft.is_file() {
            let is_editable_file = name_str.ends_with(".pth")
                || name_str.ends_with(".egg-link")
                || (name_str.starts_with("__editable__") && name_str.ends_with(".py"));
            if is_editable_file {
                let _ = rewrite_text_file(&path, replacements);
            }
        } else if ft.is_dir()
            && (name_str.ends_with(".dist-info") || name_str.ends_with(".egg-info"))
        {
            let direct_url = path.join("direct_url.json");
            if is_real_file(&direct_url) {
                let _ = rewrite_text_file(&direct_url, replacements);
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

fn build_replacements(old_roots: &[&Path], new_root: &Path) -> Vec<(String, String)> {
    let new_canon = fs::canonicalize(new_root).unwrap_or_else(|_| new_root.to_path_buf());
    let new_str = strip_trailing_slash(&new_canon.to_string_lossy());
    if new_str.is_empty() {
        return Vec::new();
    }

    let mut pairs: Vec<(String, String)> = Vec::new();
    for old_root in old_roots {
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

    // Longest prefix first so `/private/var/...` is matched before `/var/...`.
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

/// Replace `old` root prefixes with `new` root prefixes at path boundaries so
/// `/tmp/repo` matches `/tmp/repo/src` and `file:///tmp/repo` without matching
/// `/tmp/repo-other`.
fn replace_root_prefixes(text: &str, replacements: &[(String, String)]) -> Option<String> {
    let mut current = text.to_string();
    let mut changed = false;

    for (old, new) in replacements {
        if !current.contains(old.as_str()) {
            continue;
        }
        let mut out = String::with_capacity(current.len());
        let bytes = current.as_bytes();
        let old_len = old.len();
        let mut cursor = 0;

        while let Some(rel_idx) = current[cursor..].find(old.as_str()) {
            let start = cursor + rel_idx;
            let end = start + old_len;
            let prev_ok = start == 0 || !is_path_word_char(bytes[start - 1]);
            let next_ok = end == bytes.len() || is_path_end_boundary(bytes[end]);

            if prev_ok && next_ok {
                out.push_str(&current[cursor..start]);
                out.push_str(new);
                cursor = end;
                changed = true;
            } else {
                out.push_str(&current[cursor..start + 1]);
                cursor = start + 1;
            }
        }

        if cursor < current.len() {
            out.push_str(&current[cursor..]);
        }
        current = out;
    }

    changed.then_some(current)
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
    fn isolate_handles_missing_venv_and_broken_symlinks() {
        let tmp = TempDir::new().unwrap();
        let repo = tmp.path().join("repo");
        let slot = tmp.path().join("slot");
        fs::create_dir_all(&repo).unwrap();
        fs::create_dir_all(&slot).unwrap();

        // Missing `.venv` is a no-op.
        isolate_slot_venvs(&repo, &slot).unwrap();
        assert!(!slot.join(".venv").exists());

        // Broken symlink inside `.venv` is preserved without failing.
        let venv = repo.join(".venv");
        fs::create_dir_all(venv.join("bin")).unwrap();
        #[cfg(unix)]
        std::os::unix::fs::symlink("/nonexistent/python3.99", venv.join("bin/broken-py")).unwrap();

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
    }
}
