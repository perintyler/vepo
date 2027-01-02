//! A byte-exact snapshot for clients that already own a compiler or parser.
//! Reuse authenticated base files within this request. Equal bytes need not mean equal diagnostics.
use crate::{source::Leaf, PinnedRepo};
use anyhow::{ensure, Context, Result};
use serde::Serialize;
use std::collections::{BTreeMap, HashSet};
use std::path::Path;
use vepo_core::{Delta, GcGuard, HashId, OpKind, VepoStore};

/// Ordered file snapshots and a single copy of each distinct payload.
#[derive(Serialize)]
pub struct Batch {
    paths: Vec<String>,
    revisions: Vec<Revision>,
    blobs: BTreeMap<HashId, Content>,
}

#[derive(Serialize)]
struct Revision {
    delta_id: HashId,
    files: Vec<File>,
}

#[derive(Clone, Serialize)]
struct File {
    digest: HashId,
    executable: bool,
}

#[derive(Serialize)]
#[serde(untagged)]
enum Content {
    Text(String),
    Binary(Vec<u8>),
}

fn check_size(count: usize, paths: &[String]) -> Result<()> {
    ensure!(
        count.saturating_mul(paths.len()) <= 4096,
        "read-batch accepts at most 4096 revision-path pairs"
    );
    Ok(())
}

fn open(root: &Path, paths: &[String]) -> Result<VepoStore> {
    for path in paths {
        ensure!(
            vepo_core::validate_rel_path(path)? == *path && !vepo_core::is_slot_marker_path(path),
            "invalid source path: {path:?}"
        );
    }
    Ok(VepoStore::open_repo_readonly(root)?)
}

// Saved revisions carry their own guard through projection. Retained children
// share the caller's group guard, acquired before loading the parent and pages.
fn project(
    root: &Path,
    store: &VepoStore,
    paths: Vec<String>,
    deltas: impl ExactSizeIterator<Item = Result<(Delta, Option<GcGuard>)>>,
) -> Result<Batch> {
    let repo = PinnedRepo::open(root)?;
    let mut revisions = Vec::with_capacity(deltas.len());
    let mut blobs = BTreeMap::new();
    let mut remaining = 64usize * 1024 * 1024;
    let mut charge = |len| -> Result<()> {
        remaining = remaining
            .checked_sub(len)
            .context("read-batch exceeds 64 MiB before deduplication")?;
        Ok(())
    };
    let requested: HashSet<_> = paths.iter().map(String::as_str).collect();
    let mut bases = BTreeMap::new();
    for source in deltas {
        let (delta, _guard) = source?;
        let delta_id = delta.id.clone();
        ensure!(!delta.has_conflicts(), "unresolved conflicts in {delta_id}");
        let mut view = repo.view(&delta, store.cas())?;
        // Every revision still authenticates its Git root and checks its
        // namespace. Only untouched paths read the identical base leaf.
        let base: &mut BTreeMap<&str, (File, usize)> =
            bases.entry(delta.base.git_oid.clone()).or_default();
        let mut touched = HashSet::new();
        for op in &delta.ops {
            if requested.contains(op.path.as_str()) {
                touched.insert(op.path.as_str());
            }
            if let OpKind::RenameFile { from } = &op.op {
                if requested.contains(from.as_str()) {
                    touched.insert(from.as_str());
                }
            }
        }
        let mut files = Vec::with_capacity(paths.len());
        for path in &paths {
            let untouched = !touched.contains(path.as_str());
            if untouched {
                if let Some((file, len)) = base.get(path.as_str()) {
                    charge(*len)?;
                    files.push(file.clone());
                    continue;
                }
            }
            let Leaf::File(bytes, executable) = view
                .leaf(path)
                .with_context(|| format!("reading {path:?} in {delta_id}"))?
            else {
                anyhow::bail!("expected a regular file at {path:?} in {delta_id}");
            };
            let len = bytes.len();
            charge(len)?;
            let digest = HashId::from_bytes(&bytes);
            blobs
                .entry(digest.clone())
                .or_insert_with(|| match String::from_utf8(bytes) {
                    Ok(text) => Content::Text(text),
                    Err(err) => Content::Binary(err.into_bytes()),
                });
            let file = File { digest, executable };
            if untouched {
                base.insert(path.as_str(), (file.clone(), len));
            }
            files.push(file);
        }
        revisions.push(Revision { delta_id, files });
    }
    Ok(Batch {
        paths,
        revisions,
        blobs,
    })
}

/// Read regular files from saved revisions identified by full Delta IDs.
pub fn saved(root: &Path, deltas: Vec<String>, paths: Vec<String>) -> Result<Batch> {
    check_size(deltas.len(), &paths)?;
    for id in &deltas {
        ensure!(
            id.len() == 64
                && id
                    .bytes()
                    .all(|b| b.is_ascii_hexdigit() && !b.is_ascii_uppercase()),
            "expected full lowercase 64-hex Delta IDs"
        );
    }
    let store = open(root, &paths)?;
    let revisions = deltas.into_iter().map(|id| {
        let guard = store.acquire_pub_lock()?;
        Ok((store.get_delta(&HashId(id))?, Some(guard)))
    });
    project(root, &store, paths, revisions)
}

/// A batch with its retained parent and variant names in request order.
#[derive(Serialize)]
pub struct GroupBatch {
    group: String,
    parent_delta_id: HashId,
    names: Vec<String>,
    #[serde(flatten)]
    batch: Batch,
}

/// Read retained variants without promoting them. The group stays pinned
/// through projection and can be released before the result is serialized.
pub fn group(
    root: &Path,
    group: String,
    names: Vec<String>,
    paths: Vec<String>,
) -> Result<GroupBatch> {
    ensure!(
        !names.is_empty() && !paths.is_empty(),
        "expected variant names and paths"
    );
    check_size(names.len(), &paths)?;
    let mut seen = HashSet::new();
    for name in &names {
        ensure!(seen.insert(name.as_str()), "duplicate variant: {name}");
    }
    let store = open(root, &paths)?;
    let (parent_delta_id, batch) = {
        let _guard = store.acquire_pub_lock()?;
        let (parent, rows) = store.load_variant_group_matching(&group, |n| seen.contains(n))?;
        let mut children: BTreeMap<_, _> = rows.into_iter().collect();
        let revisions = names.iter().map(|name| {
            let child = children
                .remove(name)
                .with_context(|| format!("unknown variant: {name}"))?;
            Ok((child, None))
        });
        // Retained alternatives often project different edits onto the same
        // source. Share only base extractions within this preview request.
        let batch =
            vepo_lift::ts_lift::with_variant_cache(|| project(root, &store, paths, revisions))?;
        (parent, batch)
    };
    Ok(GroupBatch {
        group,
        parent_delta_id,
        names,
        batch,
    })
}
