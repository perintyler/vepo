//! Transition an idle native directory under its pool lock. A dirty marker
//! fences interrupted work. No fallback may rebuild over a failed preflight.
use crate::reconcile::source::LeafEntry as _;
use crate::reconcile::{native, source, source::Leaf, Entry};
use crate::ProjectError;
use std::collections::{BTreeMap, BTreeSet, HashSet};
use std::fs;
use std::os::unix::fs::MetadataExt;
use std::path::Path;

type Result<T> = std::result::Result<T, ProjectError>;
pub(super) type Entries = BTreeMap<String, Entry>;

fn refuse(reason: impl Into<String>) -> ProjectError {
    ProjectError::Backend(reason.into())
}

// Keep the old list of applied paths readable. A list alone cannot prove
// what was left at those paths, or which incarnation of slot-N wrote it.
#[derive(serde::Serialize, serde::Deserialize)]
struct Retained {
    base: String,
    root: (u64, u64),
    marker: (u64, u64),
    entries: Entries,
}

fn identity(path: &Path) -> Result<(u64, u64)> {
    let m = path.symlink_metadata()?;
    Ok((m.dev(), m.ino()))
}

pub(super) fn remember(slot: &Path, base: &str, paths: &[&str], snapshot: &Entries) -> Result<()> {
    let marker = slot.join(".vepo-slot-applied");
    let record = slot.with_extension("applied.json");
    if paths.is_empty() {
        for p in [marker, record] {
            match fs::remove_file(p) {
                Ok(()) => (),
                Err(e) if e.kind() == std::io::ErrorKind::NotFound => (),
                Err(e) => return Err(e.into()),
            }
        }
        return Ok(());
    }
    let mut entries = Entries::new();
    for &path in paths {
        if path.trim() != path || path.contains(['\n', '\r']) {
            return Err(refuse(format!("cannot retain Slot path {path:?}")));
        }
        let actual = native::working(slot, path)?;
        if snapshot
            .get(path)
            .is_some_and(|expected| *expected != actual)
        {
            return Err(refuse(format!("Slot changed after capture: {path}")));
        }
        entries.insert(path.to_owned(), actual);
    }
    let tmp = tempfile::NamedTempFile::new_in(slot)?;
    fs::write(tmp.path(), paths.join("\n"))?;
    tmp.persist(&marker).map_err(|e| e.error)?;
    let retained = Retained {
        base: base.to_owned(),
        root: identity(slot)?,
        marker: identity(&marker)?,
        entries,
    };
    let tmp =
        tempfile::NamedTempFile::new_in(slot.parent().ok_or_else(|| refuse("invalid pool path"))?)?;
    serde_json::to_writer(tmp.as_file(), &retained).map_err(|e| refuse(e.to_string()))?;
    tmp.persist(record).map_err(|e| e.error)?;
    Ok(())
}

fn retained(slot: &Path, base: &str) -> Result<Entries> {
    let marker = slot.join(".vepo-slot-applied");
    let record = slot.with_extension("applied.json");
    match (marker.try_exists()?, record.try_exists()?) {
        (false, false) => return Ok(Entries::new()),
        (true, true) => (),
        _ => {
            return Err(refuse(
                "missing retained Slot metadata, retry in a fresh Slot",
            ))
        }
    }
    if !marker.symlink_metadata()?.is_file() || !record.symlink_metadata()?.is_file() {
        return Err(refuse("invalid retained Slot metadata"));
    }
    let saved: Retained =
        serde_json::from_slice(&fs::read(record)?).map_err(|e| refuse(e.to_string()))?;
    if saved.base != base
        || saved.root != identity(slot)?
        || saved.marker != identity(&marker)?
        || !fs::read_to_string(marker)?
            .lines()
            .eq(saved.entries.keys().map(String::as_str))
    {
        return Err(refuse("retained paths belong to a different Slot or base"));
    }
    verify(slot, &saved.entries)?;
    Ok(saved.entries)
}

pub(super) fn verify(slot: &Path, expected: &Entries) -> Result<()> {
    for (p, entry) in expected {
        if native::working(slot, p)? != *entry {
            return Err(refuse(format!(
                "unexpected Slot contents at {p} in {}",
                slot.display()
            )));
        }
    }
    Ok(())
}

pub(super) fn advance(
    repo: &Path,
    slot: &Path,
    old: &str,
    new: &str,
    changed: &[String],
    keep: &HashSet<String>,
) -> Result<Entries> {
    let overlays = retained(slot, old)?;
    let mut paths: BTreeSet<_> = changed.iter().cloned().collect();
    paths.extend(overlays.keys().filter(|p| !keep.contains(*p)).cloned());
    if paths.is_empty() {
        return Ok(Entries::new());
    }

    // Refuse ambiguous case/normalization and file/directory transitions.
    // A clean retry can use a different root. Never prune an unknown tree.
    native::check_names(slot, paths.iter(), &BTreeSet::new())?;
    let repo = source::open_repo(repo).map_err(|e| refuse(e.to_string()))?;
    let previous = source::open_tree(&repo, old)?;
    let next = source::open_tree(&repo, new)?;
    // Keep only digests between passes, even for large changes.
    let mut updates = Vec::new();
    let mut expected = Entries::new();
    for path in paths {
        let before = match overlays.get(&path) {
            Some(entry) => *entry,
            None => source::read_leaf(&previous, &path)?.entry(),
        };
        let target = source::read_leaf(&next, &path)?;
        let after = target.entry();
        let actual = native::working(slot, &path)?;
        if actual != before && actual != after {
            return Err(refuse(format!("unexpected idle Slot edit at {path}")));
        }
        expected.insert(path.clone(), after);
        if actual != after {
            updates.push((path, actual));
        }
    }
    for (path, old) in updates {
        let target = source::read_leaf(&next, &path)?;
        native::replace_idle(slot, &path, old, &target)?;
        if matches!(target, Leaf::Absent) {
            super::prune_empty_parents(slot, &slot.join(path));
        }
        #[cfg(debug_assertions)]
        if std::env::var("VEPO_TEST_HOOKS").as_deref() == Ok("1")
            && std::env::var("VEPO_TEST_CRASH_ROLL_AFTER").as_deref() == Ok("1")
        {
            std::process::exit(86);
        }
    }
    verify(slot, &expected)?;
    // Retiring an untracked overlay is complete at this point. A later
    // named build may legitimately restore its own artifact at that path.
    // An actual Git deletion must stay absent through setup.
    let diff: HashSet<_> = changed.iter().collect();
    expected.retain(|path, entry| *entry != Entry::Absent || diff.contains(path));
    Ok(expected)
}

/// A one-shot run has a complete, revalidated observation. Never remove a
/// path first and then try to find the base, or follow a replaced parent.
pub(super) fn restore_captured(
    repo: &Path,
    slot: &Path,
    base: &str,
    changes: &Entries,
) -> Result<()> {
    let repo = source::open_repo(repo).map_err(|e| refuse(e.to_string()))?;
    let tree = source::open_tree(&repo, base)?;
    let mut expected = Entries::new();
    for path in changes.keys() {
        expected.insert(path.clone(), source::read_leaf(&tree, path)?.entry());
    }
    for (path, &old) in changes {
        if expected[path] == old {
            continue;
        }
        let target = source::read_leaf(&tree, path)?;
        native::replace_idle(slot, path, old, &target)?;
        if matches!(target, Leaf::Absent) {
            super::prune_empty_parents(slot, &slot.join(path));
        }
    }
    verify(slot, &expected)
}
