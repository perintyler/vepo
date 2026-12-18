//! Local files in a Slot that its Delta does not hold: gitignored files (`.env`,
//! `build/local.env`, editor scratch) and untracked files a save skipped.
//!
//! Resetting a Slot (on `vepo slot remove`, the reopen a `vepo rebase` requires, and `vepo drop`)
//! restores every touched path to the base commit, which deletes these files. vepo must never do
//! that silently, so before the reset they are moved into a recovery folder next to the Slot
//! pools (`<pool base>/.recovery-<delta>-<random>/`, the same place
//! [`crate::slot_head::preserve_slot`] keeps a refused Slot) and the caller reports the folder and
//! the paths. `vepo gc` prunes old recovery folders ([`prune_recovery_folders`]).
//!
//! Only installed dependencies and build output the repository itself ignores are dropped; see
//! [`DisposableRule`] for the exact rule.
//!
//! Planner note: this is one "path category" decision (user file vs. disposable output) applied
//! at one reset point. The shared reconciliation planner should own both the categories (as
//! data) and the rule "never remove a user file without a recovery copy" for every write path.

use std::cell::RefCell;
use std::collections::{BTreeSet, HashMap};
use std::fs;
use std::io::Write;
use std::path::{Path, PathBuf};

use crate::SplitPlaneClassifier;

/// Evaluate current Slot rules in one Git query, including nested rules
/// created after open. This only excludes *untracked* candidates from capture.
/// It never makes a file disposable or overrides Git/Delta source ownership.
pub fn slot_ignored_paths(
    root: &Path,
    candidates: &BTreeSet<String>,
) -> std::io::Result<BTreeSet<String>> {
    use std::io::{self, Seek};
    if candidates.is_empty() {
        return Ok(BTreeSet::new());
    }
    // A file avoids filling either pipe for large batches. Prefixing "./"
    // prevents leading colons from being interpreted as pathspec magic.
    let mut input = tempfile::tempfile()?;
    for path in candidates {
        if vepo_core::validate_rel_path(path).is_ok() {
            write!(input, "./{path}\0")?;
        }
    }
    input.rewind()?;
    let out = crate::slot_head::git_command()
        .current_dir(root)
        .args([
            "--git-dir=.git",
            "--work-tree=.",
            "check-ignore",
            "--no-index",
            "--stdin",
            "-z",
        ])
        .env_remove("GIT_LITERAL_PATHSPECS")
        .stdin(input)
        .output()?;
    if !matches!(out.status.code(), Some(0 | 1)) {
        return Err(io::Error::other(format!(
            "cannot check Slot ignore rules: {}",
            String::from_utf8_lossy(&out.stderr)
        )));
    }
    let names = std::str::from_utf8(&out.stdout)
        .map_err(|e| io::Error::new(io::ErrorKind::InvalidData, e))?;
    names
        .split_terminator('\0')
        .map(|name| {
            name.strip_prefix("./")
                .filter(|p| candidates.contains(*p))
                .map(str::to_owned)
                .ok_or_else(|| io::Error::other("unexpected Git check-ignore response"))
        })
        .collect()
}

/// The lease watcher skips these potentially enormous output directories.
/// This exclusion applies to new files only. Git and Delta ownership win.
pub fn unwatched_output(path: &str) -> bool {
    matches!(path.split('/').next(), Some("node_modules" | "target"))
}

/// Dependency directories vepo itself installs or clones into Slots (`writable_deps`). Their
/// contents are disposable even when the repository does not ignore them.
const MANAGED_DEPENDENCY_DIRS: &[&str] = &["node_modules", ".venv", "venv", ".pnpm-store"];

/// Other package-manager directories: disposable only when the repository ignores them.
const DEPENDENCY_DIRS: &[&str] = &["bower_components", ".tox", ".nox", "Pods", ".dart_tool"];
/// Two-level dependency directories (`.yarn/cache`, `vendor/bundle`).
const DEPENDENCY_DIR_PAIRS: &[(&str, &str)] = &[(".yarn", "cache"), ("vendor", "bundle")];

/// Build output and tool caches: disposable only when the repository ignores them.
const BUILD_OUTPUT_DIRS: &[&str] = &[
    "target",
    "build",
    "dist",
    "out",
    "_build",
    "obj",
    "deps",
    ".build",
    "DerivedData",
    ".next",
    ".nuxt",
    ".turbo",
    ".vite",
    ".parcel-cache",
    ".svelte-kit",
    ".gradle",
    ".astro",
    ".wrangler",
    ".terraform",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    ".cache",
    "coverage",
    "htmlcov",
    ".nyc_output",
];

/// Root-level runtime directories (Rails `tmp/` and `log/`), as in `should_skip_watch_path`.
const ROOT_RUNTIME_DIRS: &[&str] = &["tmp", "log"];

/// Generated single files: disposable only when the repository ignores them (`.DS_Store`
/// always).
const GENERATED_SUFFIXES: &[&str] = &[
    ".pyc",
    ".pyo",
    ".tsbuildinfo",
    ".eslintcache",
    ".log",
    ".DS_Store",
];

/// Local configuration and secrets. Always kept, wherever they are.
pub fn looks_like_local_config(name: &str) -> bool {
    name == ".env"
        || name.starts_with(".env.")
        || name.ends_with(".env")
        || name.ends_with(".local")
        || name.ends_with(".pem")
        || name.ends_with(".key")
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
enum Category {
    Managed,
    Ignorable,
}

/// The first dependency or build-output directory on `rel`'s path: (its Slot-relative path,
/// category).
fn category_dir(rel: &str) -> Option<(String, Category)> {
    let parts: Vec<&str> = rel.split('/').filter(|p| !p.is_empty()).collect();
    let dirs = &parts[..parts.len().saturating_sub(1)];
    for (i, d) in dirs.iter().enumerate() {
        let prefix = || dirs[..=i].join("/");
        if MANAGED_DEPENDENCY_DIRS.contains(d) {
            return Some((prefix(), Category::Managed));
        }
        if DEPENDENCY_DIRS.contains(d)
            || BUILD_OUTPUT_DIRS.contains(d)
            || d.ends_with(".egg-info")
            || (i == 0 && ROOT_RUNTIME_DIRS.contains(d))
        {
            return Some((prefix(), Category::Ignorable));
        }
        if let Some(next) = dirs.get(i + 1) {
            if DEPENDENCY_DIR_PAIRS.contains(&(*d, *next)) {
                return Some((dirs[..=i + 1].join("/"), Category::Ignorable));
            }
        }
    }
    None
}

/// The disposability rule, with the repository's ignore rules and base tree as functions so it
/// can be tested on its own. A path is disposable (dropped without a recovery copy) when:
///
/// - its name is not local configuration or a secret ([`looks_like_local_config`]); and
/// - it is under a dependency directory vepo manages (`node_modules/`, `.venv/`, `venv/`,
///   `.pnpm-store/`), or under another dependency or build-output directory (`target/`,
///   `build/`, `dist/`, `out/`, `obj/`, `.cache/`, `__pycache__/`, `.yarn/cache/`,
///   `vendor/bundle/`, `Pods/`, root `tmp/` and `log/`, ...) that the repository's own ignore
///   rules ignore, or it is a generated file (`*.pyc`, `*.log`, `*.tsbuildinfo`, ...) the
///   repository ignores (`.DS_Store` always); and
/// - that dependency or build-output directory holds no file tracked at the base commit (a
///   tracked `build/ci/` means new files there are source, not output).
///
/// Everything else (for example `.env`, `config/local.yml`, `notes/scratch.md`, a new
/// `build/ci/new.sh` next to tracked files) is a user file.
pub fn is_disposable_with(
    rel: &str,
    repo_ignores: &mut dyn FnMut(&str) -> bool,
    tracked_dir: &mut dyn FnMut(&str) -> bool,
) -> bool {
    let name = rel.rsplit('/').next().unwrap_or(rel);
    if looks_like_local_config(name) {
        return false;
    }
    match category_dir(rel) {
        Some((dir, cat)) => {
            if tracked_dir(&dir) {
                return false;
            }
            cat == Category::Managed || repo_ignores(rel)
        }
        None => {
            GENERATED_SUFFIXES.iter().any(|s| name.ends_with(s))
                && (name == ".DS_Store" || repo_ignores(rel))
        }
    }
}

/// [`is_disposable_with`] and the matching artifact rule for saves, bound to a repository and the
/// Slot's base commit.
pub struct DisposableRule<'a> {
    classifier: &'a SplitPlaneClassifier,
    repo_root: PathBuf,
    base_oid: String,
    tracked: RefCell<HashMap<String, bool>>,
}

impl<'a> DisposableRule<'a> {
    pub fn new(classifier: &'a SplitPlaneClassifier, repo_root: &Path, base_oid: &str) -> Self {
        Self {
            classifier,
            repo_root: repo_root.to_path_buf(),
            base_oid: base_oid.to_string(),
            tracked: RefCell::new(HashMap::new()),
        }
    }

    fn tracked_dir(&self, dir: &str) -> bool {
        if let Some(v) = self.tracked.borrow().get(dir) {
            return *v;
        }
        let v = vepo_direct::is_tracked_tree_in_git_oid(&self.repo_root, &self.base_oid, dir);
        self.tracked.borrow_mut().insert(dir.to_string(), v);
        v
    }

    /// See [`is_disposable_with`].
    pub fn is_disposable(&self, rel: &str) -> bool {
        is_disposable_with(
            rel,
            &mut |p| self.classifier.is_repo_ignored(p, false),
            &mut |d| self.tracked_dir(d),
        )
    }

    /// Whether a save (and the `unsaved` lease op) skips this untracked path as build output.
    /// vepo's built-in artifact patterns (root `build/`, `dist/`, `tmp/`, `log/`, ...) do not
    /// apply inside such a directory when the base tracks files there; only the repository's own
    /// ignore rules do. So a new `build/ci/new.sh` beside a tracked `build/ci/run.sh` is saved.
    pub fn skips_untracked_artifact(&self, rel: &str) -> bool {
        if unwatched_output(rel) {
            return true;
        }
        if !self.classifier.is_artifact(rel, false) {
            return false;
        }
        match category_dir(rel) {
            Some((dir, _)) if self.tracked_dir(&dir) => self.classifier.is_repo_ignored(rel, false),
            _ => true,
        }
    }

    /// A directory whose files are all disposable: a vepo-managed dependency directory
    /// (`node_modules/`, `.venv/`, ...) the base does not track (vendored ones are walked).
    pub fn skips_whole_dir(&self, dir: &str) -> bool {
        whole_dir_disposable_with(dir, &|d| self.tracked_dir(d))
    }

    /// Expand `paths` (Slot-relative files or directories about to be reset) into the regular
    /// files and symlinks on disk that are not disposable. `keep` decides, per file, whether vepo
    /// must keep it (for example: untracked at base and not saved in the Delta).
    pub fn user_files_to_keep(
        &self,
        slot_dir: &Path,
        paths: &[String],
        keep: &mut dyn FnMut(&str) -> bool,
    ) -> Vec<String> {
        user_files_to_keep_with(
            slot_dir,
            paths,
            &|r| self.is_disposable(r),
            &|d| self.skips_whole_dir(d),
            keep,
        )
    }
}

/// True when `dir` is (or is inside) a dependency directory vepo manages that the base does not
/// track, so every file in it is disposable and a walk can skip it.
fn whole_dir_disposable_with(dir: &str, tracked_dir: &dyn Fn(&str) -> bool) -> bool {
    match category_dir(&format!("{dir}/_")) {
        Some((cat_dir, Category::Managed)) => !tracked_dir(&cat_dir),
        _ => false,
    }
}

/// [`DisposableRule::user_files_to_keep`] with the disposability rule as a function.
pub fn user_files_to_keep_with(
    slot_dir: &Path,
    paths: &[String],
    disposable: &dyn Fn(&str) -> bool,
    skip_dir: &dyn Fn(&str) -> bool,
    keep: &mut dyn FnMut(&str) -> bool,
) -> Vec<String> {
    let mut out = std::collections::BTreeSet::new();
    for rel in paths {
        let full = slot_dir.join(rel);
        let Ok(meta) = fs::symlink_metadata(&full) else {
            continue;
        };
        if meta.is_dir() {
            if skip_dir(rel) {
                continue;
            }
            let walk = walkdir::WalkDir::new(&full)
                .follow_links(false)
                .into_iter()
                .filter_entry(|e| {
                    let Ok(r) = e.path().strip_prefix(slot_dir) else {
                        return false;
                    };
                    let r = r.to_string_lossy();
                    !(e.file_type().is_dir() && (skip_dir(&r) || r == ".git"))
                });
            for e in walk.flatten() {
                if e.file_type().is_dir() {
                    continue;
                }
                let Ok(r) = e.path().strip_prefix(slot_dir) else {
                    continue;
                };
                let r = r.to_string_lossy().replace('\\', "/");
                if !disposable(&r) && keep(&r) {
                    out.insert(r);
                }
            }
        } else if !disposable(rel) && keep(rel) {
            out.insert(rel.clone());
        }
    }
    out.into_iter().collect()
}

/// A recovery folder holding files moved out of a Slot before it was reset.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Preserved {
    pub dir: PathBuf,
    pub paths: Vec<String>,
}

/// Name of the description file in every recovery folder.
pub const RECOVERY_NOTE: &str = "VEPO-RECOVERY.txt";

/// Move `files` (Slot-relative) out of `slot_dir` into a new `.recovery-<delta>-*` folder beside
/// the Slot pools, keeping their relative paths. The folder's [`RECOVERY_NOTE`] is written first
/// and each path is appended before it is moved, so a crash mid-move leaves a described folder.
/// A move is a rename (no copy) on the same file system; across file systems the file is copied
/// and then removed. Files that could not be moved are left in place and returned as errors, so
/// the caller can refuse to reset them.
pub fn preserve_files(
    slot_dir: &Path,
    repo_root: &Path,
    delta: &str,
    files: &[String],
) -> (Option<Preserved>, Vec<String>) {
    if files.is_empty() {
        return (None, Vec::new());
    }
    let Some(base) = slot_dir.parent().and_then(Path::parent) else {
        return (
            None,
            vec![format!("{}: missing Slot pool", slot_dir.display())],
        );
    };
    let safe: String = delta
        .chars()
        .map(|c| {
            if c.is_ascii_alphanumeric() || c == '-' || c == '_' {
                c
            } else {
                '-'
            }
        })
        .collect();
    let dir = match tempfile::Builder::new()
        .prefix(&format!(".recovery-{safe}-"))
        .tempdir_in(base)
    {
        Ok(d) => d.keep(),
        Err(e) => {
            return (
                None,
                vec![format!("create recovery folder in {}: {e}", base.display())],
            )
        }
    };
    let header = format!(
        "vepo moved these files out of the Slot for `{delta}` ({}) before resetting it.\n\
         They were not part of the Delta (gitignored, or not saved). Copy back what you need.\n\
         `vepo gc` removes recovery folders older than {RECOVERY_MAX_AGE_DAYS} days, and those older \
         than {RECOVERY_MIN_AGE_DAYS} days beyond the newest {RECOVERY_KEEP_NEWEST} per repository.\n\
         repo: {}\n\n",
        slot_dir.display(),
        repo_root.display()
    );
    let mut note = match fs::File::create(dir.join(RECOVERY_NOTE))
        .and_then(|mut f| f.write_all(header.as_bytes()).map(|()| f))
    {
        Ok(f) => f,
        Err(e) => {
            let _ = fs::remove_dir_all(&dir);
            return (None, vec![format!("write {RECOVERY_NOTE}: {e}")]);
        }
    };
    let mut moved = Vec::new();
    let mut errors = Vec::new();
    for rel in files {
        let src = slot_dir.join(rel);
        let dst = dir.join(rel);
        if let Err(e) = writeln!(note, "{rel}").and_then(|()| note.sync_data()) {
            errors.push(format!("{rel}: {e}"));
            continue;
        }
        if let Some(parent) = dst.parent() {
            if let Err(e) = fs::create_dir_all(parent) {
                errors.push(format!("{rel}: {e}"));
                continue;
            }
        }
        let res = fs::rename(&src, &dst).or_else(|_| copy_then_remove(&src, &dst));
        match res {
            Ok(()) => moved.push(rel.clone()),
            Err(e) => errors.push(format!("{rel}: {e}")),
        }
    }
    if moved.is_empty() {
        let _ = fs::remove_dir_all(&dir);
        return (None, errors);
    }
    (Some(Preserved { dir, paths: moved }), errors)
}

fn copy_then_remove(src: &Path, dst: &Path) -> std::io::Result<()> {
    let meta = fs::symlink_metadata(src)?;
    #[cfg(unix)]
    if meta.file_type().is_symlink() {
        std::os::unix::fs::symlink(fs::read_link(src)?, dst)?;
        return fs::remove_file(src);
    }
    let _ = meta;
    fs::copy(src, dst)?;
    fs::remove_file(src)
}

/// Recovery folders older than this are removed by `vepo gc`.
pub const RECOVERY_MAX_AGE_DAYS: u64 = 30;
/// `vepo gc` removes recovery folders beyond the newest this many per repository, but only once
/// they are older than [`RECOVERY_MIN_AGE_DAYS`].
pub const RECOVERY_KEEP_NEWEST: usize = 20;
/// No recovery folder younger than this is ever removed.
pub const RECOVERY_MIN_AGE_DAYS: u64 = 7;

/// Recovery folders under `base` that [`preserve_files`] made for `repo_root` and that
/// retention removes: older than [`RECOVERY_MAX_AGE_DAYS`], or both older than
/// [`RECOVERY_MIN_AGE_DAYS`] and beyond the newest [`RECOVERY_KEEP_NEWEST`]. A folder younger than
/// [`RECOVERY_MIN_AGE_DAYS`] is always kept. Folders without a [`RECOVERY_NOTE`] naming this repository (for
/// example a refused Slot kept by `preserve_slot`) are never listed.
pub fn expired_recovery_folders(base: &Path, repo_root: &Path) -> Vec<PathBuf> {
    let canon = |p: &Path| fs::canonicalize(p).unwrap_or_else(|_| p.to_path_buf());
    let repo = canon(repo_root);
    let mut mine: Vec<(std::time::SystemTime, PathBuf)> = Vec::new();
    let Ok(entries) = fs::read_dir(base) else {
        return Vec::new();
    };
    for e in entries.flatten() {
        let p = e.path();
        if !e.file_name().to_string_lossy().starts_with(".recovery-")
            || !e.file_type().is_ok_and(|t| t.is_dir())
        {
            continue;
        }
        let Ok(note) = fs::read_to_string(p.join(RECOVERY_NOTE)) else {
            continue;
        };
        let owner = note
            .lines()
            .find_map(|l| l.strip_prefix("repo: "))
            .map(|r| canon(Path::new(r.trim())));
        if owner.as_ref() != Some(&repo) {
            continue;
        }
        let when = fs::metadata(p.join(RECOVERY_NOTE))
            .and_then(|m| m.modified())
            .unwrap_or(std::time::UNIX_EPOCH);
        mine.push((when, p));
    }
    mine.sort_by_key(|e| std::cmp::Reverse(e.0));
    let day = 24 * 3600;
    let max_age = std::time::Duration::from_secs(RECOVERY_MAX_AGE_DAYS * day);
    let min_age = std::time::Duration::from_secs(RECOVERY_MIN_AGE_DAYS * day);
    let now = std::time::SystemTime::now();
    mine.into_iter()
        .enumerate()
        .filter(|(i, (when, _))| {
            let age = now.duration_since(*when).unwrap_or_default();
            age > max_age || (age > min_age && *i >= RECOVERY_KEEP_NEWEST)
        })
        .map(|(_, (_, p))| p)
        .collect()
}

#[cfg(test)]
mod tests {
    use super::*;

    fn disposable(rel: &str, ignored: &[&str], tracked_dirs: &[&str]) -> bool {
        is_disposable_with(
            rel,
            &mut |p| ignored.iter().any(|i| p.starts_with(i) || p.ends_with(i)),
            &mut |d| tracked_dirs.contains(&d),
        )
    }

    #[test]
    fn disposable_needs_repo_ignore_unless_vepo_manages_the_dependencies() {
        let ign = &[
            "build/", "dist/", "target/", ".pyc", "tmp/", ".cache/", "app.log",
        ];
        for p in [
            "node_modules/a/index.js",
            ".venv/lib/x.py",
            "target/debug/app",
            "build/app.js",
            "dist/index.html",
            "pkg/__pycache__/m.cpython-312.pyc",
            "src/m.pyc",
            "tmp/cache/x",
            ".DS_Store",
            "app.log",
        ] {
            assert!(disposable(p, ign, &[]), "{p} should be disposable");
        }
        for p in [
            ".env",
            ".env.local",
            "build/local.env",
            "dist/.env.production",
            "config/master.key",
            "notes/scratch.md",
            "src/tmp/x.ts",
            "out/report.txt",
            "other.log",
        ] {
            assert!(!disposable(p, ign, &[]), "{p} is a user file");
        }
    }

    #[test]
    fn a_tracked_build_directory_holds_user_files() {
        // A repository that tracks `build/ci/run.sh` and does not ignore `build/`.
        assert!(!disposable("build/ci/new.sh", &[], &["build"]));
        // Even if ignored, a directory with tracked files is not build output.
        assert!(!disposable("build/ci/new.sh", &["build/"], &["build"]));
        assert!(disposable("build/app.js", &["build/"], &[]));
    }

    #[test]
    fn preserve_writes_the_note_first_and_moves_files() {
        let pool = tempfile::TempDir::new().unwrap();
        let slot = pool.path().join("repo").join("slot-0");
        fs::create_dir_all(slot.join("build")).unwrap();
        fs::write(slot.join("build/local.env"), "k").unwrap();
        fs::write(slot.join("build/app.js"), "x").unwrap();
        fs::write(slot.join(".env"), "s").unwrap();
        let files = user_files_to_keep_with(
            &slot,
            &["build".to_string(), ".env".to_string()],
            &|r| disposable(r, &["build/"], &[]),
            &|_| false,
            &mut |_| true,
        );
        assert_eq!(
            files,
            vec![".env".to_string(), "build/local.env".to_string()]
        );
        let (kept, errors) = preserve_files(&slot, Path::new("/r"), "feat/x", &files);
        assert!(errors.is_empty(), "{errors:?}");
        let kept = kept.unwrap();
        assert!(kept.dir.starts_with(pool.path()));
        assert_eq!(
            fs::read_to_string(kept.dir.join("build/local.env")).unwrap(),
            "k"
        );
        let note = fs::read_to_string(kept.dir.join(RECOVERY_NOTE)).unwrap();
        assert!(
            note.contains("repo: /r") && note.contains("build/local.env"),
            "{note}"
        );
        assert!(!slot.join(".env").exists());
        assert!(slot.join("build/app.js").exists());
    }

    #[test]
    fn retention_keeps_the_newest_folders_of_this_repository_only() {
        let base = tempfile::TempDir::new().unwrap();
        let repo = tempfile::TempDir::new().unwrap();
        let day = std::time::Duration::from_secs(24 * 3600);
        let mk = |name: &str, repo_line: &Path, age_days: u32| {
            let d = base.path().join(name);
            fs::create_dir_all(&d).unwrap();
            let note = d.join(RECOVERY_NOTE);
            fs::write(&note, format!("x\nrepo: {}\n", repo_line.display())).unwrap();
            let when = std::time::SystemTime::now() - day * age_days;
            fs::File::options()
                .write(true)
                .open(&note)
                .unwrap()
                .set_modified(when)
                .unwrap();
        };
        let name = |p: &PathBuf| p.file_name().unwrap().to_string_lossy().into_owned();

        // More young folders than the count limit: none is removed (minimum age).
        for i in 0..RECOVERY_KEEP_NEWEST + 3 {
            mk(&format!(".recovery-young-{i:03}"), repo.path(), 1);
        }
        mk(".recovery-other-1", Path::new("/elsewhere"), 60);
        fs::create_dir_all(base.path().join(".recovery-slot/worktree")).unwrap();
        assert!(expired_recovery_folders(base.path(), repo.path()).is_empty());

        // Older than the minimum age and beyond the newest N: removed. Older than the maximum
        // age: removed regardless of count. Other repositories' and foreign folders: never.
        mk(".recovery-mid-a", repo.path(), 10);
        mk(".recovery-ancient", repo.path(), 40);
        let mut expired: Vec<String> = expired_recovery_folders(base.path(), repo.path())
            .iter()
            .map(name)
            .collect();
        expired.sort();
        assert_eq!(expired, vec![".recovery-ancient", ".recovery-mid-a"]);
    }
}
