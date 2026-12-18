//! Compute's Linux executor. The scheduler and cache stay in the engine.
//! Reuse the diagnostic mount lifecycle and sandbox.
use super::{executor::ExecOutcome, ArtifactCas, ComputeError, ComputeSpec, MerkleNode};
use crate::{
    pnpm::{deps::Dependencies, platform},
    vfs_engine::VfsEngine,
    MountOpts,
};
use anyhow::{ensure, Context};
use std::{
    collections::BTreeMap,
    fs::File,
    os::unix::process::CommandExt,
    path::{Path, PathBuf},
    sync::{
        atomic::{AtomicBool, Ordering},
        Arc, Mutex,
    },
    time::Instant,
};
use vepo_direct::VirtualView;

pub(super) struct VirtualRunner {
    registry: PathBuf,
}

fn failure(err: impl std::fmt::Display) -> ComputeError {
    ComputeError::Execution(format!("virtual compute: {err:#}"))
}

impl VirtualRunner {
    pub(super) fn open(_repo_root: &Path, compute_root: &Path) -> Result<Self, ComputeError> {
        // Refuse missing prerequisites even when a cache hit would skip execution.
        File::options()
            .read(true)
            .write(true)
            .open("/dev/fuse")
            .context("Linux FUSE requires access to /dev/fuse")
            .map_err(failure)?;
        platform::require_sandbox().map_err(failure)?;
        Ok(Self {
            registry: compute_root.join("mounts"),
        })
    }

    #[allow(clippy::too_many_arguments)]
    pub(super) fn execute_step(
        &self,
        view: &VirtualView<'_>,
        spec: &ComputeSpec,
        upstream_artifacts: &BTreeMap<String, String>,
        cas: &ArtifactCas,
        source: Arc<MerkleNode>,
        deps: &Dependencies,
        cancel: Option<&AtomicBool>,
    ) -> Result<ExecOutcome, ComputeError> {
        let opts = MountOpts {
            readonly_paths: spec
                .readonly_paths
                .iter()
                .map(|path| vepo_core::validate_rel_path(path.trim_end_matches('/')))
                .collect::<Result<_, _>>()?,
            capture_writes: true,
            ..Default::default()
        };
        let mut engine = VfsEngine::for_compute(view, &opts, source, deps.layer(), deps.times())
            .map_err(failure)?;
        let mut guards = vec![engine.source_guard()];
        for digest in upstream_artifacts.values() {
            guards.push(
                engine
                    .install_compute_artifact(cas, digest)
                    .map_err(failure)?,
            );
        }
        // Sealing walks the merged mount. Require fresh output roots so a
        // successful no-op cannot republish source or an upstream artifact.
        for output in &spec.outputs {
            let root = super::spec::normalize_output_path(output)?;
            engine
                .check_artifact_destination_available(&root)
                .map_err(failure)?;
        }
        let env = super::key::virtual_env(spec)?;
        let check_reads = || -> anyhow::Result<()> {
            deps.check()?;
            ensure!(
                !guards.iter().any(|guard| guard.load(Ordering::Acquire)),
                "virtual source or upstream artifact integrity failure"
            );
            Ok(())
        };
        let (result, _) = platform::with_execution(
            Arc::new(Mutex::new(engine)),
            &self.registry,
            deps.pinned(),
            &env,
            |work, mut command| {
                let start = Instant::now();
                command.args(&spec.command);
                // SAFETY: only umask (async-signal-safe) runs in the forked
                // child. Callers with different masks must see the same modes.
                unsafe {
                    command.pre_exec(|| {
                        libc::umask(0o022);
                        Ok(())
                    });
                }
                let (output, cpu_ms) = platform::measured_output(
                    &mut command,
                    cancel.unwrap_or(&AtomicBool::new(false)),
                )?;
                let duration_ms = start.elapsed().as_millis() as u64;
                check_reads()?;
                // The sandbox PID namespace has exited, but FUSE still serves
                // the private upper. Seal directly from it before retirement.
                let artifact_digest = if output.status.success() && !spec.outputs.is_empty() {
                    cas.publish_virtual_outputs(work, &spec.outputs, cancel)?
                } else {
                    None
                };
                Ok(ExecOutcome {
                    exit_code: output.status.code().unwrap_or(-1),
                    stdout: String::from_utf8_lossy(&output.stdout).into_owned(),
                    stderr: String::from_utf8_lossy(&output.stderr).into_owned(),
                    duration_ms,
                    cpu_ms,
                    artifact_digest,
                })
            },
        )
        .map_err(failure)?;
        // Retirement waits for outstanding kernel requests to finish.
        check_reads().map_err(failure)?;
        Ok(result)
    }
}
