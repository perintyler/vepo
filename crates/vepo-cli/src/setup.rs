use anyhow::{bail, Context, Result};
use serde_json::{json, Value};
use std::fs;
use std::path::{Path, PathBuf};
use std::process::Command;

const CODEX_SHIM_HEADER: &str = "# vepo-codex-shim";
const MERGE_DRIVER_EXTS: &[&str] = &[
    "*.ts", "*.tsx", "*.js", "*.jsx", "*.mjs", "*.cjs", "*.py", "*.rs", "*.go", "*.json", "*.toml",
];

fn home_dir() -> Result<PathBuf> {
    std::env::var_os("HOME")
        .map(PathBuf::from)
        .context("HOME environment variable is not set")
}

fn default_shim_dir() -> Result<PathBuf> {
    Ok(home_dir()?.join(".local").join("bin"))
}

fn codex_shim_script() -> &'static str {
    r#"#!/usr/bin/env bash
# vepo-codex-shim — Transparent wrapper that runs Codex inside an isolated, warm vepo slot.
# Installed by `vepo setup codex`. Bypass any time with `VEPO_NO_SHIM=1 codex ...`.
set -euo pipefail

SELF_PATH="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/$(basename "${BASH_SOURCE[0]}")"

find_real_codex() {
  if [ -n "${VEPO_REAL_CODEX:-}" ] && [ -x "$VEPO_REAL_CODEX" ]; then
    echo "$VEPO_REAL_CODEX"
    return 0
  fi
  local IFS=':'
  for dir in $PATH; do
    [ -z "$dir" ] && continue
    local cand="$dir/codex"
    if [ -x "$cand" ] && [ ! -d "$cand" ]; then
      local real_cand
      real_cand="$(cd "$dir" 2>/dev/null && pwd)/codex"
      if [ "$real_cand" != "$SELF_PATH" ]; then
        echo "$cand"
        return 0
      fi
    fi
  done
  return 1
}

REAL_CODEX="$(find_real_codex || true)"
if [ -z "$REAL_CODEX" ]; then
  echo "[vepo-codex-shim] error: could not find real 'codex' binary on PATH (set VEPO_REAL_CODEX)" >&2
  exit 127
fi

# Pass through untouched when disabled, outside a git repo, or for meta/explicit-cwd flags.
if [ "${VEPO_NO_SHIM:-0}" = "1" ] || ! git rev-parse --show-toplevel >/dev/null 2>&1; then
  exec "$REAL_CODEX" "$@"
fi

for arg in "$@"; do
  case "$arg" in
    -h|--help|-V|--version|-C|--cd|--cd=*|-C=*)
      exec "$REAL_CODEX" "$@"
      ;;
  esac
done

case "${1:-}" in
  login|logout|mcp|completion|help)
    exec "$REAL_CODEX" "$@"
    ;;
esac

VEPO="${VEPO_BIN:-vepo}"
if ! command -v "$VEPO" >/dev/null 2>&1; then
  exec "$REAL_CODEX" "$@"
fi

TASK="${VEPO_TASK:-codex-$(date +%Y%m%d-%H%M%S)-$$}"
SLOT="$("$VEPO" slot create "$TASK")"

cleanup() {
  "$VEPO" slot remove "$TASK" >/dev/null 2>&1 || true
  echo "[vepo] saved Codex session to delta '$TASK' (inspect: vepo diff $TASK · land: vepo land $TASK)" >&2
}
trap cleanup EXIT

"$REAL_CODEX" -C "$SLOT" "$@"
"#
}

/// Idempotently merge a hook entry (`{ "hooks": [{ "type": "command", "command": cmd }] }`)
/// into `json_path` under `hooks.<event>`, preserving all existing settings and hooks.
fn merge_json_hook(
    json_path: &Path,
    event: &str,
    matcher: Option<&str>,
    command: &str,
) -> Result<bool> {
    let mut root: Value = if json_path.is_file() {
        let raw = fs::read_to_string(json_path)
            .with_context(|| format!("failed to read {}", json_path.display()))?;
        if raw.trim().is_empty() {
            json!({})
        } else {
            serde_json::from_str(&raw)
                .with_context(|| format!("invalid JSON in {}", json_path.display()))?
        }
    } else {
        json!({})
    };

    let obj = root
        .as_object_mut()
        .with_context(|| format!("{} must contain a JSON object", json_path.display()))?;
    let hooks_obj = obj
        .entry("hooks")
        .or_insert_with(|| json!({}))
        .as_object_mut()
        .context("`hooks` field must be a JSON object")?;
    let arr = hooks_obj
        .entry(event)
        .or_insert_with(|| json!([]))
        .as_array_mut()
        .with_context(|| format!("`hooks.{event}` must be an array"))?;

    // Check if an identical command is already installed under this event.
    let already_present = arr.iter().any(|entry| {
        entry
            .get("hooks")
            .and_then(|h| h.as_array())
            .map(|inner| {
                inner
                    .iter()
                    .any(|item| item.get("command").and_then(|c| c.as_str()) == Some(command))
            })
            .unwrap_or(false)
    });
    if already_present {
        return Ok(false);
    }

    let mut new_entry = serde_json::Map::new();
    if let Some(m) = matcher {
        new_entry.insert("matcher".to_string(), json!(m));
    }
    new_entry.insert(
        "hooks".to_string(),
        json!([{ "type": "command", "command": command }]),
    );
    arr.push(Value::Object(new_entry));

    if let Some(parent) = json_path.parent() {
        fs::create_dir_all(parent)?;
    }
    fs::write(
        json_path,
        format!("{}\n", serde_json::to_string_pretty(&root)?),
    )?;
    Ok(true)
}

fn remove_json_hook(json_path: &Path, event: &str, command: &str) -> Result<bool> {
    if !json_path.is_file() {
        return Ok(false);
    }
    let raw = fs::read_to_string(json_path)?;
    let mut root: Value = serde_json::from_str(&raw)?;
    let mut removed = false;
    if let Some(arr) = root
        .get_mut("hooks")
        .and_then(|h| h.get_mut(event))
        .and_then(|e| e.as_array_mut())
    {
        let before = arr.len();
        arr.retain(|entry| {
            !entry
                .get("hooks")
                .and_then(|h| h.as_array())
                .map(|inner| {
                    inner
                        .iter()
                        .any(|item| item.get("command").and_then(|c| c.as_str()) == Some(command))
                })
                .unwrap_or(false)
        });
        removed = arr.len() != before;
    }
    if removed {
        fs::write(
            json_path,
            format!("{}\n", serde_json::to_string_pretty(&root)?),
        )?;
    }
    Ok(removed)
}

pub fn setup_codex(
    repo_root: &Path,
    global: bool,
    shim_dir: Option<&Path>,
    no_shim: bool,
    uninstall: bool,
) -> Result<()> {
    let hooks_path = if global {
        home_dir()?.join(".codex").join("hooks.json")
    } else {
        repo_root.join(".codex").join("hooks.json")
    };
    let shim_path = match shim_dir {
        Some(d) => d.join("codex"),
        None => default_shim_dir()?.join("codex"),
    };

    if uninstall {
        let r1 = remove_json_hook(&hooks_path, "PostToolUse", "vepo slot sync --from-hook")?;
        let r2 = remove_json_hook(&hooks_path, "SessionEnd", "vepo slot sync --from-hook")?;
        if r1 || r2 {
            println!("Removed vepo hooks from {}", hooks_path.display());
        }
        if shim_path.is_file() {
            let content = fs::read_to_string(&shim_path).unwrap_or_default();
            if content.contains(CODEX_SHIM_HEADER) {
                fs::remove_file(&shim_path)?;
                println!("Removed codex shim at {}", shim_path.display());
            } else {
                println!(
                    "Skipped {} (not installed by vepo setup)",
                    shim_path.display()
                );
            }
        }
        return Ok(());
    }

    let a1 = merge_json_hook(
        &hooks_path,
        "PostToolUse",
        Some("apply_patch|shell"),
        "vepo slot sync --from-hook",
    )?;
    let a2 = merge_json_hook(
        &hooks_path,
        "SessionEnd",
        None,
        "vepo slot sync --from-hook",
    )?;
    println!(
        "Codex hooks: {} ({})",
        hooks_path.display(),
        if a1 || a2 {
            "installed"
        } else {
            "already configured"
        }
    );

    if !no_shim {
        if let Some(parent) = shim_path.parent() {
            fs::create_dir_all(parent)?;
        }
        if shim_path.is_file() {
            let existing = fs::read_to_string(&shim_path).unwrap_or_default();
            if !existing.contains(CODEX_SHIM_HEADER) {
                bail!(
                    "refusing to overwrite existing non-vepo binary at {} (pass --shim-dir or --no-shim)",
                    shim_path.display()
                );
            }
        }
        fs::write(&shim_path, codex_shim_script())?;
        #[cfg(unix)]
        {
            use std::os::unix::fs::PermissionsExt;
            fs::set_permissions(&shim_path, fs::Permissions::from_mode(0o755))?;
        }
        println!(
            "Codex shim:  {} (ensure {} is before real `codex` on $PATH; bypass with VEPO_NO_SHIM=1)",
            shim_path.display(),
            shim_path.parent().unwrap_or(Path::new("")).display()
        );
    }
    Ok(())
}

pub fn setup_claude(repo_root: &Path, global: bool, uninstall: bool) -> Result<()> {
    let settings_path = if global {
        home_dir()?.join(".claude").join("settings.json")
    } else {
        repo_root.join(".claude").join("settings.json")
    };

    if uninstall {
        let r1 = remove_json_hook(
            &settings_path,
            "WorktreeCreate",
            "vepo slot create --from-hook",
        )?;
        let r2 = remove_json_hook(
            &settings_path,
            "WorktreeRemove",
            "vepo slot remove --from-hook",
        )?;
        println!(
            "Claude Code hooks: {} ({})",
            settings_path.display(),
            if r1 || r2 { "removed" } else { "not present" }
        );
        return Ok(());
    }

    let a1 = merge_json_hook(
        &settings_path,
        "WorktreeCreate",
        None,
        "vepo slot create --from-hook",
    )?;
    let a2 = merge_json_hook(
        &settings_path,
        "WorktreeRemove",
        None,
        "vepo slot remove --from-hook",
    )?;
    println!(
        "Claude Code hooks: {} ({})",
        settings_path.display(),
        if a1 || a2 {
            "installed"
        } else {
            "already configured"
        }
    );
    Ok(())
}

pub fn setup_merge_driver(repo_root: &Path, global: bool, uninstall: bool) -> Result<()> {
    let attrs_path = if global {
        home_dir()?.join(".config").join("git").join("attributes")
    } else {
        let out = Command::new("git")
            .arg("-C")
            .arg(repo_root)
            .args(["rev-parse", "--git-common-dir"])
            .output()?;
        if !out.status.success() {
            bail!("not inside a Git repository (pass --global to configure user-wide)");
        }
        let raw = String::from_utf8_lossy(&out.stdout).trim().to_string();
        let p = PathBuf::from(raw);
        let git_dir = if p.is_absolute() {
            p
        } else {
            repo_root.join(p)
        };
        git_dir.join("info").join("attributes")
    };

    if uninstall {
        let mut cmd = Command::new("git");
        if global {
            cmd.args(["config", "--global", "--remove-section", "merge.vepo"]);
        } else {
            cmd.arg("-C")
                .arg(repo_root)
                .args(["config", "--remove-section", "merge.vepo"]);
        }
        let _ = cmd.output();
        if attrs_path.is_file() {
            let raw = fs::read_to_string(&attrs_path)?;
            let filtered: Vec<&str> = raw
                .lines()
                .filter(|l| {
                    !l.trim().ends_with("merge=vepo")
                        && l.trim() != "# vepo semantic AST merge driver"
                })
                .collect();
            let next = if filtered.is_empty() {
                String::new()
            } else {
                format!("{}\n", filtered.join("\n"))
            };
            fs::write(&attrs_path, next)?;
        }
        println!(
            "Git merge driver: removed from {} config & {}",
            if global { "global" } else { "repo" },
            attrs_path.display()
        );
        return Ok(());
    }

    let run_git_cfg = |k: &str, v: &str| -> Result<()> {
        let mut cmd = Command::new("git");
        if global {
            cmd.args(["config", "--global", k, v]);
        } else {
            cmd.arg("-C").arg(repo_root).args(["config", k, v]);
        }
        let out = cmd.output()?;
        if !out.status.success() {
            bail!(
                "git config {k} failed: {}",
                String::from_utf8_lossy(&out.stderr).trim()
            );
        }
        Ok(())
    };

    run_git_cfg("merge.vepo.name", "vepo semantic AST merge")?;
    run_git_cfg("merge.vepo.driver", "vepo merge-driver %O %A %B %P")?;
    if global {
        // Only set core.attributesFile if not already explicitly configured.
        let check = Command::new("git")
            .args(["config", "--global", "--get", "core.attributesFile"])
            .output()?;
        if !check.status.success() || String::from_utf8_lossy(&check.stdout).trim().is_empty() {
            run_git_cfg("core.attributesFile", &attrs_path.to_string_lossy())?;
        }
    }

    if let Some(parent) = attrs_path.parent() {
        fs::create_dir_all(parent)?;
    }
    let existing = fs::read_to_string(&attrs_path).unwrap_or_default();
    let missing: Vec<String> = MERGE_DRIVER_EXTS
        .iter()
        .map(|ext| format!("{ext} merge=vepo"))
        .filter(|line| !existing.lines().any(|l| l.trim() == line))
        .collect();
    if !missing.is_empty() {
        let mut updated = existing;
        if !updated.is_empty() && !updated.ends_with('\n') {
            updated.push('\n');
        }
        if !updated.contains("# vepo semantic AST merge driver") {
            updated.push_str("# vepo semantic AST merge driver\n");
        }
        for line in &missing {
            updated.push_str(line);
            updated.push('\n');
        }
        fs::write(&attrs_path, updated)?;
    }
    println!(
        "Git merge driver: configured ({}, {})",
        if global { "global" } else { "repo-local" },
        attrs_path.display()
    );
    Ok(())
}
