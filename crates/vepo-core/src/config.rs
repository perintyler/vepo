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
        }
    }
}

impl VepoConfig {
    /// Load `<repo>/vepo.toml` if present, or return defaults.
    pub fn load(repo_root: &Path) -> Self {
        let p = repo_root.join("vepo.toml");
        if let Ok(raw) = fs::read_to_string(&p) {
            if let Ok(cfg) = toml::from_str::<VepoConfig>(&raw) {
                return cfg;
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

    /// Render the `[env]` templates into a `.env` file body for a specific slot and delta name.
    /// Supports `{{slot}}`, `{{port_offset}}`, `{{delta}}`, and `{{BASE + slot}}` (e.g. `{{3000 + slot}}`).
    pub fn render_virtual_env(&self, slot: usize, delta: &str) -> Option<String> {
        if self.env.is_empty() {
            return None;
        }
        let mut out = String::new();
        for (k, v) in &self.env {
            let rendered = expand_template(v, slot, delta);
            out.push_str(&format!("{k}={rendered}\n"));
        }
        Some(out)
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
