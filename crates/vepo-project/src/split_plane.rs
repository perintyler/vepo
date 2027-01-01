use ignore::gitignore::{Gitignore, GitignoreBuilder};
use std::path::{Path, PathBuf};

/// Classifies untracked filesystem mutations produced inside a Virtual Checkout into:
/// - **Source Plane** (intentional edits -> lifted back into the Delta)
/// - **Artifact Plane** (derived build/test caches -> never pollutes Delta)
///
/// NOTE: Callers must check tracked status (`base tree ∪ delta paths`) BEFORE calling
/// `is_artifact()`, so edits to tracked files under `build/`/`dist/` or force-added ignored
/// files are never silently dropped.
pub struct SplitPlaneClassifier {
    root_gitignore: Gitignore,
    /// Per-directory nested `.gitignore` matchers, each rooted at its own directory
    /// (so `packages/a/.gitignore` never leaks repo-wide).
    nested: Vec<(PathBuf, Gitignore)>,
    /// The repository's own root rules (`.gitignore`, `.git/info/exclude`) without vepo's
    /// built-in `ARTIFACT_PATTERNS`.
    repo_root_gitignore: Gitignore,
}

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
    ".build/",
    ".wrangler/",
    "/tmp/",
    "/log/",
    ".astro/",
    ".terraform/",
    "DerivedData/",
    ".pytest_cache/",
    "__pycache__/",
    "*.pyc",
    "*.tsbuildinfo",
    ".DS_Store",
];

/// Returns `true` if a repo-relative path should be skipped by slot/mount filesystem watchers
/// (internal vepo markers, VCS metadata, dependencies, and heavy ecosystem build/cache dirs).
pub fn should_skip_watch_path(rel: &str) -> bool {
    if rel.is_empty() || vepo_core::is_slot_marker_path(rel) {
        return true;
    }
    const TOP_OR_NESTED_DIRS: &[&str] = &[
        ".git",
        ".vepo",
        "node_modules",
        "target",
        ".build",
        ".wrangler",
        ".astro",
        ".terraform",
        "DerivedData",
    ];
    for dir in TOP_OR_NESTED_DIRS {
        if rel == *dir
            || rel.starts_with(&format!("{dir}/"))
            || rel.contains(&format!("/{dir}/"))
            || rel.ends_with(&format!("/{dir}"))
        {
            return true;
        }
    }
    // Rails `tmp/` and `log/` are root-level runtime/log directories.
    rel == "tmp" || rel.starts_with("tmp/") || rel == "log" || rel.starts_with("log/")
}

impl SplitPlaneClassifier {
    pub fn for_repo(repo_root: &Path) -> Self {
        Self::for_checkout(repo_root, repo_root)
    }

    /// Build a classifier for a Slot or virtual checkout rooted at `work_tree`, backed by
    /// `host_repo_root`. Root and nested `.gitignore` files are read from `work_tree` so
    /// uncommitted `.gitignore` edits (or a different branch) in the primary checkout never
    /// cause Slot source files to be silently ignored as artifacts. Repository-level
    /// `.git/info/exclude` rules are still loaded from `host_repo_root` (and `work_tree` if
    /// it owns a private `.git/info/exclude`).
    pub fn for_checkout(work_tree: &Path, host_repo_root: &Path) -> Self {
        let mut builder = GitignoreBuilder::new(work_tree);
        let gi = work_tree.join(".gitignore");
        if gi.is_file() {
            let _ = builder.add(&gi);
        }
        let host_exclude = host_repo_root.join(".git").join("info").join("exclude");
        if host_exclude.is_file() {
            let _ = builder.add(&host_exclude);
        }
        if work_tree != host_repo_root {
            let slot_exclude = work_tree.join(".git").join("info").join("exclude");
            if slot_exclude.is_file() {
                let _ = builder.add(&slot_exclude);
            }
        }
        let repo_root_gitignore = builder.build().unwrap_or_else(|_| Gitignore::empty());
        for pat in ARTIFACT_PATTERNS {
            let _ = builder.add_line(None, pat);
        }
        let root_gitignore = builder.build().unwrap_or_else(|_| Gitignore::empty());

        let mut nested = Vec::new();
        let mut walk = walkdir::WalkDir::new(work_tree).max_depth(6).into_iter();
        while let Some(Ok(entry)) = walk.next() {
            let p = entry.path();
            if p == work_tree {
                continue;
            }
            let name = entry.file_name().to_string_lossy();
            if entry.file_type().is_dir() {
                if matches!(
                    name.as_ref(),
                    ".git"
                        | ".vepo"
                        | "node_modules"
                        | "target"
                        | ".build"
                        | ".wrangler"
                        | ".astro"
                        | ".terraform"
                        | "DerivedData"
                        | "worktrees"
                        | ".worktrees"
                        | ".claude"
                        | "tmp"
                        | "log"
                        | ".playwright-mcp"
                        | ".ruby-lsp"
                        | ".idea"
                        | ".venv"
                        | "venv"
                        | ".pnpm-store"
                        | ".next"
                        | ".nuxt"
                        | ".turbo"
                        | "dist"
                ) {
                    walk.skip_current_dir();
                }
                continue;
            }
            if name == ".gitignore" {
                if let Some(dir) = p.parent() {
                    if let Ok(rel_dir) = dir.strip_prefix(work_tree) {
                        if !rel_dir.as_os_str().is_empty() {
                            let mut nb = GitignoreBuilder::new(dir);
                            let _ = nb.add(p);
                            if let Ok(gi_sub) = nb.build() {
                                nested.push((rel_dir.to_path_buf(), gi_sub));
                            }
                        }
                    }
                }
            }
        }
        Self {
            root_gitignore,
            nested,
            repo_root_gitignore,
        }
    }

    /// Returns `true` if the repository's own ignore rules (root and nested `.gitignore`,
    /// `.git/info/exclude`) ignore `rel_path`, not counting vepo's built-in artifact patterns.
    pub fn is_repo_ignored(&self, rel_path: &str, is_dir: bool) -> bool {
        let p = Path::new(rel_path);
        if Self::matches_gitignore(&self.repo_root_gitignore, p, is_dir) {
            return true;
        }
        self.nested.iter().any(|(dir_rel, gi)| {
            p.strip_prefix(dir_rel).is_ok_and(|sub| {
                !sub.as_os_str().is_empty() && Self::matches_gitignore(gi, sub, is_dir)
            })
        })
    }

    /// Returns `true` if an *untracked* `rel_path` belongs to the Artifact Plane.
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
        let p = Path::new(rel_path);
        if Self::matches_gitignore(&self.root_gitignore, p, is_dir) {
            return true;
        }
        for (dir_rel, gi) in &self.nested {
            if let Ok(sub) = p.strip_prefix(dir_rel) {
                if !sub.as_os_str().is_empty() && Self::matches_gitignore(gi, sub, is_dir) {
                    return true;
                }
            }
        }
        false
    }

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
            || rel_path.starts_with("app/javascript/routes/")
            || rel_path.ends_with("/routes.js")
            || rel_path.ends_with("/routes.d.ts")
            || rel_path.ends_with("/routes.ts")
            || rel_path.ends_with(".tsbuildinfo")
    }

    fn matches_gitignore(gi: &Gitignore, rel: &Path, is_dir: bool) -> bool {
        let mut cur = rel;
        while let Some(parent) = cur.parent() {
            if parent.as_os_str().is_empty() {
                break;
            }
            if gi.matched(parent, true).is_ignore() {
                return true;
            }
            cur = parent;
        }
        gi.matched(rel, is_dir).is_ignore()
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use tempfile::TempDir;

    #[test]
    fn ecosystem_artifacts_and_watch_skips_cover_swiftpm_wrangler_rails_astro_terraform_xcode() {
        let dir = TempDir::new().unwrap();
        let classifier = SplitPlaneClassifier::for_repo(dir.path());

        let expected_artifacts = [
            ".build/debug/App",
            "Packages/Core/.build/release/Core",
            ".wrangler/state/v3/d1/db.sqlite",
            "apps/worker/.wrangler/tmp/dev.js",
            "tmp/cache/bootsnap",
            "log/development.log",
            ".astro/types.d.ts",
            "docs/.astro/data-store.json",
            ".terraform/providers/registry.terraform.io/foo",
            "infra/.terraform/terraform.tfstate",
            "DerivedData/App/Build/Products/Debug/App",
        ];
        for p in expected_artifacts {
            assert!(
                classifier.is_artifact(p, false),
                "expected `{p}` to be classified as artifact"
            );
            assert!(
                should_skip_watch_path(p),
                "expected `{p}` to be skipped by watch"
            );
        }

        // Source files must NOT be treated as artifacts or skipped by watchers.
        for src in [
            "Sources/App/main.swift",
            "Package.swift",
            "wrangler.jsonc",
            "app/models/user.rb",
            "src/pages/index.astro",
            "infra/main.tf",
        ] {
            assert!(
                !classifier.is_artifact(src, false),
                "source `{src}` must not be classified as artifact"
            );
            assert!(
                !should_skip_watch_path(src),
                "source `{src}` must not be skipped by watch"
            );
        }
    }

    #[test]
    fn watch_skip_uses_exact_slot_marker_list() {
        for marker in vepo_core::SLOT_MARKER_FILES {
            assert!(
                should_skip_watch_path(marker),
                "slot marker `{marker}` must be skipped"
            );
        }
        assert!(should_skip_watch_path(".vepo-slot-meta"));
        assert!(should_skip_watch_path(".vepo-slot-intent-added"));
        assert!(!should_skip_watch_path(".vepo-slot-notes"));
        assert!(!should_skip_watch_path("sub/.vepo-slot-meta"));
    }

    #[test]
    fn for_checkout_uses_checkout_gitignore_and_host_info_exclude() {
        let host = TempDir::new().unwrap();
        let slot = TempDir::new().unwrap();
        // Host checkout has an uncommitted `research/` ignore rule, plus an explicit
        // `.git/info/exclude` rule for `private/`.
        std::fs::write(host.path().join(".gitignore"), "research/\n").unwrap();
        std::fs::create_dir_all(host.path().join(".git/info")).unwrap();
        std::fs::write(host.path().join(".git/info/exclude"), "private/\n").unwrap();
        // Slot checkout has its own clean `.gitignore` without `research/`.
        std::fs::write(slot.path().join(".gitignore"), "*.tmp\n").unwrap();

        let clf = SplitPlaneClassifier::for_checkout(slot.path(), host.path());
        assert!(
            !clf.is_artifact("research/report.md", false),
            "uncommitted host .gitignore must not ignore Slot source files"
        );
        assert!(
            clf.is_artifact("notes.tmp", false),
            "Slot's own .gitignore must still apply"
        );
        assert!(
            clf.is_artifact("private/secret.txt", false),
            "host .git/info/exclude must still apply"
        );
    }
}
