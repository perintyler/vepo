use crate::ProjectError;
use std::collections::BTreeMap;
use std::fs;
use std::net::TcpStream;
use std::path::{Path, PathBuf};
use std::process::{Child, Command, Stdio};
use std::sync::atomic::{AtomicU64, Ordering};
use std::time::{Duration, Instant};
use vepo_core::{validate_rel_path, ServiceConfig};

static LEASE_SEQ: AtomicU64 = AtomicU64::new(1);

enum CleanupAction {
    RemoveFile(PathBuf),
    KillChildAndDir(Child, PathBuf),
    DropPostgresDb { admin_url: String, db_name: String },
}

/// RAII lease for declarative per-slot ephemeral services (`[services.*]` in `vepo.toml`).
/// When `services` is empty, `ServiceLease::start` does zero allocations and zero syscalls.
pub struct ServiceLease {
    env: BTreeMap<String, String>,
    cleanups: Vec<CleanupAction>,
}

impl ServiceLease {
    pub fn start(
        repo_root: &Path,
        slot_index: usize,
        services: &BTreeMap<String, ServiceConfig>,
    ) -> Result<Self, ProjectError> {
        if services.is_empty() {
            return Ok(Self {
                env: BTreeMap::new(),
                cleanups: Vec::new(),
            });
        }

        let mut lease = Self {
            env: BTreeMap::new(),
            cleanups: Vec::new(),
        };
        let pid = std::process::id();
        let seq = LEASE_SEQ.fetch_add(1, Ordering::Relaxed);

        for (name, svc) in services {
            let safe_name: String = name
                .chars()
                .map(|c| if c.is_ascii_alphanumeric() { c } else { '_' })
                .collect();
            match svc.mode.as_str() {
                "cow-file" => {
                    let rel = svc.path.as_deref().ok_or_else(|| {
                        ProjectError::Backend(format!(
                            "service `{name}` (mode=cow-file) requires `path`"
                        ))
                    })?;
                    let clean_rel = validate_rel_path(rel)?;
                    let src = repo_root.join(&clean_rel);
                    if !src.is_file() {
                        return Err(ProjectError::Backend(format!(
                            "service `{name}` source file not found: {}",
                            src.display()
                        )));
                    }
                    let ext = src
                        .extension()
                        .and_then(|e| e.to_str())
                        .map(|e| format!(".{e}"))
                        .unwrap_or_default();
                    let dst = std::env::temp_dir().join(format!(
                        "vepo-svc-{pid}-{seq}-s{slot_index}-{safe_name}{ext}"
                    ));
                    cow_clone_file(&src, &dst)?;
                    let path_str = dst.to_string_lossy().to_string();
                    let val = match &svc.env_template {
                        Some(tpl) => tpl
                            .replace("{path}", &path_str)
                            .replace("{slot}", &slot_index.to_string()),
                        None => path_str,
                    };
                    lease.env.insert(svc.env_var.clone(), val);
                    lease.cleanups.push(CleanupAction::RemoveFile(dst));
                }
                "ephemeral-cmd" => {
                    let cmd_tpl = svc.cmd.as_deref().ok_or_else(|| {
                        ProjectError::Backend(format!(
                            "service `{name}` (mode=ephemeral-cmd) requires `cmd`"
                        ))
                    })?;
                    let port = svc.base_port.map(|bp| bp.saturating_add(slot_index as u16));
                    let port_str = port.map(|p| p.to_string()).unwrap_or_default();
                    let svc_dir = std::env::temp_dir()
                        .join(format!("vepo-svc-{pid}-{seq}-s{slot_index}-{safe_name}"));
                    fs::create_dir_all(&svc_dir)?;
                    let dir_str = svc_dir.to_string_lossy().to_string();
                    let expanded_cmd = cmd_tpl
                        .replace("{port}", &port_str)
                        .replace("{dir}", &dir_str)
                        .replace("{slot}", &slot_index.to_string());

                    let child = Command::new("sh")
                        .args(["-c", &expanded_cmd])
                        .current_dir(repo_root)
                        .stdout(Stdio::null())
                        .stderr(Stdio::null())
                        .spawn()
                        .map_err(|e| {
                            ProjectError::Backend(format!("failed to spawn service `{name}`: {e}"))
                        })?;

                    lease
                        .cleanups
                        .push(CleanupAction::KillChildAndDir(child, svc_dir));

                    if let Some(p) = port {
                        wait_for_tcp_port(p, Duration::from_millis(svc.ready_timeout_ms)).map_err(
                            |msg| {
                                ProjectError::Backend(format!(
                                    "service `{name}` did not become ready on port {p}: {msg}"
                                ))
                            },
                        )?;
                    }

                    let val = match &svc.env_template {
                        Some(tpl) => tpl
                            .replace("{port}", &port_str)
                            .replace("{dir}", &dir_str)
                            .replace("{slot}", &slot_index.to_string()),
                        None => port_str,
                    };
                    lease.env.insert(svc.env_var.clone(), val);
                }
                "template-db" => {
                    let admin_url = svc.admin_url.as_deref().ok_or_else(|| {
                        ProjectError::Backend(format!(
                            "service `{name}` (mode=template-db) requires `admin_url`"
                        ))
                    })?;
                    let template_db = svc.template_db.as_deref().ok_or_else(|| {
                        ProjectError::Backend(format!(
                            "service `{name}` (mode=template-db) requires `template_db`"
                        ))
                    })?;
                    validate_pg_ident(template_db)?;
                    let db_name = format!("vepo_s{slot_index}_{pid}_{seq}_{safe_name}");
                    validate_pg_ident(&db_name)?;

                    let out = Command::new("psql")
                        .arg(admin_url)
                        .args([
                            "-v",
                            "ON_ERROR_STOP=1",
                            "-c",
                            &format!("CREATE DATABASE \"{db_name}\" TEMPLATE \"{template_db}\";"),
                        ])
                        .output()
                        .map_err(|e| {
                            ProjectError::Backend(format!(
                                "failed to invoke `psql` for service `{name}`: {e}"
                            ))
                        })?;
                    if !out.status.success() {
                        return Err(ProjectError::Backend(format!(
                            "psql CREATE DATABASE failed for service `{name}`: {}",
                            String::from_utf8_lossy(&out.stderr).trim()
                        )));
                    }

                    lease.cleanups.push(CleanupAction::DropPostgresDb {
                        admin_url: admin_url.to_string(),
                        db_name: db_name.clone(),
                    });

                    let val = match &svc.env_template {
                        Some(tpl) => tpl
                            .replace("{db}", &db_name)
                            .replace("{slot}", &slot_index.to_string()),
                        None => {
                            // Derive full connection URL from admin_url when env_template is omitted
                            // (e.g. `postgres://user:pass@host:5432/postgres` -> `.../vepo_s0_...`).
                            if let Some((prefix, _)) = admin_url.rsplit_once('/') {
                                if prefix.contains("://") {
                                    format!("{prefix}/{db_name}")
                                } else {
                                    db_name
                                }
                            } else {
                                db_name
                            }
                        }
                    };
                    lease.env.insert(svc.env_var.clone(), val);
                }
                other => {
                    return Err(ProjectError::Backend(format!(
                        "unsupported service mode `{other}` for service `{name}` (expected `cow-file`, `ephemeral-cmd`, or `template-db`)"
                    )));
                }
            }
        }

        Ok(lease)
    }

    pub fn env(&self) -> &BTreeMap<String, String> {
        &self.env
    }
}

impl Drop for ServiceLease {
    fn drop(&mut self) {
        for action in self.cleanups.drain(..).rev() {
            match action {
                CleanupAction::RemoveFile(p) => {
                    let _ = fs::remove_file(p);
                }
                CleanupAction::KillChildAndDir(mut child, dir) => {
                    let _ = child.kill();
                    let _ = child.wait();
                    let _ = fs::remove_dir_all(dir);
                }
                CleanupAction::DropPostgresDb { admin_url, db_name } => {
                    let _ = Command::new("psql")
                        .arg(&admin_url)
                        .args([
                            "-c",
                            &format!("DROP DATABASE IF EXISTS \"{db_name}\" WITH (FORCE);"),
                        ])
                        .output();
                }
            }
        }
    }
}

fn cow_clone_file(src: &Path, dst: &Path) -> Result<(), ProjectError> {
    #[cfg(target_os = "macos")]
    {
        if let Ok(st) = Command::new("cp")
            .args(["-c"])
            .arg(src)
            .arg(dst)
            .stdout(Stdio::null())
            .stderr(Stdio::null())
            .status()
        {
            if st.success() {
                return Ok(());
            }
        }
    }
    #[cfg(target_os = "linux")]
    {
        if let Ok(st) = Command::new("cp")
            .args(["--reflink=auto"])
            .arg(src)
            .arg(dst)
            .stdout(Stdio::null())
            .stderr(Stdio::null())
            .status()
        {
            if st.success() {
                return Ok(());
            }
        }
    }
    fs::copy(src, dst)?;
    Ok(())
}

fn wait_for_tcp_port(port: u16, timeout: Duration) -> Result<(), String> {
    let deadline = Instant::now() + timeout;
    while Instant::now() < deadline {
        if TcpStream::connect(("127.0.0.1", port)).is_ok() {
            return Ok(());
        }
        std::thread::sleep(Duration::from_millis(5));
    }
    Err(format!("timed out after {}ms", timeout.as_millis()))
}

fn validate_pg_ident(ident: &str) -> Result<(), ProjectError> {
    if ident.is_empty() || !ident.chars().all(|c| c.is_ascii_alphanumeric() || c == '_') {
        return Err(ProjectError::Backend(format!(
            "invalid Postgres identifier: `{ident}`"
        )));
    }
    Ok(())
}
