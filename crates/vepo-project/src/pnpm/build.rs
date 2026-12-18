//! A saved Git commit covers every unchanged path (including tree membership).
//! Hash changes to observed files and directory membership. This avoids an
//! allowlist of "build inputs" and includes negative lookups, directory globs
//! and new files without having to predict what the next invocation may read.
use super::{check_cancelled, run_attempt, select, Artifact, Transfer};
use crate::diagnostic::{Diagnostic, Request};
use std::{
    collections::BTreeSet,
    fs,
    io::{ErrorKind, Read, Write},
    path::{Path, PathBuf},
};
use vepo_core::{VepoConfig, VepoStore};

use anyhow::{ensure, Context, Result};
use vepo_direct::{
    source::{self, Kind, Leaf},
    VirtualView,
};

pub(crate) struct BuildSpec {
    pub(crate) command: Vec<String>,
    pub(crate) destination: String,
    pub(crate) always_keyed_prefixes: Vec<String>,
}

fn is_hex64(value: &str) -> bool {
    value.len() == 64 && value.bytes().all(|b| b.is_ascii_hexdigit())
}

fn is_always_keyed(path: &str, always_keyed_prefixes: &[String]) -> bool {
    let rel = Path::new(path);
    always_keyed_prefixes
        .iter()
        .any(|prefix| !prefix.is_empty() && rel.starts_with(prefix))
}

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
    always_keyed_prefixes: &[String],
) -> Result<String> {
    let base = view.base_oid().context("build needs a pinned Git base")?;
    ensure!(
        crate::mac_skeleton::is_full_git_oid(base) && view.delta_id().is_some(),
        "build needs a saved Delta"
    );
    let mut hash = recipe(
        base,
        installation,
        command,
        destination,
        readonly,
        always_keyed_prefixes,
    )?;
    // touched_paths is ordered by the VirtualView BTreeMap. Include tombstones
    // even for paths absent at base, as these can affect destination admission.
    for path in view.touched_paths() {
        ensure!(
            vepo_core::validate_rel_path(&path)? == path,
            "noncanonical build input {path}"
        );
        let always_keyed = is_always_keyed(&path, always_keyed_prefixes);
        let top = path.split('/').next().unwrap();
        if !always_keyed && !observed.contains("") && !observed.contains(top) {
            continue;
        }
        let leaf = view.leaf(&path)?;
        // A listing of an ancestor cannot observe a content-only edit
        // below it. Require a regular Git file with unchanged mode and no
        // lookup of the leaf. Always include additions, removals and links
        // in a probed subtree, even when the old lookup missed a parent.
        if !always_keyed && !observed.contains(&path) {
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
    always_keyed_prefixes: &[String],
) -> Result<blake3::Hasher> {
    // Bump when changing sandbox, projection or build semantics.
    let mut hash = blake3::Hasher::new_derive_key("vepo.pnpm.build.v4");
    hash.update(&serde_json::to_vec(&(
        base,
        installation,
        command,
        destination,
        readonly,
        always_keyed_prefixes,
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
const MAX_BLOB_BYTES: u64 = 200 << 20;

fn encode_sealed_json<T: serde::Serialize>(value: &T) -> Result<(Vec<u8>, String)> {
    let body = serde_json::to_vec(value)?;
    let digest = blake3::hash(&body);
    let mut envelope = Vec::with_capacity(32 + body.len());
    envelope.extend_from_slice(digest.as_bytes());
    envelope.extend_from_slice(&body);
    Ok((envelope, digest.to_hex().to_string()))
}

fn decode_sealed_json<T: serde::de::DeserializeOwned>(
    bytes: &[u8],
    expected_hex: Option<&str>,
) -> Option<T> {
    if bytes.len() < 32 {
        return None;
    }
    let (stored_hash, body) = bytes.split_at(32);
    let actual_hash = blake3::hash(body);
    if stored_hash != actual_hash.as_bytes() {
        return None;
    }
    if let Some(expected) = expected_hex {
        if actual_hash.to_hex().as_str() != expected {
            return None;
        }
    }
    serde_json::from_slice(body).ok()
}

#[derive(Clone, Debug, PartialEq, Eq, serde::Serialize, serde::Deserialize)]
struct ActionRecord {
    producer: String,
    observed: BTreeSet<String>,
    key: String,
    artifact_digest: String,
}

#[derive(Clone, Debug, PartialEq, Eq, serde::Serialize, serde::Deserialize)]
struct TraceRecord {
    recipe_digest: String,
    observed: BTreeSet<String>,
}

/// Multi-variant content-addressed build store under `.vepo/sdk-builds/<installation_id>/`:
/// - `blobs/<artifact_digest>`: immutable deduplicated `Artifact::encode()` payloads
/// - `records/<key>.json`: immutable action records mapping an action key to a blob digest
/// - `traces/<observed_hash>.json`: index of observed-input sets enabling lock-free lookups
/// - `inflight/<variant_key>.lock`: per-variant singleflight lock on cache misses
struct BuildCache {
    root: PathBuf,
}

impl BuildCache {
    fn new(root: PathBuf) -> Self {
        Self { root }
    }

    fn blobs_dir(&self) -> PathBuf {
        self.root.join("blobs")
    }

    fn records_dir(&self) -> PathBuf {
        self.root.join("records")
    }

    fn traces_dir(&self) -> PathBuf {
        self.root.join("traces")
    }

    fn inflight_dir(&self) -> PathBuf {
        self.root.join("inflight")
    }

    fn ensure_root_dir(&self) -> Result<()> {
        if self.root.is_file() {
            let _ = fs::remove_file(&self.root);
        }
        fs::create_dir_all(&self.root)?;
        Ok(())
    }

    fn read_blob(&self, digest: &str, destination: &str) -> Result<Option<Artifact>> {
        if !is_hex64(digest) {
            return Ok(None);
        }
        let path = self.blobs_dir().join(digest);
        let file = match fs::File::open(path) {
            Err(e) if e.kind() == ErrorKind::NotFound => return Ok(None),
            other => other?,
        };
        let mut bytes = Vec::new();
        file.take(MAX_BLOB_BYTES).read_to_end(&mut bytes)?;
        if bytes.len() as u64 >= MAX_BLOB_BYTES {
            return Ok(None);
        }
        let artifact = match Artifact::decode(&bytes) {
            Ok(a) => a,
            Err(_) => return Ok(None),
        };
        if artifact.digest() != digest || artifact.path() != destination {
            return Ok(None);
        }
        Ok(Some(artifact))
    }

    /// Lock-free cache lookup across all published trace/record variants.
    fn lookup(
        &self,
        recipe_digest: &str,
        destination: &str,
        make_key: impl Fn(&BTreeSet<String>) -> Result<String>,
    ) -> Result<Option<(String, Artifact)>> {
        let entries = match fs::read_dir(self.traces_dir()) {
            Err(e) if matches!(e.kind(), ErrorKind::NotFound | ErrorKind::NotADirectory) => {
                return Ok(None);
            }
            other => other?,
        };
        let mut trace_paths: Vec<PathBuf> = entries
            .filter_map(|e| e.ok().map(|entry| entry.path()))
            .filter(|p| {
                p.extension().and_then(|ext| ext.to_str()) == Some("json")
                    && p.file_stem()
                        .and_then(|stem| stem.to_str())
                        .is_some_and(is_hex64)
            })
            .collect();
        trace_paths.sort();

        for trace_path in trace_paths {
            let Some(trace_stem) = trace_path.file_stem().and_then(|s| s.to_str()) else {
                continue;
            };
            let trace_bytes = match fs::read(&trace_path) {
                Ok(b) => b,
                Err(e) if e.kind() == ErrorKind::NotFound => continue,
                Err(e) => return Err(e.into()),
            };
            let Some(trace) = decode_sealed_json::<TraceRecord>(&trace_bytes, Some(trace_stem))
            else {
                continue;
            };
            if trace.recipe_digest != recipe_digest {
                continue;
            }
            let candidate_key = make_key(&trace.observed)?;
            if !is_hex64(&candidate_key) {
                continue;
            }
            let record_path = self.records_dir().join(format!("{candidate_key}.json"));
            let record_bytes = match fs::read(&record_path) {
                Ok(b) => b,
                Err(e) if e.kind() == ErrorKind::NotFound => continue,
                Err(e) => return Err(e.into()),
            };
            let Some(record) = decode_sealed_json::<ActionRecord>(&record_bytes, None) else {
                continue;
            };
            if record.key != candidate_key {
                continue;
            }
            // Always re-verify the action record's key against its own observed set.
            if make_key(&record.observed)? != record.key {
                continue;
            }
            if let Some(artifact) = self.read_blob(&record.artifact_digest, destination)? {
                return Ok(Some((record.producer, artifact)));
            }
        }
        Ok(None)
    }

    /// Atomically publish immutable blob -> action record -> trace index.
    /// Strict ordering ensures lock-free readers never observe dangling references.
    fn publish(
        &self,
        recipe_digest: &str,
        record: &ActionRecord,
        artifact: &Artifact,
        cancellation: Option<&super::AtomicBool>,
    ) -> Result<()> {
        ensure!(is_hex64(artifact.digest()), "invalid artifact digest");
        ensure!(is_hex64(&record.key), "invalid action key");
        ensure!(
            record.artifact_digest == artifact.digest(),
            "action record digest mismatch"
        );
        self.ensure_root_dir()?;
        let blobs_dir = self.blobs_dir();
        let records_dir = self.records_dir();
        let traces_dir = self.traces_dir();
        fs::create_dir_all(&blobs_dir)?;
        fs::create_dir_all(&records_dir)?;
        fs::create_dir_all(&traces_dir)?;

        // 1. Content-addressed blob (deduplicated across variants; replace if corrupt).
        let blob_path = blobs_dir.join(artifact.digest());
        let existing_blob_ok = self
            .read_blob(artifact.digest(), artifact.path())?
            .is_some();
        if !existing_blob_ok {
            let encoded = artifact.encode()?;
            let mut tmp = tempfile::NamedTempFile::new_in(&blobs_dir)?;
            tmp.write_all(&encoded)?;
            tmp.as_file().sync_all()?;
            check_cancelled(cancellation)?;
            match tmp.persist_noclobber(&blob_path) {
                Ok(_) => {}
                Err(e) if e.error.kind() == ErrorKind::AlreadyExists => {
                    if self
                        .read_blob(artifact.digest(), artifact.path())?
                        .is_none()
                    {
                        e.file.persist(&blob_path).map_err(|err| err.error)?;
                    }
                }
                Err(e) => return Err(e.error.into()),
            }
        }

        // 2. Immutable action record (BLAKE3 integrity-sealed).
        let record_path = records_dir.join(format!("{}.json", record.key));
        let (record_bytes, _) = encode_sealed_json(record)?;
        let mut tmp = tempfile::NamedTempFile::new_in(&records_dir)?;
        tmp.write_all(&record_bytes)?;
        tmp.as_file().sync_all()?;
        check_cancelled(cancellation)?;
        tmp.persist(&record_path)?;

        // 3. Observed-input trace index for lock-free lookups (BLAKE3 integrity-sealed; replace if corrupt).
        let trace = TraceRecord {
            recipe_digest: recipe_digest.to_owned(),
            observed: record.observed.clone(),
        };
        let (trace_bytes, trace_hash) = encode_sealed_json(&trace)?;
        let trace_path = traces_dir.join(format!("{trace_hash}.json"));
        let existing_trace_ok = fs::read(&trace_path)
            .ok()
            .and_then(|b| decode_sealed_json::<TraceRecord>(&b, Some(&trace_hash)))
            .is_some_and(|existing| existing == trace);
        if !existing_trace_ok {
            let mut tmp = tempfile::NamedTempFile::new_in(&traces_dir)?;
            tmp.write_all(&trace_bytes)?;
            tmp.as_file().sync_all()?;
            check_cancelled(cancellation)?;
            match tmp.persist_noclobber(&trace_path) {
                Ok(_) => {}
                Err(e) if e.error.kind() == ErrorKind::AlreadyExists => {
                    let still_valid = fs::read(&trace_path)
                        .ok()
                        .and_then(|b| decode_sealed_json::<TraceRecord>(&b, Some(&trace_hash)))
                        .is_some_and(|existing| existing == trace);
                    if !still_valid {
                        e.file.persist(&trace_path).map_err(|err| err.error)?;
                    }
                }
                Err(e) => return Err(e.error.into()),
            }
        }
        Ok(())
    }

    fn lock_inflight(
        &self,
        variant_key: &str,
        cancellation: Option<&super::AtomicBool>,
    ) -> Result<fs::File> {
        ensure!(is_hex64(variant_key), "invalid inflight lock key");
        self.ensure_root_dir()?;
        let inflight_dir = self.inflight_dir();
        fs::create_dir_all(&inflight_dir)?;
        let lock = fs::File::options()
            .create(true)
            .truncate(false)
            .write(true)
            .open(inflight_dir.join(format!("{variant_key}.lock")))?;
        loop {
            check_cancelled(cancellation)?;
            match lock.try_lock() {
                Ok(()) => return Ok(lock),
                Err(fs::TryLockError::WouldBlock) => {
                    std::thread::sleep(std::time::Duration::from_millis(25))
                }
                Err(fs::TryLockError::Error(e)) => return Err(e.into()),
            }
        }
    }
}

/// Multi-variant, content-addressed build cache with lock-free reads and
/// per-variant singleflight locking on misses.
pub(crate) fn run_cached_build(
    root: &Path,
    store: &VepoStore,
    request: Request<'_>,
    spec: BuildSpec,
    cfg: &VepoConfig,
) -> Result<Diagnostic> {
    super::validate_command(request.command)?;
    let id = request
        .installation
        .context("SDK builds require a frozen installation")?;
    ensure!(is_hex64(id), "invalid installation ID");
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
    let base = view.base_oid().context("build needs a pinned Git base")?;
    let opts = crate::MountOpts::for_run(
        cfg,
        expected,
        "virtual",
        crate::RunIntent::Diagnostic,
        request.readonly.clone(),
    );
    let recipe_digest = recipe(
        base,
        id,
        &spec.command,
        &spec.destination,
        &opts.readonly_paths,
        &spec.always_keyed_prefixes,
    )?
    .finalize()
    .to_hex()
    .to_string();
    let make_key = |observed: &BTreeSet<String>| {
        key(
            observed,
            &view,
            id,
            &spec.command,
            &spec.destination,
            &opts.readonly_paths,
            &spec.always_keyed_prefixes,
        )
    };
    // Pinned tool mounts have distinct metadata and mount semantics.
    let namespace = if super::pin_requested()? {
        "sdk-builds-pinned"
    } else {
        "sdk-builds"
    };
    let cache = BuildCache::new(store.vepo_dir().join(namespace).join(id));

    // Lock-free cache-hit read path: never blocks on unrelated builds.
    let (producer, artifact, reused) = if let Some((producer, artifact)) =
        cache.lookup(&recipe_digest, &spec.destination, make_key)?
    {
        (producer, artifact, true)
    } else {
        // Per-variant singleflight lock keyed by recipe + always-keyed inputs.
        let variant_key = make_key(&BTreeSet::new())?;
        let lock = cache.lock_inflight(&variant_key, request.cancellation)?;
        let hit = cache.lookup(&recipe_digest, &spec.destination, make_key)?;
        let outcome = if let Some((producer, artifact)) = hit {
            (producer, artifact, true)
        } else {
            let ignored = vec!["node_modules/".to_owned()];
            let (result, sealed) = run_attempt(
                root,
                store,
                Request {
                    target: expected,
                    command: &spec.command,
                    readonly: request.readonly.clone(),
                    ..request
                },
                cfg,
                |id| id.map(str::to_owned),
                Transfer::ProduceWith {
                    path: &spec.destination,
                    always_keyed_prefixes: &spec.always_keyed_prefixes,
                    ignored_prefixes: &ignored,
                },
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
            let record = ActionRecord {
                producer: expected.to_owned(),
                observed: artifact.observed.clone(),
                key: make_key(&artifact.observed)?,
                artifact_digest: artifact.digest().to_owned(),
            };
            check_cancelled(request.cancellation)?;
            cache.publish(&recipe_digest, &record, &artifact, request.cancellation)?;
            (record.producer, artifact, false)
        };
        drop(lock);
        outcome
    };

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

/// Build and cache `sdk/dist` for the frozen installation, then run the consumer command.
pub fn run_sdk(root: &Path, store: &VepoStore, request: Request<'_>) -> Result<Diagnostic> {
    run_sdk_configured(root, store, request, &VepoConfig::load(root))
}

pub(crate) fn run_sdk_configured(
    root: &Path,
    store: &VepoStore,
    request: Request<'_>,
    cfg: &VepoConfig,
) -> Result<Diagnostic> {
    run_cached_build(
        root,
        store,
        request,
        BuildSpec {
            command: vec!["node".into(), "sdk/scripts/build.mjs".into()],
            destination: DEST.into(),
            always_keyed_prefixes: vec!["sdk".into()],
        },
        cfg,
    )
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::vfs_engine::{VfsEngine, ROOT_INO};

    fn make_artifact(destination: &str, body: &[u8]) -> Result<Artifact> {
        let tmp = tempfile::tempdir()?;
        let parent = Path::new(destination).parent().unwrap_or(Path::new(""));
        if !parent.as_os_str().is_empty() {
            fs::create_dir_all(tmp.path().join(parent))?;
        }
        let cas = vepo_core::CasStore::open(tmp.path().join(".vepo/objects"))?;
        let view = VirtualView::new(tmp.path(), &[], &cas);
        let mut engine = VfsEngine::new(tmp.path(), "test", "v", &view, None, false, vec![])?;
        engine.require_artifact_destination(destination)?;
        let mut cur_ino = ROOT_INO;
        for component in parent.components() {
            let name = component.as_os_str().to_str().unwrap();
            cur_ino = engine.lookup(cur_ino, name)?.ino;
        }
        let leaf = Path::new(destination)
            .file_name()
            .unwrap()
            .to_str()
            .unwrap();
        let dir_ino = engine.mkdir(cur_ino, leaf, 0o755)?.ino;
        let file_ino = engine.create_file(dir_ino, "bundle.js", 0o644)?.ino;
        engine.write(file_ino, 0, body)?;
        engine.seal_artifact(destination)
    }

    #[test]
    fn all_overlay_entries_affect_the_key() -> Result<()> {
        let seed = recipe("base", "deps", &["build".into()], "dist", &[], &[])?;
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
        let seed = recipe("base", "deps", &cmd, "dist", &[], &["sdk".into()])?.finalize();
        for other in [
            recipe("other", "deps", &cmd, "dist", &[], &["sdk".into()])?,
            recipe("base", "other", &cmd, "dist", &[], &["sdk".into()])?,
            recipe(
                "base",
                "deps",
                &["build sdk".into()],
                "dist",
                &[],
                &["sdk".into()],
            )?,
            recipe("base", "deps", &cmd, "other", &[], &["sdk".into()])?,
            recipe(
                "base",
                "deps",
                &cmd,
                "dist",
                &["sdk".into()],
                &["sdk".into()],
            )?,
            recipe("base", "deps", &cmd, "dist", &[], &["core".into()])?,
        ] {
            assert_ne!(seed, other.finalize());
        }
        Ok(())
    }

    #[test]
    fn protected_file_modes_invalidate_pre_v4_builds() -> Result<()> {
        let cmd = ["node".into(), "sdk/scripts/build.mjs".into()];
        let readonly = ["producer/src".into()];
        let prefixes = ["sdk".into()];
        // A v3 producer could observe writable mode bits on protected source.
        let mut old = blake3::Hasher::new_derive_key("vepo.pnpm.build.v3");
        old.update(&serde_json::to_vec(&(
            "base", "deps", &cmd, DEST, &readonly, &prefixes,
        ))?);
        let previous = old.finalize().to_hex().to_string();
        let current = recipe("base", "deps", &cmd, DEST, &readonly, &prefixes)?
            .finalize()
            .to_hex()
            .to_string();
        let tmp = tempfile::tempdir()?;
        let cache = BuildCache::new(tmp.path().join("inst"));
        let artifact = make_artifact(DEST, b"0644")?;
        let record = ActionRecord {
            producer: "old".into(),
            observed: BTreeSet::new(),
            key: previous.clone(),
            artifact_digest: artifact.digest().to_owned(),
        };
        cache.publish(&previous, &record, &artifact, None)?;
        let lookup = |digest: &str| cache.lookup(digest, DEST, |_| Ok(previous.clone()));
        assert!(lookup(&previous)?.is_some());
        assert!(lookup(&current)?.is_none());
        Ok(())
    }

    #[test]
    fn multi_variant_cache_coexistence_without_thrashing() -> Result<()> {
        let tmp = tempfile::tempdir()?;
        let cache = BuildCache::new(tmp.path().join("inst"));
        let recipe_digest = blake3::hash(b"recipe-1").to_hex().to_string();

        let art_a = make_artifact("sdk/dist", b"variant-a-bytes")?;
        let art_b = make_artifact("sdk/dist", b"variant-b-bytes")?;
        assert_ne!(art_a.digest(), art_b.digest());

        let obs_a: BTreeSet<String> = ["tsconfig.json".into()].into_iter().collect();
        let obs_b: BTreeSet<String> = ["tsconfig.json".into(), "extra.json".into()]
            .into_iter()
            .collect();

        let key_a = blake3::hash(b"variant-a-key").to_hex().to_string();
        let key_b = blake3::hash(b"variant-b-key").to_hex().to_string();

        let rec_a = ActionRecord {
            producer: "delta-a".into(),
            observed: obs_a.clone(),
            key: key_a.clone(),
            artifact_digest: art_a.digest().to_owned(),
        };
        let rec_b = ActionRecord {
            producer: "delta-b".into(),
            observed: obs_b.clone(),
            key: key_b.clone(),
            artifact_digest: art_b.digest().to_owned(),
        };

        cache.publish(&recipe_digest, &rec_a, &art_a, None)?;
        cache.publish(&recipe_digest, &rec_b, &art_b, None)?;

        // Both variants coexist and are independently retrievable lock-free.
        let hit_a = cache
            .lookup(&recipe_digest, "sdk/dist", |obs| {
                Ok(if obs == &obs_a {
                    key_a.clone()
                } else {
                    blake3::hash(b"miss-a").to_hex().to_string()
                })
            })?
            .expect("variant A must remain cached after variant B is published");
        assert_eq!(hit_a.0, "delta-a");
        assert_eq!(hit_a.1.digest(), art_a.digest());

        let hit_b = cache
            .lookup(&recipe_digest, "sdk/dist", |obs| {
                Ok(if obs == &obs_b {
                    key_b.clone()
                } else {
                    blake3::hash(b"miss-b").to_hex().to_string()
                })
            })?
            .expect("variant B must be cached");
        assert_eq!(hit_b.0, "delta-b");
        assert_eq!(hit_b.1.digest(), art_b.digest());

        // Different recipe digest must not match.
        let other_recipe = blake3::hash(b"recipe-2").to_hex().to_string();
        assert!(cache
            .lookup(&other_recipe, "sdk/dist", |_| Ok(key_a.clone()))?
            .is_none());
        Ok(())
    }

    #[test]
    fn content_addressed_blob_deduplication() -> Result<()> {
        let tmp = tempfile::tempdir()?;
        let cache = BuildCache::new(tmp.path().join("inst"));
        let recipe_digest = blake3::hash(b"recipe-dedup").to_hex().to_string();

        // Two distinct action keys producing byte-identical artifacts.
        let art_1 = make_artifact("sdk/dist", b"identical-output")?;
        let art_2 = make_artifact("sdk/dist", b"identical-output")?;
        assert_eq!(art_1.digest(), art_2.digest());

        let obs_1: BTreeSet<String> = ["a.ts".into()].into_iter().collect();
        let obs_2: BTreeSet<String> = ["b.ts".into()].into_iter().collect();
        let key_1 = blake3::hash(b"key-1").to_hex().to_string();
        let key_2 = blake3::hash(b"key-2").to_hex().to_string();

        cache.publish(
            &recipe_digest,
            &ActionRecord {
                producer: "delta-1".into(),
                observed: obs_1.clone(),
                key: key_1.clone(),
                artifact_digest: art_1.digest().to_owned(),
            },
            &art_1,
            None,
        )?;
        cache.publish(
            &recipe_digest,
            &ActionRecord {
                producer: "delta-2".into(),
                observed: obs_2.clone(),
                key: key_2.clone(),
                artifact_digest: art_2.digest().to_owned(),
            },
            &art_2,
            None,
        )?;

        // Exactly ONE blob file on disk, while BOTH action records exist.
        let blobs: Vec<_> = fs::read_dir(cache.blobs_dir())?
            .filter_map(|e| e.ok())
            .collect();
        let records: Vec<_> = fs::read_dir(cache.records_dir())?
            .filter_map(|e| e.ok())
            .collect();
        assert_eq!(
            blobs.len(),
            1,
            "identical artifacts must deduplicate to 1 blob"
        );
        assert_eq!(records.len(), 2, "both action records must be retained");

        // Both keys resolve to the shared artifact digest.
        let hit_1 = cache
            .lookup(&recipe_digest, "sdk/dist", |obs| {
                Ok(if obs == &obs_1 {
                    key_1.clone()
                } else {
                    blake3::hash(b"other").to_hex().to_string()
                })
            })?
            .expect("key 1 must hit");
        let hit_2 = cache
            .lookup(&recipe_digest, "sdk/dist", |obs| {
                Ok(if obs == &obs_2 {
                    key_2.clone()
                } else {
                    blake3::hash(b"other").to_hex().to_string()
                })
            })?
            .expect("key 2 must hit");
        assert_eq!(hit_1.1.digest(), art_1.digest());
        assert_eq!(hit_2.1.digest(), art_2.digest());
        Ok(())
    }

    #[test]
    fn per_variant_inflight_locks_do_not_block_distinct_variants_or_reads() -> Result<()> {
        let tmp = tempfile::tempdir()?;
        let cache = BuildCache::new(tmp.path().join("inst"));
        let recipe_digest = blake3::hash(b"recipe-lock").to_hex().to_string();

        let art = make_artifact("sdk/dist", b"cached-v1")?;
        let obs: BTreeSet<String> = ["cfg.json".into()].into_iter().collect();
        let key_v1 = blake3::hash(b"v1-key").to_hex().to_string();
        cache.publish(
            &recipe_digest,
            &ActionRecord {
                producer: "delta-v1".into(),
                observed: obs.clone(),
                key: key_v1.clone(),
                artifact_digest: art.digest().to_owned(),
            },
            &art,
            None,
        )?;

        // Hold an inflight lock for variant A.
        let variant_a = blake3::hash(b"variant-a").to_hex().to_string();
        let variant_b = blake3::hash(b"variant-b").to_hex().to_string();
        let _lock_a = cache.lock_inflight(&variant_a, None)?;

        // Variant B can acquire its own inflight lock immediately without blocking.
        let _lock_b = cache.lock_inflight(&variant_b, None)?;

        // Lock-free cache-hit read succeeds while both inflight locks are held.
        let hit = cache
            .lookup(&recipe_digest, "sdk/dist", |_| Ok(key_v1.clone()))?
            .expect("lock-free lookup must succeed while inflight locks are held");
        assert_eq!(hit.0, "delta-v1");
        assert_eq!(hit.1.digest(), art.digest());
        Ok(())
    }

    #[test]
    fn legacy_single_file_cache_is_miss_and_migrates_cleanly() -> Result<()> {
        let tmp = tempfile::tempdir()?;
        let legacy_path = tmp.path().join("inst");
        fs::write(&legacy_path, b"legacy single-slot cache payload")?;
        assert!(legacy_path.is_file());

        let cache = BuildCache::new(legacy_path.clone());
        let recipe_digest = blake3::hash(b"recipe-legacy").to_hex().to_string();

        // Pre-migration lock-free lookup must treat ENOTDIR as a cache miss, not an error.
        assert!(cache
            .lookup(&recipe_digest, "sdk/dist", |_| {
                Ok(blake3::hash(b"unused").to_hex().to_string())
            })?
            .is_none());

        // Subsequent publish removes the legacy regular file and migrates to the CAS directory.
        let art = make_artifact("sdk/dist", b"migrated-v1")?;
        let obs: BTreeSet<String> = ["tsconfig.json".into()].into_iter().collect();
        let key_v1 = blake3::hash(b"migrated-key").to_hex().to_string();
        cache.publish(
            &recipe_digest,
            &ActionRecord {
                producer: "delta-migrated".into(),
                observed: obs.clone(),
                key: key_v1.clone(),
                artifact_digest: art.digest().to_owned(),
            },
            &art,
            None,
        )?;
        assert!(legacy_path.is_dir());

        let hit = cache
            .lookup(&recipe_digest, "sdk/dist", |_| Ok(key_v1.clone()))?
            .expect("migrated cache must hit after publish");
        assert_eq!(hit.0, "delta-migrated");
        assert_eq!(hit.1.digest(), art.digest());
        Ok(())
    }

    #[test]
    fn corrupted_action_record_observation_is_rejected() -> Result<()> {
        let tmp = tempfile::tempdir()?;
        let cache = BuildCache::new(tmp.path().join("inst"));
        let recipe_digest = blake3::hash(b"recipe-corrupt-obs").to_hex().to_string();

        let art = make_artifact("sdk/dist", b"valid-v1")?;
        let obs: BTreeSet<String> = ["src/a.ts".into()].into_iter().collect();
        let key_v1 = blake3::hash(b"obs-key").to_hex().to_string();
        let record = ActionRecord {
            producer: "delta-v1".into(),
            observed: obs.clone(),
            key: key_v1.clone(),
            artifact_digest: art.digest().to_owned(),
        };
        cache.publish(&recipe_digest, &record, &art, None)?;

        // Tamper with the observed set in the action record without matching the BLAKE3 envelope.
        let record_path = cache.records_dir().join(format!("{key_v1}.json"));
        let mut raw = fs::read(&record_path)?;
        let mut tampered_record = record.clone();
        tampered_record.observed.insert("src/evil.ts".into());
        let tampered_json = serde_json::to_vec(&tampered_record)?;
        raw.truncate(32);
        raw.extend_from_slice(&tampered_json);
        fs::write(&record_path, &raw)?;

        // Lookup must reject the damaged metadata before accepting the record.
        let hit = cache.lookup(&recipe_digest, "sdk/dist", |seen| {
            assert_eq!(
                seen, &obs,
                "damaged ActionRecord must be rejected before evaluating its observations"
            );
            Ok(key_v1.clone())
        })?;
        assert!(hit.is_none(), "corrupted ActionRecord must not hit");
        Ok(())
    }

    #[test]
    fn substituted_artifact_digest_in_action_record_is_rejected() -> Result<()> {
        let tmp = tempfile::tempdir()?;
        let cache = BuildCache::new(tmp.path().join("inst"));
        let recipe_digest = blake3::hash(b"recipe-sub-digest").to_hex().to_string();

        let art_a = make_artifact("sdk/dist", b"artifact-A")?;
        let art_b = make_artifact("sdk/dist", b"artifact-B")?;
        let obs_a: BTreeSet<String> = ["src/a.ts".into()].into_iter().collect();
        let obs_b: BTreeSet<String> = ["src/b.ts".into()].into_iter().collect();
        let key_a = blake3::hash(b"key-a").to_hex().to_string();
        let key_b = blake3::hash(b"key-b").to_hex().to_string();

        let rec_a = ActionRecord {
            producer: "delta-a".into(),
            observed: obs_a.clone(),
            key: key_a.clone(),
            artifact_digest: art_a.digest().to_owned(),
        };
        let rec_b = ActionRecord {
            producer: "delta-b".into(),
            observed: obs_b.clone(),
            key: key_b.clone(),
            artifact_digest: art_b.digest().to_owned(),
        };
        cache.publish(&recipe_digest, &rec_a, &art_a, None)?;
        cache.publish(&recipe_digest, &rec_b, &art_b, None)?;

        // Substitute art_b's valid digest into key_a's action record without updating its BLAKE3 prefix.
        let record_a_path = cache.records_dir().join(format!("{key_a}.json"));
        let mut raw = fs::read(&record_a_path)?;
        let mut forged = rec_a.clone();
        forged.artifact_digest = art_b.digest().to_owned();
        let forged_json = serde_json::to_vec(&forged)?;
        raw.truncate(32);
        raw.extend_from_slice(&forged_json);
        fs::write(&record_a_path, &raw)?;

        // Lookup for key_a must miss instead of returning art_b.
        let hit = cache.lookup(&recipe_digest, "sdk/dist", |seen| {
            Ok(if seen == &obs_a {
                key_a.clone()
            } else {
                blake3::hash(b"other").to_hex().to_string()
            })
        })?;
        assert!(
            hit.is_none(),
            "substituted artifact_digest in ActionRecord must be rejected"
        );
        Ok(())
    }

    #[test]
    fn corrupt_blob_is_replaced_on_republish() -> Result<()> {
        let tmp = tempfile::tempdir()?;
        let cache = BuildCache::new(tmp.path().join("inst"));
        let recipe_digest = blake3::hash(b"recipe-corrupt-blob").to_hex().to_string();

        let art = make_artifact("sdk/dist", b"good-artifact-payload")?;
        let obs: BTreeSet<String> = ["src/index.ts".into()].into_iter().collect();
        let key_v1 = blake3::hash(b"blob-key").to_hex().to_string();
        let record = ActionRecord {
            producer: "delta-v1".into(),
            observed: obs.clone(),
            key: key_v1.clone(),
            artifact_digest: art.digest().to_owned(),
        };
        cache.publish(&recipe_digest, &record, &art, None)?;

        // Corrupt the stored blob on disk.
        let blob_path = cache.blobs_dir().join(art.digest());
        fs::write(&blob_path, b"corrupted-blob-bytes")?;
        assert!(
            cache
                .lookup(&recipe_digest, "sdk/dist", |_| Ok(key_v1.clone()))?
                .is_none(),
            "corrupted blob must not produce a cache hit"
        );

        // Re-publishing the artifact must atomically replace the corrupted blob.
        cache.publish(&recipe_digest, &record, &art, None)?;
        let hit = cache
            .lookup(&recipe_digest, "sdk/dist", |_| Ok(key_v1.clone()))?
            .expect("republished artifact must heal corrupted blob and hit");
        assert_eq!(hit.0, "delta-v1");
        assert_eq!(hit.1.digest(), art.digest());
        Ok(())
    }
}
