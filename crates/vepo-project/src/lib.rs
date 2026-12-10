pub mod linux_overlay;
pub mod mac_skeleton;
pub mod mac_vm;
pub mod split_plane;

pub use linux_overlay::LinuxOverlayProjector;
pub use mac_skeleton::MacWarmSkeletonProjector;
pub use mac_vm::MacMicroVMProjector;
pub use split_plane::SplitPlaneClassifier;

use serde::{Deserialize, Serialize};
use std::collections::BTreeMap;
use std::path::{Path, PathBuf};
use thiserror::Error;
use vepo_core::{Delta, DeltaOp, Provenance, StoreError, VepoStore};
use vepo_direct::{DirectError, VirtualView};
use vepo_lift::{lift_file, LiftError};

#[derive(Debug, Error)]
pub enum ProjectError {
    #[error("I/O error: {0}")]
    Io(#[from] std::io::Error),
    #[error("direct view error: {0}")]
    Direct(#[from] DirectError),
    #[error("lift error: {0}")]
    Lift(#[from] LiftError),
    #[error("store error: {0}")]
    Store(#[from] StoreError),
    #[error("projector backend error: {0}")]
    Backend(String),
}

#[derive(Debug, Clone, Default)]
pub struct MountOpts {
    /// Optional synthesized `.env` content projected only inside the virtual checkout.
    pub virtual_env_file: Option<String>,
    /// Subpaths to enforce read-only during execution (e.g. `tests/` anti-cheat mode).
    pub readonly_paths: Vec<String>,
    /// Optional shell hook run after mount (receives `VEPO_MOUNT_PATH`).
    pub on_mount_hook: Option<String>,
    /// Optional shell hook run before unmount.
    pub on_teardown_hook: Option<String>,
}

#[derive(Debug, Clone)]
pub struct MountedCheckout {
    pub mount_path: PathBuf,
    pub canonical_path: PathBuf,
    pub applied_paths: Vec<String>,
    pub pre_snapshot: BTreeMap<String, (u64, i128)>,
    pub upper_dir: Option<PathBuf>,
    pub work_dir: Option<PathBuf>,
    pub mount_ms: u128,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ExecReport {
    pub exit_code: i32,
    pub stdout: String,
    pub stderr: String,
    pub duration_ms: u128,
}

#[derive(Debug, Clone)]
pub struct RawWrite {
    pub path: String,
    pub content: Option<Vec<u8>>,
    pub executable: bool,
}

#[derive(Debug, Clone)]
pub struct RawWriteSet {
    pub writes: Vec<RawWrite>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct RunOutcome {
    pub exec: ExecReport,
    pub mount_ms: u128,
    pub source_files_lifted: Vec<String>,
    pub artifact_files_ignored: Vec<String>,
    pub new_delta_id: Option<String>,
}

pub trait Projector {
    fn mount(&self, view: &VirtualView<'_>, opts: &MountOpts) -> Result<MountedCheckout, ProjectError>;
    fn exec(
        &self,
        checkout: &MountedCheckout,
        program: &str,
        args: &[String],
        extra_env: &BTreeMap<String, String>,
        readonly_paths: &[String],
    ) -> Result<ExecReport, ProjectError>;
    fn capture_writes(&self, checkout: &MountedCheckout) -> Result<RawWriteSet, ProjectError>;
    fn unmount(&self, checkout: MountedCheckout) -> Result<(), ProjectError>;
}

/// High-level closed-loop execution:
/// 1. Mounts `Base ⊕ Δ` via the chosen `Projector`
/// 2. Runs optional `on_mount` hook
/// 3. Executes `program args...` with write isolation
/// 4. Captures writes and classifies them via `SplitPlaneClassifier`
///    - Source Plane writes -> automatically lifted via Tree-sitter into a new child `Delta`!
///    - Artifact Plane writes -> ignored from Delta (never pollutes diffs!)
/// 5. Runs optional `on_teardown` hook and reverts/unmounts cleanly
#[allow(clippy::too_many_arguments)]
pub fn run_in_virtual_checkout(
    projector: &dyn Projector,
    store: &VepoStore,
    repo_root: &Path,
    delta: &Delta,
    ref_to_update: Option<&str>,
    program: &str,
    args: &[String],
    extra_env: &BTreeMap<String, String>,
    opts: &MountOpts,
    capture_to_delta: bool,
) -> Result<RunOutcome, ProjectError> {
    let view = VirtualView::new(repo_root, &delta.ops, store.cas());
    let checkout = projector.mount(&view, opts)?;
    let mount_ms = checkout.mount_ms;

    if let Some(hook) = &opts.on_mount_hook {
        let _ = std::process::Command::new("sh")
            .args(["-c", hook])
            .env("VEPO_MOUNT_PATH", &checkout.mount_path)
            .status();
    }

    let exec_res = projector.exec(&checkout, program, args, extra_env, &opts.readonly_paths);

    let mut source_files_lifted = Vec::new();
    let mut artifact_files_ignored = Vec::new();
    let mut new_delta_id = None;

    if capture_to_delta {
        let raw_writes = projector.capture_writes(&checkout)?;
        let classifier = SplitPlaneClassifier::for_repo(repo_root);
        let mut next_ops: Vec<DeltaOp> = delta.ops.clone();

        for w in raw_writes.writes {
            if classifier.is_artifact(&w.path, false) {
                artifact_files_ignored.push(w.path);
                continue;
            }
            // Source Plane mutation: lift against Base!
            let base_full = repo_root.join(&w.path);
            let base_bytes = if base_full.is_file() {
                Some(std::fs::read(&base_full)?)
            } else {
                None
            };
            let lifted = lift_file(
                &w.path,
                base_bytes.as_deref(),
                w.content.as_deref(),
                w.executable,
                store.cas(),
            )?;
            next_ops.retain(|op| op.path != w.path);
            next_ops.extend(lifted);
            source_files_lifted.push(w.path);
        }

        if !source_files_lifted.is_empty() {
            let next_delta = store.create_delta(
                ref_to_update,
                vec![delta.id.clone()],
                delta.base.clone(),
                next_ops,
                Provenance::new("vepo-run", format!("exec: {program} {}", args.join(" "))),
            )?;
            new_delta_id = Some(next_delta.id.0);
        }
    }

    if let Some(hook) = &opts.on_teardown_hook {
        let _ = std::process::Command::new("sh")
            .args(["-c", hook])
            .env("VEPO_MOUNT_PATH", &checkout.mount_path)
            .status();
    }

    projector.unmount(checkout)?;

    let exec = exec_res?;
    Ok(RunOutcome {
        exec,
        mount_ms,
        source_files_lifted,
        artifact_files_ignored,
        new_delta_id,
    })
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::fs;
    use tempfile::TempDir;
    use vepo_core::BaseRef;

    #[test]
    fn mac_warm_skeleton_runs_isolated_and_lifts_source_writes_only() {
        let dir = TempDir::new().unwrap();
        let root = dir.path();
        fs::create_dir_all(root.join("src")).unwrap();
        fs::write(root.join(".gitignore"), "dist/\n*.log\n").unwrap();
        fs::write(
            root.join("src/lib.ts"),
            "export function greet() { return 'base'; }\n",
        )
        .unwrap();

        let store = VepoStore::init(root).unwrap();
        let d0 = store
            .create_delta(
                Some("agent-a"),
                vec![],
                BaseRef {
                    repo_root: root.display().to_string(),
                    git_oid: "111122223333".into(),
                },
                vec![],
                Provenance::new("agent-a", "init"),
            )
            .unwrap();

        let projector = MacWarmSkeletonProjector::new(root, "111122223333");

        // Run a command that writes BOTH a source file (src/lib.ts) AND an ignored artifact (dist/out.js)
        let outcome = run_in_virtual_checkout(
            &projector,
            &store,
            root,
            &d0,
            Some("agent-a"),
            "sh",
            &[
                "-c".into(),
                "mkdir -p dist && echo 'artifact' > dist/out.js && printf \"export function greet() { return 'base'; }\\n\\nexport function added() { return 42; }\\n\" > src/lib.ts".into(),
            ],
            &BTreeMap::new(),
            &MountOpts::default(),
            true,
        )
        .unwrap();

        assert_eq!(outcome.exec.exit_code, 0);
        assert_eq!(outcome.source_files_lifted, vec!["src/lib.ts"]);
        assert!(outcome.artifact_files_ignored.iter().any(|p| p == "dist/out.js"));
        assert!(outcome.new_delta_id.is_some());

        // Host file MUST be 100% untouched!
        let host_txt = fs::read_to_string(root.join("src/lib.ts")).unwrap();
        assert!(!host_txt.contains("added"));
        assert!(!root.join("dist/out.js").exists());

        // Delta now has the lifted Tier-1 `AddDecl(added)` op!
        let d1 = store.resolve("agent-a").unwrap();
        assert_eq!(d1.ops.len(), 1);
        assert_eq!(d1.ops[0].key, "decl:added#body");
    }
}
