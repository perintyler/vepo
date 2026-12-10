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
use vepo_core::{Delta, DeltaOp, PathError, Provenance, StoreError, VepoStore};
use vepo_direct::{read_base_file, DirectError, VirtualView};
use vepo_lift::{lift_file, LiftError};

#[derive(Debug, Error)]
pub enum ProjectError {
    #[error("I/O error: {0}")]
    Io(#[from] std::io::Error),
    #[error("invalid path: {0}")]
    InvalidPath(#[from] PathError),
    #[error("direct view error: {0}")]
    Direct(#[from] DirectError),
    #[error("lift error: {0}")]
    Lift(#[from] LiftError),
    #[error("store error: {0}")]
    Store(#[from] StoreError),
    #[error("projector backend error: {0}")]
    Backend(String),
}

#[derive(Debug, Clone)]
pub struct MountOpts {
    /// Optional synthesized `.env` content projected only inside the virtual checkout.
    pub virtual_env_file: Option<String>,
    /// Subpaths to enforce read-only during execution (e.g. `tests/` anti-cheat mode).
    pub readonly_paths: Vec<String>,
    /// Optional shell hook run after mount (receives `VEPO_MOUNT_PATH`).
    pub on_mount_hook: Option<String>,
    /// Optional shell hook run before unmount.
    pub on_teardown_hook: Option<String>,
    /// Whether post-run writes will be captured (when false, warm skeleton skips full tree snapshotting).
    pub capture_writes: bool,
}

impl Default for MountOpts {
    fn default() -> Self {
        Self {
            virtual_env_file: None,
            readonly_paths: Vec::new(),
            on_mount_hook: None,
            on_teardown_hook: None,
            capture_writes: true,
        }
    }
}

#[derive(Debug, Clone)]
pub struct MountedCheckout {
    pub mount_path: PathBuf,
    pub canonical_path: PathBuf,
    pub applied_paths: Vec<String>,
    pub deleted_paths: Vec<String>,
    pub pre_snapshot: BTreeMap<String, (u64, i128)>,
    pub upper_dir: Option<PathBuf>,
    pub work_dir: Option<PathBuf>,
    pub mount_ms: u128,
    /// When true, the slot is kernel-locked read-only (Seatbelt) during `exec`, eliminating full-tree snapshotting.
    pub readonly_slot: bool,
    /// Optional exclusive OS file lock (`flock`) held for the lifetime of a Warm Skeleton slot.
    pub slot_lock: Option<std::sync::Arc<std::fs::File>>,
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
    fn mount(
        &self,
        view: &VirtualView<'_>,
        opts: &MountOpts,
    ) -> Result<MountedCheckout, ProjectError>;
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
    let view = VirtualView::for_delta(repo_root, delta, store.cas());
    let mut mount_opts = opts.clone();
    mount_opts.capture_writes = capture_to_delta;
    let checkout = projector.mount(&view, &mount_opts)?;
    let mount_ms = checkout.mount_ms;

    // Guarantee `unmount()` ALWAYS executes even if exec, capture_writes, or lifting returns an error!
    let body_res: Result<RunOutcome, ProjectError> = (|| {
        if let Some(hook) = &opts.on_mount_hook {
            let _ = std::process::Command::new("sh")
                .args(["-c", hook])
                .env("VEPO_MOUNT_PATH", &checkout.mount_path)
                .status();
        }

        let exec = projector.exec(&checkout, program, args, extra_env, &opts.readonly_paths)?;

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
                let base_entry = read_base_file(repo_root, Some(&delta.base.git_oid), &w.path)?;
                let base_bytes = base_entry.map(|(b, _)| b);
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
                let next_delta = Delta::new(
                    vec![delta.id.clone()],
                    delta.base.clone(),
                    next_ops,
                    Vec::new(),
                    Provenance::new("vepo-run", format!("exec: {program} {}", args.join(" "))),
                );
                store.put_delta(&next_delta)?;
                if let Some(r) = ref_to_update {
                    store.cas_ref(r, &delta.id, &next_delta.id)?;
                }
                new_delta_id = Some(next_delta.id.0);
            }
        }

        if let Some(hook) = &opts.on_teardown_hook {
            let _ = std::process::Command::new("sh")
                .args(["-c", hook])
                .env("VEPO_MOUNT_PATH", &checkout.mount_path)
                .status();
        }

        Ok(RunOutcome {
            exec,
            mount_ms,
            source_files_lifted,
            artifact_files_ignored,
            new_delta_id,
        })
    })();

    let unmount_res = projector.unmount(checkout);
    let outcome = body_res?;
    unmount_res?;
    Ok(outcome)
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
        assert!(outcome
            .artifact_files_ignored
            .iter()
            .any(|p| p == "dist/out.js"));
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

    #[test]
    fn mac_warm_skeleton_pool_handles_concurrent_runs_and_file_deletions() {
        let dir = TempDir::new().unwrap();
        let root = dir.path().to_path_buf();
        fs::create_dir_all(root.join("src")).unwrap();
        fs::write(root.join("src/keep.ts"), "export const v = 1;\n").unwrap();
        fs::write(root.join("src/delete_me.ts"), "export const dead = true;\n").unwrap();

        let store = VepoStore::init(&root).unwrap();
        let mut deltas = Vec::new();
        for i in 0..4 {
            let name = format!("worker-{i}");
            let d = store
                .create_delta(
                    Some(&name),
                    vec![],
                    BaseRef {
                        repo_root: root.display().to_string(),
                        git_oid: "cafebabe0000".into(),
                    },
                    vec![],
                    Provenance::new(&name, "init"),
                )
                .unwrap();
            deltas.push((name, d));
        }

        // Spawn 4 simultaneous runs against the same repo!
        let handles: Vec<_> = deltas
            .into_iter()
            .enumerate()
            .map(|(i, (name, d))| {
                let root_c = root.clone();
                std::thread::spawn(move || {
                    let s = VepoStore::open(&root_c).unwrap();
                    let proj = MacWarmSkeletonProjector::new(&root_c, "cafebabe0000");
                    let cmd = if i == 0 {
                        // Worker 0 deletes `src/delete_me.ts`!
                        "sleep 0.05 && rm src/delete_me.ts && echo worker-0-ok".to_string()
                    } else {
                        format!(
                            "sleep 0.05 && echo 'export const w{i} = {i};' > src/w{i}.ts && echo worker-{i}-ok"
                        )
                    };
                    let out = run_in_virtual_checkout(
                        &proj,
                        &s,
                        &root_c,
                        &d,
                        Some(&name),
                        "sh",
                        &["-c".into(), cmd],
                        &BTreeMap::new(),
                        &MountOpts::default(),
                        true,
                    )
                    .unwrap();
                    assert_eq!(out.exec.exit_code, 0);
                    assert!(out.exec.stdout.contains(&format!("worker-{i}-ok")));
                })
            })
            .collect();

        for h in handles {
            h.join().expect("concurrent worker panicked");
        }

        // Host repo MUST still have `src/delete_me.ts` and NONE of `w1..w3`!
        assert!(root.join("src/delete_me.ts").exists());
        assert!(!root.join("src/w1.ts").exists());

        // Worker 0's Delta recorded `DeleteFile` for `src/delete_me.ts`!
        let d0 = store.resolve("worker-0").unwrap();
        assert!(d0
            .ops
            .iter()
            .any(|op| op.path == "src/delete_me.ts"
                && matches!(op.op, vepo_core::OpKind::DeleteFile)));
    }
}
