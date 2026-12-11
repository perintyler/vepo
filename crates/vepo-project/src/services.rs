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
    DropClickHouseDb { url: String, db_name: String },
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
                "redis-db" => {
                    let env_map = redis_env_for_slot(svc, slot_index);
                    lease.env.extend(env_map);
                }
                "clickhouse-db" => {
                    let db_name = clickhouse_db_name(slot_index);
                    validate_pg_ident(&db_name)?;
                    let ch_url = resolve_clickhouse_url(svc);
                    let create_sql = format!("CREATE DATABASE IF NOT EXISTS {db_name}");
                    exec_clickhouse_query(&ch_url, &create_sql).map_err(|e| {
                        ProjectError::Backend(format!(
                            "failed to create ClickHouse database `{db_name}` for service `{name}`: {e}"
                        ))
                    })?;
                    lease.cleanups.push(CleanupAction::DropClickHouseDb {
                        url: ch_url,
                        db_name: db_name.clone(),
                    });
                    let env_map = clickhouse_env_for_slot(svc, slot_index, &db_name);
                    lease.env.extend(env_map);
                }
                other => {
                    return Err(ProjectError::Backend(format!(
                        "unsupported service mode `{other}` for service `{name}` (expected `cow-file`, `ephemeral-cmd`, `template-db`, `redis-db`, or `clickhouse-db`)"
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
                CleanupAction::DropClickHouseDb { url, db_name } => {
                    let _ =
                        exec_clickhouse_query(&url, &format!("DROP DATABASE IF EXISTS {db_name}"));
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

/// Format a Redis connection URL with `/<db_idx>`, replacing any existing database path segment
/// while preserving authentication credentials and query parameters.
pub fn format_redis_url(base_url: &str, db_idx: usize) -> String {
    let (without_query, query) = match base_url.split_once('?') {
        Some((l, r)) => (l, Some(r)),
        None => (base_url, None),
    };
    let base_trimmed = without_query.trim_end_matches('/');
    let host_part = if let Some(scheme_pos) = base_trimmed.find("://") {
        let after_scheme = scheme_pos + 3;
        if let Some(slash_rel) = base_trimmed[after_scheme..].find('/') {
            &base_trimmed[..after_scheme + slash_rel]
        } else {
            base_trimmed
        }
    } else {
        base_trimmed
    };
    match query {
        Some(q) => format!("{host_part}/{db_idx}?{q}"),
        None => format!("{host_part}/{db_idx}"),
    }
}

/// Compute the isolated Redis environment variables (`REDIS_DB`, `REDIS_URL`, and optional custom `env_var`)
/// for a given slot index (`db = slot_index % 16`).
pub fn redis_env_for_slot(svc: &ServiceConfig, slot_index: usize) -> BTreeMap<String, String> {
    let db_idx = slot_index % 16;
    let db_str = db_idx.to_string();
    let base_url = svc
        .url
        .clone()
        .or_else(|| svc.admin_url.clone())
        .or_else(|| std::env::var("REDIS_URL").ok())
        .unwrap_or_else(|| "redis://127.0.0.1:6379".to_string());

    let redis_url = match &svc.env_template {
        Some(tpl) => tpl
            .replace("{db}", &db_str)
            .replace("{slot}", &slot_index.to_string()),
        None => format_redis_url(&base_url, db_idx),
    };

    let mut env = BTreeMap::new();
    env.insert("REDIS_DB".to_string(), db_str);
    env.insert("REDIS_URL".to_string(), redis_url.clone());
    if !svc.env_var.is_empty() && svc.env_var != "REDIS_URL" && svc.env_var != "REDIS_DB" {
        env.insert(svc.env_var.clone(), redis_url);
    }
    env
}

/// Deterministic isolated ClickHouse database name for `slot_index` (`vepo_<slot>`).
pub fn clickhouse_db_name(slot_index: usize) -> String {
    format!("vepo_{slot_index}")
}

fn resolve_clickhouse_url(svc: &ServiceConfig) -> String {
    svc.url
        .clone()
        .or_else(|| svc.admin_url.clone())
        .or_else(|| std::env::var("CLICKHOUSE_URL").ok())
        .unwrap_or_else(|| "http://127.0.0.1:8123".to_string())
}

/// Compute the isolated ClickHouse environment variables (`CLICKHOUSE_DATABASE` and optional custom `env_var`).
pub fn clickhouse_env_for_slot(
    svc: &ServiceConfig,
    slot_index: usize,
    db_name: &str,
) -> BTreeMap<String, String> {
    let val = match &svc.env_template {
        Some(tpl) => tpl
            .replace("{db}", db_name)
            .replace("{slot}", &slot_index.to_string()),
        None => db_name.to_string(),
    };
    let mut env = BTreeMap::new();
    env.insert("CLICKHOUSE_DATABASE".to_string(), db_name.to_string());
    if !svc.env_var.is_empty() && svc.env_var != "CLICKHOUSE_DATABASE" {
        env.insert(svc.env_var.clone(), val);
    } else if svc.env_template.is_some() {
        env.insert("CLICKHOUSE_DATABASE".to_string(), val);
    }
    env
}

fn exec_clickhouse_query(url: &str, query: &str) -> Result<(), String> {
    let is_http = url.starts_with("http://") || url.starts_with("https://");
    let run_curl = || -> Result<(), String> {
        let out = Command::new("curl")
            .args(["-sfS", "--max-time", "5", "--data-binary", query, url])
            .output()
            .map_err(|e| format!("failed to invoke `curl`: {e}"))?;
        if out.status.success() {
            Ok(())
        } else {
            Err(format!(
                "curl HTTP error: {}",
                String::from_utf8_lossy(&out.stderr).trim()
            ))
        }
    };
    let run_client = || -> Result<(), String> {
        let out = Command::new("clickhouse-client")
            .args(["--query", query])
            .output()
            .map_err(|e| format!("failed to invoke `clickhouse-client`: {e}"))?;
        if out.status.success() {
            Ok(())
        } else {
            Err(format!(
                "clickhouse-client error: {}",
                String::from_utf8_lossy(&out.stderr).trim()
            ))
        }
    };

    if is_http {
        run_curl().or_else(|curl_err| {
            run_client().map_err(|cli_err| format!("{curl_err}; fallback: {cli_err}"))
        })
    } else {
        run_client().or_else(|cli_err| {
            run_curl().map_err(|curl_err| format!("{cli_err}; fallback: {curl_err}"))
        })
    }
}

/// Parse a single Docker Compose `ports:` string entry (e.g. `"5432:5432"`, `"127.0.0.1:6379:6379/tcp"`)
/// and shift its numeric host port by `port_offset`. Returns `None` if the entry already uses a
/// `${...}` env var or has no explicit numeric host port.
fn offset_compose_port_spec(raw: &str, port_offset: usize) -> Option<String> {
    let trimmed = raw
        .trim()
        .trim_start_matches('-')
        .trim()
        .trim_matches(|c| c == '"' || c == '\'');
    if trimmed.is_empty() || trimmed.contains("${") || trimmed.contains('$') {
        return None;
    }
    let (body, proto) = match trimmed.split_once('/') {
        Some((b, p)) => (b, Some(p)),
        None => (trimmed, None),
    };
    let parts: Vec<&str> = body.split(':').collect();
    let shifted = match parts.as_slice() {
        [host_p, cont_p] => {
            let hp: u16 = host_p.parse().ok()?;
            let new_hp = hp.checked_add(port_offset as u16)?;
            format!("{new_hp}:{cont_p}")
        }
        [ip, host_p, cont_p] => {
            let hp: u16 = host_p.parse().ok()?;
            let new_hp = hp.checked_add(port_offset as u16)?;
            format!("{ip}:{new_hp}:{cont_p}")
        }
        _ => return None,
    };
    Some(match proto {
        Some(p) => format!("{shifted}/{p}"),
        None => shifted,
    })
}

/// Extract service -> shifted `ports:` entries from a `docker-compose.yml` / `compose.yml`.
fn parse_compose_shifted_ports(yaml: &str, port_offset: usize) -> BTreeMap<String, Vec<String>> {
    let mut out: BTreeMap<String, Vec<String>> = BTreeMap::new();
    let mut in_services = false;
    let mut services_indent: Option<usize> = None;
    let mut cur_service: Option<String> = None;
    let mut in_ports = false;
    let mut ports_indent = 0usize;

    for raw_line in yaml.lines() {
        let trimmed = raw_line.trim();
        if trimmed.is_empty() || trimmed.starts_with('#') {
            continue;
        }
        let indent = raw_line.len() - raw_line.trim_start_matches(' ').len();

        if indent == 0 {
            in_services = trimmed == "services:";
            services_indent = None;
            cur_service = None;
            in_ports = false;
            continue;
        }
        if !in_services {
            continue;
        }
        if services_indent.is_none() {
            services_indent = Some(indent);
        }
        let svc_ind = services_indent.unwrap();
        if indent == svc_ind && trimmed.ends_with(':') {
            cur_service = Some(trimmed.trim_end_matches(':').trim().to_string());
            in_ports = false;
            continue;
        }
        if indent <= svc_ind {
            cur_service = None;
            in_ports = false;
            continue;
        }
        if let Some(ref svc) = cur_service {
            if !in_ports {
                if trimmed == "ports:" {
                    in_ports = true;
                    ports_indent = indent;
                }
            } else if indent <= ports_indent && !trimmed.starts_with('-') {
                in_ports = false;
            } else if trimmed.starts_with('-') {
                let item = trimmed.trim_start_matches('-').trim();
                let entry = offset_compose_port_spec(item, port_offset)
                    .unwrap_or_else(|| item.trim_matches(|c| c == '"' || c == '\'').to_string());
                out.entry(svc.clone()).or_default().push(entry);
            }
        }
    }
    out
}

/// Auto-generate slot-local Docker Compose (`!override` ports via `COMPOSE_FILE`) and Cloudflare
/// Wrangler (`VEPO_WRANGLER_PORT` / `WRANGLER_DEV_PORT` / `INSPECTOR_PORT`) port-offset overrides
/// so hardcoded ports (`5432`, `6379`, `8123`, `8787`, etc.) never collide across parallel slots.
/// Zero overhead when `slot_index == 0` or neither Compose nor Wrangler files are present.
pub fn prepare_port_offset_overrides(
    repo_root: &Path,
    slot_index: usize,
) -> BTreeMap<String, String> {
    let mut env = BTreeMap::new();
    let port_offset = slot_index * 100;

    // 1. Docker Compose port-offset override (out-of-tree under `.vepo/compose-overrides/`)
    if port_offset > 0 {
        const COMPOSE_CANDIDATES: &[&str] = &[
            "docker-compose.yml",
            "docker-compose.yaml",
            "compose.yml",
            "compose.yaml",
        ];
        if let Some(base_compose) = COMPOSE_CANDIDATES
            .iter()
            .map(|c| repo_root.join(c))
            .find(|p| p.is_file())
        {
            if let Ok(raw) = fs::read_to_string(&base_compose) {
                let shifted = parse_compose_shifted_ports(&raw, port_offset);
                if !shifted.is_empty() {
                    let mut override_yaml = String::from(
                        "# Auto-generated by vepo to prevent parallel slot port collisions\nservices:\n",
                    );
                    for (svc, ports) in &shifted {
                        override_yaml.push_str(&format!("  {svc}:\n    ports: !override\n"));
                        for p in ports {
                            override_yaml.push_str(&format!("      - \"{p}\"\n"));
                        }
                    }
                    let dir = repo_root.join(".vepo").join("compose-overrides");
                    if fs::create_dir_all(&dir).is_ok() {
                        let override_path = dir.join(format!("slot-{slot_index}.yml"));
                        if fs::write(&override_path, override_yaml).is_ok() {
                            env.insert(
                                "COMPOSE_FILE".to_string(),
                                format!("{}:{}", base_compose.display(), override_path.display()),
                            );
                        }
                    }
                }
            }
        }
    }

    // 2. Cloudflare Wrangler port-offset env vars (`wrangler.toml` / `wrangler.json` / `wrangler.jsonc`)
    let wrangler_toml = repo_root.join("wrangler.toml");
    let wrangler_json = repo_root.join("wrangler.json");
    let wrangler_jsonc = repo_root.join("wrangler.jsonc");
    if wrangler_toml.is_file() || wrangler_json.is_file() || wrangler_jsonc.is_file() {
        let mut base_port: u16 = 8787;
        let mut base_inspector: u16 = 9229;
        if wrangler_toml.is_file() {
            if let Ok(raw) = fs::read_to_string(&wrangler_toml) {
                if let Ok(val) = toml::from_str::<toml::Value>(&raw) {
                    if let Some(dev) = val.get("dev").and_then(|v| v.as_table()) {
                        if let Some(p) = dev.get("port").and_then(|v| v.as_integer()) {
                            if (1..=65535).contains(&p) {
                                base_port = p as u16;
                            }
                        }
                        if let Some(ip) = dev.get("inspector_port").and_then(|v| v.as_integer()) {
                            if (1..=65535).contains(&ip) {
                                base_inspector = ip as u16;
                            }
                        }
                    }
                }
            }
        }
        let eff_port = base_port.saturating_add(port_offset as u16);
        let eff_inspector = base_inspector.saturating_add(port_offset as u16);
        env.insert("VEPO_WRANGLER_PORT".to_string(), eff_port.to_string());
        env.insert("WRANGLER_DEV_PORT".to_string(), eff_port.to_string());
        env.insert("INSPECTOR_PORT".to_string(), eff_inspector.to_string());
    }

    env
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::io::{Read, Write};
    use std::net::TcpListener;
    use tempfile::TempDir;
    use vepo_core::VepoConfig;

    fn load_cfg_from_toml(raw: &str) -> (TempDir, VepoConfig) {
        let dir = TempDir::new().unwrap();
        fs::write(dir.path().join("vepo.toml"), raw).unwrap();
        let cfg = VepoConfig::load(dir.path());
        (dir, cfg)
    }

    #[test]
    fn redis_db_parses_config_and_assigns_slot_modulo_16() {
        let raw = r#"
[services.redis]
mode = "redis-db"
url = "redis://127.0.0.1:6379/0?timeout=5"
"#;
        let (dir, cfg) = load_cfg_from_toml(raw);

        let lease0 = ServiceLease::start(dir.path(), 0, &cfg.services).unwrap();
        assert_eq!(lease0.env().get("REDIS_DB").map(String::as_str), Some("0"));
        assert_eq!(
            lease0.env().get("REDIS_URL").map(String::as_str),
            Some("redis://127.0.0.1:6379/0?timeout=5")
        );

        let lease3 = ServiceLease::start(dir.path(), 3, &cfg.services).unwrap();
        assert_eq!(lease3.env().get("REDIS_DB").map(String::as_str), Some("3"));
        assert_eq!(
            lease3.env().get("REDIS_URL").map(String::as_str),
            Some("redis://127.0.0.1:6379/3?timeout=5")
        );

        // Slot 17 wraps modulo 16 -> DB 1
        let lease17 = ServiceLease::start(dir.path(), 17, &cfg.services).unwrap();
        assert_eq!(lease17.env().get("REDIS_DB").map(String::as_str), Some("1"));
        assert_eq!(
            lease17.env().get("REDIS_URL").map(String::as_str),
            Some("redis://127.0.0.1:6379/1?timeout=5")
        );
    }

    #[test]
    fn redis_db_supports_custom_env_var_and_template() {
        let raw = r#"
[services.cache]
mode = "redis-db"
env_var = "SIDEKIQ_REDIS_URL"
env_template = "redis://cache.internal:6379/{db}"
"#;
        let (_dir, cfg) = load_cfg_from_toml(raw);
        let env = redis_env_for_slot(&cfg.services["cache"], 5);
        assert_eq!(env.get("REDIS_DB").map(String::as_str), Some("5"));
        assert_eq!(
            env.get("REDIS_URL").map(String::as_str),
            Some("redis://cache.internal:6379/5")
        );
        assert_eq!(
            env.get("SIDEKIQ_REDIS_URL").map(String::as_str),
            Some("redis://cache.internal:6379/5")
        );
    }

    #[test]
    fn clickhouse_db_parses_config_and_generates_env() {
        let raw = r#"
[services.analytics]
mode = "clickhouse-db"
url = "http://127.0.0.1:8123"
env_var = "CH_DB_NAME"
"#;
        let (_dir, cfg) = load_cfg_from_toml(raw);
        let db = clickhouse_db_name(4);
        assert_eq!(db, "vepo_4");
        let env = clickhouse_env_for_slot(&cfg.services["analytics"], 4, &db);
        assert_eq!(
            env.get("CLICKHOUSE_DATABASE").map(String::as_str),
            Some("vepo_4")
        );
        assert_eq!(env.get("CH_DB_NAME").map(String::as_str), Some("vepo_4"));
    }

    #[test]
    fn clickhouse_db_creates_and_drops_database_via_http() {
        let listener = TcpListener::bind("127.0.0.1:0").unwrap();
        let port = listener.local_addr().unwrap().port();
        let server = std::thread::spawn(move || {
            let mut queries = Vec::new();
            for _ in 0..2 {
                let (mut stream, _) = listener.accept().unwrap();
                let mut buf = [0u8; 4096];
                let n = stream.read(&mut buf).unwrap_or(0);
                let req = String::from_utf8_lossy(&buf[..n]).to_string();
                let body = req
                    .split_once("\r\n\r\n")
                    .map(|(_, b)| b.trim().to_string())
                    .unwrap_or_default();
                queries.push(body);
                let _ = stream.write_all(b"HTTP/1.1 200 OK\r\nContent-Length: 0\r\n\r\n");
            }
            queries
        });

        let raw =
            format!("[services.ch]\nmode = \"clickhouse-db\"\nurl = \"http://127.0.0.1:{port}\"\n");
        let (dir, cfg) = load_cfg_from_toml(&raw);

        {
            let lease = ServiceLease::start(dir.path(), 2, &cfg.services).unwrap();
            assert_eq!(
                lease.env().get("CLICKHOUSE_DATABASE").map(String::as_str),
                Some("vepo_2")
            );
        }

        let queries = server.join().unwrap();
        assert_eq!(queries.len(), 2);
        assert_eq!(queries[0], "CREATE DATABASE IF NOT EXISTS vepo_2");
        assert_eq!(queries[1], "DROP DATABASE IF EXISTS vepo_2");
    }

    #[test]
    fn compose_and_wrangler_port_offset_overrides_shift_hardcoded_ports() {
        let dir = tempfile::tempdir().unwrap();
        fs::write(
            dir.path().join("docker-compose.yml"),
            "services:\n  postgres:\n    image: postgres:16\n    ports:\n      - \"5432:5432\"\n  redis:\n    image: redis:7\n    ports:\n      - \"127.0.0.1:6379:6379\"\n  clickhouse:\n    image: clickhouse/clickhouse-server\n    ports:\n      - \"8123:8123\"\n",
        )
        .unwrap();
        fs::write(
            dir.path().join("wrangler.toml"),
            "name = \"api\"\n[dev]\nport = 8787\ninspector_port = 9229\n",
        )
        .unwrap();

        let env = prepare_port_offset_overrides(dir.path(), 2);
        let compose_file = env.get("COMPOSE_FILE").expect("COMPOSE_FILE should be set");
        let override_path = compose_file.split(':').nth(1).unwrap();
        let override_yaml = fs::read_to_string(override_path).unwrap();
        assert!(override_yaml.contains("ports: !override"));
        assert!(override_yaml.contains("\"5632:5432\""));
        assert!(override_yaml.contains("\"127.0.0.1:6579:6379\""));
        assert!(override_yaml.contains("\"8323:8123\""));

        assert_eq!(
            env.get("VEPO_WRANGLER_PORT").map(String::as_str),
            Some("8987")
        );
        assert_eq!(
            env.get("WRANGLER_DEV_PORT").map(String::as_str),
            Some("8987")
        );
        assert_eq!(env.get("INSPECTOR_PORT").map(String::as_str), Some("9429"));
    }
}
