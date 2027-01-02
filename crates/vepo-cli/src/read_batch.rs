//! A byte-exact snapshot for clients that already own a compiler or parser.
//! Deduplicate transport only. Equal bytes need not mean equal diagnostics.
use anyhow::{ensure, Context, Result};
use serde::Serialize;
use std::collections::BTreeMap;
use std::io::{self, Write};
use std::path::Path;
use vepo_core::{HashId, VepoStore};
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

#[derive(Serialize)]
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
    for id in deltas {
        // Retain the source during projection. Never block publication on stdout.
        let _guard = store.acquire_pub_lock()?;
        let delta_id = HashId(id);
        let delta = store.get_delta(&delta_id)?;
        ensure!(!delta.has_conflicts(), "unresolved conflicts in {delta_id}");
        let mut view = repo.view(&delta, store.cas())?;
        let mut files = Vec::with_capacity(paths.len());
        for path in &paths {
            let Leaf::File(bytes, executable) = view
                .leaf(path)
                .with_context(|| format!("reading {path:?} in {delta_id}"))?
            else {
                anyhow::bail!("expected a regular file at {path:?} in {delta_id}");
            };
            remaining = remaining
                .checked_sub(bytes.len())
                .context("read-batch exceeds 64 MiB before deduplication")?;
            let digest = HashId::from_bytes(&bytes);
            blobs
                .entry(digest.clone())
                .or_insert_with(|| match String::from_utf8(bytes) {
                    Ok(text) => Content::Text(text),
                    Err(err) => Content::Binary(err.into_bytes()),
                });
            files.push(File { digest, executable });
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
