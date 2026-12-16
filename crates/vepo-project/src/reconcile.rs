//! Pure preflight for a guarded Slot transition. No reads, writes or ref moves.
//!
//! Feed this the union of the incoming diff and locally changed paths. Previous
//! means the view actually installed (including a rebased checkpoint's lifted
//! state), not necessarily today's ref. Supply independent working tree and
//! index observations. A watcher gap requires a rescan. Do not infer absence
//! from a failed read, or a clean index from a clean working tree.
//!
//! The backend must check ancestors without following links, include affected
//! descendants and guard against races. File/directory swaps and unsupported
//! types require a separate plan. Before applying anything, journal the pinned
//! views and expected entries. Revalidate each precondition, replace leaves
//! without following symlinks, and verify the result before publishing the new
//! baseline. A refusal invalidates the entire transition, including fallbacks.
//! This plan grants no permission to reset the index or prune directories.

#[cfg(unix)]
pub mod native;
#[cfg(unix)]
pub(crate) mod pool;

use std::collections::{BTreeMap, BTreeSet};
use vepo_core::{is_slot_marker_path, validate_rel_path};

/// Hash raw bytes, including the exact target bytes of a symlink.
#[derive(Debug, Clone, Copy, PartialEq, Eq, serde::Serialize, serde::Deserialize)]
pub enum Entry {
    Absent,
    File {
        #[serde(with = "hash")]
        content: blake3::Hash,
        executable: bool,
    },
    Symlink {
        #[serde(with = "hash")]
        target: blake3::Hash,
    },
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Ownership {
    /// Source paths, including newly managed paths with a previously absent entry.
    Managed,
    /// Ignored outputs, synced host files, or other explicitly preserved paths.
    Protected,
    Unknown,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Index {
    /// No local staging relative to the expected index, or no index in this backend.
    Clean,
    Staged,
    Unknown,
}

/// None means unreadable, unsupported or otherwise uncertain. Only
/// Some(Entry::Absent) is evidence of absence.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct PathState {
    pub previous: Option<Entry>,
    pub target: Option<Entry>,
    pub working: Option<Entry>,
    pub ownership: Ownership,
    pub index: Index,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Replacement {
    pub expected: Entry,
    pub target: Entry,
}

#[derive(Debug, Default, PartialEq, Eq)]
pub struct Plan<'a> {
    /// Creates, edits and deletions. A deletion has an absent target.
    pub updates: BTreeMap<&'a str, Replacement>,
    /// Local exceptions to retain, including staged changes on untouched paths.
    pub preserved: BTreeSet<&'a str>,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Reason<'a> {
    InvalidPath,
    Overlap(&'a str),
    Unknown,
    Protected,
    Staged,
    Diverged,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Refusal<'a> {
    pub path: &'a str,
    pub reason: Reason<'a>,
}

fn valid_path(path: &str) -> bool {
    // Protect metadata regardless of the direction of case folding used
    // by the backend (and even if an alias was supplied in the raw path).
    validate_rel_path(path).as_deref() == Ok(path)
        && !path
            .split('/')
            .any(|part| part.eq_ignore_ascii_case(".git") || part.eq_ignore_ascii_case(".vepo"))
        && !is_slot_marker_path(
            &path
                .split('/')
                .next()
                .unwrap_or_default()
                .to_ascii_lowercase(),
        )
}

/// Also used by the lease to report all pending conflicts in a single error.
pub fn diverged(previous: Entry, working: Entry, target: Entry) -> bool {
    previous != target && working != previous && working != target
}

impl Entry {
    pub fn file(bytes: &[u8], executable: bool) -> Self {
        Self::File {
            content: blake3::hash(bytes),
            executable,
        }
    }

    pub fn link(target: &[u8]) -> Self {
        Self::Symlink {
            target: blake3::hash(target),
        }
    }
}

#[derive(Debug, PartialEq, Eq)]
pub enum Decision {
    Current,
    Preserve,
    Replace(Replacement),
}

impl PathState {
    /// The caller has established ownership and separately guarded the index.
    pub fn managed(previous: Entry, working: Entry, target: Entry) -> Self {
        Self {
            previous: Some(previous),
            working: Some(working),
            target: Some(target),
            ownership: Ownership::Managed,
            index: Index::Clean,
        }
    }

    /// Per-leaf contract shared by lease sync, workspace switching and
    /// incremental pool reuse. Each caller owns its directory shape checks.
    pub fn decide(self) -> Result<Decision, Reason<'static>> {
        let (Some(previous), Some(target), Some(working)) =
            (self.previous, self.target, self.working)
        else {
            return Err(Reason::Unknown);
        };
        if self.ownership == Ownership::Unknown || self.index == Index::Unknown {
            return Err(Reason::Unknown);
        }
        if previous == target {
            return Ok(if working != target || self.index == Index::Staged {
                Decision::Preserve
            } else {
                Decision::Current
            });
        }
        if self.ownership == Ownership::Protected {
            return Err(Reason::Protected);
        }
        if self.index == Index::Staged {
            return Err(Reason::Staged);
        }
        if diverged(previous, working, target) {
            return Err(Reason::Diverged);
        }
        if working == target {
            return Ok(Decision::Current);
        }
        Ok(Decision::Replace(Replacement {
            expected: working,
            target,
        }))
    }
}

/// Decide a batch atomically. The backend supplies a filesystem comparison key
/// for a relative path, preserving separators and folding aliases to the same
/// spelling (including reserved names). Return None if equivalence is unknown.
/// On native volumes, an identity key requires a separate filesystem
/// alias probe before accepting the plan.
pub fn plan<'a>(
    paths: &'a BTreeMap<String, PathState>,
    path_key: impl Fn(&str) -> Option<String>,
) -> Result<Plan<'a>, Refusal<'a>> {
    let mut names = BTreeMap::new();
    let mut plan = Plan::default();
    for (name, state) in paths {
        let path = name.as_str();
        let refuse = |reason| Refusal { path, reason };
        if !valid_path(path) {
            return Err(refuse(Reason::InvalidPath));
        }
        let key = path_key(path).ok_or_else(|| refuse(Reason::Unknown))?;
        if !valid_path(&key) || key.matches('/').count() != path.matches('/').count() {
            return Err(refuse(Reason::InvalidPath));
        }
        if let Some(other) = names.insert(key, path) {
            return Err(refuse(Reason::Overlap(other)));
        }

        match state.decide().map_err(refuse)? {
            Decision::Replace(update) => {
                plan.updates.insert(path, update);
            }
            Decision::Preserve => {
                plan.preserved.insert(path);
            }
            Decision::Current => {}
        }
    }

    // The input and filesystem keys need not sort in the same order.
    // Even distinct leaves cannot faithfully materialize differently spelled
    // parent directories if the volume aliases them, e.g. Src/a and src/b.
    let mut directories = BTreeMap::new();
    for (key, &path) in &names {
        for ((i, _), (j, _)) in key.match_indices('/').zip(path.match_indices('/')) {
            let (dir_key, spelling) = (&key[..i], &path[..j]);
            if let Some(&ancestor) = names.get(dir_key) {
                return Err(Refusal {
                    path,
                    reason: Reason::Overlap(ancestor),
                });
            }
            if let Some(other) = directories.insert(dir_key, spelling) {
                if spelling != other {
                    return Err(Refusal {
                        path,
                        reason: Reason::Overlap(other),
                    });
                }
            }
        }
    }
    Ok(plan)
}

mod hash {
    use serde::{Deserialize, Deserializer, Serialize, Serializer};

    pub fn serialize<S: Serializer>(hash: &blake3::Hash, serializer: S) -> Result<S::Ok, S::Error> {
        hash.as_bytes().serialize(serializer)
    }

    pub fn deserialize<'de, D: Deserializer<'de>>(
        deserializer: D,
    ) -> Result<blake3::Hash, D::Error> {
        <[u8; 32]>::deserialize(deserializer).map(blake3::Hash::from_bytes)
    }
}

#[cfg(test)]
mod tests;
