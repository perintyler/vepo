//! Experimental source-only leases. Never put a virtual mount in a reusable
//! skeleton directory. The normal lock still allocates the Slot number.
#[cfg(target_os = "linux")]
use crate::vfs_engine::VfsEngine;
#[cfg(target_os = "macos")]
use crate::{MacFSKitProjector, Projector};
use crate::{MacWarmSkeletonProjector, MountOpts, MountedCheckout, ProjectError};
#[cfg(target_os = "linux")]
use std::sync::{Arc, Mutex};
use vepo_direct::VirtualView;

// Only native directories support installs, environment and artifact seeding.
// Explicit execution must refuse the same cases that a lazy lease falls back for.
pub(crate) fn supports_source_only(
    root: &std::path::Path,
    view: &VirtualView<'_>,
    opts: &MountOpts,
) -> bool {
    !(opts.net_isolate
        || opts.setup_cmd.is_some()
        || !opts.services.is_empty()
        || !opts.sync_files.is_empty()
        || !opts.env_templates.is_empty()
        || opts.artifact_overlay_dir.is_some()
        || !crate::mac_skeleton::discover_default_sync_files(root).is_empty()
        || ["node_modules", ".venv", "venv", "Cargo.toml", ".gitmodules"]
            .iter()
            .any(|p| root.join(p).exists())
        || MacWarmSkeletonProjector::compute_dep_inputs_key_from_host_files(root).is_some()
        || MacWarmSkeletonProjector::compute_dep_env_key_from_view(view).is_some()
        || view
            .touched_paths()
            .iter()
            .any(|p| p.ends_with("package.json")))
}

pub struct LazySlot {
    pub checkout: MountedCheckout,
    #[cfg(target_os = "macos")]
    projector: MacFSKitProjector,
    #[cfg(target_os = "linux")]
    session: Option<fuser::BackgroundSession>,
    #[cfg(target_os = "linux")]
    engine: Arc<Mutex<VfsEngine>>,
}

impl LazySlot {
    pub fn try_mount(
        skeleton: &MacWarmSkeletonProjector,
        view: &VirtualView<'_>,
        opts: &MountOpts,
    ) -> Result<Option<Self>, ProjectError> {
        if std::env::var("VEPO_LAZY_SLOT").as_deref() != Ok("1") {
            return Ok(None);
        }
        MacWarmSkeletonProjector::check_external_deps(view)?;
        let root = skeleton.repo_root();
        if !view
            .base_oid()
            .is_some_and(crate::mac_skeleton::is_full_git_oid)
            || !supports_source_only(root, view, opts)
        {
            return Ok(None);
        }
        let (index, _, lock) = skeleton.acquire_slot(&Default::default())?;
        #[cfg(target_os = "macos")]
        {
            let projector = MacFSKitProjector::for_lease(root);
            let mut checkout = projector.mount(view, opts)?;
            checkout.slot_lock = Some(lock);
            checkout.slot_index = index;
            Ok(Some(Self {
                checkout,
                projector,
            }))
        }
        #[cfg(target_os = "linux")]
        {
            let start = std::time::Instant::now();
            let engine = VfsEngine::for_execution(root, "vepo", view, opts)
                .map_err(|e| ProjectError::Backend(e.to_string()))?;
            let readonly_slot = engine.readonly();
            let engine = Arc::new(Mutex::new(engine));
            let mount_path = skeleton
                .pool_path()
                .join(format!("lazy-{index}-{}", std::process::id()));
            std::fs::create_dir(&mount_path)?;
            let session = mount_engine(engine.clone(), &mount_path, "vepo").map_err(|err| {
                let _ = std::fs::remove_dir(&mount_path);
                ProjectError::Backend(format!("mounting lazy Slot with FUSE: {err}"))
            })?;
            let checkout = MountedCheckout {
                mount_path,
                canonical_path: root.to_owned(),
                applied_paths: view.touched_paths(),
                deleted_paths: vec![],
                pre_snapshot: Default::default(),
                upper_dir: None,
                work_dir: None,
                cold_ms: 0,
                mount_ms: start.elapsed().as_millis(),
                warmth: vepo_core::events::RunWarmth::Unknown,
                slot_index: index,
                readonly_slot,
                slot_lock: Some(lock),
                captured_changed_paths: Default::default(),
                stream_output: false,
                pty: false,
                net_isolate: false,
                no_sandbox: false,
                direct_seatbelt: false,
            };
            Ok(Some(Self {
                checkout,
                session: Some(session),
                engine,
            }))
        }
    }

    pub fn changed_paths(&self) -> Result<Vec<String>, ProjectError> {
        #[cfg(target_os = "linux")]
        return VfsEngine::observe(&self.engine, VfsEngine::changed_paths);
        #[cfg(target_os = "macos")]
        self.projector.changed_paths(&self.checkout.mount_path)
    }
}

impl Drop for LazySlot {
    fn drop(&mut self) {
        #[cfg(target_os = "macos")]
        let _ = self.projector.unmount(self.checkout.clone());
        #[cfg(target_os = "linux")]
        {
            drop(self.session.take());
            let _ = std::fs::remove_dir(&self.checkout.mount_path);
        }
    }
}

#[cfg(target_os = "linux")]
pub(crate) fn mount_engine(
    engine: Arc<Mutex<VfsEngine>>,
    mount_path: &std::path::Path,
    name: &str,
) -> std::io::Result<fuser::BackgroundSession> {
    fuser::spawn_mount2(
        crate::linux_fuse::Fuse::new(engine),
        mount_path,
        &[
            fuser::MountOption::FSName(name.into()),
            fuser::MountOption::DefaultPermissions,
            fuser::MountOption::NoSuid,
            fuser::MountOption::NoDev,
        ],
    )
}
