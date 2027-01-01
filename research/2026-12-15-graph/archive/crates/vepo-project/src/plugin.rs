use crate::{
    ExecReport, MountOpts, MountedCheckout, ProjectError, Projector, RawWrite, RawWriteSet,
};
use serde::{Deserialize, Serialize};
use std::collections::BTreeMap;
use std::io::Write;
use std::path::{Path, PathBuf};
use std::process::{Command, Stdio};
use std::sync::Mutex;
use std::time::Instant;
use vepo_core::validate_rel_path;
use vepo_direct::VirtualView;

#[derive(Debug, Clone, Serialize, Deserialize)]
struct PluginFile {
    path: String,
    content_b64: String,
    #[serde(default)]
    executable: bool,
}

#[derive(Debug, Serialize)]
struct PluginRequest {
    protocol_version: u32,
    repo_root: String,
    base_oid: String,
    delta_name: Option<String>,
    slot_index: usize,
    program: String,
    args: Vec<String>,
    env: BTreeMap<String, String>,
    readonly_paths: Vec<String>,
    capture_writes: bool,
    files: Vec<PluginFile>,
    deletes: Vec<String>,
}

#[derive(Debug, Deserialize)]
struct PluginResponse {
    exit_code: i32,
    #[serde(default)]
    stdout: String,
    #[serde(default)]
    stderr: String,
    #[serde(default)]
    writes: Vec<PluginFile>,
    #[serde(default)]
    deletes: Vec<String>,
}

struct StagedDelta {
    base_oid: String,
    delta_name: Option<String>,
    capture_writes: bool,
    files: Vec<PluginFile>,
    deletes: Vec<String>,
}

/// External Projector Plugin backend (`--backend plugin:<cmd>`).
///
/// Speaks a simple JSON-over-stdio protocol so any external sandbox runtime
/// (Firecracker, E2B, Fly.io Sprites, Modal, Docker, remote GPU box) can act as
/// a `vepo` execution backend while preserving `vepo`'s Split-Plane Classifier,
/// Tree-sitter semantic lifter, and path-traversal security checks.
pub struct PluginProjector {
    repo_root: PathBuf,
    base_oid: String,
    plugin_cmd: String,
    staged: Mutex<Option<StagedDelta>>,
    captured: Mutex<Option<RawWriteSet>>,
}

impl PluginProjector {
    pub fn new(
        repo_root: &Path,
        base_oid: impl Into<String>,
        plugin_cmd: impl Into<String>,
    ) -> Self {
        Self {
            repo_root: repo_root.to_path_buf(),
            base_oid: base_oid.into(),
            plugin_cmd: plugin_cmd.into(),
            staged: Mutex::new(None),
            captured: Mutex::new(None),
        }
    }
}

impl Projector for PluginProjector {
    fn mount(
        &self,
        view: &VirtualView<'_>,
        opts: &MountOpts,
    ) -> Result<MountedCheckout, ProjectError> {
        let t0 = Instant::now();
        let mut files = Vec::new();
        let mut deletes = Vec::new();
        let mut applied_paths = Vec::new();
        let mut deleted_paths = Vec::new();

        for path in view.touched_paths() {
            let clean = validate_rel_path(&path)?;
            match view.read_file(&clean)? {
                Some((content, executable)) => {
                    files.push(PluginFile {
                        path: clean.clone(),
                        content_b64: b64_encode(&content),
                        executable,
                    });
                    applied_paths.push(clean);
                }
                None => {
                    deletes.push(clean.clone());
                    deleted_paths.push(clean);
                }
            }
        }

        if let Some(env_body) = &opts.virtual_env_file {
            files.push(PluginFile {
                path: ".env".to_string(),
                content_b64: b64_encode(env_body.as_bytes()),
                executable: false,
            });
            applied_paths.push(".env".to_string());
        }

        *self
            .staged
            .lock()
            .map_err(|_| ProjectError::Backend("plugin staged lock poisoned".into()))? =
            Some(StagedDelta {
                base_oid: self.base_oid.clone(),
                delta_name: opts.delta_name.clone(),
                capture_writes: opts.capture_writes,
                files,
                deletes,
            });

        Ok(MountedCheckout {
            mount_path: self.repo_root.clone(),
            canonical_path: self.repo_root.clone(),
            applied_paths,
            deleted_paths,
            pre_snapshot: BTreeMap::new(),
            upper_dir: None,
            work_dir: None,
            cold_ms: 0,
            mount_ms: t0.elapsed().as_millis(),
            warmth: vepo_core::events::RunWarmth::Unknown,
            slot_index: 0,
            readonly_slot: !opts.capture_writes,
            slot_lock: None,
            captured_changed_paths: std::sync::Arc::new(std::sync::Mutex::new(None)),
            stream_output: opts.stream_output,
            pty: opts.pty,
            net_isolate: opts.net_isolate,
            no_sandbox: opts.no_sandbox,
            direct_seatbelt: false,
        })
    }

    fn exec(
        &self,
        checkout: &MountedCheckout,
        program: &str,
        args: &[String],
        extra_env: &BTreeMap<String, String>,
        readonly_paths: &[String],
    ) -> Result<ExecReport, ProjectError> {
        let t0 = Instant::now();
        let staged = self
            .staged
            .lock()
            .map_err(|_| ProjectError::Backend("plugin staged lock poisoned".into()))?
            .take()
            .ok_or_else(|| ProjectError::Backend("plugin projector not mounted".into()))?;

        let req = PluginRequest {
            protocol_version: 1,
            repo_root: self.repo_root.to_string_lossy().to_string(),
            base_oid: staged.base_oid,
            delta_name: staged.delta_name,
            slot_index: checkout.slot_index,
            program: program.to_string(),
            args: args.to_vec(),
            env: extra_env.clone(),
            readonly_paths: readonly_paths.to_vec(),
            capture_writes: staged.capture_writes,
            files: staged.files,
            deletes: staged.deletes,
        };
        let payload = serde_json::to_vec(&req)
            .map_err(|e| ProjectError::Backend(format!("serialize plugin request: {e}")))?;

        let mut child = Command::new("sh")
            .args(["-c", &self.plugin_cmd])
            .current_dir(&self.repo_root)
            .stdin(Stdio::piped())
            .stdout(Stdio::piped())
            .stderr(Stdio::piped())
            .spawn()
            .map_err(|e| {
                ProjectError::Backend(format!("failed to spawn plugin `{}`: {e}", self.plugin_cmd))
            })?;

        let writer = child.stdin.take().map(|mut stdin| {
            std::thread::spawn(move || {
                let _ = stdin.write_all(&payload);
            })
        });

        let out = child.wait_with_output()?;
        if let Some(h) = writer {
            let _ = h.join();
        }
        if !out.status.success() {
            return Err(ProjectError::Backend(format!(
                "projector plugin `{}` exited with {}: {}",
                self.plugin_cmd,
                out.status.code().unwrap_or(-1),
                String::from_utf8_lossy(&out.stderr).trim()
            )));
        }

        let resp: PluginResponse = serde_json::from_slice(&out.stdout).map_err(|e| {
            ProjectError::Backend(format!(
                "invalid JSON from projector plugin `{}`: {e} (stdout={})",
                self.plugin_cmd,
                String::from_utf8_lossy(&out.stdout).trim()
            ))
        })?;

        let mut raw_writes = Vec::new();
        for w in resp.writes {
            let clean = validate_rel_path(&w.path)?;
            let bytes = b64_decode(&w.content_b64).map_err(|e| {
                ProjectError::Backend(format!("invalid base64 for plugin write `{clean}`: {e}"))
            })?;
            raw_writes.push(RawWrite {
                path: clean,
                content: Some(bytes),
                executable: w.executable,
                symlink_target: None,
            });
        }
        for d in resp.deletes {
            let clean = validate_rel_path(&d)?;
            raw_writes.push(RawWrite {
                path: clean,
                content: None,
                executable: false,
                symlink_target: None,
            });
        }

        *self
            .captured
            .lock()
            .map_err(|_| ProjectError::Backend("plugin captured lock poisoned".into()))? =
            Some(RawWriteSet {
                writes: raw_writes,
                ignored_artifacts: Vec::new(),
            });

        Ok(ExecReport {
            exit_code: resp.exit_code,
            stdout: resp.stdout,
            stderr: resp.stderr,
            duration_ms: t0.elapsed().as_millis(),
            duration_us: t0.elapsed().as_micros() as u64,
        })
    }

    fn capture_writes(&self, _checkout: &MountedCheckout) -> Result<RawWriteSet, ProjectError> {
        let captured = self
            .captured
            .lock()
            .map_err(|_| ProjectError::Backend("plugin captured lock poisoned".into()))?
            .take()
            .unwrap_or(RawWriteSet {
                writes: Vec::new(),
                ignored_artifacts: Vec::new(),
            });
        Ok(captured)
    }

    fn unmount(&self, _checkout: MountedCheckout) -> Result<(), ProjectError> {
        if let Ok(mut g) = self.staged.lock() {
            *g = None;
        }
        if let Ok(mut g) = self.captured.lock() {
            *g = None;
        }
        Ok(())
    }
}

const B64_TABLE: &[u8; 64] = b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";

fn b64_encode(input: &[u8]) -> String {
    let mut out = String::with_capacity(input.len().div_ceil(3) * 4);
    for chunk in input.chunks(3) {
        let b0 = chunk[0] as u32;
        let b1 = if chunk.len() > 1 { chunk[1] as u32 } else { 0 };
        let b2 = if chunk.len() > 2 { chunk[2] as u32 } else { 0 };
        let n = (b0 << 16) | (b1 << 8) | b2;
        out.push(B64_TABLE[((n >> 18) & 63) as usize] as char);
        out.push(B64_TABLE[((n >> 12) & 63) as usize] as char);
        if chunk.len() > 1 {
            out.push(B64_TABLE[((n >> 6) & 63) as usize] as char);
        } else {
            out.push('=');
        }
        if chunk.len() > 2 {
            out.push(B64_TABLE[(n & 63) as usize] as char);
        } else {
            out.push('=');
        }
    }
    out
}

fn b64_decode(input: &str) -> Result<Vec<u8>, String> {
    let bytes: Vec<u8> = input.bytes().filter(|b| !b.is_ascii_whitespace()).collect();
    if !bytes.len().is_multiple_of(4) {
        return Err("length is not a multiple of 4".into());
    }
    let mut out = Vec::with_capacity((bytes.len() / 4) * 3);
    for chunk in bytes.chunks(4) {
        let mut vals = [0u32; 4];
        let mut pad = 0usize;
        for (i, &c) in chunk.iter().enumerate() {
            if c == b'=' {
                pad += 1;
                vals[i] = 0;
            } else {
                vals[i] = match c {
                    b'A'..=b'Z' => (c - b'A') as u32,
                    b'a'..=b'z' => (c - b'a' + 26) as u32,
                    b'0'..=b'9' => (c - b'0' + 52) as u32,
                    b'+' => 62,
                    b'/' => 63,
                    _ => return Err(format!("invalid base64 byte: {c}")),
                };
            }
        }
        let n = (vals[0] << 18) | (vals[1] << 12) | (vals[2] << 6) | vals[3];
        out.push(((n >> 16) & 0xff) as u8);
        if pad < 2 {
            out.push(((n >> 8) & 0xff) as u8);
        }
        if pad == 0 {
            out.push((n & 0xff) as u8);
        }
    }
    Ok(out)
}
