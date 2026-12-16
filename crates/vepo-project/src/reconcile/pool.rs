//! A pooled Slot has no live owner to decide what to do with a local edit.
//! Once a roll-forward starts its dirty marker protects it on interruption.
//! A preflight refusal quarantines it before the index can change.
use super::{native, Decision, Entry, PathState, Replacement};
use crate::ProjectError;
use rayon::prelude::*;
use std::collections::{BTreeMap, BTreeSet};
use std::fs;
use std::os::unix::fs::MetadataExt;
use std::path::Path;

// Keep the mount-time observations outside the checkout. Unmount may retain
// some overlay paths for incremental builds. A list of names alone cannot
// distinguish those known bytes from a later edit by an old shell.
type Retained = BTreeMap<String, Entry>;

pub(crate) fn remember(
    slot: &Path,
    base: &str,
    paths: &BTreeSet<String>,
) -> Result<(), ProjectError> {
    let file = slot.with_extension("retained.json");
    if paths.is_empty() {
        if file.try_exists()? {
            fs::remove_file(file)?;
        }
        return Ok(());
    }
    // A path we cannot fingerprint has no exemption on the next roll.
    let observed: Retained = paths
        .iter()
        .filter_map(|p| native::working(slot, p).ok().map(|e| (p.clone(), e)))
        .collect();
    let mut pending =
        tempfile::NamedTempFile::new_in(slot.parent().ok_or_else(|| refused("Slot"))?)?;
    serde_json::to_writer(&mut pending, &(base, observed))
        .map_err(|e| ProjectError::Backend(e.to_string()))?;
    pending.persist(file).map_err(|e| e.error)?;
    Ok(())
}

fn retained(slot: &Path, base: &str) -> Retained {
    let Ok(names) = fs::read_to_string(slot.join(".vepo-slot-applied")) else {
        return Retained::new();
    };
    let Ok(buf) = fs::read(slot.with_extension("retained.json")) else {
        return Retained::new();
    };
    let Ok((previous, mut entries)) = serde_json::from_slice::<(String, Retained)>(&buf) else {
        return Retained::new();
    };
    if previous != base {
        return Retained::new();
    }
    let keep: BTreeSet<_> = names.lines().collect();
    entries.retain(|p, _| keep.contains(p.as_str()));
    entries
}

fn identity(slot: &Path, path: &str) -> Option<(u64, u64)> {
    let m = slot.join(path).symlink_metadata().ok()?;
    (m.nlink() == 1 && !m.is_dir()).then_some((m.dev(), m.ino()))
}

use vepo_direct::GitTreeEntry;

fn refused(path: &str) -> ProjectError {
    ProjectError::Backend(format!("unexpected content or file type at {path}"))
}

fn entry(
    repo: &Path,
    base: &str,
    path: &str,
    leaf: &Option<GitTreeEntry>,
) -> Result<Entry, ProjectError> {
    Ok(match leaf {
        None => Entry::Absent,
        Some(GitTreeEntry::File { bytes, executable }) => Entry::file(bytes, *executable),
        Some(GitTreeEntry::Symlink { target }) => {
            // Tree diff names links as strings. Never install lossy target bytes.
            if vepo_direct::git_link_bytes(repo, base, path)?.as_deref() != Some(target.as_bytes())
            {
                return Err(refused(path));
            }
            Entry::link(target.as_bytes())
        }
        Some(GitTreeEntry::Submodule) => return Err(refused(path)),
    })
}

pub(crate) struct Roll {
    updates: BTreeMap<String, Replacement>,
    expected: Vec<Entry>,
}

pub(crate) fn preflight(
    repo: &Path,
    slot: &Path,
    old: &str,
    new: &str,
    paths: &[String],
    entries: &[Option<GitTreeEntry>],
) -> Result<Roll, ProjectError> {
    let previous = vepo_direct::read_entries_from_git_oid(repo, old, paths)
        .ok_or_else(|| ProjectError::Backend("cannot read the previous Slot base".into()))?;
    let removals: BTreeSet<_> = paths
        .iter()
        .zip(entries)
        .filter_map(|(p, e)| e.is_none().then_some(p.as_str()))
        .collect();
    let overlay = retained(slot, old);
    // Case/normalization-insensitive filesystems can report the new spelling
    // as present until the old spelling is removed. Inode identity, excluding
    // hardlinks, lets us plan that creation against the post-removal state.
    let removed_ids: BTreeSet<_> = removals.iter().filter_map(|p| identity(slot, p)).collect();
    let mut updates = BTreeMap::new();
    let mut expected = Vec::with_capacity(paths.len());
    for ((p, before), after) in paths.iter().zip(previous.iter()).zip(entries) {
        let a = match overlay.get(p) {
            Some(e) => *e,
            None => entry(repo, old, p, before)?,
        };
        let b = entry(repo, new, p, after)?;
        let blocked = p
            .match_indices('/')
            .any(|(i, _)| removals.contains(&p[..i]));
        let alias = !blocked
            && a == Entry::Absent
            && b != Entry::Absent
            && identity(slot, p).is_some_and(|id| removed_ids.contains(&id));
        let disk = if alias || blocked {
            // A file-to-directory swap. The blocking parent has its own
            // removal precondition. Do not read through it before removal.
            Entry::Absent
        } else if a == Entry::Absent && slot.join(p).symlink_metadata().is_ok_and(|m| m.is_dir()) {
            // A directory-to-file swap can remove only accounted-for leaves.
            // Even a single ignored local file must stop the entire batch.
            for item in walkdir::WalkDir::new(slot.join(p)).follow_links(false) {
                let item = item.map_err(|_| refused(p))?;
                if item.file_type().is_dir() {
                    continue;
                }
                let rel = item
                    .path()
                    .strip_prefix(slot)
                    .ok()
                    .and_then(Path::to_str)
                    .ok_or_else(|| refused(p))?;
                if !removals.contains(rel) {
                    return Err(refused(rel));
                }
            }
            Entry::Absent
        } else {
            native::working(slot, p)?
        };
        match PathState::managed(a, disk, b).decide() {
            Ok(Decision::Replace(update)) => {
                updates.insert(p.clone(), update);
            }
            Ok(Decision::Current) => (),
            Ok(Decision::Preserve) | Err(_) => return Err(refused(p)),
        }
        expected.push(b);
    }
    Ok(Roll { updates, expected })
}

impl Roll {
    pub(crate) fn apply(
        &self,
        slot: &Path,
        paths: &[String],
        entries: &[Option<GitTreeEntry>],
    ) -> Result<(), ProjectError> {
        // Deletions first, including the old leaves of a directory swap.
        for (path, change) in &self.updates {
            if change.target != Entry::Absent {
                continue;
            }
            native::replace_pool_leaf(slot, path, *change, None)?;
            crate::mac_skeleton::prune_empty_parents(slot, &slot.join(path));
        }
        let write = |(p, leaf): (&String, &Option<GitTreeEntry>)| -> Result<(), ProjectError> {
            let Some(leaf) = leaf else { return Ok(()) };
            let Some(change) = self.updates.get(p) else {
                return Ok(());
            };
            if change.expected == Entry::Absent
                && slot.join(p).symlink_metadata().is_ok_and(|m| m.is_dir())
            {
                // Only remove empty directories. A new entry after planning
                // aborts reuse and keeps the dirty marker.
                for item in walkdir::WalkDir::new(slot.join(p))
                    .contents_first(true)
                    .follow_links(false)
                {
                    let item = item.map_err(|_| refused(p))?;
                    if !item.file_type().is_dir() {
                        return Err(refused(p));
                    }
                    fs::remove_dir(item.path())?;
                }
            }
            native::replace_pool_leaf(slot, p, *change, Some(leaf))
        };
        if paths.len() >= 64 {
            paths
                .par_iter()
                .zip(entries.par_iter())
                .try_for_each(write)?;
        } else {
            paths.iter().zip(entries.iter()).try_for_each(write)?;
        }
        // A deletion can now be a directory, or be hidden behind a new
        // parent leaf. Both were checked before the replacement phase.
        for (path, expected) in paths.iter().zip(&self.expected) {
            if *expected != Entry::Absent && native::working(slot, path)? != *expected {
                return Err(refused(path));
            }
        }
        Ok(())
    }
}
