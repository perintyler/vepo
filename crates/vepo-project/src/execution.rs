//! Shared CLI/MCP admission for run and check. Resolve the requested backend
//! before contacting a live owner. Only dependency compatibility needs a view.
use crate::{
    lease_client, require_private_backend, LinuxOverlayProjector, MacWarmSkeletonProjector,
    MountOpts, ProjectError, Projector, RunIntent,
};
use std::path::Path;
use vepo_core::VepoConfig;
use vepo_direct::VirtualView;

impl MountOpts {
    /// The caller's config snapshot must also supply the check command and backend.
    pub fn for_run(
        cfg: &VepoConfig,
        target: &str,
        op_id: &str,
        intent: RunIntent,
        readonly: Vec<String>,
    ) -> Self {
        let mut readonly_paths = cfg.readonly_paths.clone();
        for path in readonly {
            if !readonly_paths.contains(&path) {
                readonly_paths.push(path);
            }
        }
        Self {
            readonly_paths,
            env_templates: cfg.env.clone(),
            on_mount_hook: cfg.hooks.on_mount.clone(),
            on_teardown_hook: cfg.hooks.on_teardown.clone(),
            writable_deps: cfg.writable_deps,
            capture_writes: intent == RunIntent::Capture,
            delta_name: Some(target.to_owned()),
            services: cfg.services.clone(),
            sync_files: cfg.sync_files.clone(),
            setup_cmd: cfg.setup_cmd.clone(),
            parent_op_id: Some(op_id.to_owned()),
            ..Self::default()
        }
    }
}

/// Where a backend actually executes the command. A display path alone
/// cannot establish that a host process can enter the same filesystem.
#[derive(Clone, Copy)]
pub enum ExecutionSite {
    NativeDirectory,
    LocalMount,
    LinuxOverlay,
    External,
}

impl ExecutionSite {
    pub(crate) fn validate(self, opts: &MountOpts, capture: bool) -> Result<(), String> {
        if !capture
            && (opts.on_mount_hook.is_some() || opts.on_teardown_hook.is_some())
            && !matches!(self, Self::NativeDirectory | Self::LocalMount)
        {
            return Err("CHECKOUT_HOOK_UNAVAILABLE: capture-off hooks require a local checkout visible to the hook process".into());
        }
        if opts.net_isolate {
            let supported = match self {
                Self::LinuxOverlay => cfg!(target_os = "linux"),
                Self::NativeDirectory => cfg!(target_os = "macos") && !opts.no_sandbox,
                _ => false,
            };
            if !supported {
                return Err("NETWORK_ISOLATION_UNAVAILABLE: this backend or sandbox configuration cannot enforce --net-isolate".into());
            }
        }
        Ok(())
    }
}

#[derive(PartialEq, Eq)]
pub enum Route {
    /// A compatible capture may reuse its owner, falling through if absent.
    TryLease,
    Private,
    Project,
}

/// Configuration and client capability checks must precede this call. The
/// checkpoint for a disposable run must precede resolving the named Delta.
pub fn admit(
    repo: &Path,
    target: &str,
    backend: &str,
    intent: RunIntent,
    opts: &MountOpts,
    sudo: bool,
) -> Result<Route, String> {
    let directory = matches!(backend, "auto" | "mac-skeleton");
    if intent == RunIntent::Diagnostic {
        require_private_backend(backend).map_err(|e| e.to_string())?;
    }
    let needs_overlay = cfg!(target_os = "linux") && (opts.net_isolate || sudo);
    if needs_overlay && backend == "mac-skeleton" {
        return Err("Linux --net-isolate and --sudo require the overlay backend".into());
    }
    let site = match backend {
        "auto" if needs_overlay => ExecutionSite::LinuxOverlay,
        "auto" | "mac-skeleton" => ExecutionSite::NativeDirectory,
        "mac-fskit" => ExecutionSite::LocalMount,
        "linux-overlay" => ExecutionSite::LinuxOverlay,
        _ => ExecutionSite::External,
    };
    site.validate(opts, intent == RunIntent::Capture)?;
    if intent != RunIntent::Capture {
        lease_client::checkpoint_before_read(repo, target)
            .map_err(|e| format!("cannot run `{target}` with capture off: {e}"))?;
        return Ok(if directory && !needs_overlay {
            Route::Private
        } else {
            Route::Project
        });
    }

    // A leased directory already has its own mount lifetime. A request
    // requiring a different one must never skip its hooks or start a second
    // capturing writer beside the owner.
    if directory
        && !sudo
        && !opts.net_isolate
        && !opts.pty
        && !opts.keep_artifacts
        && opts.virtual_env_file.is_none()
        && opts.on_mount_hook.is_none()
        && opts.on_teardown_hook.is_none()
    {
        return Ok(Route::TryLease);
    }
    if lease_client::lease_sock_path(repo, target)
        .try_exists()
        .map_err(|e| e.to_string())?
    {
        return Err(format!(
            "incompatible lease for `{target}`: requested backend or options require a separate mount. Finish the lease or request compatible local execution"
        ));
    }
    Ok(Route::Project)
}

/// Pick the platform default only after checking the selected Delta's
/// dependencies. The overlay cannot replace the host dependency environment.
pub fn local_projector(
    view: &VirtualView<'_>,
    backend: &str,
    sudo: bool,
    net_isolate: bool,
) -> Result<Box<dyn Projector + Send + Sync>, ProjectError> {
    let root = view.repo_root();
    let base = view
        .base_oid()
        .ok_or_else(|| ProjectError::Backend("execution requires a Git base".into()))?;
    let overlay = match backend {
        "mac-skeleton" => false,
        "auto" => cfg!(target_os = "linux"),
        "linux-overlay" if cfg!(target_os = "linux") => true,
        _ => {
            return Err(ProjectError::Backend(format!(
                "unsupported local backend `{backend}`"
            )))
        }
    };
    if overlay {
        if !MacWarmSkeletonProjector::needs_private_install(root, view) {
            return Ok(Box::new(LinuxOverlayProjector::new(
                root,
                base,
                sudo,
                net_isolate,
            )));
        }
        if net_isolate || sudo || backend == "linux-overlay" {
            return Err(ProjectError::Backend("Linux overlay cannot isolate changed dependencies or a Python virtual environment. Use the directory backend without --net-isolate or --sudo.".into()));
        }
    }
    Ok(Box::new(MacWarmSkeletonProjector::new(root, base)))
}

/// The plugin wire format and the VM/remote staging directories can only
/// encode regular files and deletions. Check every changed path before
/// staging anything. A link inherited unchanged from Git needs no transport.
pub(crate) fn transport_paths(view: &VirtualView<'_>) -> Result<Vec<String>, ProjectError> {
    let paths = view.touched_paths();
    for path in &paths {
        vepo_core::validate_rel_path(path)?;
        if view.projected_link(path)?.is_some() {
            return Err(ProjectError::Backend(format!(
                "backend cannot represent changed symlink {path:?}. Use a native checkout"
            )));
        }
    }
    Ok(paths)
}

/// Both overlay transports ship the same regular files and a deletion list.
pub(crate) fn stage_overlay(
    view: &VirtualView<'_>,
    opts: &MountOpts,
    stage: &Path,
) -> Result<(Vec<String>, Vec<String>), ProjectError> {
    use std::fs;
    let paths = transport_paths(view)?;
    fs::create_dir_all(stage)?;
    let mut applied = Vec::new();
    let mut deleted = Vec::new();
    for path in paths {
        if let Some((bytes, executable)) = view.read_file(&path)? {
            let dst = stage.join(&path);
            if let Some(parent) = dst.parent() {
                fs::create_dir_all(parent)?;
            }
            fs::write(&dst, bytes)?;
            #[cfg(unix)]
            if executable {
                use std::os::unix::fs::PermissionsExt;
                fs::set_permissions(&dst, fs::Permissions::from_mode(0o755))?;
            }
            applied.push(path);
        } else {
            deleted.push(path);
        }
    }
    if let Some(env) = &opts.virtual_env_file {
        fs::write(stage.join(".env"), env)?;
        applied.push(".env".to_string());
    }
    Ok((applied, deleted))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn local_hooks_and_network_isolation_require_backend_support() {
        let tmp = tempfile::tempdir().unwrap();
        let mut opts = MountOpts {
            on_teardown_hook: Some("true".into()),
            ..Default::default()
        };
        for backend in ["remote", "mac-vm", "linux-overlay", "plugin:true"] {
            assert!(
                matches!(admit(tmp.path(), "d", backend, RunIntent::Build, &opts, false),
                Err(e) if e.contains("CHECKOUT_HOOK_UNAVAILABLE"))
            );
        }
        if cfg!(target_os = "linux") {
            assert!(admit(tmp.path(), "d", "auto", RunIntent::Build, &opts, true).is_err());
        }
        opts.on_teardown_hook = None;
        opts.net_isolate = true;
        for backend in ["remote", "mac-vm", "mac-fskit", "plugin:true"] {
            for intent in [RunIntent::Build, RunIntent::Capture] {
                assert!(
                    matches!(admit(tmp.path(), "d", backend, intent, &opts, false),
                    Err(e) if e.contains("NETWORK_ISOLATION_UNAVAILABLE"))
                );
            }
        }
        opts.no_sandbox = true;
        assert!(ExecutionSite::NativeDirectory
            .validate(&opts, false)
            .is_err());
    }
}
