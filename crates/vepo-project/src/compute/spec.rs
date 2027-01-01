//! Declarative computation plan and step specifications with Kahn's topological validation.

use super::ComputeError;
use globset::{Glob, GlobSet, GlobSetBuilder};
use serde::{Deserialize, Serialize};
use std::cmp::Reverse;
use std::collections::{BTreeMap, BinaryHeap, HashMap, HashSet};
use std::path::Path;
use vepo_core::validate_rel_path;

/// Which repository files are hashed into a step's input digest.
#[derive(Debug, Clone, Default, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub enum InputSpec {
    /// Every file in the virtual repository view.
    #[default]
    FullTree,
    /// Only files equal to or beneath one of the given relative path prefixes.
    PathPrefixes(Vec<String>),
    /// Only files matching one of the given glob patterns.
    Globs(Vec<String>),
    /// Dynamic observed-input mode: always hashes `always_keyed`, excludes `ignored`,
    /// and matches prior recorded observed-input sets for the same recipe.
    /// When no observed trace is available yet, hashes ALL non-ignored files.
    Observed {
        #[serde(default)]
        always_keyed: Vec<String>,
        #[serde(default)]
        ignored: Vec<String>,
    },
}

impl InputSpec {
    /// Validate prefixes and glob patterns strictly (rejecting `..`, absolute paths,
    /// and malformed globs).
    pub fn validate(&self) -> Result<(), ComputeError> {
        match self {
            InputSpec::FullTree => Ok(()),
            InputSpec::PathPrefixes(prefixes) => {
                for p in prefixes {
                    normalize_input_prefix(p)?;
                }
                Ok(())
            }
            InputSpec::Globs(globs) => {
                compile_globset(globs)?;
                Ok(())
            }
            InputSpec::Observed {
                always_keyed,
                ignored,
            } => {
                for pat in always_keyed {
                    validate_pattern_or_prefix(pat)?;
                }
                for pat in ignored {
                    validate_pattern_or_prefix(pat)?;
                }
                Ok(())
            }
        }
    }

    /// Canonical binary encoding of this input selector with explicit variant tags,
    /// vector lengths, and length-prefixed entries so distinct selectors (such as
    /// `PathPrefixes([])` vs `PathPrefixes(["."])`) can never collide.
    pub fn canonical_selector_bytes(&self) -> Vec<u8> {
        fn push_str(out: &mut Vec<u8>, s: &str) {
            out.extend_from_slice(&(s.len() as u64).to_le_bytes());
            out.extend_from_slice(s.as_bytes());
        }
        fn push_vec(out: &mut Vec<u8>, items: &[String]) {
            out.extend_from_slice(&(items.len() as u64).to_le_bytes());
            for item in items {
                push_str(out, item);
            }
        }

        let mut out = Vec::new();
        match self {
            InputSpec::FullTree => {
                out.push(0u8);
            }
            InputSpec::PathPrefixes(prefixes) => {
                out.push(1u8);
                let mut norm: Vec<String> = prefixes
                    .iter()
                    .map(|p| normalize_input_prefix(p).unwrap_or_else(|_| p.clone()))
                    .collect();
                norm.sort();
                norm.dedup();
                push_vec(&mut out, &norm);
            }
            InputSpec::Globs(globs) => {
                out.push(2u8);
                let mut sorted = globs.clone();
                sorted.sort();
                sorted.dedup();
                push_vec(&mut out, &sorted);
            }
            InputSpec::Observed {
                always_keyed,
                ignored,
            } => {
                out.push(3u8);
                let mut sorted_always = always_keyed.clone();
                sorted_always.sort();
                sorted_always.dedup();
                push_vec(&mut out, &sorted_always);

                let mut sorted_ignored = ignored.clone();
                sorted_ignored.sort();
                sorted_ignored.dedup();
                push_vec(&mut out, &sorted_ignored);
            }
        }
        out
    }

    /// Canonical string representation used as part of the `BaseMerkleCache` key.
    pub fn canonical_key(&self) -> String {
        let bytes = self.canonical_selector_bytes();
        let mut hex = String::with_capacity(bytes.len() * 2);
        for b in bytes {
            use std::fmt::Write as _;
            let _ = write!(&mut hex, "{b:02x}");
        }
        hex
    }
}

/// External toolchain identity hashed into the recipe digest.
#[derive(Debug, Clone, Default, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct ToolchainSpec {
    #[serde(default)]
    pub binaries: Vec<String>,
    #[serde(default)]
    pub installation_id: Option<String>,
}

fn default_cacheable() -> bool {
    true
}

/// A single build, check, lint, or test step in a computation DAG.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct ComputeSpec {
    pub name: String,
    pub command: Vec<String>,
    #[serde(default)]
    pub inputs: InputSpec,
    #[serde(default)]
    pub outputs: Vec<String>,
    #[serde(default)]
    pub deps: Vec<String>,
    #[serde(default)]
    pub env: BTreeMap<String, String>,
    #[serde(default)]
    pub readonly_paths: Vec<String>,
    #[serde(default)]
    pub toolchain: ToolchainSpec,
    #[serde(default = "default_cacheable")]
    pub cacheable: bool,
}

/// A DAG of `ComputeSpec` steps to execute over one or more Deltas.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct ComputePlan {
    pub steps: Vec<ComputeSpec>,
}

/// Reuse the deduplicated edges from validation for each Delta's readiness counters.
pub(super) struct StepGraph {
    pub order: Vec<usize>,
    pub dependencies: Vec<usize>,
    pub dependents: Vec<Vec<usize>>,
}

impl StepGraph {
    /// Greedily link each step to at most one direct child that has not
    /// already been linked from another parent. This partitions the DAG
    /// into chains, each of which can run at most one step at a time.
    /// A non-minimal cover may overestimate concurrency, never restrict it.
    pub(super) fn worker_bound(&self) -> usize {
        let mut linked = vec![false; self.order.len()];
        let mut chains = self.order.len();
        for children in &self.dependents {
            if let Some(&child) = children.iter().find(|&&child| !linked[child]) {
                linked[child] = true;
                chains -= 1;
            }
        }
        chains
    }
}

impl ComputePlan {
    /// Parse a JSON-encoded `ComputePlan`.
    pub fn from_json_str(raw: &str) -> Result<Self, ComputeError> {
        let plan: Self = serde_json::from_str(raw)?;
        Ok(plan)
    }

    /// Validate all steps and return a deterministic topological execution order (indices into
    /// `self.steps`) computed via Kahn's algorithm.
    ///
    /// Rejects:
    /// - empty plans, empty step names, or empty commands
    /// - duplicate step names
    /// - unknown dependencies
    /// - dependency cycles (including self-dependencies)
    /// - invalid output paths, readonly paths, input prefixes, or malformed globs
    pub fn validate(&self) -> Result<Vec<usize>, ComputeError> {
        Ok(self.graph(false)?.order)
    }

    /// A virtual producer must declare disjoint output roots. Native capture
    /// accepts redundant descendants and deduplicates them before staging.
    pub fn validate_virtual(&self) -> Result<Vec<usize>, ComputeError> {
        Ok(self.graph(true)?.order)
    }

    pub(super) fn graph(&self, virtual_run: bool) -> Result<StepGraph, ComputeError> {
        let n = self.steps.len();
        if n == 0 {
            return Err(ComputeError::InvalidPlan(
                "a compute plan requires at least one step".into(),
            ));
        }
        let mut name_to_idx: HashMap<&str, usize> = HashMap::with_capacity(n);
        let mut normalized_outputs: Vec<Vec<String>> = Vec::with_capacity(n);

        for (idx, step) in self.steps.iter().enumerate() {
            let trimmed = step.name.trim();
            if trimmed.is_empty() || trimmed != step.name {
                return Err(ComputeError::InvalidPlan(format!(
                    "step at index {idx} has empty or whitespace-padded name {:?}",
                    step.name
                )));
            }
            if step.command.is_empty() || step.command[0].trim().is_empty() {
                return Err(ComputeError::InvalidPlan(format!(
                    "step {:?} has an empty command",
                    step.name
                )));
            }
            if name_to_idx.insert(step.name.as_str(), idx).is_some() {
                return Err(ComputeError::InvalidPlan(format!(
                    "duplicate step name {:?}",
                    step.name
                )));
            }

            step.inputs.validate().map_err(|e| {
                ComputeError::InvalidPlan(format!("step {:?} has invalid inputs: {e}", step.name))
            })?;

            let mut seen_outputs = HashSet::new();
            let mut step_outputs = Vec::with_capacity(step.outputs.len());
            for out in &step.outputs {
                let normalized = normalize_output_path(out)?;
                if !seen_outputs.insert(normalized.clone()) {
                    return Err(ComputeError::InvalidPlan(format!(
                        "step {:?} declares duplicate output path {:?}",
                        step.name, out
                    )));
                }
                step_outputs.push(normalized);
            }
            if virtual_run {
                for out in &step_outputs {
                    for (slash, _) in out.match_indices('/') {
                        let ancestor = &out[..slash];
                        if seen_outputs.contains(ancestor) {
                            return Err(ComputeError::InvalidPlan(format!(
                                "step {:?} has nested output paths {ancestor:?} and {out:?}",
                                step.name
                            )));
                        }
                    }
                }
            }
            normalized_outputs.push(step_outputs);

            for bin in &step.toolchain.binaries {
                validate_toolchain_binary(bin).map_err(|e| {
                    ComputeError::InvalidPlan(format!(
                        "step {:?} has invalid toolchain binary {:?}: {e}",
                        step.name, bin
                    ))
                })?;
            }

            if let Some(path_val) = step.env.get("PATH") {
                validate_path_env(path_val).map_err(|e| {
                    ComputeError::InvalidPlan(format!(
                        "step {:?} has invalid PATH in env: {e}",
                        step.name
                    ))
                })?;
            }

            for ro in &step.readonly_paths {
                let norm = ro.trim_end_matches('/');
                validate_rel_path(norm).map_err(|e| {
                    ComputeError::InvalidPlan(format!(
                        "step {:?} has invalid readonly path {:?}: {e}",
                        step.name, ro
                    ))
                })?;
            }
        }

        // Build adjacency list (dep -> dependents) and in-degree table.
        let mut in_degree = vec![0usize; n];
        let mut dependents: Vec<Vec<usize>> = vec![Vec::new(); n];

        for (idx, step) in self.steps.iter().enumerate() {
            let mut seen_deps = HashSet::new();
            for dep in &step.deps {
                let Some(&dep_idx) = name_to_idx.get(dep.as_str()) else {
                    return Err(ComputeError::InvalidPlan(format!(
                        "step {:?} depends on unknown step {:?}",
                        step.name, dep
                    )));
                };
                if dep_idx == idx {
                    return Err(ComputeError::InvalidPlan(format!(
                        "step {:?} depends on itself (cycle)",
                        step.name
                    )));
                }
                if seen_deps.insert(dep_idx) {
                    dependents[dep_idx].push(idx);
                    in_degree[idx] += 1;
                }
            }
        }

        // Kahn's algorithm with min-heap for deterministic declaration-order tie-breaking.
        let mut ready: BinaryHeap<Reverse<usize>> = BinaryHeap::new();
        for (idx, &deg) in in_degree.iter().enumerate() {
            if deg == 0 {
                ready.push(Reverse(idx));
            }
        }

        let dependencies = in_degree.clone();
        let mut order = Vec::with_capacity(n);
        while let Some(Reverse(u)) = ready.pop() {
            order.push(u);
            for &v in &dependents[u] {
                in_degree[v] -= 1;
                if in_degree[v] == 0 {
                    ready.push(Reverse(v));
                }
            }
        }

        if order.len() != n {
            let stuck: Vec<&str> = self
                .steps
                .iter()
                .enumerate()
                .filter(|(i, _)| in_degree[*i] > 0)
                .map(|(_, s)| s.name.as_str())
                .collect();
            return Err(ComputeError::InvalidPlan(format!(
                "dependency cycle detected involving steps: {}",
                stuck.join(", ")
            )));
        }

        // Reject overlapping or nested output paths across distinct upstream dependencies.
        for step in &self.steps {
            if step.deps.len() < 2 {
                continue;
            }
            let mut unique_deps: Vec<usize> = Vec::with_capacity(step.deps.len());
            let mut seen = HashSet::with_capacity(step.deps.len());
            for dep in &step.deps {
                if let Some(&dep_idx) = name_to_idx.get(dep.as_str()) {
                    if seen.insert(dep_idx) {
                        unique_deps.push(dep_idx);
                    }
                }
            }
            for i in 0..unique_deps.len() {
                let dep_a = unique_deps[i];
                for &dep_b in &unique_deps[i + 1..] {
                    for out_a in &normalized_outputs[dep_a] {
                        for out_b in &normalized_outputs[dep_b] {
                            if paths_overlap(out_a, out_b) {
                                return Err(ComputeError::InvalidPlan(format!(
                                    "step {:?} has overlapping upstream outputs: dep {:?} declares {:?} and dep {:?} declares {:?}",
                                    step.name,
                                    self.steps[dep_a].name,
                                    out_a,
                                    self.steps[dep_b].name,
                                    out_b
                                )));
                            }
                        }
                    }
                }
            }
        }

        Ok(StepGraph {
            order,
            dependencies,
            dependents,
        })
    }
}

/// Validate and canonicalize a declared output path (allowing trailing `/` for directories).
pub(crate) fn normalize_output_path(raw: &str) -> Result<String, ComputeError> {
    if raw.is_empty() || raw == "/" || raw == "." {
        return Err(ComputeError::InvalidPlan(format!(
            "invalid output path {raw:?}"
        )));
    }
    let trimmed = raw.trim_end_matches('/');
    if trimmed.is_empty() {
        return Err(ComputeError::InvalidPlan(format!(
            "invalid output path {raw:?}"
        )));
    }
    let normalized = validate_rel_path(trimmed)
        .map_err(|e| ComputeError::InvalidPlan(format!("invalid output path {raw:?}: {e}")))?;
    if normalized == ".git"
        || normalized.starts_with(".git/")
        || normalized == ".vepo"
        || normalized.starts_with(".vepo/")
    {
        return Err(ComputeError::InvalidPlan(format!(
            "output path {raw:?} cannot target .git or .vepo"
        )));
    }
    Ok(normalized)
}

/// Normalize and strictly validate an `InputSpec::PathPrefixes` entry.
///
/// - Normalizes leading `./` and trailing `/`.
/// - `""` or `"."` normalizes to `""` (whole tree).
/// - Rejects absolute paths, `..` traversal, backslashes, or non-canonical interior `.` / `//`.
pub(crate) fn normalize_input_prefix(raw: &str) -> Result<String, ComputeError> {
    if raw.contains('\\') || raw.starts_with('/') {
        return Err(ComputeError::InvalidPlan(format!(
            "invalid input path prefix {raw:?}"
        )));
    }
    let mut s = raw;
    while let Some(rest) = s.strip_prefix("./") {
        s = rest;
    }
    let s = s.trim_end_matches('/');
    if s.is_empty() || s == "." {
        return Ok(String::new());
    }
    if s.contains("//") {
        return Err(ComputeError::InvalidPlan(format!(
            "non-canonical input path prefix {raw:?} (contains empty segment)"
        )));
    }
    for comp in s.split('/') {
        if comp == "." || comp == ".." {
            return Err(ComputeError::InvalidPlan(format!(
                "invalid input path prefix {raw:?} (contains {comp:?})"
            )));
        }
    }
    let validated = validate_rel_path(s).map_err(|e| {
        ComputeError::InvalidPlan(format!("invalid input path prefix {raw:?}: {e}"))
    })?;
    Ok(validated)
}

/// Validate that a glob pattern is canonical and can match normalized repo-relative paths.
///
/// Rejects empty patterns, leading `./` or bare `.`, leading `/`, backslashes `\`,
/// empty segments `//`, and `.` or `..` path components.
pub(crate) fn validate_canonical_glob(pat: &str) -> Result<Glob, ComputeError> {
    if pat.is_empty() {
        return Err(ComputeError::InvalidPlan("empty glob pattern".into()));
    }
    if pat == "." || pat.starts_with("./") {
        return Err(ComputeError::InvalidPlan(format!(
            "non-canonical glob pattern {pat:?} (must not start with \"./\" or \".\")"
        )));
    }
    if pat.starts_with('/') {
        return Err(ComputeError::InvalidPlan(format!(
            "non-canonical glob pattern {pat:?} (must be relative, not start with \"/\")"
        )));
    }
    if pat.contains('\\') {
        return Err(ComputeError::InvalidPlan(format!(
            "non-canonical glob pattern {pat:?} (must use \"/\", not \"\\\\\")"
        )));
    }
    if pat.contains("//") {
        return Err(ComputeError::InvalidPlan(format!(
            "non-canonical glob pattern {pat:?} (contains empty segment \"//\")"
        )));
    }
    for comp in pat.split('/') {
        if comp == "." || comp == ".." {
            return Err(ComputeError::InvalidPlan(format!(
                "non-canonical glob pattern {pat:?} (contains {comp:?} path component)"
            )));
        }
    }
    Glob::new(pat)
        .map_err(|e| ComputeError::InvalidPlan(format!("invalid glob pattern {pat:?}: {e}")))
}

/// Compile a slice of glob patterns strictly via `globset::Glob::new` (never falls back on error).
pub(crate) fn compile_globset(globs: &[String]) -> Result<GlobSet, ComputeError> {
    let mut builder = GlobSetBuilder::new();
    for pat in globs {
        let g = validate_canonical_glob(pat)?;
        builder.add(g);
    }
    builder
        .build()
        .map_err(|e| ComputeError::InvalidPlan(format!("failed to build globset: {e}")))
}

fn validate_pattern_or_prefix(pat: &str) -> Result<(), ComputeError> {
    validate_canonical_glob(pat)?;
    Ok(())
}

fn paths_overlap(a: &str, b: &str) -> bool {
    let pa = Path::new(a);
    let pb = Path::new(b);
    pa.starts_with(pb) || pb.starts_with(pa)
}

/// Validate a toolchain binary specifier: must be either a bare binary name (no `/`, no `\`,
/// not starting with `.`) resolved via `PATH`, or an absolute path. Relative paths like
/// `./scripts/tool.sh` or `bin/tool` are rejected because repo-local tools belong in `inputs`.
pub(crate) fn validate_toolchain_binary(bin: &str) -> Result<(), ComputeError> {
    if bin.is_empty() || bin.trim() != bin {
        return Err(ComputeError::InvalidPlan(format!(
            "empty or whitespace-padded toolchain binary {bin:?}"
        )));
    }
    if bin == "." || bin == ".." || bin.starts_with('.') {
        return Err(ComputeError::InvalidPlan(format!(
            "relative toolchain binary {bin:?} is not allowed (repo-local tools belong in inputs)"
        )));
    }
    if (bin.contains('/') || bin.contains('\\')) && !Path::new(bin).is_absolute() {
        return Err(ComputeError::InvalidPlan(format!(
            "relative toolchain binary {bin:?} is not allowed (repo-local tools belong in inputs)"
        )));
    }
    Ok(())
}

/// Validate an explicit `PATH` environment variable: must be non-empty and every segment
/// must be a non-empty absolute path (no relative segments such as `.` or `bin`).
pub(crate) fn validate_path_env(path_val: &str) -> Result<(), ComputeError> {
    if path_val.is_empty() {
        return Err(ComputeError::InvalidPlan(
            "PATH must not be empty".to_string(),
        ));
    }
    for seg in std::env::split_paths(path_val) {
        if seg.as_os_str().is_empty() || !seg.is_absolute() {
            return Err(ComputeError::InvalidPlan(format!(
                "PATH segment {:?} must be an absolute path (in PATH={path_val:?})",
                seg
            )));
        }
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_successful_plan_must_have_work() {
        assert!(ComputePlan { steps: vec![] }.validate().is_err());
    }

    #[test]
    fn virtual_output_roots_within_a_step_must_be_disjoint() {
        let mut plan = ComputePlan::from_json_str(
            r#"{"steps":[{"name":"build","command":["build"],"outputs":["dist/a/b","dist/"]}]}"#,
        )
        .unwrap();
        plan.validate().unwrap();
        assert!(plan.validate_virtual().is_err());
        plan.steps[0].outputs.reverse();
        plan.validate().unwrap();
        assert!(plan.validate_virtual().is_err());
        plan.steps[0].outputs[0] = "distribution".into();
        plan.validate_virtual().unwrap();
    }
}
