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

/// Resolve an absolute path to the `vepo` binary so macOS/Electron GUI apps
/// (which strip interactive shell `$PATH`) can always invoke `vepo` reliably.
pub fn resolve_vepo_bin() -> String {
    if let Ok(p) = std::env::var("VEPO_BIN") {
        if !p.trim().is_empty() {
            return p;
        }
    }
    if let Ok(exe) = std::env::current_exe() {
        let canon = fs::canonicalize(&exe).unwrap_or(exe);
        return canon.to_string_lossy().to_string();
    }
    "vepo".to_string()
}

fn merge_json_object_key(
    json_path: &Path,
    parent_key: &str,
    entry_key: &str,
    value: Value,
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
    let section = obj
        .entry(parent_key)
        .or_insert_with(|| json!({}))
        .as_object_mut()
        .with_context(|| format!("`{parent_key}` must be a JSON object"))?;
    let changed = section.get(entry_key) != Some(&value);
    if changed {
        section.insert(entry_key.to_string(), value);
        if let Some(parent) = json_path.parent() {
            fs::create_dir_all(parent)?;
        }
        fs::write(
            json_path,
            format!("{}\n", serde_json::to_string_pretty(&root)?),
        )?;
    }
    Ok(changed)
}

fn remove_json_object_key(json_path: &Path, parent_key: &str, entry_key: &str) -> Result<bool> {
    if !json_path.is_file() {
        return Ok(false);
    }
    let raw = fs::read_to_string(json_path)?;
    let mut root: Value = serde_json::from_str(&raw)?;
    let removed = root
        .get_mut(parent_key)
        .and_then(|s| s.as_object_mut())
        .and_then(|m| m.remove(entry_key))
        .is_some();
    if removed {
        fs::write(
            json_path,
            format!("{}\n", serde_json::to_string_pretty(&root)?),
        )?;
    }
    Ok(removed)
}

fn codex_shim_script() -> &'static str {
    r#"#!/usr/bin/env bash
# vepo-codex-shim — Transparent wrapper that runs Codex inside an isolated, warm vepo slot.
# Installed by `vepo setup codex`. Bypass any time with `VEPO_NO_SHIM=1 codex ...`.
# Optional env vars: `VEPO_TASK=<name>`, `VEPO_BASE=<branch-or-sha>`, `VEPO_NO_SHIM=1`.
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

# Pass through untouched when disabled, outside a git repo, or repo has not opted in via `vepo init`.
REPO_ROOT="$(git rev-parse --show-toplevel 2>/dev/null || true)"
if [ "${VEPO_NO_SHIM:-0}" = "1" ] || [ -z "$REPO_ROOT" ]; then
  exec "$REAL_CODEX" "$@"
fi
if [ ! -d "$REPO_ROOT/.vepo" ] && [ "${VEPO_AUTO_INIT:-0}" != "1" ]; then
  exec "$REAL_CODEX" "$@"
fi

for arg in "$@"; do
  case "$arg" in
    -h|--help|-V|--version|-C|--cd|--cd=*|-C=*)
      exec "$REAL_CODEX" "$@"
      ;;
  esac
done

# Allowlist: wrap interactive TUI, `exec`/`e`/`review`, `resume`, flags, or freeform prompts containing whitespace.
IS_RESUME=0
case "${1:-}" in
  resume)
    IS_RESUME=1
    ;;
  ""|exec|e|review|-*|*[[:space:]]*)
    ;;
  *)
    exec "$REAL_CODEX" "$@"
    ;;
esac

VEPO="${VEPO_BIN:-vepo}"
if ! command -v "$VEPO" >/dev/null 2>&1; then
  exec "$REAL_CODEX" "$@"
fi

if [ "$IS_RESUME" -eq 1 ]; then
  LAST_TASK=""
  if [ -f "$REPO_ROOT/.vepo/codex-last-task" ]; then
    LAST_TASK="$(cat "$REPO_ROOT/.vepo/codex-last-task" 2>/dev/null || true)"
  fi
  TASK="${VEPO_TASK:-$LAST_TASK}"
  if [ -z "$TASK" ] || ! "$VEPO" -C "$REPO_ROOT" diff "$TASK" --ops-only >/dev/null 2>&1; then
    exec "$REAL_CODEX" "$@"
  fi
else
  TASK="${VEPO_TASK:-codex-$(date +%Y%m%d-%H%M%S)-$$}"
fi
if [ -n "${VEPO_BASE:-}" ]; then
  SLOT="$("$VEPO" slot create "$TASK" --base "$VEPO_BASE")"
  BASE_BRANCH="$VEPO_BASE"
  BASE_SHA="$(git -C "$REPO_ROOT" rev-parse --short "$VEPO_BASE" 2>/dev/null || echo 'unknown')"
else
  SLOT="$("$VEPO" slot create "$TASK")"
  BASE_BRANCH="$(git -C "$REPO_ROOT" symbolic-ref --short HEAD 2>/dev/null || echo 'detached')"
  BASE_SHA="$(git -C "$REPO_ROOT" rev-parse --short HEAD 2>/dev/null || echo 'unknown')"
fi
echo "[vepo] workspace ready: delta='$TASK' base=$BASE_BRANCH@$BASE_SHA slot=$SLOT" >&2
HOST_DIRTY="$(git -C "$REPO_ROOT" status --porcelain --untracked-files=no 2>/dev/null | wc -l | tr -d ' ')"
if [ "${HOST_DIRTY:-0}" -gt 0 ]; then
  echo "[vepo] note: host checkout has $HOST_DIRTY uncommitted tracked file(s); slot starts clean at $BASE_BRANCH@$BASE_SHA" >&2
fi

cleanup() {
  local rc=$?
  local rm_out=""
  local rm_rc=0
  if rm_out="$("$VEPO" slot remove --drop-empty "$TASK" 2>&1)"; then
    case "$rm_out" in
      *"dropped=true"*) ;;
      *)
        printf '%s\n' "$TASK" > "$REPO_ROOT/.vepo/codex-last-task" 2>/dev/null || true
        echo "[vepo] saved Codex session to delta '$TASK' (inspect: vepo diff $TASK · land: vepo land $TASK)" >&2
        ;;
    esac
  else
    rm_rc=$?
    [ -n "$rm_out" ] && echo "$rm_out" >&2
    echo "[vepo] WARNING: failed to capture/remove slot for delta '$TASK'; workspace preserved at '$SLOT'" >&2
    echo "[vepo] inspect or resolve edits there, then run: $VEPO slot remove '$TASK'" >&2
  fi
  if [ -n "${VEPO_SHIM_LOG:-}" ]; then
    printf '%s repo=%s task=%s rc=%s rm_rc=%s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$REPO_ROOT" "$TASK" "$rc" "$rm_rc" >> "$VEPO_SHIM_LOG" 2>/dev/null || true
  fi
  if [ "$rm_rc" -ne 0 ] && [ "$rc" -eq 0 ]; then
    exit 1
  fi
}
trap cleanup EXIT

eval "$("$VEPO" slot env "$TASK" 2>/dev/null || true)"

# Auto-trust the slot path in ~/.codex/config.toml when the owning repo is already trusted
# (or VEPO_CODEX_AUTO_TRUST is explicitly non-zero; set VEPO_CODEX_AUTO_TRUST=0 to disable).
if [ "${VEPO_CODEX_AUTO_TRUST:-1}" != "0" ]; then
  CODEX_CFG="${CODEX_HOME:-$HOME/.codex}/config.toml"
  REPO_TRUSTED=0
  if [ -f "$CODEX_CFG" ] && awk -v p="[projects.\"$REPO_ROOT\"]" '
    $0 == p { in_sec=1; next }
    /^\[/ { in_sec=0 }
    in_sec && /trust_level[[:space:]]*=[[:space:]]*"trusted"/ { found=1; exit }
    END { exit(found ? 0 : 1) }
  ' "$CODEX_CFG" 2>/dev/null; then
    REPO_TRUSTED=1
  fi
  if [ "$REPO_TRUSTED" -eq 1 ] || [ "${VEPO_CODEX_AUTO_TRUST:-0}" != "0" ]; then
    if [ ! -f "$CODEX_CFG" ] || ! grep -Fq "[projects.\"$SLOT\"]" "$CODEX_CFG" 2>/dev/null; then
      mkdir -p "$(dirname "$CODEX_CFG")" 2>/dev/null || true
      printf '\n[projects."%s"]\ntrust_level = "trusted"\n' "$SLOT" >> "$CODEX_CFG" 2>/dev/null || true
    fi
  fi
fi

# Gently nudge Codex toward vepo MCP search/read tools unless the caller already passed developer_instructions.
HAS_DEV_INSTR=0
for arg in "$@"; do
  case "$arg" in
    *developer_instructions*)
      HAS_DEV_INSTR=1
      ;;
  esac
done
DEV_INSTR='developer_instructions="Prefer vepo MCP tools (vepo_grep, vepo_find_files, vepo_context, vepo_find_symbol, vepo_read) for fast indexed repo search and symbol/outline reads; fall back to rg for untracked/node_modules files."'

if [ "$IS_RESUME" -eq 1 ]; then
  if [ "$HAS_DEV_INSTR" -eq 0 ] && [ "${VEPO_CODEX_NO_MCP_HINT:-0}" != "1" ]; then
    "$REAL_CODEX" -c "$DEV_INSTR" "$@"
  else
    "$REAL_CODEX" "$@"
  fi
else
  if [ "$HAS_DEV_INSTR" -eq 0 ] && [ "${VEPO_CODEX_NO_MCP_HINT:-0}" != "1" ]; then
    "$REAL_CODEX" -C "$SLOT" -c "$DEV_INSTR" "$@"
  else
    "$REAL_CODEX" -C "$SLOT" "$@"
  fi
fi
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

const CODEX_MCP_BEGIN: &str = "# BEGIN vepo-mcp";
const CODEX_MCP_END: &str = "# END vepo-mcp";

fn merge_codex_mcp_server(config_path: &Path) -> Result<bool> {
    let existing = if config_path.is_file() {
        fs::read_to_string(config_path)?
    } else {
        String::new()
    };
    if existing.contains("[mcp_servers.vepo]") {
        return Ok(false);
    }
    if let Some(parent) = config_path.parent() {
        fs::create_dir_all(parent)?;
    }
    let mut out = existing;
    if !out.is_empty() && !out.ends_with('\n') {
        out.push('\n');
    }
    if !out.is_empty() {
        out.push('\n');
    }
    out.push_str(CODEX_MCP_BEGIN);
    out.push('\n');
    out.push_str("[mcp_servers.vepo]\n");
    out.push_str("command = \"vepo\"\n");
    out.push_str("args = [\"mcp\"]\n");
    out.push_str(CODEX_MCP_END);
    out.push('\n');
    fs::write(config_path, out)?;
    Ok(true)
}

fn remove_codex_mcp_server(config_path: &Path) -> Result<bool> {
    if !config_path.is_file() {
        return Ok(false);
    }
    let existing = fs::read_to_string(config_path)?;
    let Some(start) = existing.find(CODEX_MCP_BEGIN) else {
        return Ok(false);
    };
    let after = &existing[start..];
    let end_rel = after
        .find(CODEX_MCP_END)
        .map(|i| i + CODEX_MCP_END.len())
        .unwrap_or(after.len());
    let mut end = start + end_rel;
    if existing.as_bytes().get(end) == Some(&b'\n') {
        end += 1;
    }
    let prefix = existing[..start].trim_end_matches('\n');
    let suffix = existing[end..].trim_start_matches('\n');
    let mut out = String::new();
    if !prefix.is_empty() {
        out.push_str(prefix);
        out.push('\n');
    }
    if !suffix.is_empty() {
        if !out.is_empty() {
            out.push('\n');
        }
        out.push_str(suffix);
    }
    fs::write(config_path, out)?;
    Ok(true)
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
    let codex_config_path = if global {
        Some(home_dir()?.join(".codex").join("config.toml"))
    } else {
        None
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
        if let Some(ref cfg_path) = codex_config_path {
            if remove_codex_mcp_server(cfg_path)? {
                println!("Removed [mcp_servers.vepo] from {}", cfg_path.display());
            }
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
    if !global {
        println!(
            "Tip: run `vepo setup codex --global` to install hooks in ~/.codex/hooks.json (avoiding per-slot hook trust prompts) and register `vepo mcp` in ~/.codex/config.toml."
        );
    } else if let Some(ref cfg_path) = codex_config_path {
        let added_mcp = merge_codex_mcp_server(cfg_path)?;
        println!(
            "Codex MCP:   {} ({})",
            cfg_path.display(),
            if added_mcp {
                "registered [mcp_servers.vepo]"
            } else {
                "already configured"
            }
        );
    }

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

/// Register `[mcp_servers.vepo]` in `~/.codex/config.toml` (shared by Codex CLI & Desktop App)
/// and `.codex/environments/environment.toml` worktree hydration script.
pub fn setup_codex_app(repo_root: &Path, global: bool, uninstall: bool) -> Result<()> {
    let vepo_bin = resolve_vepo_bin();
    let cfg_path = home_dir()?.join(".codex").join("config.toml");
    let env_path = repo_root
        .join(".codex")
        .join("environments")
        .join("environment.toml");

    if uninstall {
        if cfg_path.is_file() {
            let raw = fs::read_to_string(&cfg_path)?;
            if let Some(idx) = raw.find("[mcp_servers.vepo]") {
                let rest = &raw[idx + "[mcp_servers.vepo]".len()..];
                let end = rest
                    .find("\n[")
                    .map(|off| idx + "[mcp_servers.vepo]".len() + off + 1)
                    .unwrap_or(raw.len());
                let updated = format!("{}{}", raw[..idx].trim_end(), &raw[end..]);
                fs::write(&cfg_path, updated)?;
            }
        }
        if !global && env_path.is_file() {
            let raw = fs::read_to_string(&env_path)?;
            if raw.contains("# vepo-codex-env") {
                fs::remove_file(&env_path)?;
            }
        }
        println!("Codex Desktop App: removed vepo MCP / environment entries");
        return Ok(());
    }

    // 1. Register `[mcp_servers.vepo]` with absolute binary path in ~/.codex/config.toml
    if let Some(parent) = cfg_path.parent() {
        fs::create_dir_all(parent)?;
    }
    let existing_cfg = fs::read_to_string(&cfg_path).unwrap_or_default();
    if !existing_cfg.contains("[mcp_servers.vepo]") {
        let mut updated = existing_cfg;
        if !updated.is_empty() && !updated.ends_with('\n') {
            updated.push('\n');
        }
        updated.push_str(&format!(
            "\n[mcp_servers.vepo]\ncommand = {vepo_bin:?}\nargs = [\"mcp\"]\n"
        ));
        fs::write(&cfg_path, updated)?;
        println!("Codex MCP: {} (installed)", cfg_path.display());
    } else {
        println!("Codex MCP: {} (already configured)", cfg_path.display());
    }

    // 2. Write `.codex/environments/environment.toml` for worktree hydration (unless --global)
    if !global {
        if let Some(parent) = env_path.parent() {
            fs::create_dir_all(parent)?;
        }
        let existing_env = fs::read_to_string(&env_path).unwrap_or_default();
        if !existing_env.contains("hydrate") {
            let snippet = format!("# vepo-codex-env\n[setup]\nscript = \"'{vepo_bin}' hydrate\"\n");
            let mut updated = existing_env;
            if !updated.is_empty() && !updated.ends_with('\n') {
                updated.push('\n');
            }
            updated.push_str(&snippet);
            fs::write(&env_path, updated)?;
            println!(
                "Codex App worktree setup: {} (installed)",
                env_path.display()
            );
        } else {
            println!(
                "Codex App worktree setup: {} (already configured)",
                env_path.display()
            );
        }
    }
    Ok(())
}

/// Configure T3 Code `t3.json` with a `runOnWorktreeCreate` hydration script.
pub fn setup_t3code(repo_root: &Path, uninstall: bool) -> Result<()> {
    let t3_path = repo_root.join("t3.json");
    let vepo_bin = resolve_vepo_bin();
    let mut root: Value = if t3_path.is_file() {
        let raw = fs::read_to_string(&t3_path)?;
        if raw.trim().is_empty() {
            json!({})
        } else {
            serde_json::from_str(&raw)?
        }
    } else if uninstall {
        println!("T3 Code: {} (not present)", t3_path.display());
        return Ok(());
    } else {
        json!({ "$schema": "https://t3.codes/schema/t3.json" })
    };

    let obj = root
        .as_object_mut()
        .context("t3.json must be a JSON object")?;
    let scripts = obj
        .entry("scripts")
        .or_insert_with(|| json!([]))
        .as_array_mut()
        .context("t3.json `scripts` must be an array")?;

    if uninstall {
        let before = scripts.len();
        scripts.retain(|s| s.get("id").and_then(|v| v.as_str()) != Some("vepo-hydrate"));
        if scripts.len() != before {
            fs::write(
                &t3_path,
                format!("{}\n", serde_json::to_string_pretty(&root)?),
            )?;
        }
        println!("T3 Code: removed vepo-hydrate from {}", t3_path.display());
        return Ok(());
    }

    let exists = scripts
        .iter()
        .any(|s| s.get("id").and_then(|v| v.as_str()) == Some("vepo-hydrate"));
    if !exists {
        scripts.push(json!({
            "id": "vepo-hydrate",
            "name": "Hydrate warm dependencies (vepo)",
            "command": format!("'{vepo_bin}' hydrate"),
            "runOnWorktreeCreate": true
        }));
        fs::write(
            &t3_path,
            format!("{}\n", serde_json::to_string_pretty(&root)?),
        )?;
        println!("T3 Code: {} (installed)", t3_path.display());
    } else {
        println!("T3 Code: {} (already configured)", t3_path.display());
    }
    Ok(())
}

/// Configure Cursor `.cursor/worktrees.json` (`setup-worktree-unix`) + MCP config.
pub fn setup_cursor(repo_root: &Path, global: bool, uninstall: bool) -> Result<()> {
    let vepo_bin = resolve_vepo_bin();
    let mcp_path = if global {
        home_dir()?.join(".cursor").join("mcp.json")
    } else {
        repo_root.join(".cursor").join("mcp.json")
    };
    let wt_path = repo_root.join(".cursor").join("worktrees.json");

    if uninstall {
        let _ = remove_json_object_key(&mcp_path, "mcpServers", "vepo")?;
        if !global && wt_path.is_file() {
            let raw = fs::read_to_string(&wt_path)?;
            if let Ok(mut val) = serde_json::from_str::<Value>(&raw) {
                if let Some(arr) = val
                    .get_mut("setup-worktree-unix")
                    .and_then(|v| v.as_array_mut())
                {
                    arr.retain(|item| !item.as_str().unwrap_or("").contains("hydrate"));
                    fs::write(
                        &wt_path,
                        format!("{}\n", serde_json::to_string_pretty(&val)?),
                    )?;
                }
            }
        }
        println!("Cursor: removed vepo MCP / worktree hydration");
        return Ok(());
    }

    let c1 = merge_json_object_key(
        &mcp_path,
        "mcpServers",
        "vepo",
        json!({ "command": vepo_bin, "args": ["mcp"] }),
    )?;
    println!(
        "Cursor MCP: {} ({})",
        mcp_path.display(),
        if c1 {
            "installed"
        } else {
            "already configured"
        }
    );

    if !global {
        let mut wt: Value = if wt_path.is_file() {
            serde_json::from_str(&fs::read_to_string(&wt_path)?).unwrap_or_else(|_| json!({}))
        } else {
            json!({})
        };
        let cmd_str = format!("'{vepo_bin}' hydrate --from \"$ROOT_WORKTREE_PATH\"");
        let arr = wt
            .as_object_mut()
            .context(".cursor/worktrees.json must be a JSON object")?
            .entry("setup-worktree-unix")
            .or_insert_with(|| json!([]))
            .as_array_mut()
            .context("setup-worktree-unix must be an array")?;
        let exists = arr
            .iter()
            .any(|v| v.as_str().map(|s| s.contains("hydrate")).unwrap_or(false));
        if !exists {
            arr.push(json!(cmd_str));
            if let Some(parent) = wt_path.parent() {
                fs::create_dir_all(parent)?;
            }
            fs::write(
                &wt_path,
                format!("{}\n", serde_json::to_string_pretty(&wt)?),
            )?;
            println!("Cursor worktrees: {} (installed)", wt_path.display());
        } else {
            println!(
                "Cursor worktrees: {} (already configured)",
                wt_path.display()
            );
        }
    }
    Ok(())
}

/// Configure Windsurf / Cascade `.windsurf/hooks.json` (`post_setup_worktree`) + global MCP config.
pub fn setup_windsurf(repo_root: &Path, global: bool, uninstall: bool) -> Result<()> {
    let vepo_bin = resolve_vepo_bin();
    let mcp_path = home_dir()?
        .join(".codeium")
        .join("windsurf")
        .join("mcp_config.json");
    let hooks_path = repo_root.join(".windsurf").join("hooks.json");
    let hook_cmd = format!("'{vepo_bin}' hydrate --from \"$ROOT_WORKSPACE_PATH\"");

    if uninstall {
        let _ = remove_json_object_key(&mcp_path, "mcpServers", "vepo")?;
        if !global {
            let _ = remove_json_hook(&hooks_path, "post_setup_worktree", &hook_cmd)?;
        }
        println!("Windsurf: removed vepo MCP / worktree hook");
        return Ok(());
    }

    let c1 = merge_json_object_key(
        &mcp_path,
        "mcpServers",
        "vepo",
        json!({ "command": vepo_bin, "args": ["mcp"] }),
    )?;
    println!(
        "Windsurf MCP: {} ({})",
        mcp_path.display(),
        if c1 {
            "installed"
        } else {
            "already configured"
        }
    );
    if !global {
        let c2 = merge_json_hook(&hooks_path, "post_setup_worktree", None, &hook_cmd)?;
        println!(
            "Windsurf hooks: {} ({})",
            hooks_path.display(),
            if c2 {
                "installed"
            } else {
                "already configured"
            }
        );
    }
    Ok(())
}

/// Configure Zed global `context_servers` (bypasses worktree Restricted Mode) + `.zed/tasks.json` `create_worktree`.
pub fn setup_zed(repo_root: &Path, global: bool, uninstall: bool) -> Result<()> {
    let vepo_bin = resolve_vepo_bin();
    let settings_path = home_dir()?
        .join(".config")
        .join("zed")
        .join("settings.json");
    let tasks_path = repo_root.join(".zed").join("tasks.json");

    if uninstall {
        let _ = remove_json_object_key(&settings_path, "context_servers", "vepo")?;
        if !global && tasks_path.is_file() {
            if let Ok(mut arr) =
                serde_json::from_str::<Vec<Value>>(&fs::read_to_string(&tasks_path)?)
            {
                let before = arr.len();
                arr.retain(|t| t.get("label").and_then(|l| l.as_str()) != Some("vepo hydrate"));
                if arr.len() != before {
                    fs::write(
                        &tasks_path,
                        format!("{}\n", serde_json::to_string_pretty(&arr)?),
                    )?;
                }
            }
        }
        println!("Zed: removed vepo context_server / create_worktree task");
        return Ok(());
    }

    let c1 = merge_json_object_key(
        &settings_path,
        "context_servers",
        "vepo",
        json!({ "command": vepo_bin, "args": ["mcp"] }),
    )?;
    println!(
        "Zed context_servers: {} ({})",
        settings_path.display(),
        if c1 {
            "installed"
        } else {
            "already configured"
        }
    );

    if !global {
        let mut tasks: Vec<Value> = if tasks_path.is_file() {
            serde_json::from_str(&fs::read_to_string(&tasks_path)?).unwrap_or_default()
        } else {
            Vec::new()
        };
        let exists = tasks
            .iter()
            .any(|t| t.get("label").and_then(|l| l.as_str()) == Some("vepo hydrate"));
        if !exists {
            tasks.push(json!({
                "label": "vepo hydrate",
                "command": vepo_bin,
                "args": ["hydrate", "--from", "$ZED_MAIN_GIT_WORKTREE"],
                "hooks": ["create_worktree"]
            }));
            if let Some(parent) = tasks_path.parent() {
                fs::create_dir_all(parent)?;
            }
            fs::write(
                &tasks_path,
                format!("{}\n", serde_json::to_string_pretty(&tasks)?),
            )?;
            println!(
                "Zed create_worktree task: {} (installed)",
                tasks_path.display()
            );
        } else {
            println!(
                "Zed create_worktree task: {} (already configured)",
                tasks_path.display()
            );
        }
    }
    Ok(())
}

/// Configure VS Code / Copilot (`.vscode/mcp.json` + Git `post-checkout` hook for new linked worktrees).
pub fn setup_vscode(repo_root: &Path, uninstall: bool) -> Result<()> {
    let vepo_bin = resolve_vepo_bin();
    let mcp_path = repo_root.join(".vscode").join("mcp.json");
    let hook_marker = "# vepo-worktree-hydrate";

    let post_checkout_path = Command::new("git")
        .arg("-C")
        .arg(repo_root)
        .args(["rev-parse", "--git-common-dir"])
        .output()
        .ok()
        .filter(|o| o.status.success())
        .map(|o| {
            let raw = String::from_utf8_lossy(&o.stdout).trim().to_string();
            let p = PathBuf::from(raw);
            if p.is_absolute() {
                p
            } else {
                repo_root.join(p)
            }
        })
        .map(|g| g.join("hooks").join("post-checkout"));

    if uninstall {
        let _ = remove_json_object_key(&mcp_path, "servers", "vepo")?;
        if let Some(ref hp) = post_checkout_path {
            if hp.is_file() {
                let raw = fs::read_to_string(hp)?;
                if raw.contains(hook_marker) {
                    let filtered: Vec<&str> = raw
                        .lines()
                        .filter(|l| {
                            !l.contains(hook_marker)
                                && !l.contains("vepo")
                                && !l.contains("hydrate")
                        })
                        .collect();
                    if filtered
                        .iter()
                        .all(|l| l.trim().is_empty() || l.starts_with("#!"))
                    {
                        let _ = fs::remove_file(hp);
                    } else {
                        fs::write(hp, format!("{}\n", filtered.join("\n")))?;
                    }
                }
            }
        }
        println!("VS Code: removed vepo MCP / post-checkout hydrate hook");
        return Ok(());
    }

    let c1 = merge_json_object_key(
        &mcp_path,
        "servers",
        "vepo",
        json!({ "type": "stdio", "command": vepo_bin, "args": ["mcp"] }),
    )?;
    println!(
        "VS Code MCP: {} ({})",
        mcp_path.display(),
        if c1 {
            "installed"
        } else {
            "already configured"
        }
    );

    if let Some(hp) = post_checkout_path {
        let existing = fs::read_to_string(&hp).unwrap_or_default();
        if !existing.contains(hook_marker) {
            if let Some(parent) = hp.parent() {
                fs::create_dir_all(parent)?;
            }
            let mut updated = if existing.is_empty() {
                "#!/usr/bin/env bash\n".to_string()
            } else {
                existing
            };
            if !updated.ends_with('\n') {
                updated.push('\n');
            }
            updated.push_str(&format!(
                "{hook_marker}\nif [ \"${{3:-0}}\" = \"1\" ] && [ \"$(git rev-parse --git-dir)\" != \"$(git rev-parse --git-common-dir)\" ]; then '{vepo_bin}' hydrate >/dev/null 2>&1 || true; fi\n"
            ));
            fs::write(&hp, updated)?;
            #[cfg(unix)]
            {
                use std::os::unix::fs::PermissionsExt;
                fs::set_permissions(&hp, fs::Permissions::from_mode(0o755))?;
            }
            println!(
                "Git post-checkout hydrate hook: {} (installed)",
                hp.display()
            );
        } else {
            println!(
                "Git post-checkout hydrate hook: {} (already configured)",
                hp.display()
            );
        }
    }
    Ok(())
}

/// Configure OpenCode `opencode.json` (or `~/.config/opencode/opencode.json` with `--global`).
pub fn setup_opencode(repo_root: &Path, global: bool, uninstall: bool) -> Result<()> {
    let vepo_bin = resolve_vepo_bin();
    let cfg_path = if global {
        home_dir()?
            .join(".config")
            .join("opencode")
            .join("opencode.json")
    } else {
        repo_root.join("opencode.json")
    };
    if uninstall {
        let _ = remove_json_object_key(&cfg_path, "mcp", "vepo")?;
        println!("OpenCode: removed vepo MCP from {}", cfg_path.display());
        return Ok(());
    }
    let c = merge_json_object_key(
        &cfg_path,
        "mcp",
        "vepo",
        json!({ "type": "local", "command": [vepo_bin, "mcp"] }),
    )?;
    println!(
        "OpenCode MCP: {} ({})",
        cfg_path.display(),
        if c { "installed" } else { "already configured" }
    );
    Ok(())
}

/// Configure Gemini CLI `.gemini/settings.json` (or `~/.gemini/settings.json` with `--global`).
pub fn setup_gemini(repo_root: &Path, global: bool, uninstall: bool) -> Result<()> {
    let vepo_bin = resolve_vepo_bin();
    let cfg_path = if global {
        home_dir()?.join(".gemini").join("settings.json")
    } else {
        repo_root.join(".gemini").join("settings.json")
    };
    if uninstall {
        let _ = remove_json_object_key(&cfg_path, "mcpServers", "vepo")?;
        println!("Gemini CLI: removed vepo MCP from {}", cfg_path.display());
        return Ok(());
    }
    let c = merge_json_object_key(
        &cfg_path,
        "mcpServers",
        "vepo",
        json!({ "command": vepo_bin, "args": ["mcp"] }),
    )?;
    println!(
        "Gemini CLI MCP: {} ({})",
        cfg_path.display(),
        if c { "installed" } else { "already configured" }
    );
    Ok(())
}

/// Install or uninstall the transparent multicall `rg` symlink (`~/.local/bin/rg -> vepo`).
/// Accelerates common agent `rg` queries inside active vepo slots via `VEPO_LEASE_SOCK` (~1-2ms)
/// and transparently falls back to real `rg` for anything unsupported (bypass: `VEPO_NO_RG_SHIM=1`).
pub fn setup_rg(shim_dir: Option<&Path>, uninstall: bool) -> Result<()> {
    let dir = match shim_dir {
        Some(d) => d.to_path_buf(),
        None => default_shim_dir()?,
    };
    let link_path = dir.join("rg");
    if uninstall {
        if let Ok(meta) = fs::symlink_metadata(&link_path) {
            if meta.file_type().is_symlink() {
                let target = fs::read_link(&link_path).unwrap_or_default();
                if target.to_string_lossy().contains("vepo") {
                    fs::remove_file(&link_path)?;
                    println!("Removed vepo rg shim: {}", link_path.display());
                    return Ok(());
                }
            }
            bail!(
                "refusing to remove {} (not a vepo rg symlink)",
                link_path.display()
            );
        }
        println!("No vepo rg shim found at {}", link_path.display());
        return Ok(());
    }

    fs::create_dir_all(&dir)?;
    let vepo_bin = std::env::current_exe()
        .ok()
        .and_then(|p| fs::canonicalize(p).ok())
        .unwrap_or_else(|| PathBuf::from(resolve_vepo_bin()));

    if let Ok(meta) = fs::symlink_metadata(&link_path) {
        if meta.file_type().is_symlink() {
            let target = fs::read_link(&link_path).unwrap_or_default();
            if target.to_string_lossy().contains("vepo") {
                let _ = fs::remove_file(&link_path);
            } else {
                bail!(
                    "refusing to overwrite existing symlink {} -> {}",
                    link_path.display(),
                    target.display()
                );
            }
        } else {
            bail!(
                "refusing to overwrite existing binary at {}",
                link_path.display()
            );
        }
    }

    #[cfg(unix)]
    std::os::unix::fs::symlink(&vepo_bin, &link_path).with_context(|| {
        format!(
            "failed to symlink {} -> {}",
            link_path.display(),
            vepo_bin.display()
        )
    })?;
    #[cfg(not(unix))]
    bail!("vepo setup rg requires Unix symlinks");

    println!(
        "rg shim:     {} -> {} (bypass with VEPO_NO_RG_SHIM=1)",
        link_path.display(),
        vepo_bin.display()
    );
    Ok(())
}
