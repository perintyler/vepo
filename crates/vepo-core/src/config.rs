use serde::{Deserialize, Serialize};
use std::collections::BTreeMap;
use std::fs;
use std::path::Path;

#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct HooksConfig {
    pub on_mount: Option<String>,
    pub on_teardown: Option<String>,
}

#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct RemoteConfig {
    pub host: Option<String>,
    pub repo: Option<String>,
}

fn default_ready_timeout_ms() -> u64 {
    2000
}

/// Declarative per-slot ephemeral service configuration (`[services.<name>]` in `vepo.toml`).
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ServiceConfig {
    /// Isolation mode: `"cow-file"`, `"ephemeral-cmd"`, or `"template-db"`.
    pub mode: String,
    /// Environment variable injected into the virtual checkout (e.g. `"DATABASE_URL"`, `"REDIS_URL"`).
    pub env_var: String,
    /// Optional value template supporting `{path}`, `{port}`, `{dir}`, `{db}`, `{slot}`.
    pub env_template: Option<String>,
    /// For `cow-file`: repo-relative path to the seeded file (e.g. `"data/dev.db"`).
    pub path: Option<String>,
    /// For `ephemeral-cmd`: shell command to start the service (supports `{port}`, `{dir}`, `{slot}`).
    pub cmd: Option<String>,
    /// For `ephemeral-cmd`: base TCP port (`effective_port = base_port + slot`).
    pub base_port: Option<u16>,
    /// For `ephemeral-cmd`: max ms to wait for TCP readiness (default: 2000).
    #[serde(default = "default_ready_timeout_ms")]
    pub ready_timeout_ms: u64,
    /// For `template-db`: Postgres admin connection URL (e.g. `"postgres://localhost:5432/postgres"`).
    pub admin_url: Option<String>,
    /// For `template-db`: Postgres template database name to clone per slot.
    pub template_db: Option<String>,
}

/// Optional repo-level configuration loaded from `<repo>/vepo.toml`.
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct VepoConfig {
    #[serde(default = "default_backend")]
    pub backend: String,
    #[serde(default)]
    pub readonly_paths: Vec<String>,
    #[serde(default)]
    pub artifact_globs: Vec<String>,
    #[serde(default)]
    pub env: BTreeMap<String, String>,
    #[serde(default)]
    pub hooks: HooksConfig,
    /// Map of lockfile repo-relative path -> regeneration command (e.g. `"pnpm-lock.yaml" = "pnpm install --lockfile-only"`).
    #[serde(default)]
    pub lockfiles: BTreeMap<String, String>,
    #[serde(default)]
    pub remote: RemoteConfig,
    /// Declarative per-slot ephemeral services (`[services.<name>]`). Zero overhead when empty.
    #[serde(default)]
    pub services: BTreeMap<String, ServiceConfig>,
    /// Untracked/ignored local config files (e.g. `[".env", "local.ini"]`) to refresh from host on warm mount.
    #[serde(default)]
    pub sync_files: Vec<String>,
    /// Optional project-defined dependency setup command run when a Delta's lockfile differs from host.
    #[serde(default)]
    pub setup_cmd: Option<String>,
    /// Optional default preview command for zero-arg `vepo try <delta>` / `vepo serve <delta>`.
    #[serde(default)]
    pub preview_cmd: Option<String>,
}

fn default_backend() -> String {
    "auto".to_string()
}

impl Default for VepoConfig {
    fn default() -> Self {
        Self {
            backend: default_backend(),
            readonly_paths: Vec::new(),
            artifact_globs: Vec::new(),
            env: BTreeMap::new(),
            hooks: HooksConfig::default(),
            lockfiles: BTreeMap::new(),
            remote: RemoteConfig::default(),
            services: BTreeMap::new(),
            sync_files: Vec::new(),
            setup_cmd: None,
            preview_cmd: None,
        }
    }
}

impl VepoConfig {
    /// Load `<repo>/vepo.toml` if present, or return defaults.
    pub fn load(repo_root: &Path) -> Self {
        let p = repo_root.join("vepo.toml");
        if let Ok(raw) = fs::read_to_string(&p) {
            match toml::from_str::<VepoConfig>(&raw) {
                Ok(cfg) => return cfg,
                Err(e) => {
                    eprintln!(
                        "[vepo] WARNING: failed to parse {}: {e} (falling back to defaults)",
                        p.display()
                    );
                }
            }
        }
        Self::default()
    }

    /// Detect if this repo contains hardcoded-path ecosystems (`.venv`, `CMakeLists.txt`)
    /// that benefit from canonical-path Linux `overlayfs` / `mac-vm`.
    pub fn has_hardcoded_path_ecosystem(repo_root: &Path) -> bool {
        repo_root.join(".venv").is_dir()
            || repo_root.join("venv").is_dir()
            || repo_root.join("CMakeLists.txt").is_file()
    }

    /// Return the effective regenerable lockfile table (built-in defaults + `vepo.toml` overrides).
    pub fn effective_lockfiles(&self) -> BTreeMap<String, String> {
        let mut map = BTreeMap::new();
        map.insert(
            "pnpm-lock.yaml".to_string(),
            "pnpm install --lockfile-only".to_string(),
        );
        map.insert(
            "Cargo.lock".to_string(),
            "cargo generate-lockfile".to_string(),
        );
        map.insert(
            "package-lock.json".to_string(),
            "npm install --package-lock-only".to_string(),
        );
        map.insert("uv.lock".to_string(), "uv lock".to_string());
        for (k, v) in &self.lockfiles {
            map.insert(k.clone(), v.clone());
        }
        map
    }

    /// Render an arbitrary `[env]` template map into a `.env` file body for a specific slot and delta name.
    /// Supports `{{slot}}`, `{{port_offset}}`, `{{delta}}`, and `{{BASE + slot}}` (e.g. `{{3000 + slot}}`).
    pub fn render_env_map(
        env: &BTreeMap<String, String>,
        slot: usize,
        delta: &str,
    ) -> Option<String> {
        if env.is_empty() {
            return None;
        }
        let mut out = String::new();
        for (k, v) in env {
            let rendered = expand_template(v, slot, delta);
            out.push_str(&format!("{k}={rendered}\n"));
        }
        Some(out)
    }

    pub fn render_virtual_env(&self, slot: usize, delta: &str) -> Option<String> {
        Self::render_env_map(&self.env, slot, delta)
    }
}

fn expand_template(raw: &str, slot: usize, delta: &str) -> String {
    let mut s = raw
        .replace("{{slot}}", &slot.to_string())
        .replace("{{port_offset}}", &(slot * 100).to_string())
        .replace("{{delta}}", delta);

    // Expand `{{<num> + slot}}` patterns
    while let Some(start) = s.find("{{") {
        let Some(end_rel) = s[start + 2..].find("}}") else {
            break;
        };
        let end = start + 2 + end_rel;
        let inner = s[start + 2..end].trim();
        if let Some((lhs, rhs)) = inner.split_once('+') {
            if rhs.trim() == "slot" {
                if let Ok(base_num) = lhs.trim().parse::<usize>() {
                    let val = (base_num + slot).to_string();
                    s.replace_range(start..end + 2, &val);
                    continue;
                }
            }
        }
        break;
    }
    s
}
