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

/// `[cache]` in `vepo.toml`: limits for the machine-wide `~/.cache/vepo/{cargo-target,dep-envs}`
/// caches (defaults: 10 GB, 7 days). `VEPO_CACHE_MAX_GB` / `VEPO_CACHE_MAX_AGE_DAYS` override;
/// `VEPO_CACHE_AUTO_PRUNE=0` disables the automatic daily prune at lease start.
#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct CacheConfig {
    pub max_size_gb: Option<f64>,
    pub max_age_days: Option<f64>,
}

fn default_ready_timeout_ms() -> u64 {
    2000
}

/// Declarative per-slot ephemeral service configuration (`[services.<name>]` in `vepo.toml`).
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ServiceConfig {
    /// Isolation mode: `"cow-file"`, `"ephemeral-cmd"`, `"template-db"`, `"redis-db"`, or `"clickhouse-db"`.
    pub mode: String,
    /// Environment variable injected into the virtual checkout (e.g. `"DATABASE_URL"`, `"REDIS_URL"`).
    /// Optional for `"redis-db"` (defaults to `REDIS_URL` + `REDIS_DB`) and `"clickhouse-db"` (defaults to `CLICKHOUSE_DATABASE`).
    #[serde(default)]
    pub env_var: String,
    /// Optional value template supporting `{path}`, `{port}`, `{dir}`, `{db}`, `{slot}`.
    #[serde(default)]
    pub env_template: Option<String>,
    /// For `cow-file`: repo-relative path to the seeded file (e.g. `"data/dev.db"`).
    #[serde(default)]
    pub path: Option<String>,
    /// For `ephemeral-cmd`: shell command to start the service (supports `{port}`, `{dir}`, `{slot}`).
    #[serde(default)]
    pub cmd: Option<String>,
    /// For `ephemeral-cmd`: base TCP port (`effective_port = base_port + slot`).
    #[serde(default)]
    pub base_port: Option<u16>,
    /// For `ephemeral-cmd`: max ms to wait for TCP readiness (default: 2000).
    #[serde(default = "default_ready_timeout_ms")]
    pub ready_timeout_ms: u64,
    /// For `template-db`: Postgres admin connection URL (e.g. `"postgres://localhost:5432/postgres"`).
    #[serde(default)]
    pub admin_url: Option<String>,
    /// For `template-db`: Postgres template database name to clone per slot.
    #[serde(default)]
    pub template_db: Option<String>,
    /// For `redis-db` / `clickhouse-db`: base connection URL (e.g. `"redis://127.0.0.1:6379"`, `"http://127.0.0.1:8123"`).
    #[serde(default)]
    pub url: Option<String>,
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
    /// Optional fast verification command run by `vepo check [<delta>] [-- <extra args>]` (and the MCP
    /// `vepo_check` tool) in a Slot of the Delta. Extra args are appended to it, shell-quoted.
    #[serde(default)]
    pub check_cmd: Option<String>,
    /// Sandbox mode on macOS/Linux: `"default"`, `"fs-only"`, or `"off"` (disables Seatbelt for GUI/Playwright repos).
    #[serde(default)]
    pub sandbox: Option<String>,
    /// Optional default base revision (e.g. `"origin/main"` or `"main"`) used when `--base` and `VEPO_BASE` are unset.
    #[serde(default)]
    pub default_base: Option<String>,
    /// When `true`, give every slot its own private APFS CoW copy of `node_modules/` instead of symlinking to host.
    #[serde(default)]
    pub writable_deps: bool,
    /// Optional external merge fallback when algebraic + diff3 + CST merge still conflicts: `"auto"` (default: use `mergiraf` if on PATH) or `"off"`.
    #[serde(default)]
    pub merge_fallback: Option<String>,
    /// Cache pruning limits (`[cache]`).
    #[serde(default)]
    pub cache: CacheConfig,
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
            check_cmd: None,
            sandbox: None,
            default_base: None,
            writable_deps: false,
            merge_fallback: None,
            cache: CacheConfig::default(),
        }
    }
}

impl VepoConfig {
    /// Argv that runs `check_cmd` through `sh -c`, with `extra_args` appended to it as separate,
    /// properly quoted words (`sh -c '<check_cmd> "$@"' vepo-check <args>...`).
    /// Returns `None` when `check_cmd` is unset or blank.
    pub fn check_argv(&self, extra_args: &[String]) -> Option<Vec<String>> {
        let cmd = self.check_cmd.as_deref()?.trim();
        if cmd.is_empty() {
            return None;
        }
        let mut argv = vec!["sh".to_string(), "-c".to_string()];
        if extra_args.is_empty() {
            argv.push(cmd.to_string());
        } else {
            argv.push(format!("{cmd} \"$@\""));
            argv.push("vepo-check".to_string());
            argv.extend(extra_args.iter().cloned());
        }
        Some(argv)
    }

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
        map.insert(
            "Package.resolved".to_string(),
            "swift package resolve".to_string(),
        );
        map.insert("Gemfile.lock".to_string(), "bundle lock".to_string());
        map.insert(
            "bun.lock".to_string(),
            "bun install --lockfile-only".to_string(),
        );
        map.insert(
            "bun.lockb".to_string(),
            "bun install --lockfile-only".to_string(),
        );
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

/// Inspect `repo_root` for common ecosystems and untracked local config/secret files,
/// returning a clean, commented `vepo.toml` suitable for `vepo init --detect`.
pub fn detect_default_config(repo_root: &Path) -> String {
    let has_pnpm_ws = repo_root.join("pnpm-workspace.yaml").is_file();
    let has_gemfile = repo_root.join("Gemfile").is_file();
    let has_swiftpm = repo_root.join("Package.swift").is_file();
    let has_wrangler =
        repo_root.join("wrangler.jsonc").is_file() || repo_root.join("wrangler.toml").is_file();
    let has_compose =
        repo_root.join("docker-compose.yml").is_file() || repo_root.join("compose.yaml").is_file();
    let has_cargo = repo_root.join("Cargo.toml").is_file();

    let mut detected: Vec<&str> = Vec::new();
    if has_pnpm_ws {
        detected.push("pnpm workspace");
    }
    if has_gemfile {
        detected.push("Ruby / Rails (Gemfile)");
    }
    if has_swiftpm {
        detected.push("SwiftPM (Package.swift)");
    }
    if has_wrangler {
        detected.push("Cloudflare Wrangler");
    }
    if has_compose {
        detected.push("Docker Compose");
    }
    if has_cargo {
        detected.push("Rust (Cargo)");
    }

    // Discover untracked/local secret & config files to refresh from host on warm mount.
    let mut sync_files: Vec<String> = Vec::new();
    if let Ok(entries) = fs::read_dir(repo_root) {
        let mut root_envs: Vec<String> = Vec::new();
        for entry in entries.flatten() {
            if !entry.file_type().map(|t| t.is_file()).unwrap_or(false) {
                continue;
            }
            let name = entry.file_name().to_string_lossy().to_string();
            let is_example = name.ends_with(".example")
                || name.ends_with(".sample")
                || name.ends_with(".template");
            if ((name == ".env" || name.starts_with(".env.")) && !is_example) || name == ".dev.vars"
            {
                root_envs.push(name);
            }
        }
        root_envs.sort();
        sync_files.extend(root_envs);
    }
    if repo_root.join("config/master.key").is_file() {
        sync_files.push("config/master.key".to_string());
    }
    let creds_dir = repo_root.join("config/credentials");
    if creds_dir.is_dir() {
        if let Ok(entries) = fs::read_dir(&creds_dir) {
            let mut keys: Vec<String> = Vec::new();
            for entry in entries.flatten() {
                if !entry.file_type().map(|t| t.is_file()).unwrap_or(false) {
                    continue;
                }
                let name = entry.file_name().to_string_lossy().to_string();
                if name.ends_with(".key") {
                    keys.push(format!("config/credentials/{name}"));
                }
            }
            keys.sort();
            sync_files.extend(keys);
        }
    }

    let mut out = String::new();
    out.push_str("# vepo.toml — generated by `vepo init --detect`\n");
    if !detected.is_empty() {
        out.push_str(&format!("# Detected: {}\n", detected.join(", ")));
    }
    out.push('\n');
    out.push_str("backend = \"auto\"\n");
    out.push_str("# Sandbox mode: \"default\" | \"fs-only\" | \"off\" (use \"off\" for macOS GUI / Playwright apps)\n");
    out.push_str("# sandbox = \"default\"\n");
    out.push_str("# Fast per-repo verification, run by `vepo check [<delta>] [-- <args>]` / MCP `vepo_check`:\n");
    out.push_str("# check_cmd = \"scripts/check.sh\"\n");

    if has_pnpm_ws {
        out.push_str("\n# pnpm monorepo dependency setup when lockfile changes\n");
        out.push_str("setup_cmd = \"pnpm install --frozen-lockfile\"\n");
    } else if has_gemfile {
        out.push_str("\n# Ruby / Rails dependency setup when Gemfile.lock changes\n");
        out.push_str("setup_cmd = \"bundle install\"\n");
    } else if has_swiftpm {
        out.push_str("\n# SwiftPM dependency resolution when Package.resolved changes\n");
        out.push_str("setup_cmd = \"swift package resolve\"\n");
    } else if has_cargo {
        out.push_str("\n# Rust builds automatically use a warm, per-slot CARGO_TARGET_DIR outside the skeleton.\n");
    }

    if has_wrangler {
        out.push_str(
            "\n# Wrangler local state (.wrangler/) is automatically classified as an artifact.\n",
        );
    }

    if !sync_files.is_empty() {
        out.push_str(
            "\n# Local untracked config/secret files synced from host into each virtual checkout\n",
        );
        out.push_str("sync_files = [\n");
        for f in &sync_files {
            out.push_str(&format!("  \"{f}\",\n"));
        }
        out.push_str("]\n");
    } else {
        out.push_str("\n# sync_files = [\".env\", \".dev.vars\"]\n");
    }

    if has_compose {
        out.push_str(
            "\n# Docker Compose: COMPOSE_PROJECT_NAME is automatically isolated per slot.\n",
        );
        out.push_str(
            "# Uncomment below for fast per-slot database isolation without extra containers:\n",
        );
        out.push_str("# [services.redis]\n");
        out.push_str("# mode = \"redis-db\"\n");
        out.push_str("# url = \"redis://127.0.0.1:6379\"\n");
        out.push_str("#\n");
        out.push_str("# [services.clickhouse]\n");
        out.push_str("# mode = \"clickhouse-db\"\n");
        out.push_str("# url = \"http://127.0.0.1:8123\"\n");
    }

    out.push_str(
        "\n# Machine-wide build caches under ~/.cache/vepo (cargo-target, dep-envs) are pruned\n",
    );
    out.push_str(
        "# automatically (at most daily) by age, then least-recently-used until under the cap.\n",
    );
    out.push_str("# [cache]\n# max_size_gb = 10\n# max_age_days = 7\n");

    out
}

#[cfg(test)]
mod tests {
    use super::*;
    use tempfile::TempDir;

    #[test]
    fn parses_cache_section() {
        let cfg: VepoConfig =
            toml::from_str("[cache]\nmax_size_gb = 2.5\nmax_age_days = 3\n").unwrap();
        assert_eq!(cfg.cache.max_size_gb, Some(2.5));
        assert_eq!(cfg.cache.max_age_days, Some(3.0));
        assert!(VepoConfig::default().cache.max_size_gb.is_none());
    }

    #[test]
    fn parses_default_base() {
        let raw = r#"
default_base = "origin/main"
"#;
        let cfg: VepoConfig = toml::from_str(raw).unwrap();
        assert_eq!(cfg.default_base.as_deref(), Some("origin/main"));

        let empty: VepoConfig = toml::from_str("").unwrap();
        assert_eq!(empty.default_base, None);
    }

    #[test]
    fn parses_check_cmd_and_builds_argv() {
        let cfg: VepoConfig = toml::from_str("check_cmd = \"scripts/check.sh\"\n").unwrap();
        assert_eq!(cfg.check_cmd.as_deref(), Some("scripts/check.sh"));
        assert_eq!(
            cfg.check_argv(&[]).unwrap(),
            vec!["sh", "-c", "scripts/check.sh"]
        );
        let argv = cfg.check_argv(&["-p".into(), "a b".into()]).unwrap();
        assert_eq!(
            argv,
            vec![
                "sh",
                "-c",
                "scripts/check.sh \"$@\"",
                "vepo-check",
                "-p",
                "a b"
            ]
        );

        let empty: VepoConfig = toml::from_str("").unwrap();
        assert_eq!(empty.check_cmd, None);
        assert!(empty.check_argv(&[]).is_none());
        let blank: VepoConfig = toml::from_str("check_cmd = \"  \"\n").unwrap();
        assert!(blank.check_argv(&[]).is_none());
    }

    #[test]
    fn parses_sandbox_mode_and_service_urls() {
        let raw = r#"
backend = "auto"
sandbox = "off"

[services.redis]
mode = "redis-db"
url = "redis://127.0.0.1:6379"

[services.ch]
mode = "clickhouse-db"
url = "http://127.0.0.1:8123"
"#;
        let cfg: VepoConfig = toml::from_str(raw).unwrap();
        assert_eq!(cfg.sandbox.as_deref(), Some("off"));
        assert_eq!(cfg.services["redis"].mode, "redis-db");
        assert_eq!(
            cfg.services["redis"].url.as_deref(),
            Some("redis://127.0.0.1:6379")
        );
        assert_eq!(cfg.services["ch"].mode, "clickhouse-db");
    }

    #[test]
    fn effective_lockfiles_includes_swiftpm_rails_and_bun() {
        let cfg = VepoConfig::default();
        let locks = cfg.effective_lockfiles();
        assert_eq!(
            locks.get("Package.resolved").map(String::as_str),
            Some("swift package resolve")
        );
        assert_eq!(
            locks.get("Gemfile.lock").map(String::as_str),
            Some("bundle lock")
        );
        assert_eq!(
            locks.get("bun.lock").map(String::as_str),
            Some("bun install --lockfile-only")
        );
        assert_eq!(
            locks.get("bun.lockb").map(String::as_str),
            Some("bun install --lockfile-only")
        );
    }

    #[test]
    fn detect_default_config_detects_ecosystems_and_secrets_as_valid_toml() {
        let dir = TempDir::new().unwrap();
        let root = dir.path();
        fs::write(root.join("pnpm-workspace.yaml"), "packages:\n  - apps/*\n").unwrap();
        fs::write(root.join("wrangler.jsonc"), "{}\n").unwrap();
        fs::write(root.join("docker-compose.yml"), "services: {}\n").unwrap();
        fs::write(root.join(".env"), "FOO=bar\n").unwrap();
        fs::write(root.join(".env.local"), "SECRET=1\n").unwrap();
        fs::write(root.join(".env.example"), "FOO=\n").unwrap();
        fs::write(root.join(".dev.vars"), "API_KEY=123\n").unwrap();
        fs::create_dir_all(root.join("config/credentials")).unwrap();
        fs::write(root.join("config/credentials/development.key"), "abc").unwrap();

        let rendered = detect_default_config(root);
        let parsed: VepoConfig = toml::from_str(&rendered).expect("generated TOML must parse");
        assert_eq!(
            parsed.setup_cmd.as_deref(),
            Some("pnpm install --frozen-lockfile")
        );
        assert_eq!(
            parsed.sync_files,
            vec![
                ".dev.vars",
                ".env",
                ".env.local",
                "config/credentials/development.key",
            ]
        );
        assert!(rendered.contains("Cloudflare Wrangler"));
        assert!(rendered.contains("Docker Compose"));
    }
}
