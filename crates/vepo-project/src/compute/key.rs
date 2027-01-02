//! Domain-separated content-addressed cache keys + O(k) Adaptive Merkle Subtree Input Hashing.
//!
//! Key properties:
//! - **Base-OID-independent**: both `recipe_digest` and `input_digest` depend purely on
//!   canonical content/metadata/recipe semantics, never on `base_oid`.
//! - **O(k) incremental Merkle hashing (`BaseMerkleCache`)**: for pinned Git bases, the base
//!   directory Merkle trie is shared per `(base_oid, InputSpec)` in parallel and memoized.
//!   Each candidate Delta touching `k` matching paths only re-hashes those `k` leaves and
//!   updates their ancestor directory nodes in `O(k * depth)` — bit-for-bit identical to
//!   hashing the entire `Base ⊕ Δ` tree from scratch.

use super::spec::{
    compile_globset, normalize_input_prefix, normalize_output_path, validate_path_env,
    validate_toolchain_binary, ComputeSpec, InputSpec, ToolchainSpec,
};
use super::ComputeError;
use globset::GlobSet;
use rayon::prelude::*;
use std::collections::{BTreeMap, BTreeSet, HashMap};
use std::fs::{self, File};
use std::io::Read;
use std::path::{Path, PathBuf};
use std::sync::{Arc, Mutex};
use vepo_core::{CasStore, Delta, OpKind};
use vepo_direct::source::Leaf;
use vepo_direct::VirtualView;

/// Deterministic baseline `PATH` used by `ComputeExecutor` and toolchain resolution
/// whenever a step does not explicitly specify `PATH` in `spec.env`.
pub const DEFAULT_COMPUTE_PATH: &str =
    "/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin";

const RECIPE_DOMAIN: &[u8] = b"vepo.compute.recipe.v2";
const INPUT_DOMAIN: &[u8] = b"vepo.compute.input.v2";
const INPUT_OBSERVED_DOMAIN: &[u8] = b"vepo.compute.input.observed.v1";
const KEY_DOMAIN: &[u8] = b"vepo.compute.key.v1";

type Digest = [u8; 32];
type PathUpdate<'a> = (&'a [&'a str], Option<Digest>);
type LeafEntry = (String, Digest);

fn feed_str(h: &mut blake3::Hasher, s: &str) {
    h.update(&(s.len() as u64).to_le_bytes());
    h.update(s.as_bytes());
}

fn feed_bytes(h: &mut blake3::Hasher, b: &[u8]) {
    h.update(&(b.len() as u64).to_le_bytes());
    h.update(b);
}

/// Returns true if `oid` is a pinned Git commit SHA (hex, not `UNBORN` or empty).
pub(crate) fn is_pinned_git_oid(oid: &str) -> bool {
    !oid.is_empty()
        && oid != "UNBORN"
        && oid.len() >= 40
        && oid.bytes().all(|b| b.is_ascii_hexdigit())
}

/// Canonical BLAKE3 leaf digest for a single file or symlink at `rel_path`.
/// Returns `None` for `Leaf::Absent`.
pub fn hash_leaf(rel_path: &str, leaf: &Leaf) -> Option<Digest> {
    let mut h = blake3::Hasher::new();
    h.update(b"vepo-compute-leaf-v1\0");
    h.update(rel_path.as_bytes());
    h.update(b"\0");
    match leaf {
        Leaf::Absent => return None,
        Leaf::File(bytes, exec) => {
            h.update(b"F");
            h.update(&[u8::from(*exec)]);
            let content_hash = blake3::hash(bytes);
            h.update(content_hash.as_bytes());
        }
        Leaf::Link(target) => {
            h.update(b"L");
            h.update(&[0u8]);
            let target_hash = blake3::hash(target);
            h.update(target_hash.as_bytes());
        }
    }
    Some(*h.finalize().as_bytes())
}

/// Immutable canonical directory Merkle trie node.
/// Empty subdirectories are never stored, guaranteeing a unique canonical structure.
#[derive(Debug, Clone)]
pub struct MerkleNode {
    pub(super) files: BTreeMap<String, Digest>,
    pub(super) dirs: BTreeMap<String, Arc<MerkleNode>>,
    digest: Digest,
}

impl MerkleNode {
    /// Create an empty Merkle directory node.
    pub fn empty() -> Arc<Self> {
        let mut node = Self {
            files: BTreeMap::new(),
            dirs: BTreeMap::new(),
            digest: [0u8; 32],
        };
        node.recompute_digest();
        Arc::new(node)
    }

    pub fn digest(&self) -> Digest {
        self.digest
    }

    pub(super) fn digest_with_artifacts(
        &self,
        upstream_artifacts: &BTreeMap<String, String>,
    ) -> String {
        finalize_merkle_input_digest(&self.digest(), upstream_artifacts)
    }

    fn directory(&self, rel: &str) -> Option<&Self> {
        if rel.is_empty() {
            return Some(self);
        }
        rel.split('/')
            .try_fold(self, |node, name| node.dirs.get(name).map(Arc::as_ref))
    }

    pub(crate) fn contains(&self, rel: &str) -> bool {
        let (parent, name) = rel.rsplit_once('/').unwrap_or(("", rel));
        self.directory(parent)
            .is_some_and(|dir| dir.files.contains_key(name) || dir.dirs.contains_key(name))
    }

    pub(crate) fn is_file(&self, rel: &str) -> bool {
        let (parent, name) = rel.rsplit_once('/').unwrap_or(("", rel));
        self.directory(parent)
            .is_some_and(|dir| dir.files.contains_key(name))
    }

    pub(crate) fn children(&self, rel: &str) -> impl Iterator<Item = &String> {
        self.directory(rel)
            .into_iter()
            .flat_map(|dir| dir.files.keys().chain(dir.dirs.keys()))
    }

    pub fn is_empty(&self) -> bool {
        self.files.is_empty() && self.dirs.is_empty()
    }

    fn recompute_digest(&mut self) {
        let mut h = blake3::Hasher::new();
        h.update(b"vepo-compute-dir-v1\0");
        for (name, leaf_digest) in &self.files {
            h.update(b"F\0");
            h.update(name.as_bytes());
            h.update(b"\0");
            h.update(leaf_digest);
        }
        for (name, child) in &self.dirs {
            h.update(b"D\0");
            h.update(name.as_bytes());
            h.update(b"\0");
            h.update(&child.digest);
        }
        self.digest = *h.finalize().as_bytes();
    }

    /// Build a canonical Merkle trie from a full list of `(rel_path, leaf_digest)` pairs.
    pub fn from_leaves(leaves: impl IntoIterator<Item = (String, Digest)>) -> Arc<Self> {
        #[derive(Default)]
        struct Builder {
            files: BTreeMap<String, Digest>,
            dirs: BTreeMap<String, Builder>,
        }
        impl Builder {
            fn insert(&mut self, parts: &[&str], digest: Digest) {
                match parts {
                    [] => {}
                    [file] => {
                        self.files.insert((*file).to_string(), digest);
                    }
                    [dir, rest @ ..] => {
                        self.dirs
                            .entry((*dir).to_string())
                            .or_default()
                            .insert(rest, digest);
                    }
                }
            }
            fn build(self) -> Arc<MerkleNode> {
                let mut dirs = BTreeMap::new();
                for (name, child_builder) in self.dirs {
                    let child = child_builder.build();
                    if !child.is_empty() {
                        dirs.insert(name, child);
                    }
                }
                let mut node = MerkleNode {
                    files: self.files,
                    dirs,
                    digest: [0u8; 32],
                };
                node.recompute_digest();
                Arc::new(node)
            }
        }

        let mut root = Builder::default();
        for (rel_path, digest) in leaves {
            let norm = rel_path.replace('\\', "/");
            let norm = norm.strip_prefix("./").unwrap_or(&norm);
            let parts: Vec<&str> = norm.split('/').filter(|s| !s.is_empty()).collect();
            if !parts.is_empty() {
                root.insert(&parts, digest);
            }
        }
        root.build()
    }

    /// Apply a batch of `k` path updates `(rel_path, Option<leaf_digest>)` to this Merkle trie
    /// in `O(k * depth)` time, sharing all untouched `Arc<MerkleNode>` subtrees.
    pub fn apply_updates(self: &Arc<Self>, updates: &[(String, Option<Digest>)]) -> Arc<Self> {
        if updates.is_empty() {
            return Arc::clone(self);
        }

        let mut parsed: Vec<(Vec<&str>, Option<Digest>)> = Vec::with_capacity(updates.len());
        for (path, val) in updates {
            let trimmed = path.strip_prefix("./").unwrap_or(path.as_str());
            let parts: Vec<&str> = trimmed.split('/').filter(|s| !s.is_empty()).collect();
            if !parts.is_empty() {
                parsed.push((parts, *val));
            }
        }
        if parsed.is_empty() {
            return Arc::clone(self);
        }

        let slices: Vec<PathUpdate<'_>> = parsed.iter().map(|(p, v)| (p.as_slice(), *v)).collect();
        self.apply_grouped(&slices)
    }

    fn apply_grouped(self: &Arc<Self>, updates: &[PathUpdate<'_>]) -> Arc<Self> {
        let mut next = (**self).clone();
        let mut child_groups: BTreeMap<&str, Vec<PathUpdate<'_>>> = BTreeMap::new();

        for &(parts, val) in updates {
            match parts {
                [] => {}
                [file] => match val {
                    Some(d) => {
                        next.files.insert((*file).to_string(), d);
                    }
                    None => {
                        next.files.remove(*file);
                    }
                },
                [dir, rest @ ..] => {
                    child_groups.entry(*dir).or_default().push((rest, val));
                }
            }
        }

        for (dir_name, group) in child_groups {
            let base_child = next
                .dirs
                .get(dir_name)
                .cloned()
                .unwrap_or_else(MerkleNode::empty);
            let updated_child = base_child.apply_grouped(&group);
            if updated_child.is_empty() {
                next.dirs.remove(dir_name);
            } else {
                next.dirs.insert(dir_name.to_string(), updated_child);
            }
        }

        next.recompute_digest();
        Arc::new(next)
    }
}

/// Precompiled path matcher for an `InputSpec` (strictly validated, no silent fallbacks).
enum InputMatcher {
    FullTree,
    PathPrefixes(Vec<String>),
    Globs(GlobSet),
    ObservedAllMinusIgnored {
        ignored_prefixes: Vec<String>,
        ignored_globs: GlobSet,
    },
}

impl InputMatcher {
    fn compile(spec: &InputSpec) -> Result<Self, ComputeError> {
        match spec {
            InputSpec::FullTree => Ok(Self::FullTree),
            InputSpec::PathPrefixes(prefixes) => {
                let mut norm = Vec::with_capacity(prefixes.len());
                for p in prefixes {
                    norm.push(normalize_input_prefix(p)?);
                }
                Ok(Self::PathPrefixes(norm))
            }
            InputSpec::Globs(globs) => Ok(Self::Globs(compile_globset(globs)?)),
            InputSpec::Observed { ignored, .. } => {
                let ignored_globs = compile_globset(ignored)?;
                let ignored_prefixes = ignored
                    .iter()
                    .filter_map(|p| normalize_input_prefix(p).ok())
                    .filter(|p| !p.is_empty())
                    .collect();
                Ok(Self::ObservedAllMinusIgnored {
                    ignored_prefixes,
                    ignored_globs,
                })
            }
        }
    }

    fn matches(&self, path: &str) -> bool {
        match self {
            Self::FullTree => true,
            Self::PathPrefixes(prefixes) => prefixes.iter().any(|p| matches_norm_prefix(path, p)),
            Self::Globs(gs) => gs.is_match(path),
            Self::ObservedAllMinusIgnored {
                ignored_prefixes,
                ignored_globs,
            } => {
                !(ignored_prefixes
                    .iter()
                    .any(|p| matches_norm_prefix(path, p))
                    || ignored_globs.is_match(path))
            }
        }
    }
}

fn matches_norm_prefix(path: &str, norm_prefix: &str) -> bool {
    if norm_prefix.is_empty() {
        return true;
    }
    path == norm_prefix
        || (path.starts_with(norm_prefix) && path.as_bytes().get(norm_prefix.len()) == Some(&b'/'))
}

#[derive(Debug, Clone, PartialEq, Eq, Hash)]
struct BaseCacheKey {
    base_oid: String,
    input_spec_key: Vec<u8>,
}

type BaseTreeSlot = Arc<Mutex<Option<Arc<MerkleNode>>>>;

/// Thread-safe in-memory cache of precomputed base Merkle tries for `O(k)` per-Delta hashing.
#[derive(Debug, Default)]
pub struct BaseMerkleCache {
    entries: Mutex<HashMap<BaseCacheKey, BaseTreeSlot>>,
}

impl BaseMerkleCache {
    pub fn new() -> Self {
        Self::default()
    }

    pub fn len(&self) -> usize {
        self.entries.lock().unwrap_or_else(|e| e.into_inner()).len()
    }

    pub fn is_empty(&self) -> bool {
        self.len() == 0
    }

    /// Prime a cold batch of independent selected inputs from one authenticated
    /// walk. Failure leaves normal per-step initialization and error reporting
    /// intact. Keep only the union of leaf hashes, even for overlapping globs.
    pub(super) fn prime_selected<'a>(
        &self,
        root: &Path,
        oid: &str,
        inputs: impl Iterator<Item = &'a InputSpec>,
    ) {
        if !self.is_empty() {
            return;
        }
        let mut selectors = HashMap::new();
        for spec in inputs {
            let key = BaseCacheKey {
                base_oid: oid.to_owned(),
                input_spec_key: spec.canonical_selector_bytes(),
            };
            if let std::collections::hash_map::Entry::Vacant(entry) = selectors.entry(key) {
                let Ok(matcher) = InputMatcher::compile(spec) else {
                    return;
                };
                entry.insert(matcher);
            }
            // Bound eager work on large plans.
            if selectors.len() > 32 {
                return;
            }
        }
        if selectors.len() < 2 {
            return;
        }
        let Ok(leaves) = vepo_direct::source::map_selected_leaves(
            root,
            oid,
            |path| selectors.values().any(|matcher| matcher.matches(path)),
            |path, leaf| hash_leaf(&path, leaf).map(|digest| (path, digest)),
        ) else {
            return;
        };
        // Never hold a cache lock across a tree walk or a Rayon join.
        for (key, matcher) in selectors {
            let tree = MerkleNode::from_leaves(
                leaves
                    .iter()
                    .flatten()
                    .filter(|(path, _)| matcher.matches(path))
                    .cloned(),
            );
            self.entries
                .lock()
                .unwrap_or_else(|e| e.into_inner())
                .entry(key)
                .or_insert_with(|| Arc::new(Mutex::new(Some(tree))));
        }
    }

    /// Compute the canonical `input_digest` for `(delta, input_spec, upstream_artifacts)` in
    /// `O(k * depth)` time for cached pinned Git bases.
    pub fn compute_input_digest(
        &self,
        repo_root: &Path,
        delta: &Delta,
        cas: &CasStore,
        input_spec: &InputSpec,
        upstream_artifacts: &BTreeMap<String, String>,
    ) -> Result<String, ComputeError> {
        let tree = self.input_tree(repo_root, delta, cas, input_spec)?;
        Ok(tree.digest_with_artifacts(upstream_artifacts))
    }

    /// Keep the selected namespace available to the mount. Do not approximate
    /// a glob's directory ancestors or trust a previous read trace.
    pub(super) fn input_tree(
        &self,
        repo_root: &Path,
        delta: &Delta,
        cas: &CasStore,
        input_spec: &InputSpec,
    ) -> Result<Arc<MerkleNode>, ComputeError> {
        let matcher = InputMatcher::compile(input_spec)?;
        let base_oid = delta.base.git_oid.as_str();
        let is_pinned = is_pinned_git_oid(base_oid);

        let base_tree = if is_pinned {
            let cache_key = BaseCacheKey {
                base_oid: base_oid.to_string(),
                input_spec_key: input_spec.canonical_selector_bytes(),
            };
            // Hold the map only to find this key's slot. The first caller
            // builds the tree. Ordinary workers share it. Errors leave the slot
            // empty so another caller can retry.
            let slot = self
                .entries
                .lock()
                .unwrap_or_else(|e| e.into_inner())
                .entry(cache_key)
                .or_default()
                .clone();
            cached_base_tree(&slot, || {
                build_base_merkle_tree(repo_root, Some(base_oid), cas, &matcher)
            })?
        } else {
            build_base_merkle_tree(repo_root, Some(base_oid), cas, &matcher)?
        };

        let touched = collect_delta_affected_paths(delta);
        let matching_touched: Vec<String> =
            touched.into_iter().filter(|p| matcher.matches(p)).collect();

        let final_tree = if matching_touched.is_empty() {
            base_tree
        } else {
            let view = VirtualView::for_delta(repo_root, delta, cas);
            let updates: Vec<(String, Option<Digest>)> = matching_touched
                .par_iter()
                .map(|rel| -> Result<(String, Option<Digest>), ComputeError> {
                    let leaf = view.leaf(rel)?;
                    Ok((rel.clone(), hash_leaf(rel, &leaf)))
                })
                .collect::<Result<Vec<_>, _>>()?;
            base_tree.apply_updates(&updates)
        };

        Ok(final_tree)
    }
}

fn cached_base_tree(
    slot: &BaseTreeSlot,
    build: impl FnOnce() -> Result<Arc<MerkleNode>, ComputeError>,
) -> Result<Arc<MerkleNode>, ComputeError> {
    use std::sync::TryLockError;
    let mut tree = match slot.try_lock() {
        Ok(tree) => tree,
        Err(TryLockError::Poisoned(err)) => err.into_inner(),
        // An ordinary initializer may need this very worker for par_iter.
        // On contention a Rayon worker builds locally with serial hashing,
        // leaving the cache entry to its owner.
        Err(TryLockError::WouldBlock) if rayon::current_thread_index().is_some() => return build(),
        Err(TryLockError::WouldBlock) => slot.lock().unwrap_or_else(|e| e.into_inner()),
    };
    if let Some(existing) = tree.as_ref() {
        return Ok(existing.clone());
    }
    let built = build()?;
    *tree = Some(built.clone());
    Ok(built)
}

#[test]
fn virtual_merkle_worker_cannot_block_the_initializers_pool() {
    use std::sync::mpsc::channel;
    use std::time::Duration;

    let pool = rayon::ThreadPoolBuilder::new()
        .num_threads(1)
        .build()
        .unwrap();
    let slot = BaseTreeSlot::default();
    let (started, ready) = channel();
    let (send, result) = channel();
    let owner = cached_base_tree(&slot, || {
        // Reproduce a cold ordinary caller listing files while the only
        // worker in its hashing pool asks for the same base and selector.
        let other = slot.clone();
        pool.spawn(move || {
            started.send(()).unwrap();
            let tree = cached_base_tree(&other, || Ok(MerkleNode::empty()));
            let _ = send.send(tree);
        });
        ready.recv_timeout(Duration::from_secs(5)).unwrap();
        // A bounded wait instead of par_iter lets a regression unwind
        // and release the lock rather than hanging the test process.
        let (hash, hashed) = channel();
        pool.spawn(move || {
            let _ = hash.send(MerkleNode::empty());
        });
        Ok(hashed
            .recv_timeout(Duration::from_secs(5))
            .expect("hashing pool blocked on the cold Merkle slot"))
    })
    .unwrap();
    let worker = result
        .recv_timeout(Duration::from_secs(5))
        .unwrap()
        .unwrap();
    assert_eq!(worker.digest(), owner.digest());
    let warm = cached_base_tree(&slot, || panic!("lost cached tree")).unwrap();
    assert!(Arc::ptr_eq(&warm, &owner));
}

/// Collect every repo-relative path affected by a Delta (including `RenameFile { from }` sources).
pub fn collect_delta_affected_paths(delta: &Delta) -> BTreeSet<String> {
    let mut paths = BTreeSet::new();
    for op in &delta.ops {
        paths.insert(op.path.clone());
        if let OpKind::RenameFile { from } = &op.op {
            paths.insert(from.clone());
        }
    }
    paths
}

fn build_base_merkle_tree(
    repo_root: &Path,
    base_oid: Option<&str>,
    cas: &CasStore,
    matcher: &InputMatcher,
) -> Result<Arc<MerkleNode>, ComputeError> {
    if let Some(oid) = base_oid.filter(|oid| is_pinned_git_oid(oid)) {
        let leaves = vepo_direct::source::map_selected_leaves(
            repo_root,
            oid,
            |path| matcher.matches(path),
            |path, leaf| hash_leaf(&path, leaf).map(|digest| (path, digest)),
        )?;
        return Ok(MerkleNode::from_leaves(leaves.into_iter().flatten()));
    }

    let empty_view = VirtualView::new_with_base(repo_root, base_oid.map(str::to_string), &[], cas);
    let all_files = empty_view.list_files()?;
    let matching: Vec<String> = all_files
        .into_iter()
        .filter(|p| matcher.matches(p))
        .collect();

    let hash = |rel: &String| -> Result<Option<LeafEntry>, ComputeError> {
        let leaf = empty_view.leaf(rel)?;
        Ok(hash_leaf(rel, &leaf).map(|d| (rel.clone(), d)))
    };
    // Do not yield to nested callers of this same key on a Rayon worker
    // while holding the initialization lock.
    let leaves = if rayon::current_thread_index().is_some() {
        matching.iter().map(hash).collect::<Result<Vec<_>, _>>()?
    } else {
        matching
            .par_iter()
            .map(hash)
            .collect::<Result<Vec<_>, _>>()?
    };
    Ok(MerkleNode::from_leaves(leaves.into_iter().flatten()))
}

fn finalize_merkle_input_digest(
    merkle_root: &Digest,
    upstream_artifacts: &BTreeMap<String, String>,
) -> String {
    let mut h = blake3::Hasher::new();
    feed_bytes(&mut h, INPUT_DOMAIN);
    h.update(merkle_root);
    h.update(&[0xFFu8]);
    h.update(&(upstream_artifacts.len() as u64).to_le_bytes());
    for (dep_name, artifact_digest) in upstream_artifacts {
        feed_str(&mut h, dep_name);
        feed_str(&mut h, artifact_digest);
    }
    h.finalize().to_hex().to_string()
}

/// Compute the deterministic recipe digest for a step.
///
/// Intentionally NOT anchored to `base_oid`: identical recipes across rebased or
/// divergent Git bases produce the exact same recipe digest.
pub fn recipe_digest(
    spec: &ComputeSpec,
    toolchain_hashes: &BTreeMap<String, String>,
) -> Result<String, ComputeError> {
    let mut h = blake3::Hasher::new();
    feed_bytes(&mut h, RECIPE_DOMAIN);

    h.update(&(spec.command.len() as u64).to_le_bytes());
    for arg in &spec.command {
        feed_str(&mut h, arg);
    }

    feed_bytes(&mut h, &spec.inputs.canonical_selector_bytes());

    let mut outputs: Vec<String> = Vec::with_capacity(spec.outputs.len());
    for out in &spec.outputs {
        outputs.push(normalize_output_path(out)?);
    }
    outputs.sort();
    h.update(&(outputs.len() as u64).to_le_bytes());
    for out in &outputs {
        feed_str(&mut h, out);
    }

    let mut effective_env: BTreeMap<&str, &str> = BTreeMap::new();
    effective_env.insert("PATH", DEFAULT_COMPUTE_PATH);
    for (k, v) in &spec.env {
        effective_env.insert(k.as_str(), v.as_str());
    }
    h.update(&(effective_env.len() as u64).to_le_bytes());
    for (k, v) in &effective_env {
        feed_str(&mut h, k);
        feed_str(&mut h, v);
    }

    let mut ro_paths: Vec<String> = spec
        .readonly_paths
        .iter()
        .map(|p| p.trim_end_matches('/').to_string())
        .collect();
    ro_paths.sort();
    ro_paths.dedup();
    h.update(&(ro_paths.len() as u64).to_le_bytes());
    for ro in &ro_paths {
        feed_str(&mut h, ro);
    }

    feed_str(&mut h, std::env::consts::OS);
    feed_str(&mut h, std::env::consts::ARCH);

    match &spec.toolchain.installation_id {
        Some(id) => {
            h.update(&[1u8]);
            feed_str(&mut h, id);
        }
        None => {
            h.update(&[0u8]);
        }
    }
    h.update(&(toolchain_hashes.len() as u64).to_le_bytes());
    for (bin, digest) in toolchain_hashes {
        feed_str(&mut h, bin);
        feed_str(&mut h, digest);
    }

    Ok(h.finalize().to_hex().to_string())
}

/// Combine a `recipe_digest` and an `input_digest` into the final `compute_key`.
pub fn compute_key(recipe_digest: &str, input_digest: &str) -> String {
    let mut h = blake3::Hasher::new();
    feed_bytes(&mut h, KEY_DOMAIN);
    feed_str(&mut h, recipe_digest);
    feed_str(&mut h, input_digest);
    h.finalize().to_hex().to_string()
}

/// Resolve and BLAKE3-hash every binary listed in `spec.binaries` using the step's
/// environment `PATH` (falling back to deterministic `DEFAULT_COMPUTE_PATH`).
///
/// Relative binary paths and relative `PATH` entries are rejected; repo-local tools
/// must be declared in `inputs`.
///
/// Deduplicates hashing strictly within `batch_cache` (fresh per `run_plan`/`run_batch`
/// invocation) and never uses a process-wide `(mtime, len)` cache, so in-place binary
/// replacements with identical length and timestamp are always rehashed on subsequent batches.
pub fn resolve_toolchain_with_env(
    spec: &ToolchainSpec,
    env: &BTreeMap<String, String>,
    _cwd: &Path,
    batch_cache: &mut HashMap<PathBuf, String>,
) -> Result<BTreeMap<String, String>, ComputeError> {
    if let Some(path_val) = env.get("PATH") {
        validate_path_env(path_val)?;
    }
    let mut result = BTreeMap::new();
    for bin in &spec.binaries {
        validate_toolchain_binary(bin)?;
        let resolved = find_binary_with_env(bin, env)
            .ok_or_else(|| ComputeError::ToolchainNotFound(bin.clone()))?;
        let canonical = fs::canonicalize(&resolved).unwrap_or(resolved);
        let digest = if let Some(cached) = batch_cache.get(&canonical) {
            cached.clone()
        } else {
            let d = hash_file_streaming(&canonical)?;
            batch_cache.insert(canonical, d.clone());
            d
        };
        result.insert(bin.clone(), digest);
    }

    Ok(result)
}

/// Resolve and BLAKE3-hash every binary listed in `spec.binaries` against `DEFAULT_COMPUTE_PATH`
/// without process-wide caching.
pub fn resolve_toolchain(spec: &ToolchainSpec) -> Result<BTreeMap<String, String>, ComputeError> {
    let cwd = std::env::current_dir().unwrap_or_else(|_| PathBuf::from("."));
    let mut batch_cache = HashMap::new();
    resolve_toolchain_with_env(spec, &BTreeMap::new(), &cwd, &mut batch_cache)
}

fn find_binary_with_env(bin: &str, env: &BTreeMap<String, String>) -> Option<PathBuf> {
    let p = Path::new(bin);
    if bin.contains('/') || bin.contains('\\') {
        if !p.is_absolute() {
            return None;
        }
        return is_executable_file(p).then(|| p.to_path_buf());
    }
    let path_var = env
        .get("PATH")
        .map(String::as_str)
        .unwrap_or(DEFAULT_COMPUTE_PATH);
    if path_var.is_empty() {
        return None;
    }
    for dir in std::env::split_paths(path_var) {
        if dir.as_os_str().is_empty() || dir.is_relative() {
            continue;
        }
        let candidate = dir.join(bin);
        if is_executable_file(&candidate) {
            return Some(candidate);
        }
    }
    None
}

fn is_executable_file(path: &Path) -> bool {
    let Ok(meta) = fs::metadata(path) else {
        return false;
    };
    if !meta.is_file() {
        return false;
    }
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        meta.permissions().mode() & 0o111 != 0
    }
    #[cfg(not(unix))]
    {
        true
    }
}

fn hash_file_streaming(path: &Path) -> Result<String, ComputeError> {
    let mut f = File::open(path)?;
    let mut hasher = blake3::Hasher::new();
    let mut buf = [0u8; 64 * 1024];
    loop {
        let n = f.read(&mut buf)?;
        if n == 0 {
            break;
        }
        hasher.update(&buf[..n]);
    }
    Ok(hasher.finalize().to_hex().to_string())
}

/// Compute the deterministic input digest over all matching files in `VirtualView`
/// plus sorted `(dep_name, artifact_digest)` pairs for early cutoff.
///
/// - When `observed_override` is `None`: builds the canonical `MerkleNode` over all matching
///   files (bit-for-bit identical to `BaseMerkleCache::compute_input_digest`).
/// - When `observed_override` is `Some(paths)`: hashes every observed path (including absent
///   paths as explicit `Absent` sentinels so newly created observed files invalidate the cache)
///   union `always_keyed` minus `ignored`.
pub fn compute_input_digest(
    view: &VirtualView<'_>,
    input_spec: &InputSpec,
    upstream_artifacts: &BTreeMap<String, String>,
    observed_override: Option<&BTreeSet<String>>,
) -> Result<String, ComputeError> {
    if let Some(observed) = observed_override {
        let selected_paths: BTreeSet<String> = match input_spec {
            InputSpec::Observed {
                always_keyed,
                ignored,
            } => {
                let ignored_globs = compile_globset(ignored)?;
                let ignored_prefixes: Vec<String> = ignored
                    .iter()
                    .filter_map(|p| normalize_input_prefix(p).ok())
                    .filter(|p| !p.is_empty())
                    .collect();
                let is_ignored = |p: &str| {
                    ignored_prefixes
                        .iter()
                        .any(|pref| matches_norm_prefix(p, pref))
                        || ignored_globs.is_match(p)
                };

                let mut set: BTreeSet<String> = observed
                    .iter()
                    .filter(|p| !is_ignored(p))
                    .cloned()
                    .collect();

                if !always_keyed.is_empty() {
                    let always_globs = compile_globset(always_keyed)?;
                    let always_prefixes: Vec<String> = always_keyed
                        .iter()
                        .filter_map(|p| normalize_input_prefix(p).ok())
                        .filter(|p| !p.is_empty())
                        .collect();
                    for p in view.list_files()? {
                        if !is_ignored(&p)
                            && (always_prefixes
                                .iter()
                                .any(|pref| matches_norm_prefix(&p, pref))
                                || always_globs.is_match(&p))
                        {
                            set.insert(p);
                        }
                    }
                }
                set
            }
            _ => observed.clone(),
        };

        let mut h = blake3::Hasher::new();
        feed_bytes(&mut h, INPUT_OBSERVED_DOMAIN);
        h.update(&(selected_paths.len() as u64).to_le_bytes());
        for rel_path in &selected_paths {
            feed_str(&mut h, rel_path);
            match view.leaf(rel_path)? {
                Leaf::Absent => {
                    h.update(&[0u8]);
                }
                Leaf::File(bytes, executable) => {
                    h.update(&[1u8, u8::from(executable)]);
                    h.update(blake3::hash(&bytes).as_bytes());
                }
                Leaf::Link(target) => {
                    h.update(&[2u8]);
                    h.update(blake3::hash(&target).as_bytes());
                }
            }
        }
        h.update(&[0xFFu8]);
        h.update(&(upstream_artifacts.len() as u64).to_le_bytes());
        for (dep_name, artifact_digest) in upstream_artifacts {
            feed_str(&mut h, dep_name);
            feed_str(&mut h, artifact_digest);
        }
        return Ok(h.finalize().to_hex().to_string());
    }

    let matcher = InputMatcher::compile(input_spec)?;
    let all_files = view.list_files()?;
    let matching: Vec<String> = all_files
        .into_iter()
        .filter(|p| matcher.matches(p))
        .collect();

    let leaves: Vec<LeafEntry> = matching
        .par_iter()
        .map(|rel| -> Result<Option<LeafEntry>, ComputeError> {
            let leaf = view.leaf(rel)?;
            Ok(hash_leaf(rel, &leaf).map(|d| (rel.clone(), d)))
        })
        .collect::<Result<Vec<_>, _>>()?
        .into_iter()
        .flatten()
        .collect();

    let root = MerkleNode::from_leaves(leaves);
    Ok(finalize_merkle_input_digest(
        &root.digest(),
        upstream_artifacts,
    ))
}

/// The sandbox exposes /usr read-only, but it cannot freeze the host's
/// libraries and other system inputs. Require a trusted caller to pin the
/// execution image for the lifetime of the batch and identify it by digest.
/// As with native compute, cacheable asserts determinism (no clocks, /proc,
/// randomness etc.). Without both assertions, skip even in-flight reuse.
pub fn virtual_cacheable(step: &ComputeSpec) -> bool {
    step.cacheable
        && step
            .env
            .get("VEPO_FROZEN_HOST_ID")
            .is_some_and(|id| id.len() == 64 && id.bytes().all(|b| b.is_ascii_hexdigit()))
}

/// Apply the same defaults and constraints before cache lookup and at execution.
pub(super) fn virtual_env(step: &ComputeSpec) -> Result<BTreeMap<String, String>, ComputeError> {
    let pinned = step.toolchain.installation_id.is_some();
    let path = if pinned {
        "/tools:/usr/bin:/bin"
    } else {
        "/usr/bin:/bin"
    };
    let mut env = BTreeMap::from([
        ("PATH".into(), path.into()),
        ("LANG".into(), "C.UTF-8".into()),
        ("LC_ALL".into(), "C".into()),
        ("PYTHONDONTWRITEBYTECODE".into(), "1".into()),
    ]);
    for (key, value) in &step.env {
        if key.is_empty()
            || key.contains(['=', '\0'])
            || value.contains('\0')
            || (pinned
                && (key == "PATH"
                    || key.eq_ignore_ascii_case("pnpm_config_verify_deps_before_run")))
        {
            return Err(ComputeError::InvalidPlan(format!(
                "unsupported virtual environment key or value for {key:?}"
            )));
        }
        env.insert(key.clone(), value.clone());
    }
    Ok(env)
}

/// Key exactly the sandbox PATH, never the caller's PATH. The pnpm image
/// digest already covers /tools/{node,pnpm}. /work programs are source or
/// upstream inputs. Only resolve host tools in the mounted system tree.
pub fn virtual_recipe_digest(
    step: &ComputeSpec,
    repo_root: &Path,
    cache: &mut HashMap<PathBuf, String>,
) -> Result<String, ComputeError> {
    if !cfg!(target_os = "linux") {
        return Err(ComputeError::Execution(
            "virtual compute requires Linux FUSE".into(),
        ));
    }
    let mut effective = step.clone();
    effective.env = virtual_env(step)?;
    let pinned = step.toolchain.installation_id.is_some();
    let path = &effective.env["PATH"];
    // /bin is a symlink to usr/bin in the sandbox, even on split-usr hosts.
    let system_path = |p: &Path| {
        if p.components().any(|c| c == std::path::Component::ParentDir) {
            return None;
        }
        if let Ok(rest) = p.strip_prefix("/bin") {
            Some(Path::new("/usr/bin").join(rest))
        } else {
            p.starts_with("/usr").then(|| p.to_path_buf())
        }
    };
    let dirs = std::env::split_paths(path.as_str())
        .filter_map(|p| system_path(&p))
        .collect::<Vec<_>>();
    let frozen_tool =
        |bin: &str| pinned && matches!(bin, "node" | "pnpm" | "/tools/node" | "/tools/pnpm");
    let system_binary = |bin: &str| {
        if bin.contains('/') {
            system_path(Path::new(bin)).filter(|p| is_executable_file(p))
        } else {
            dirs.iter()
                .map(|d| d.join(bin))
                .find(|p| is_executable_file(p))
        }
    };
    let mut tools = ToolchainSpec::default();
    for bin in &step.toolchain.binaries {
        if frozen_tool(bin) {
            continue;
        }
        let resolved =
            system_binary(bin).ok_or_else(|| ComputeError::ToolchainNotFound(bin.clone()))?;
        tools.binaries.push(resolved.to_string_lossy().into_owned());
    }
    if let Some(program) = step
        .command
        .first()
        .filter(|p| !frozen_tool(p))
        .and_then(|p| system_binary(p))
    {
        tools.binaries.push(program.to_string_lossy().into_owned());
    }
    tools.binaries.push("/usr/bin/bwrap".into());
    let mut hashes = resolve_toolchain_with_env(&tools, &effective.env, repo_root, cache)?;
    for path in ["/etc/hosts", "/etc/ssl/openssl.cnf"] {
        hashes.insert(path.into(), hash_file_streaming(Path::new(path))?);
    }
    // VfsEngine reports the caller's effective IDs in source metadata.
    #[cfg(unix)]
    {
        // SAFETY: neither libc getter takes arguments or has preconditions.
        let (uid, gid) = unsafe { (libc::geteuid(), libc::getegid()) };
        hashes.insert("executor".into(), format!("{uid}:{gid}"));
    }
    virtual_recipe(&effective, &hashes)
}

fn virtual_recipe(
    effective: &ComputeSpec,
    hashes: &BTreeMap<String, String>,
) -> Result<String, ComputeError> {
    // Version the sandbox defaults separately from native recipes. A native
    // hit (full checkout, different env and cwd) cannot authorize this run.
    Ok(compute_key(
        // v1 could seal pre-existing inputs. v2 predates pinned Linux
        // page retention and kernel enforcement of protected file modes.
        // v3 allowed new children under frozen package roots.
        "vepo.compute.virtual.bwrap./work.v4",
        &recipe_digest(effective, hashes)?,
    ))
}

#[cfg(test)]
mod virtual_key_tests {
    use super::*;

    fn step() -> ComputeSpec {
        serde_json::from_str(r#"{"name":"sdk","command":["sh","build"]}"#).unwrap()
    }

    #[test]
    fn pinned_programs_cannot_be_shadowed_before_a_cache_hit() {
        let mut s = step();
        assert_eq!(virtual_env(&s).unwrap()["PATH"], "/usr/bin:/bin");
        s.toolchain.installation_id = Some("dependencies".into());
        assert_eq!(virtual_env(&s).unwrap()["PATH"], "/tools:/usr/bin:/bin");
        for path in ["/tools:/usr/bin:/bin", "/usr/bin:/tools"] {
            s.env.insert("PATH".into(), path.into());
            assert!(virtual_env(&s).is_err());
        }
        s.env.remove("PATH");
        s.env
            .insert("PNPM_CONFIG_VERIFY_DEPS_BEFORE_RUN".into(), "false".into());
        assert!(virtual_env(&s).is_err());
    }

    #[test]
    fn mutable_or_unidentified_hosts_are_never_shared() {
        let mut s = step();
        assert!(!virtual_cacheable(&s));
        let key = "VEPO_FROZEN_HOST_ID".to_string();
        for invalid in ["".to_string(), "z".repeat(64), "a".repeat(63)] {
            s.env.insert(key.clone(), invalid);
            assert!(!virtual_cacheable(&s));
        }
        s.env.insert(key, "a".repeat(64));
        assert!(virtual_cacheable(&s));
        s.cacheable = false;
        assert!(!virtual_cacheable(&s));
    }

    #[test]
    fn virtual_keys_bind_image_tools_and_environment_and_exclude_revision_labels() {
        let mut s = step();
        s.env.insert("VEPO_FROZEN_HOST_ID".into(), "a".repeat(64));
        let mut hashes = BTreeMap::from([("/usr/bin/sh".into(), "shell".into())]);
        let key = virtual_recipe(&s, &hashes).unwrap();
        let native = recipe_digest(&s, &hashes).unwrap();
        assert_ne!(native, key);
        for previous in [
            "vepo.compute.virtual.bwrap./work.v1",
            "vepo.compute.virtual.bwrap./work.v2",
            "vepo.compute.virtual.bwrap./work.v3",
        ] {
            assert_ne!(compute_key(previous, &native), key);
        }
        s.name = "other".into();
        assert_eq!(virtual_recipe(&s, &hashes).unwrap(), key);

        let mut other = s.clone();
        other
            .env
            .insert("VEPO_FROZEN_HOST_ID".into(), "b".repeat(64));
        assert_ne!(virtual_recipe(&other, &hashes).unwrap(), key);
        other = s.clone();
        other.toolchain.installation_id = Some("dependencies".into());
        assert_ne!(virtual_recipe(&other, &hashes).unwrap(), key);
        other = s.clone();
        other.command.push("--new".into());
        assert_ne!(virtual_recipe(&other, &hashes).unwrap(), key);
        hashes.insert("/usr/bin/sh".into(), "different shell".into());
        assert_ne!(virtual_recipe(&s, &hashes).unwrap(), key);
    }
}
