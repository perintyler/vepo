#[cfg(target_os = "macos")]
use crate::vfs_engine::VfsEngine;
#[cfg(unix)]
use crate::vfs_server::VfsSocketServer;
use crate::{ExecReport, MountOpts, MountedCheckout, ProjectError, Projector, RawWriteSet};
use serde::{Deserialize, Serialize};
use std::collections::{BTreeMap, HashMap};
use std::fs;
use std::path::{Path, PathBuf};
use std::process::Command;
#[cfg(target_os = "macos")]
use std::sync::atomic::{AtomicU64, Ordering};
#[cfg(unix)]
use std::sync::{Mutex, MutexGuard};
use std::time::Instant;
use vepo_direct::VirtualView;

pub const SUPERBLOCK_MAGIC: &[u8; 8] = b"VEPOFS01";
pub const SUPERBLOCK_VERSION: u32 = 1;
/// 64 KiB (128 × 512-byte sectors) synthetic raw disk image carrying the superblock header.
pub const SUPERBLOCK_IMAGE_SIZE: usize = 64 * 1024;
pub const FSKIT_EXTENSION_BUNDLE_ID: &str = "com.vepo.fs.extension";
pub const FSKIT_FS_TYPE: &str = "vepo";

#[cfg(target_os = "macos")]
static FSKIT_MOUNT_COUNTER: AtomicU64 = AtomicU64::new(0);

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct VepoSuperblock {
    pub socket_path: String,
    pub volume_name: String,
    pub repo_root: String,
    pub delta_id: String,
    pub auth_token: String,
}

/// Encode a `VepoSuperblock` into a 64 KiB sector-aligned raw disk image (`VEPOFS01`).
/// Layout:
/// - `[0..8]`:   ASCII magic `"VEPOFS01"`
/// - `[8..12]`:  `u32` little-endian format version (`1`)
/// - `[12..16]`: `u32` little-endian JSON payload byte length
/// - `[16..16+len]`: UTF-8 JSON `VepoSuperblock`
/// - `[16+len..65536]`: zero padding
pub fn encode_superblock_image(sb: &VepoSuperblock) -> Result<Vec<u8>, ProjectError> {
    let payload = serde_json::to_vec(sb)
        .map_err(|e| ProjectError::Backend(format!("superblock encode failed: {e}")))?;
    if 16 + payload.len() > SUPERBLOCK_IMAGE_SIZE {
        return Err(ProjectError::Backend(format!(
            "superblock payload too large ({} bytes)",
            payload.len()
        )));
    }
    let mut img = vec![0u8; SUPERBLOCK_IMAGE_SIZE];
    img[0..8].copy_from_slice(SUPERBLOCK_MAGIC);
    img[8..12].copy_from_slice(&SUPERBLOCK_VERSION.to_le_bytes());
    img[12..16].copy_from_slice(&(payload.len() as u32).to_le_bytes());
    img[16..16 + payload.len()].copy_from_slice(&payload);
    Ok(img)
}

/// Parse a `VepoSuperblock` from the leading sector(s) of a `VEPOFS01` raw disk image.
pub fn decode_superblock_image(bytes: &[u8]) -> Result<VepoSuperblock, ProjectError> {
    if bytes.len() < 16 {
        return Err(ProjectError::Backend(
            "superblock buffer shorter than 16 bytes".to_string(),
        ));
    }
    if &bytes[0..8] != SUPERBLOCK_MAGIC {
        return Err(ProjectError::Backend(
            "invalid superblock magic (expected VEPOFS01)".to_string(),
        ));
    }
    let version = u32::from_le_bytes([bytes[8], bytes[9], bytes[10], bytes[11]]);
    if version != SUPERBLOCK_VERSION {
        return Err(ProjectError::Backend(format!(
            "unsupported superblock version {version}"
        )));
    }
    let len = u32::from_le_bytes([bytes[12], bytes[13], bytes[14], bytes[15]]) as usize;
    if 16 + len > bytes.len() {
        return Err(ProjectError::Backend(format!(
            "superblock payload truncated (need {} bytes, have {})",
            16 + len,
            bytes.len()
        )));
    }
    serde_json::from_slice(&bytes[16..16 + len])
        .map_err(|e| ProjectError::Backend(format!("invalid superblock JSON: {e}")))
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct FskitDiagnostics {
    pub is_macos: bool,
    pub os_version: Option<String>,
    pub os_supported: bool,
    pub framework_present: bool,
    pub sdk_version: Option<String>,
    pub sdk_supported: bool,
    pub extension_registered: bool,
    pub extension_path: Option<String>,
    pub ready_to_mount: bool,
    pub next_step: String,
}

fn parse_version_ge(ver: &str, min_major: u32, min_minor: u32) -> bool {
    let mut parts = ver.trim().split('.');
    let major: u32 = parts.next().and_then(|s| s.parse().ok()).unwrap_or(0);
    let minor: u32 = parts.next().and_then(|s| s.parse().ok()).unwrap_or(0);
    major > min_major || (major == min_major && minor >= min_minor)
}

/// Probe macOS 15.4+ FSKit runtime, Xcode SDK, and `com.vepo.fs.extension` registration status.
pub fn detect_fskit_status() -> FskitDiagnostics {
    if !cfg!(target_os = "macos") {
        return FskitDiagnostics {
            is_macos: false,
            os_version: None,
            os_supported: false,
            framework_present: false,
            sdk_version: None,
            sdk_supported: false,
            extension_registered: false,
            extension_path: None,
            ready_to_mount: false,
            next_step: "FSKit is macOS 15.4+ only (use linux-overlay on Linux).".to_string(),
        };
    }

    let os_version = Command::new("sw_vers")
        .arg("-productVersion")
        .output()
        .ok()
        .filter(|o| o.status.success())
        .map(|o| String::from_utf8_lossy(&o.stdout).trim().to_string());
    let os_supported = os_version
        .as_deref()
        .map(|v| parse_version_ge(v, 15, 4))
        .unwrap_or(false);

    let framework_present = Path::new("/System/Library/Frameworks/FSKit.framework").exists();

    let sdk_version = Command::new("xcrun")
        .arg("--show-sdk-version")
        .output()
        .ok()
        .filter(|o| o.status.success())
        .map(|o| String::from_utf8_lossy(&o.stdout).trim().to_string());
    let sdk_supported = sdk_version
        .as_deref()
        .map(|v| parse_version_ge(v, 15, 4))
        .unwrap_or(false);

    let mut extension_registered = false;
    let mut extension_path = None;
    if let Ok(out) = Command::new("pluginkit")
        .args(["-m", "-v", "-p", "com.apple.fskit.fsmodule"])
        .output()
    {
        if out.status.success() {
            let text = String::from_utf8_lossy(&out.stdout);
            for line in text.lines() {
                if line.contains(FSKIT_EXTENSION_BUNDLE_ID) {
                    extension_registered = true;
                    if let Some(p) = line.split('\t').next_back() {
                        let p = p.trim();
                        if p.starts_with('/') {
                            extension_path = Some(p.to_string());
                        }
                    }
                    break;
                }
            }
        }
    }

    let ready_to_mount = os_supported && framework_present && extension_registered;
    let next_step = if !os_supported {
        "Upgrade to macOS 15.4 or newer to enable FSKit.".to_string()
    } else if !extension_registered && !sdk_supported {
        format!(
            "Install Xcode 16.3+ (macOS 15.4+ SDK; active SDK is {}), then run `./macos/VepoFS/build.sh` and enable VepoFS in System Settings > Login Items & Extensions > File System Extensions.",
            sdk_version.as_deref().unwrap_or("unknown")
        )
    } else if !extension_registered {
        "Run `./macos/VepoFS/build.sh` to build/sign VepoFS.app and enable VepoFS in System Settings > Login Items & Extensions > File System Extensions.".to_string()
    } else {
        "Ready: FSKit runtime and com.vepo.fs.extension are active.".to_string()
    };

    FskitDiagnostics {
        is_macos: true,
        os_version,
        os_supported,
        framework_present,
        sdk_version,
        sdk_supported,
        extension_registered,
        extension_path,
        ready_to_mount,
        next_step,
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct FskitMountRecord {
    pub mount_id: String,
    pub mount_point: PathBuf,
    pub socket_path: PathBuf,
    pub auth_token: String,
    pub dev_node: String,
    pub image_path: PathBuf,
    pub delta_id: String,
}

#[cfg(unix)]
struct ActiveFskitMount {
    server: VfsSocketServer,
    record: FskitMountRecord,
    record_path: PathBuf,
}

/// macOS 15.4+ FSKit Projector:
/// Zero-copy persistent VFS mount backed by `VfsEngine` over a Unix domain socket and a
/// 64 KiB `VEPOFS01` synthetic block device attached via `hdiutil` + `mount -F -t vepo`.
pub struct MacFSKitProjector {
    #[cfg(target_os = "macos")]
    lease_admitted: bool,
    #[cfg_attr(not(target_os = "macos"), allow(dead_code))]
    repo_root: PathBuf,
    #[cfg(unix)]
    active: Mutex<HashMap<PathBuf, ActiveFskitMount>>,
}

impl MacFSKitProjector {
    pub fn new(repo_root: impl AsRef<Path>) -> Self {
        let repo_root = fs::canonicalize(repo_root.as_ref())
            .unwrap_or_else(|_| repo_root.as_ref().to_path_buf());
        Self {
            repo_root,
            #[cfg(target_os = "macos")]
            lease_admitted: false,
            #[cfg(unix)]
            active: Mutex::new(HashMap::new()),
        }
    }

    #[cfg(target_os = "macos")]
    pub(crate) fn for_lease(root: &Path) -> Self {
        Self {
            lease_admitted: true,
            ..Self::new(root)
        }
    }

    #[cfg(unix)]
    fn active_mounts(
        &self,
    ) -> Result<MutexGuard<'_, HashMap<PathBuf, ActiveFskitMount>>, ProjectError> {
        self.active
            .lock()
            .map_err(|_| ProjectError::Backend("mac-fskit mount registry is unavailable".into()))
    }

    #[cfg(unix)]
    fn with_server<T>(
        &self,
        mount: &Path,
        observe: impl FnOnce(&VfsSocketServer) -> Result<T, ProjectError>,
    ) -> Result<T, ProjectError> {
        let active = self.active_mounts()?;
        let registered = active.get(mount).ok_or_else(|| {
            ProjectError::Backend(format!(
                "mac-fskit mount is not registered: {}",
                mount.display()
            ))
        })?;
        observe(&registered.server)
    }

    #[cfg(target_os = "macos")]
    pub(crate) fn changed_paths(&self, mount: &Path) -> Result<Vec<String>, ProjectError> {
        self.with_server(mount, VfsSocketServer::changed_paths)
    }

    #[cfg(target_os = "macos")]
    fn resolve_socket_dir(&self) -> PathBuf {
        if let Ok(custom) = std::env::var("VEPO_FSKIT_SOCKET_DIR") {
            if !custom.trim().is_empty() {
                return PathBuf::from(custom);
            }
        }
        // Prefer App Group container if present so sandboxed FSKit `.appex` can connect cleanly.
        if let Ok(home) = std::env::var("HOME") {
            let group_base = PathBuf::from(home).join("Library/Group Containers");
            if let Ok(rd) = fs::read_dir(&group_base) {
                for entry in rd.flatten() {
                    let name = entry.file_name();
                    if name.to_string_lossy().ends_with(".com.vepo.fs") {
                        return entry.path().join("sockets");
                    }
                }
            }
        }
        self.repo_root.join(".vepo").join("fskit").join("sockets")
    }

    #[cfg(target_os = "macos")]
    fn attach_raw_image(img_path: &Path) -> Result<String, ProjectError> {
        let out = Command::new("hdiutil")
            .args([
                "attach",
                "-imagekey",
                "diskimage-class=CRawDiskImage",
                "-nomount",
            ])
            .arg(img_path)
            .output()?;
        if !out.status.success() {
            return Err(ProjectError::Backend(format!(
                "hdiutil attach failed: {}",
                String::from_utf8_lossy(&out.stderr).trim()
            )));
        }
        let stdout = String::from_utf8_lossy(&out.stdout);
        let dev = stdout
            .lines()
            .next()
            .and_then(|l| l.split_whitespace().next())
            .map(str::trim)
            .filter(|s| s.starts_with("/dev/disk"))
            .ok_or_else(|| {
                ProjectError::Backend(format!(
                    "unexpected hdiutil attach output: {}",
                    stdout.trim()
                ))
            })?;
        Ok(dev.to_string())
    }

    fn detach_raw_image(dev_node: &str) {
        let _ = Command::new("hdiutil")
            .args(["detach", "-force", dev_node])
            .output();
    }

    #[cfg(target_os = "macos")]
    fn generate_auth_token(mount_id: &str) -> String {
        let nanos = std::time::SystemTime::now()
            .duration_since(std::time::UNIX_EPOCH)
            .unwrap_or_default()
            .as_nanos();
        let seed = format!("{mount_id}:{}:{nanos}", std::process::id());
        blake3::hash(seed.as_bytes()).to_hex()[..32].to_string()
    }
}

impl Projector for MacFSKitProjector {
    fn execution_site(&self) -> crate::execution::ExecutionSite {
        crate::execution::ExecutionSite::LocalMount
    }

    fn mount(
        &self,
        view: &VirtualView<'_>,
        opts: &MountOpts,
    ) -> Result<MountedCheckout, ProjectError> {
        #[cfg(not(target_os = "macos"))]
        {
            let _ = (view, opts);
            Err(ProjectError::Backend(
                "mac-fskit backend requires macOS 15.4+".to_string(),
            ))
        }

        #[cfg(target_os = "macos")]
        {
            let t0 = Instant::now();
            // LazySlot already checked eligibility before acquiring the slot.
            // An explicit backend request cannot fall back to a directory.
            if !self.lease_admitted {
                crate::MacWarmSkeletonProjector::check_external_deps(view)?;
                if !crate::lazy_slot::supports_source_only(&self.repo_root, view, opts) {
                    return Err(ProjectError::Backend(
                        "mac-fskit requires a source-only checkout. Use --backend auto for dependencies, synced files, services, artifact overlays or network isolation.".into()
                    ));
                }
            }
            // One-shot commands and leases must read the same saved view.
            // Refuse an unavailable base before probing the extension or mounting.
            let volume_name = format!("vepo-{}", opts.delta_name.as_deref().unwrap_or("delta"));
            let engine = VfsEngine::for_execution(&self.repo_root, &volume_name, view, opts)
                .map_err(|e| ProjectError::Backend(format!("VfsEngine init failed: {e}")))?;
            let delta_id = engine.delta_id().to_owned();
            let readonly_slot = engine.readonly();
            if !self.lease_admitted {
                let diag = detect_fskit_status();
                if !diag.ready_to_mount {
                    return Err(ProjectError::Backend(format!(
                        "mac-fskit is not ready: {}",
                        diag.next_step
                    )));
                }
            }
            let seq = FSKIT_MOUNT_COUNTER.fetch_add(1, Ordering::Relaxed);
            let mount_id = format!("fskit-{}-{seq}", std::process::id());
            let auth_token = Self::generate_auth_token(&mount_id);

            let fskit_dir = self.repo_root.join(".vepo").join("fskit");
            let mounts_dir = fskit_dir.join("mounts");
            let sock_dir = self.resolve_socket_dir();
            fs::create_dir_all(&mounts_dir)?;
            fs::create_dir_all(&sock_dir)?;

            let mount_point = mounts_dir.join(&mount_id);
            fs::create_dir_all(&mount_point)?;
            let socket_path = sock_dir.join(format!("{mount_id}.sock"));
            let image_path = fskit_dir.join(format!("{mount_id}.img"));

            let server = VfsSocketServer::start(&socket_path, engine, auth_token.clone())?;

            let sb = VepoSuperblock {
                socket_path: socket_path.to_string_lossy().to_string(),
                volume_name,
                repo_root: self.repo_root.to_string_lossy().to_string(),
                delta_id: delta_id.clone(),
                auth_token: auth_token.clone(),
            };
            let img_bytes = encode_superblock_image(&sb)?;
            fs::write(&image_path, &img_bytes)?;

            let dev_node = match Self::attach_raw_image(&image_path) {
                Ok(d) => d,
                Err(e) => {
                    server.stop();
                    let _ = fs::remove_file(&image_path);
                    let _ = fs::remove_dir(&mount_point);
                    return Err(e);
                }
            };

            let mount_out = Command::new("mount")
                .args(["-F", "-t", FSKIT_FS_TYPE, &dev_node])
                .arg(&mount_point)
                .output()?;
            if !mount_out.status.success() {
                Self::detach_raw_image(&dev_node);
                server.stop();
                let _ = fs::remove_file(&image_path);
                let _ = fs::remove_dir(&mount_point);
                return Err(ProjectError::Backend(format!(
                    "mount -F -t {FSKIT_FS_TYPE} failed: {}",
                    String::from_utf8_lossy(&mount_out.stderr).trim()
                )));
            }

            let record = FskitMountRecord {
                mount_id: mount_id.clone(),
                mount_point: mount_point.clone(),
                socket_path,
                auth_token,
                dev_node,
                image_path,
                delta_id,
            };
            let record_path = mounts_dir.join(format!("{mount_id}.json"));
            if let Ok(json) = serde_json::to_vec_pretty(&record) {
                let _ = fs::write(&record_path, json);
            }

            self.active_mounts()?.insert(
                mount_point.clone(),
                ActiveFskitMount {
                    server,
                    record,
                    record_path,
                },
            );

            Ok(MountedCheckout {
                mount_path: mount_point,
                canonical_path: self.repo_root.clone(),
                applied_paths: view.touched_paths(),
                deleted_paths: Vec::new(),
                pre_snapshot: BTreeMap::new(),
                upper_dir: None,
                work_dir: None,
                cold_ms: 0,
                mount_ms: t0.elapsed().as_millis(),
                warmth: vepo_core::events::RunWarmth::Unknown,
                slot_index: 0,
                readonly_slot,
                slot_lock: None,
                captured_changed_paths: Default::default(),
                stream_output: opts.stream_output,
                pty: opts.pty,
                net_isolate: opts.net_isolate,
                no_sandbox: opts.no_sandbox,
                direct_seatbelt: false,
            })
        }
    }

    fn exec(
        &self,
        checkout: &MountedCheckout,
        program: &str,
        args: &[String],
        extra_env: &BTreeMap<String, String>,
        _readonly_paths: &[String],
    ) -> Result<ExecReport, ProjectError> {
        let t0 = Instant::now();
        let mut cmd = Command::new(program);
        cmd.args(args)
            .current_dir(&checkout.mount_path)
            .envs(extra_env);
        let t_exec = Instant::now();
        let out = cmd.output()?;
        let exec_us = t_exec.elapsed().as_micros() as u64;
        Ok(ExecReport {
            exit_code: out.status.code().unwrap_or(-1),
            stdout: String::from_utf8_lossy(&out.stdout).to_string(),
            stderr: String::from_utf8_lossy(&out.stderr).to_string(),
            duration_ms: t0.elapsed().as_millis(),
            duration_us: exec_us,
        })
    }

    fn capture_writes(&self, checkout: &MountedCheckout) -> Result<RawWriteSet, ProjectError> {
        #[cfg(unix)]
        {
            let raw =
                self.with_server(&checkout.mount_path, VfsSocketServer::try_capture_writes)?;
            crate::vfs_engine::filter_ignored(&checkout.mount_path, raw)
        }
        #[cfg(not(unix))]
        Err(ProjectError::Backend(
            "mac-fskit backend requires macOS 15.4+".into(),
        ))
    }

    fn unmount(&self, checkout: MountedCheckout) -> Result<(), ProjectError> {
        #[cfg(unix)]
        {
            let registered = self.active_mounts()?.remove(&checkout.mount_path);
            if let Some(active) = registered {
                let umount_ok = Command::new("umount")
                    .arg(&active.record.mount_point)
                    .status()
                    .map(|s| s.success())
                    .unwrap_or(false);
                if !umount_ok {
                    let _ = Command::new("diskutil")
                        .args(["unmount", "force"])
                        .arg(&active.record.mount_point)
                        .status();
                }
                Self::detach_raw_image(&active.record.dev_node);
                active.server.stop();
                let _ = fs::remove_file(&active.record.image_path);
                let _ = fs::remove_file(&active.record_path);
                let _ = fs::remove_dir(&active.record.mount_point);
            }
        }
        Ok(())
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[cfg(unix)]
    #[test]
    fn missing_mount_is_not_a_clean_capture() {
        let root = tempfile::tempdir().unwrap();
        let projector = MacFSKitProjector::new(root.path());
        let checkout = MountedCheckout {
            mount_path: root.path().join("unregistered"),
            canonical_path: root.path().to_owned(),
            applied_paths: vec![],
            deleted_paths: vec![],
            pre_snapshot: Default::default(),
            upper_dir: None,
            work_dir: None,
            cold_ms: 0,
            mount_ms: 0,
            warmth: vepo_core::events::RunWarmth::Unknown,
            slot_index: 0,
            readonly_slot: false,
            slot_lock: None,
            captured_changed_paths: Default::default(),
            stream_output: false,
            pty: false,
            net_isolate: false,
            no_sandbox: false,
            direct_seatbelt: false,
        };
        let err = projector.capture_writes(&checkout).unwrap_err();
        assert!(err.to_string().contains("not registered"));
        #[cfg(target_os = "macos")]
        assert!(projector.changed_paths(&checkout.mount_path).is_err());
    }

    #[cfg(target_os = "macos")]
    #[test]
    fn explicit_fskit_refuses_unpinned_source_and_unsupported_setup() {
        let root = tempfile::tempdir().unwrap();
        let cas = vepo_core::CasStore::open(root.path().join(".vepo/objects")).unwrap();
        // Even a regression must never attach a disk in this unit test.
        fs::write(root.path().join(".vepo/fskit"), b"reserved").unwrap();
        let view = VirtualView::new(root.path(), &[], &cas);
        let projector = MacFSKitProjector::new(root.path());
        for capture_writes in [false, true] {
            let opts = MountOpts {
                capture_writes,
                ..Default::default()
            };
            let err = projector.mount(&view, &opts).unwrap_err();
            assert!(err.to_string().contains("saved Git commit"), "{err}");
        }

        for opts in [
            MountOpts {
                setup_cmd: Some("install".into()),
                ..Default::default()
            },
            MountOpts {
                net_isolate: true,
                ..Default::default()
            },
        ] {
            let err = projector.mount(&view, &opts).unwrap_err();
            assert!(err.to_string().contains("source-only"), "{err}");
        }
    }

    #[test]
    fn superblock_image_encode_decode_roundtrip() {
        let sb = VepoSuperblock {
            socket_path: "/tmp/vepo-test.sock".to_string(),
            volume_name: "vepo-feat-a".to_string(),
            repo_root: "/Users/tyler/repos/vepo".to_string(),
            delta_id: "d1234567".to_string(),
            auth_token: "abcdef0123456789".to_string(),
        };
        let img = encode_superblock_image(&sb).unwrap();
        assert_eq!(img.len(), SUPERBLOCK_IMAGE_SIZE);
        assert_eq!(&img[0..8], SUPERBLOCK_MAGIC);
        let decoded = decode_superblock_image(&img).unwrap();
        assert_eq!(decoded, sb);

        // Corrupt magic rejected
        let mut bad = img.clone();
        bad[0] = b'X';
        assert!(decode_superblock_image(&bad).is_err());
    }

    #[test]
    fn version_check_handles_macos_versions() {
        assert!(!parse_version_ge("15.0", 15, 4));
        assert!(!parse_version_ge("15.3.2", 15, 4));
        assert!(parse_version_ge("15.4", 15, 4));
        assert!(parse_version_ge("15.8.3", 15, 4));
        assert!(parse_version_ge("26.0", 15, 4));
    }
}
