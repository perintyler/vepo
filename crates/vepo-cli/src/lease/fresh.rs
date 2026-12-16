//! A live owner keeps its root. On explicit release, inventory even entries
//! missed by the watcher and Git. A failed terminal check leaves a dirty root.
use super::*;
use std::os::unix::fs::MetadataExt;
use vepo_project::local_files::DisposableRule;

pub(super) struct Root {
    dir: fs::File,
    git: fs::File,
}

pub(super) type Files = BTreeMap<String, Entry>;

impl Root {
    pub(super) fn open(path: &Path) -> Result<Self> {
        let held = Self {
            dir: fs::File::open(path)?,
            git: fs::File::open(path.join(".git"))?,
        };
        held.check(path)?;
        Ok(held)
    }

    fn check(&self, path: &Path) -> Result<()> {
        for (fd, p) in [(&self.dir, path.to_owned()), (&self.git, path.join(".git"))] {
            let old = fd.metadata()?;
            let new = p.symlink_metadata()?;
            if !new.is_dir() || old.dev() != new.dev() || old.ino() != new.ino() {
                bail!("Slot directory changed at {}", p.display());
            }
        }
        Ok(())
    }

    pub(super) fn inventory(&self, path: &Path, rule: &DisposableRule<'_>) -> Result<Files> {
        self.check(path)?;
        let refs = git_out(path, &["for-each-ref", "--format=%(refname)"])
            .context("cannot inspect private Git refs")?;
        if !refs.is_empty() {
            bail!("Private Git refs at {}. Save and remove branches, tags or stashes before release: {}",path.display(),String::from_utf8_lossy(&refs));
        }
        let mut files = Files::new();
        let mut dirs = vec![path.to_owned()];
        while let Some(dir) = dirs.pop() {
            for child in fs::read_dir(dir)? {
                let child = child?;
                let p = child.path();
                let rel = p
                    .strip_prefix(path)?
                    .to_str()
                    .context("non-UTF-8 Slot path. Rename before release")?;
                if rel == ".git" || vepo_core::is_slot_marker_path(rel) {
                    continue;
                }
                if rel == "target"
                    && fs::read_link(&p).ok().as_deref()
                        == Some(&path.join(".git/vepo-cache/cargo"))
                {
                    continue;
                }
                if validate_rel_path(rel)? != rel {
                    bail!("unrepresentable Slot path {rel:?}")
                }
                if child.file_type()?.is_dir() {
                    if !rule.skips_whole_dir(rel) {
                        dirs.push(p)
                    }
                } else if !rule.is_disposable(rel) {
                    files.insert(rel.to_owned(), native::working(path, rel)?);
                }
            }
        }
        Ok(files)
    }

    pub(super) fn retire(
        &self,
        path: &Path,
        rule: &DisposableRule<'_>,
        expected: &Files,
    ) -> Result<()> {
        if self.inventory(path, rule)? != *expected {
            bail!("late Slot edits retained at {}", path.display());
        }
        vepo_project::slot_head::check_slot_index(path)?;
        let parent = path.parent().context("missing pool")?;
        let retired = parent.join(format!(".retire-{}", vepo_core::events::new_op_id()));
        fs::create_dir(&retired)?;
        let detached = retired.join("closed");
        fs::rename(path, &detached)?;
        self.check(&detached)?;
        vepo_project::mac_skeleton::remove_dir_all_one_fs(&detached)?;
        fs::remove_dir(retired)?;
        Ok(())
    }
}

// A failed scan must never be interpreted as an empty set. Compare the
// complete Git + Delta inventory, including absent entries and ignored names.
pub(super) fn changes(
    root: &Path,
    repo_root: &Path,
    store: &VepoStore,
    cur: &Delta,
    files: &Files,
) -> Result<BTreeSet<String>> {
    let repo = native::open_repo(repo_root)?;
    let base = native::Base::open(&repo, &cur.base.git_oid, store.cas())?;
    let tree = git_out(
        repo_root,
        &[
            "--no-replace-objects",
            "ls-tree",
            "-r",
            "-z",
            &cur.base.git_oid,
        ],
    )
    .context("cannot enumerate Slot base")?;
    let ops = group_ops(&cur.ops);
    let mut paths: BTreeSet<_> = files.keys().chain(ops.keys()).cloned().collect();
    for raw in tree.split(|b| *b == 0).filter(|r| !r.is_empty()) {
        let (mode, name) = std::str::from_utf8(raw)?
            .split_once('\t')
            .context("invalid Git tree entry")?;
        if mode.starts_with("160000 ") {
            let p = root.join(name);
            if !p.symlink_metadata()?.is_dir() || fs::read_dir(&p)?.next().is_some() {
                bail!("submodule {name} must remain empty. Preserve its contents before release");
            }
            continue;
        }
        paths.insert(name.to_owned());
    }
    let mut changed = BTreeSet::new();
    for p in paths {
        let expected = base
            .project(&p, ops.get(&p).map_or(&[], Vec::as_slice))?
            .entry();
        if !files.contains_key(&p) && native::working(root, &p)? != Entry::Absent {
            bail!("source path {p} is in an excluded directory. Recover before release");
        }
        if files.get(&p).copied().unwrap_or(Entry::Absent) != expected {
            changed.insert(p);
        }
    }
    Ok(changed)
}
