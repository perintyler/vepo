//! A saved Git commit covers every unchanged path (including tree membership).
//! Hash changes to observed files and directory membership. This avoids an
//! allowlist of "build inputs" and includes negative lookups, directory globs
//! and new files without having to predict what the next invocation may read.
use super::{check_cancelled, run_attempt, select, Artifact, Transfer};
use crate::diagnostic::{self, Diagnostic, Request};
use std::{
    collections::BTreeSet,
    fs,
    io::{Read, Write},
    path::Path,
};
use vepo_core::{VepoConfig, VepoStore};

use anyhow::{ensure, Context, Result};
use vepo_direct::{
    source::{self, Kind, Leaf},
    VirtualView,
};

/// For deterministic, sandboxed producers only. The installation record binds
/// the executable hashes, platform, input times, filters and package image.
/// The caller must still validate it on every consumer and reject drafts.
fn key(
    observed: &BTreeSet<String>,
    view: &VirtualView<'_>,
    installation: &str,
    command: &[String],
    destination: &str,
    readonly: &[String],
) -> Result<String> {
    let base = view.base_oid().context("build needs a pinned Git base")?;
    ensure!(
        crate::mac_skeleton::is_full_git_oid(base) && view.delta_id().is_some(),
        "build needs a saved Delta"
    );
    let mut hash = recipe(base, installation, command, destination, readonly)?;
    // touched_paths is ordered by the VirtualView BTreeMap. Include tombstones
    // even for paths absent at base, as these can affect destination admission.
    for path in view.touched_paths() {
        ensure!(
            vepo_core::validate_rel_path(&path)? == path,
            "noncanonical build input {path}"
        );
        let top = path.split('/').next().unwrap();
        if top != "sdk" && !observed.contains("") && !observed.contains(top) {
            continue;
        }
        let leaf = view.leaf(&path)?;
        // A listing of an ancestor cannot observe a content-only edit
        // below it. Require a regular Git file with unchanged mode and no
        // lookup of the leaf. Always include additions, removals and links
        // in a probed subtree, even when the old lookup missed a parent.
        if top != "sdk" && !observed.contains(&path) {
            if let Leaf::File(_, executable) = &leaf {
                if source::base_kind(view.repo_root(), Some(base), &path)?
                    == Kind::File(*executable)
                {
                    continue;
                }
            }
        }
        add_leaf(&mut hash, &path, leaf);
    }
    Ok(hash.finalize().to_string())
}

fn recipe(
    base: &str,
    installation: &str,
    command: &[String],
    destination: &str,
    readonly: &[String],
) -> Result<blake3::Hasher> {
    // Bump when changing sandbox, projection or build semantics.
    let mut hash = blake3::Hasher::new_derive_key("vepo.pnpm.build.v2");
    hash.update(&serde_json::to_vec(&(
        base,
        installation,
        command,
        destination,
        readonly,
    ))?);
    Ok(hash)
}

fn add_leaf(hash: &mut blake3::Hasher, path: &str, leaf: Leaf) {
    let (tag, data) = match leaf {
        Leaf::Absent => (0, Vec::new()),
        Leaf::File(data, false) => (1, data),
        Leaf::File(data, true) => (2, data),
        Leaf::Link(data) => (3, data),
    };
    hash.update(&(path.len() as u64).to_le_bytes());
    hash.update(path.as_bytes());
    hash.update(&[tag]);
    hash.update(blake3::hash(&data).as_bytes());
}

const DEST: &str = "sdk/dist";

#[derive(serde::Serialize, serde::Deserialize)]
struct Record {
    producer: String,
    observed: BTreeSet<String>,
    key: String,
}

fn read(path: &Path) -> Result<Option<(Record, Artifact)>> {
    let file = match fs::File::open(path) {
        Err(e) if e.kind() == std::io::ErrorKind::NotFound => return Ok(None),
        other => other?,
    };
    let mut bytes = Vec::new();
    file.take(200 << 20).read_to_end(&mut bytes)?;
    ensure!(
        bytes.len() >= 32 && bytes.len() < 200 << 20,
        "invalid SDK cache length"
    );
    let (digest, body) = bytes.split_at(32);
    ensure!(
        blake3::hash(body).as_bytes() == digest,
        "damaged SDK build cache"
    );
    let split = body
        .iter()
        .position(|b| *b == b'\n')
        .context("missing SDK build metadata")?;
    let record: Record = serde_json::from_slice(&body[..split])?;
    let artifact = Artifact::decode(&body[split + 1..])?;
    ensure!(artifact.path() == DEST, "wrong SDK output");
    Ok(Some((record, artifact)))
}

fn publish(
    path: &Path,
    record: &Record,
    artifact: &Artifact,
    cancellation: Option<&super::AtomicBool>,
) -> Result<()> {
    let mut bytes = serde_json::to_vec(record)?;
    bytes.push(b'\n');
    bytes.extend(artifact.encode()?);
    let mut tmp = tempfile::NamedTempFile::new_in(path.parent().unwrap())?;
    tmp.write_all(blake3::hash(&bytes).as_bytes())?;
    tmp.write_all(&bytes)?;
    tmp.as_file().sync_all()?;
    check_cancelled(cancellation)?;
    tmp.persist(path)?;
    Ok(())
}

/// One rolling entry per installation. Hold the writer lock only through
/// retirement and publication. Concurrent consumers own their decoded bytes.
pub fn run_sdk(root: &Path, store: &VepoStore, request: Request<'_>) -> Result<Diagnostic> {
    run_sdk_configured(root, store, request, &VepoConfig::load(root))
}

pub(crate) fn run_sdk_configured(
    root: &Path,
    store: &VepoStore,
    request: Request<'_>,
    cfg: &VepoConfig,
) -> Result<Diagnostic> {
    // Reject a malformed consumer before invoking its producer.
    super::validate_command(request.command)?;
    let id = request
        .installation
        .context("SDK builds require a frozen installation")?;
    ensure!(
        id.len() == 64 && id.bytes().all(|b| b.is_ascii_hexdigit()),
        "invalid installation ID"
    );
    ensure!(
        !request.capture && request.draft_token.is_none(),
        "SDK builds require saved revisions and --no-capture"
    );
    ensure!(
        !crate::lease_client::lease_sock_path(root, request.target).try_exists()?,
        "active lease on SDK target"
    );
    let selected = select(root, store, request.target, None)?;
    let expected = selected.delta.id.as_str();
    let view = VirtualView::for_delta(root, &selected.delta, store.cas());
    let command = ["node".into(), "sdk/scripts/build.mjs".into()];
    let opts = crate::MountOpts::for_run(
        cfg,
        expected,
        "virtual",
        crate::RunIntent::Diagnostic,
        request.readonly.clone(),
    );
    let make_key = |observed: &BTreeSet<String>| {
        key(observed, &view, id, &command, DEST, &opts.readonly_paths)
    };
    // The pinned FUSE tool volume has distinct metadata and mount semantics.
    let cache = store.vepo_dir().join(if super::pin_requested()? {
        "sdk-builds-pinned"
    } else {
        "sdk-builds"
    });
    fs::create_dir_all(&cache)?;
    let path = cache.join(id);
    let lock = fs::File::options()
        .create(true)
        .truncate(false)
        .write(true)
        .open(path.with_extension("lock"))?;
    loop {
        check_cancelled(request.cancellation)?;
        match lock.try_lock() {
            Ok(()) => break,
            Err(fs::TryLockError::WouldBlock) => {
                std::thread::sleep(std::time::Duration::from_millis(25))
            }
            Err(fs::TryLockError::Error(e)) => return Err(e.into()),
        }
    }
    let hit = match read(&path)? {
        Some((record, artifact)) if record.key == make_key(&record.observed)? => {
            Some((record.producer, artifact))
        }
        _ => None,
    };
    let reused = hit.is_some();
    let (producer, artifact) = if let Some(hit) = hit {
        hit
    } else {
        let (result, sealed) = diagnostic::produce(
            root,
            store,
            Request {
                target: expected,
                command: &command,
                readonly: request.readonly.clone(),
                ..request
            },
            cfg,
            DEST,
        )?;
        let Some(artifact) = sealed else {
            anyhow::bail!(
                "SDK build failed for {expected} installation={id} attempt={} exit={}\n{}{}",
                result.receipt.attempt,
                result.exec.exit_code,
                result.exec.stdout,
                result.exec.stderr
            );
        };
        let record = Record {
            producer: expected.to_owned(),
            observed: artifact.observed.clone(),
            key: make_key(&artifact.observed)?,
        };
        check_cancelled(request.cancellation)?;
        publish(&path, &record, &artifact, request.cancellation)?;
        (record.producer, artifact)
    };
    drop(lock);
    run_attempt(
        root,
        store,
        request,
        cfg,
        |id| id.map(str::to_owned),
        Transfer::Consume {
            artifact: &artifact,
            producer: &producer,
            current: Some((expected, reused)),
        },
    )
    .map(|(result, _)| result)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn all_overlay_entries_affect_the_key() -> Result<()> {
        let seed = recipe("base", "deps", &["build".into()], "dist", &[])?;
        let digest = |path, leaf| {
            let mut hash = seed.clone();
            add_leaf(&mut hash, path, leaf);
            hash.finalize()
        };
        let path = "previously-unknown/input";
        let keys = [
            seed.finalize(),
            digest(path, Leaf::Absent),
            digest(path, Leaf::File(vec![], false)),
            digest(path, Leaf::File(vec![1], false)),
            digest(path, Leaf::File(vec![1], true)),
            digest(path, Leaf::Link(vec![1])),
            digest("another/input", Leaf::File(vec![1], false)),
        ];
        for (i, key) in keys.iter().enumerate() {
            assert!(!keys[..i].contains(key));
        }
        Ok(())
    }

    #[test]
    fn recipe_binds_argument_boundaries_and_build_context() -> Result<()> {
        let cmd = ["build".into(), "sdk".into()];
        let seed = recipe("base", "deps", &cmd, "dist", &[])?.finalize();
        for other in [
            recipe("other", "deps", &cmd, "dist", &[])?,
            recipe("base", "other", &cmd, "dist", &[])?,
            recipe("base", "deps", &["build sdk".into()], "dist", &[])?,
            recipe("base", "deps", &cmd, "other", &[])?,
            recipe("base", "deps", &cmd, "dist", &["sdk".into()])?,
        ] {
            assert_ne!(seed, other.finalize());
        }
        Ok(())
    }
}
