use ignore::gitignore::{Gitignore, GitignoreBuilder};
use std::path::Path;

/// Classifies filesystem mutations produced inside a Virtual Checkout into:
/// - **Source Plane** (intentional edits -> lifted back into the Delta)
/// - **Artifact Plane** (derived build/test caches -> never pollutes Delta)
pub struct SplitPlaneClassifier {
    gitignore: Gitignore,
}

/// Root-anchored build/cache patterns so real source paths like `src/build/foo.ts`
/// are NOT misclassified as artifacts.
const ARTIFACT_PATTERNS: &[&str] = &[
    "/.git/",
    "/.vepo/",
    "node_modules/",
    "/.pnpm-store/",
    "/target/",
    "/dist/",
    "/build/",
    "/.next/",
    "/.nuxt/",
    "/.vite/",
    "/.turbo/",
    ".pytest_cache/",
    "__pycache__/",
    "*.pyc",
    "*.tsbuildinfo",
    ".DS_Store",
];

impl SplitPlaneClassifier {
    pub fn for_repo(repo_root: &Path) -> Self {
        let mut builder = GitignoreBuilder::new(repo_root);
        let gi = repo_root.join(".gitignore");
        if gi.is_file() {
            let _ = builder.add(&gi);
        }
        let info_exclude = repo_root.join(".git").join("info").join("exclude");
        if info_exclude.is_file() {
            let _ = builder.add(&info_exclude);
        }
        // Also load nested `.gitignore` files in monorepo sub-packages (skipping heavy dirs).
        let mut walk = walkdir::WalkDir::new(repo_root).max_depth(4).into_iter();
        while let Some(Ok(entry)) = walk.next() {
            let p = entry.path();
            if p == repo_root {
                continue;
            }
            let name = entry.file_name().to_string_lossy();
            if entry.file_type().is_dir() {
                if matches!(
                    name.as_ref(),
                    ".git" | ".vepo" | "node_modules" | "target" | "dist" | "build"
                ) {
                    walk.skip_current_dir();
                }
                continue;
            }
            if name == ".gitignore" {
                let _ = builder.add(p);
            }
        }
        for pat in ARTIFACT_PATTERNS {
            let _ = builder.add_line(None, pat);
        }
        let gitignore = builder.build().unwrap_or_else(|_| Gitignore::empty());
        Self { gitignore }
    }

    /// Returns `true` if `rel_path` belongs to the Artifact Plane (should NOT enter the Delta).
    pub fn is_artifact(&self, rel_path: &str, is_dir: bool) -> bool {
        if rel_path.starts_with(".git/")
            || rel_path == ".git"
            || rel_path.starts_with(".vepo/")
            || rel_path == ".vepo"
            || rel_path.starts_with("node_modules/")
            || rel_path == "node_modules"
        {
            return true;
        }
        // Git semantics: once ANY parent directory is ignored (e.g. `sdk/dist/`),
        // files inside it can NEVER be re-included by a later `!` negation rule (e.g. `!*secret*`).
        let mut cur = Path::new(rel_path);
        while let Some(parent) = cur.parent() {
            if parent.as_os_str().is_empty() {
                break;
            }
            if self.gitignore.matched(parent, true).is_ignore() {
                return true;
            }
            cur = parent;
        }
        self.gitignore.matched(rel_path, is_dir).is_ignore()
    }

    /// Returns `true` if an artifact should be persisted in the per-Delta Artifact Cache
    /// across turns (e.g. compiled `dist/`, `build/`, `*.tsbuildinfo`), as opposed to
    /// throwaway runtime junk (`.vite-temp`, `__pycache__`, `.DS_Store`, `node_modules`).
    pub fn is_cacheable_build_artifact(&self, rel_path: &str) -> bool {
        if rel_path.starts_with(".git/")
            || rel_path.starts_with(".vepo/")
            || rel_path.starts_with("node_modules/")
            || rel_path.contains("/.vite")
            || rel_path.contains("__pycache__")
            || rel_path.ends_with(".DS_Store")
            || rel_path.ends_with(".pyc")
        {
            return false;
        }
        rel_path.starts_with("dist/")
            || rel_path.contains("/dist/")
            || rel_path.starts_with("build/")
            || rel_path.contains("/build/")
            || rel_path.ends_with(".tsbuildinfo")
    }
}
