//! Domain-separated content-addressed cache keys + O(k) Adaptive Merkle Subtree Input Hashing.
//!
//! Key properties:
//! - **Base-OID-independent**: both `recipe_digest` and `input_digest` depend purely on
//!   canonical content/metadata/recipe semantics, never on `base_oid`.
//! - **O(k) incremental Merkle hashing (`BaseMerkleCache`)**: for pinned Git bases, the base
//!   directory Merkle trie is built once per `(base_oid, InputSpec)` in parallel and memoized.
//!   Each candidate Delta touching `k` matching paths only re-hashes those `k` leaves and
//!   updates their ancestor directory nodes in `O(k * depth)` — bit-for-bit identical to
//!   hashing the entire `Base ⊕ Δ` tree from scratch.

use super::executor::{step_env, StepEnv};
use super::spec::{
    compile_globset, normalize_input_prefix, normalize_output_path, ComputeSpec, InputSpec,
    ToolchainSpec,
};
use super::ComputeError;
use globset::GlobSet;
use rayon::prelude::*;
use std::collections::{BTreeMap, BTreeSet, HashMap};
use std::fs::{self, File};
use std::io::Read;
use std::path::{Path, PathBuf};
use std::sync::{Arc, RwLock};
use vepo_core::{CasStore, Delta, OpKind};
use vepo_direct::source::Leaf;
use vepo_direct::VirtualView;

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
    files: BTreeMap<String, Digest>,
    dirs: BTreeMap<String, Arc<MerkleNode>>,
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

    pub fn digest_hex(&self) -> String {
        blake3::Hash::from(self.digest).to_hex().to_string()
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

/// Thread-safe in-memory cache of precomputed base Merkle tries for `O(k)` per-Delta hashing.
#[derive(Debug, Default)]
pub struct BaseMerkleCache {
    entries: RwLock<HashMap<BaseCacheKey, Arc<MerkleNode>>>,
}

impl BaseMerkleCache {
    pub fn new() -> Self {
        Self::default()
    }

    pub fn len(&self) -> usize {
        self.entries.read().map(|m| m.len()).unwrap_or(0)
    }

    pub fn is_empty(&self) -> bool {
        self.len() == 0
    }

    /// Compute the canonical `input_digest` for `(delta, input_spec, upstream_artifacts)` in
    /// `O(k * depth)` time for pinned Git bases (hashing each `(base_oid, input_spec)` once).
    pub fn compute_input_digest(
        &self,
        repo_root: &Path,
        delta: &Delta,
        cas: &CasStore,
        input_spec: &InputSpec,
        upstream_artifacts: &BTreeMap<String, String>,
    ) -> Result<String, ComputeError> {
        let matcher = InputMatcher::compile(input_spec)?;
        let base_oid = delta.base.git_oid.as_str();
        let is_pinned = is_pinned_git_oid(base_oid);

        let base_tree = if is_pinned {
            let cache_key = BaseCacheKey {
                base_oid: base_oid.to_string(),
                input_spec_key: input_spec.canonical_selector_bytes(),
            };
            if let Some(existing) = self
                .entries
                .read()
                .ok()
                .and_then(|m| m.get(&cache_key).cloned())
            {
                existing
            } else {
                let built = build_base_merkle_tree(repo_root, Some(base_oid), cas, &matcher)?;
                if let Ok(mut guard) = self.entries.write() {
                    guard.insert(cache_key, Arc::clone(&built));
                }
                built
            }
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

        Ok(finalize_merkle_input_digest(
            &final_tree.digest(),
            upstream_artifacts,
        ))
    }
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
    let empty_view = VirtualView::new_with_base(repo_root, base_oid.map(str::to_string), &[], cas);
    let all_files = empty_view.list_files()?;
    let matching: Vec<String> = all_files
        .into_iter()
        .filter(|p| matcher.matches(p))
        .collect();

    let leaves: Vec<LeafEntry> = matching
        .par_iter()
        .map(|rel| -> Result<Option<LeafEntry>, ComputeError> {
            let leaf = empty_view.leaf(rel)?;
            Ok(hash_leaf(rel, &leaf).map(|d| (rel.clone(), d)))
        })
        .collect::<Result<Vec<_>, _>>()?
        .into_iter()
        .flatten()
        .collect();
    Ok(MerkleNode::from_leaves(leaves))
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
    recipe_digest_with_env(spec, toolchain_hashes, &step_env(spec))
}

pub(super) fn recipe_digest_with_env(
    spec: &ComputeSpec,
    toolchain_hashes: &BTreeMap<String, String>,
    env: &StepEnv,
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

    h.update(&(env.len() as u64).to_le_bytes());
    for (k, v) in env {
        feed_bytes(&mut h, k.as_encoded_bytes());
        feed_bytes(&mut h, v.as_encoded_bytes());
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
/// environment `PATH` (falling back to the host `PATH`) and `cwd` for relative paths.
///
/// Deduplicates hashing strictly within `batch_cache` (fresh per `run_plan`/`run_batch`
/// invocation) and never uses a process-wide `(mtime, len)` cache, so in-place binary
/// replacements with identical length and timestamp are always rehashed on subsequent batches.
pub fn resolve_toolchain_with_env(
    spec: &ToolchainSpec,
    env: &BTreeMap<String, String>,
    cwd: &Path,
    batch_cache: &mut HashMap<PathBuf, String>,
) -> Result<BTreeMap<String, String>, ComputeError> {
    let path = env
        .get("PATH")
        .map(std::ffi::OsString::from)
        .or_else(|| std::env::var_os("PATH"));
    resolve_toolchain_with_path(spec, path.as_deref(), cwd, batch_cache)
}

pub(super) fn resolve_toolchain_with_path(
    spec: &ToolchainSpec,
    path: Option<&std::ffi::OsStr>,
    cwd: &Path,
    batch_cache: &mut HashMap<PathBuf, String>,
) -> Result<BTreeMap<String, String>, ComputeError> {
    let mut result = BTreeMap::new();
    for bin in &spec.binaries {
        let resolved = find_binary_with_env(bin, path, cwd)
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

/// Resolve and BLAKE3-hash every binary listed in `spec.binaries` against the host `PATH`
/// and current working directory without process-wide caching.
pub fn resolve_toolchain(spec: &ToolchainSpec) -> Result<BTreeMap<String, String>, ComputeError> {
    let cwd = std::env::current_dir().unwrap_or_else(|_| PathBuf::from("."));
    let mut batch_cache = HashMap::new();
    resolve_toolchain_with_env(spec, &BTreeMap::new(), &cwd, &mut batch_cache)
}

fn find_binary_with_env(bin: &str, path: Option<&std::ffi::OsStr>, cwd: &Path) -> Option<PathBuf> {
    let p = Path::new(bin);
    if bin.contains('/') || bin.contains('\\') {
        let candidate = if p.is_absolute() {
            p.to_path_buf()
        } else {
            cwd.join(p)
        };
        return is_executable_file(&candidate).then_some(candidate);
    }
    let path_var = path?;
    if path_var.is_empty() {
        return None;
    }
    for dir in std::env::split_paths(path_var) {
        let search_dir = if dir.as_os_str().is_empty() {
            cwd.to_path_buf()
        } else if dir.is_relative() {
            cwd.join(&dir)
        } else {
            dir
        };
        let candidate = search_dir.join(bin);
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
