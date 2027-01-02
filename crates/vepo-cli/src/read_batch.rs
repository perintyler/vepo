//! A byte-exact snapshot for clients that already own a compiler or parser.
//! Reuse authenticated base files within this request. Equal bytes need not mean equal diagnostics.
use anyhow::{ensure, Context, Result};
use serde::Serialize;
use std::collections::{BTreeMap, HashSet};
use std::io::{self, Write};
use std::path::Path;
use vepo_core::{HashId, OpKind, VepoStore};
use vepo_direct::{source::Leaf, PinnedRepo};

#[derive(Serialize)]
struct Batch {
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

fn collect(root: &Path, deltas: Vec<String>, paths: Vec<String>) -> Result<Batch> {
    ensure!(
        deltas.len().saturating_mul(paths.len()) <= 4096,
        "read-batch accepts at most 4096 revision-path pairs"
    );
    for id in &deltas {
        ensure!(
            id.len() == 64
                && id
                    .bytes()
                    .all(|b| b.is_ascii_hexdigit() && !b.is_ascii_uppercase()),
            "expected full lowercase 64-hex Delta IDs"
        );
    }
    for path in &paths {
        ensure!(
            vepo_core::validate_rel_path(path)? == *path && !vepo_core::is_slot_marker_path(path),
            "invalid source path: {path:?}"
        );
    }

    let store = VepoStore::open_readonly(root.join(".vepo"))?;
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
    for id in deltas {
        // Retain the source during projection. Never block publication on stdout.
        let _guard = store.acquire_pub_lock()?;
        let delta_id = HashId(id);
        let delta = store.get_delta(&delta_id)?;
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

pub fn run(root: &Path, deltas: Vec<String>, paths: Vec<String>) -> Result<()> {
    let batch = collect(root, deltas, paths)?;
    let mut out = io::BufWriter::new(io::stdout().lock());
    serde_json::to_writer(&mut out, &batch)?;
    writeln!(out)?;
    out.flush()?;
    Ok(())
}
