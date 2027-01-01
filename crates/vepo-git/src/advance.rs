//! One read-only snapshot of the integration branch per status request.
//! A remote-tracking ref describes the last local observation, never remote freshness.
use super::{
    ancestry::{base_relation, git, BaseRelation},
    is_hex_oid,
};
use std::{collections::BTreeMap, path::Path};

const ORIGIN_HEAD: &str = "refs/remotes/origin/HEAD";
const ORIGIN_MAIN: &str = "refs/remotes/origin/main";
const LOCAL_MAIN: &str = "refs/heads/main";

pub struct Target<'a> {
    root: &'a Path,
    pub reference: String,
    pub oid: Option<String>,
    relations: BTreeMap<String, BaseRelation>,
}

impl<'a> Target<'a> {
    /// An explicit full local or remote-tracking branch ref always wins, even
    /// when missing. Never silently switch an unavailable target to HEAD.
    pub fn resolve(root: &'a Path, requested: Option<&str>) -> Self {
        let (reference, oid) = match requested {
            Some(name) => (name.to_owned(), branch_oid(root, name)),
            None => default_target(root),
        };
        Self {
            root,
            reference,
            oid,
            relations: BTreeMap::new(),
        }
    }

    pub fn relation(&mut self, base_oid: &str) -> BaseRelation {
        let Some(oid) = &self.oid else {
            return BaseRelation::Unknown {
                reason: "target branch is unavailable locally".into(),
            };
        };
        if !is_hex_oid(base_oid) {
            return BaseRelation::Unknown {
                reason: "expected a full base commit id".into(),
            };
        }
        self.relations
            .entry(base_oid.to_owned())
            .or_insert_with(|| base_relation(self.root, base_oid, oid))
            .clone()
    }
}

// A new repository or a fetch by commit ID can have an origin remote but
// no remote-tracking refs. Skip the two Git probes for origin/HEAD and
// origin/main only when both loose and packed refs are provably absent.
// Never follow symlinks or infer absence from a permission error.
fn files_layout_without_remote_refs(root: &Path) -> bool {
    use std::fs::symlink_metadata;
    let dir = root.join(".git");
    let missing = |name: &str| {
        symlink_metadata(dir.join(name)).is_err_and(|e| e.kind() == std::io::ErrorKind::NotFound)
    };
    symlink_metadata(&dir).is_ok_and(|m| m.is_dir())
        && symlink_metadata(dir.join("refs")).is_ok_and(|m| m.is_dir())
        && missing("refs/remotes")
        && missing("packed-refs")
        && missing("commondir")
        && missing("reftable")
        && symlink_metadata(dir.join("HEAD")).is_ok_and(|m| m.is_file())
}

// Let Git resolve the remote configuration, including conditional includes.
fn has_origin(root: &Path, args: &[&str]) -> Option<bool> {
    let out = git(root, args).ok()?;
    out.status.success().then(|| {
        String::from_utf8_lossy(&out.stdout)
            .lines()
            .any(|r| r == "origin")
    })
}

fn default_target(root: &Path) -> (String, Option<String>) {
    if [
        "GIT_DIR",
        "GIT_COMMON_DIR",
        "GIT_NAMESPACE",
        "GIT_WORK_TREE",
    ]
    .iter()
    .all(|key| std::env::var_os(key).is_none())
        && files_layout_without_remote_refs(root)
    {
        // Require Git to recognize this exact directory. An incomplete .git
        // could otherwise cause discovery to select an enclosing repository.
        match has_origin(root, &["--git-dir=.git", "remote"]) {
            Some(true) => return (ORIGIN_MAIN.into(), None),
            Some(false) => return (LOCAL_MAIN.into(), branch_oid(root, LOCAL_MAIN)),
            None => {} // Preserve Git's usual behavior on unusual layouts.
        }
    }
    // A symbolic default that points at an unfetched branch is itself useful
    // information. Report that branch as unknown instead of guessing main.
    match git(root, &["symbolic-ref", "-q", "--no-recurse", ORIGIN_HEAD]) {
        Ok(out) if out.status.success() => {
            if let Ok(value) = std::str::from_utf8(&out.stdout) {
                let name = value.strip_suffix('\n').unwrap_or(value);
                if name.starts_with("refs/remotes/origin/") {
                    return (name.to_owned(), branch_oid(root, name));
                }
            }
            return (ORIGIN_HEAD.into(), None);
        }
        Ok(out) if out.status.code() == Some(1) => {}
        _ => return (ORIGIN_HEAD.into(), None),
    }
    let oid = branch_oid(root, ORIGIN_MAIN);
    if oid.is_none() && has_origin(root, &["remote"]) == Some(false) {
        return (LOCAL_MAIN.into(), branch_oid(root, LOCAL_MAIN));
    }
    (ORIGIN_MAIN.into(), oid)
}

// Match the exact ref and require a commit. Revision expressions, ambiguous
// short names, tags and prefix matches must never select a different branch.
fn branch_oid(root: &Path, name: &str) -> Option<String> {
    if !(name.starts_with("refs/heads/") || name.starts_with("refs/remotes/")) {
        return None;
    }
    let out = git(
        root,
        &[
            "for-each-ref",
            "--count=1",
            "--format=%(objectname) %(objecttype) %(refname)",
            name,
        ],
    )
    .ok()?;
    if !out.status.success() {
        return None;
    }
    let line = std::str::from_utf8(&out.stdout).ok()?.strip_suffix('\n')?;
    let (oid, found) = line.split_once(" commit ")?;
    (found == name && is_hex_oid(oid)).then(|| oid.to_owned())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn remote_ref_shortcut_requires_an_unambiguous_files_layout() {
        use std::fs;
        let tmp = tempfile::tempdir().unwrap();
        let root = tmp.path();
        let dir = root.join(".git");
        fs::create_dir_all(dir.join("refs")).unwrap();
        fs::write(dir.join("HEAD"), "ref: refs/heads/main\n").unwrap();
        assert!(files_layout_without_remote_refs(root));
        for name in ["packed-refs", "commondir", "refs/remotes", "reftable"] {
            fs::write(dir.join(name), "").unwrap();
            assert!(!files_layout_without_remote_refs(root), "{name}");
            fs::remove_file(dir.join(name)).unwrap();
        }
        #[cfg(unix)]
        {
            std::os::unix::fs::symlink("absent", dir.join("refs/remotes")).unwrap();
            assert!(!files_layout_without_remote_refs(root));
        }
    }

    #[test]
    fn target_is_local_exact_and_pinned_across_forks() {
        let tmp = tempfile::tempdir().unwrap();
        let root = tmp.path();
        let run = |args: &[&str]| {
            let output = std::process::Command::new("git")
                .current_dir(root)
                .args(args)
                .env_clear()
                .env("PATH", std::env::var_os("PATH").unwrap())
                .env("HOME", root)
                .env("GIT_CONFIG_NOSYSTEM", "1")
                .env("GIT_AUTHOR_NAME", "test")
                .env("GIT_COMMITTER_NAME", "test")
                .env("GIT_AUTHOR_EMAIL", "test@example.invalid")
                .env("GIT_COMMITTER_EMAIL", "test@example.invalid")
                .output()
                .unwrap();
            assert!(output.status.success(), "{args:?} {output:?}");
            String::from_utf8(output.stdout).unwrap().trim().to_string()
        };
        run(&["init", "-q", "-b", "main"]);
        let tree = run(&["write-tree"]);
        let base = run(&["commit-tree", &tree, "-m", "base"]);
        let tip = run(&["commit-tree", &tree, "-p", &base, "-m", "tip"]);
        let fork = run(&["commit-tree", &tree, "-p", &base, "-m", "fork"]);
        run(&["update-ref", LOCAL_MAIN, &base]);
        assert_eq!(
            Target::resolve(root, None).relation(&base),
            BaseRelation::Same
        );
        run(&["remote", "add", "origin", "unused"]);
        run(&["update-ref", "refs/heads/origin/main", &tip]);
        let mut missing = Target::resolve(root, None);
        assert_eq!(missing.reference, ORIGIN_MAIN);
        assert!(matches!(
            missing.relation(&base),
            BaseRelation::Unknown { .. }
        ));
        run(&["symbolic-ref", ORIGIN_HEAD, "refs/remotes/origin/unfetched"]);
        let dangling = Target::resolve(root, None);
        assert_eq!(dangling.reference, "refs/remotes/origin/unfetched");
        assert_eq!(dangling.oid, None);
        run(&["symbolic-ref", "--delete", ORIGIN_HEAD]);
        run(&["update-ref", ORIGIN_MAIN, &tip]);
        run(&["pack-refs", "--all", "--prune"]);
        assert_eq!(Target::resolve(root, None).oid.as_ref(), Some(&tip));
        let mut pinned = Target::resolve(root, None);
        run(&["update-ref", ORIGIN_MAIN, &fork]);
        assert_eq!(pinned.relation(&base), BaseRelation::Behind { behind: 1 });
        assert_eq!(
            pinned.relation(&fork),
            BaseRelation::Diverged {
                ahead: 1,
                behind: 1
            }
        );
        assert_eq!(
            Target::resolve(root, None).relation(&fork),
            BaseRelation::Same
        );
        // A non-breaking space is a legal final ref byte sequence.
        let trunk = "refs/remotes/origin/main\u{a0}";
        run(&["symbolic-ref", ORIGIN_HEAD, trunk]);
        assert!(Target::resolve(root, None).oid.is_none());
        run(&["update-ref", trunk, &base]);
        assert_eq!(
            Target::resolve(root, None).relation(&fork),
            BaseRelation::Ahead { ahead: 1 }
        );
        assert_eq!(
            Target::resolve(root, Some(ORIGIN_MAIN)).relation(&fork),
            BaseRelation::Same
        );
        let local = "refs/heads/main\u{a0}";
        run(&["update-ref", local, &tip]);
        run(&["symbolic-ref", "HEAD", local]);
        assert_eq!(crate::current_head(root).unwrap(), tip);
        run(&["pack-refs", "--all", "--prune"]);
        assert_eq!(crate::current_head(root).unwrap(), tip);
        for bad in [
            "origin/main",
            "refs/heads/main~1",
            "refs/remotes/origin",
            "--help",
        ] {
            assert!(Target::resolve(root, Some(bad)).oid.is_none());
        }
    }
}
