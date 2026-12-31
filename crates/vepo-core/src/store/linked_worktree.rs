//! A linked Git worktree (`git worktree add`) has no vepo store of its own: the store is a
//! directory of one checkout, not of the Git repository. This finds the main checkout's store so
//! "not initialized" can say where the store is. It never redirects a command to that store:
//! commands read `HEAD`, the index and the working tree of the checkout they run in.

use std::fs;
use std::path::{Path, PathBuf};

/// The main checkout of the repository `dir` is a linked Git worktree of, if that checkout has a
/// vepo store and `dir` does not.
///
/// `None` for a main checkout, a Slot (its `.git` is a directory), a submodule (no `commondir`),
/// a worktree of a bare repository, a directory that is not a checkout, and anything unreadable.
pub fn main_checkout_with_store(dir: &Path) -> Option<PathBuf> {
    if has_store(dir) {
        return None;
    }
    let dot_git = dir.join(".git");
    if !dot_git.is_file() {
        return None;
    }
    let raw = fs::read_to_string(&dot_git).ok()?;
    let git_dir = raw.lines().next()?.trim().strip_prefix("gitdir:")?.trim();
    if git_dir.is_empty() {
        return None;
    }
    let git_dir = dir.join(git_dir);
    let common = fs::read_to_string(git_dir.join("commondir")).ok()?;
    let common = common.trim();
    if common.is_empty() {
        return None;
    }
    let common = fs::canonicalize(git_dir.join(common)).ok()?;
    if common.file_name()? != ".git" {
        return None;
    }
    let main = common.parent()?;
    let here = fs::canonicalize(dir).ok()?;
    (main != here && has_store(main)).then(|| main.to_path_buf())
}

fn has_store(dir: &Path) -> bool {
    dir.join(".vepo").join("vepo.db").is_file()
}

#[cfg(test)]
mod tests {
    use super::*;

    /// The files Git writes for `git worktree add`, with `commondir` as given.
    fn link(main: &Path, worktree: &Path, name: &str, commondir: &str) {
        let git_dir = main.join(".git").join("worktrees").join(name);
        fs::create_dir_all(&git_dir).unwrap();
        fs::create_dir_all(worktree).unwrap();
        fs::write(git_dir.join("commondir"), commondir).unwrap();
        fs::write(
            worktree.join(".git"),
            format!("gitdir: {}\n", git_dir.display()),
        )
        .unwrap();
    }

    fn init_store(dir: &Path) {
        fs::create_dir_all(dir.join(".vepo")).unwrap();
        fs::write(dir.join(".vepo").join("vepo.db"), b"").unwrap();
    }

    #[test]
    fn linked_worktree_names_the_main_checkout_only_when_it_has_a_store() {
        let tmp = tempfile::tempdir().unwrap();
        let main = tmp.path().join("main");
        let wt = tmp.path().join("wt");
        link(&main, &wt, "wt", "../..\n");
        assert_eq!(main_checkout_with_store(&wt), None);

        init_store(&main);
        assert_eq!(
            main_checkout_with_store(&wt),
            Some(fs::canonicalize(&main).unwrap())
        );
        assert_eq!(main_checkout_with_store(&main), None);

        init_store(&wt);
        assert_eq!(main_checkout_with_store(&wt), None);
    }

    #[test]
    fn absolute_commondir_and_relative_gitdir_resolve() {
        let tmp = tempfile::tempdir().unwrap();
        let main = tmp.path().join("main");
        let wt = tmp.path().join("wt");
        link(&main, &wt, "wt", &main.join(".git").display().to_string());
        fs::write(wt.join(".git"), "gitdir: ../main/.git/worktrees/wt\n").unwrap();
        init_store(&main);
        assert_eq!(
            main_checkout_with_store(&wt),
            Some(fs::canonicalize(&main).unwrap())
        );
    }

    #[test]
    fn other_layouts_have_no_main_checkout() {
        let tmp = tempfile::tempdir().unwrap();
        let root = tmp.path();

        // Not a checkout, and a path that does not exist.
        assert_eq!(main_checkout_with_store(root), None);
        assert_eq!(main_checkout_with_store(&root.join("missing")), None);

        // A Slot or main checkout: `.git` is a directory, even one holding `commondir`.
        let slot = root.join("slot");
        fs::create_dir_all(slot.join(".git")).unwrap();
        fs::write(slot.join(".git").join("commondir"), "../../main/.git").unwrap();
        assert_eq!(main_checkout_with_store(&slot), None);

        // A submodule: `gitdir:` without `commondir`.
        let sub = root.join("super").join("sub");
        fs::create_dir_all(&sub).unwrap();
        fs::create_dir_all(root.join("super/.git/modules/sub")).unwrap();
        fs::write(sub.join(".git"), "gitdir: ../.git/modules/sub\n").unwrap();
        init_store(&root.join("super"));
        assert_eq!(main_checkout_with_store(&sub), None);

        // A worktree of a bare repository: the common dir is not a checkout's `.git`.
        let bare = root.join("bare.git");
        let bare_wt = root.join("bare-wt");
        let git_dir = bare.join("worktrees").join("bare-wt");
        fs::create_dir_all(&git_dir).unwrap();
        fs::create_dir_all(&bare_wt).unwrap();
        fs::write(git_dir.join("commondir"), "../..\n").unwrap();
        fs::write(
            bare_wt.join(".git"),
            format!("gitdir: {}\n", git_dir.display()),
        )
        .unwrap();
        init_store(root);
        assert_eq!(main_checkout_with_store(&bare_wt), None);

        // Malformed or dangling `.git` files.
        for (i, text) in ["", "gitdir:", "nonsense", "gitdir: /nonexistent/x\n"]
            .iter()
            .enumerate()
        {
            let odd = root.join(format!("odd-{i}"));
            fs::create_dir_all(&odd).unwrap();
            fs::write(odd.join(".git"), text).unwrap();
            assert_eq!(main_checkout_with_store(&odd), None);
        }
    }
}
