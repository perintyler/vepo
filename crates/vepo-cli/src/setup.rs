use anyhow::{bail, Context, Result};
use serde_json::{json, Value};
use std::fs;
use std::path::{Path, PathBuf};
use std::process::Command;
use vepo_project::slot_guidance::slot_guidance;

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
        let exe_str = exe.to_string_lossy();
        const STABLE_BIN_DIRS: &[&str] = &[
            "/.local/bin/",
            "/opt/homebrew/bin/",
            "/usr/local/bin/",
            "/.cargo/bin/",
        ];
        if STABLE_BIN_DIRS.iter().any(|dir| exe_str.contains(dir)) {
            return exe_str.into_owned();
        }
        let canon = fs::canonicalize(&exe).unwrap_or(exe);
        return canon.to_string_lossy().to_string();
    }
    "vepo".to_string()
}

/// Strip JSONC `//` line comments, `/* ... */` block comments (respecting string literals),
/// and trailing commas before `}` or `]`.
fn strip_jsonc(raw: &str) -> String {
    let bytes = raw.as_bytes();
    let len = bytes.len();
    let mut no_comments = Vec::with_capacity(len);
    let mut i = 0;
    let mut in_str = false;
    while i < len {
        let b = bytes[i];
        if in_str {
            no_comments.push(b);
            if b == b'\\' && i + 1 < len {
                i += 1;
                no_comments.push(bytes[i]);
            } else if b == b'"' {
                in_str = false;
            }
            i += 1;
            continue;
        }
        if b == b'"' {
            in_str = true;
            no_comments.push(b);
            i += 1;
        } else if b == b'/' && i + 1 < len && bytes[i + 1] == b'/' {
            i += 2;
            while i < len && bytes[i] != b'\n' {
                i += 1;
            }
        } else if b == b'/' && i + 1 < len && bytes[i + 1] == b'*' {
            i += 2;
            while i + 1 < len && !(bytes[i] == b'*' && bytes[i + 1] == b'/') {
                i += 1;
            }
            i = if i + 1 < len { i + 2 } else { len };
        } else {
            no_comments.push(b);
            i += 1;
        }
    }

    let len2 = no_comments.len();
    let mut out = Vec::with_capacity(len2);
    let mut j = 0;
    in_str = false;
    while j < len2 {
        let b = no_comments[j];
        if in_str {
            out.push(b);
            if b == b'\\' && j + 1 < len2 {
                j += 1;
                out.push(no_comments[j]);
            } else if b == b'"' {
                in_str = false;
            }
            j += 1;
            continue;
        }
        if b == b'"' {
            in_str = true;
            out.push(b);
            j += 1;
        } else if b == b',' {
            let mut k = j + 1;
            while k < len2 && matches!(no_comments[k], b' ' | b'\t' | b'\r' | b'\n') {
                k += 1;
            }
            if k < len2 && matches!(no_comments[k], b'}' | b']') {
                j += 1;
            } else {
                out.push(b);
                j += 1;
            }
        } else {
            out.push(b);
            j += 1;
        }
    }

    String::from_utf8(out).expect("strip_jsonc preserves valid UTF-8")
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
        let cleaned = strip_jsonc(&raw);
        if cleaned.trim().is_empty() {
            json!({})
        } else {
            serde_json::from_str(&cleaned).with_context(|| {
                format!(
                    "invalid JSON/JSONC in {} — fix syntax and retry",
                    json_path.display()
                )
            })?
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
    let raw = fs::read_to_string(json_path)
        .with_context(|| format!("failed to read {}", json_path.display()))?;
    let cleaned = strip_jsonc(&raw);
    if cleaned.trim().is_empty() {
        return Ok(false);
    }
    let mut root: Value = serde_json::from_str(&cleaned).with_context(|| {
        format!(
            "invalid JSON/JSONC in {} — fix syntax and retry",
            json_path.display()
        )
    })?;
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

/// Marker in the shim template replaced by the shared Slot guidance (see `slot_guidance`).
const SHIM_GUIDANCE_MARKER: &str = "@@VEPO_SLOT_GUIDANCE@@";

/// The shared guidance with the shim's shell variables spliced in. It is placed inside a
/// single-quoted shell string that becomes a TOML basic string, so the shell variables
/// `$SLOT_TOML`/`$TASK_TOML` (the Slot path and Delta with `\` and `"` escaped) are expanded by
/// closing and reopening the quotes.
pub(crate) fn shim_guidance() -> String {
    slot_guidance("'\"$SLOT_TOML\"'", "'\"$TASK_TOML\"'")
}

fn codex_shim_script() -> String {
    CODEX_SHIM_TEMPLATE.replace(SHIM_GUIDANCE_MARKER, &shim_guidance())
}

const CODEX_SHIM_TEMPLATE: &str = r#"#!/usr/bin/env bash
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
  if [ -t 2 ]; then
    printf '\033[2m[vepo] inactive in this repo (run '\''vepo init'\'' to isolate Codex sessions)\033[0m\n' >&2
  fi
  exec "$REAL_CODEX" "$@"
fi

for arg in "$@"; do
  case "$arg" in
    --) break ;;
    -h|--help|-V|--version|-C|--cd|--cd=*|-C=*)
      exec "$REAL_CODEX" "$@"
      ;;
  esac
done

# Find the command even when model/profile flags precede resume.
COMMAND=""
POSITION=0
IS_RESUME=0
RESUME_ARG=2
SKIP_NEXT=0
for arg in "$@"; do
  POSITION=$((POSITION + 1))
  if [ "$SKIP_NEXT" -eq 1 ]; then
    SKIP_NEXT=0
    continue
  fi
  case "$arg" in
    --) break ;;
    -c|--config|-m|--model|-p|--profile|-s|--sandbox|-a|--ask-for-approval|--enable|--disable|--add-dir|--local-provider|-i|--image|-o|--output-last-message|--output-schema|--thread-source|--remote|--remote-auth-token-env|--env)
      SKIP_NEXT=1 ;;
    -*) ;;
    *)
      if [ -z "$COMMAND" ]; then
        COMMAND="$arg"
        case "$COMMAND" in
          resume)
            IS_RESUME=1
            RESUME_ARG=$((POSITION + 1))
            break
            ;;
          exec|e) ;;
          *) break ;;
        esac
      else
        if [ "$arg" = resume ]; then
          IS_RESUME=1
          RESUME_ARG=$((POSITION + 1))
        fi
        break
      fi
      ;;
  esac
done
case "$COMMAND" in
  ""|exec|e|review|resume|*[[:space:]]*) ;;
  *) exec "$REAL_CODEX" "$@" ;;
esac

VEPO="${VEPO_BIN:-vepo}"
if ! command -v "$VEPO" >/dev/null 2>&1; then
  exec "$REAL_CODEX" "$@"
fi

if [ "$IS_RESUME" -eq 1 ]; then
  HAS_EXPLICIT_RESUME_ID=0
  SKIP_NEXT=0
  AFTER_DD=0
  for arg in "${@:$RESUME_ARG}"; do
    if [ "$SKIP_NEXT" -eq 1 ]; then
      SKIP_NEXT=0
      continue
    fi
    if [ "$AFTER_DD" -eq 1 ]; then
      HAS_EXPLICIT_RESUME_ID=1
      break
    fi
    case "$arg" in
      --)
        AFTER_DD=1
        ;;
      -c|--config|-m|--model|-p|--profile|-s|--sandbox|-a|--ask-for-approval|--enable|--disable|--add-dir|--local-provider|-i|--image|-o|--output-last-message|--output-schema)
        SKIP_NEXT=1
        ;;
      --last|-l)
        break
        ;;
      --all|-*)
        ;;
      *)
        HAS_EXPLICIT_RESUME_ID=1
        break
        ;;
    esac
  done
  if [ "$HAS_EXPLICIT_RESUME_ID" -eq 1 ] && [ -z "${VEPO_TASK:-}" ]; then
    echo "[vepo] Choose VEPO_TASK for this session or bypass with VEPO_NO_SHIM=1." >&2
    exit 2
  fi
  LAST_TASK=""
  if [ -f "$REPO_ROOT/.vepo/codex-last-task" ]; then
    LAST_TASK="$(cat "$REPO_ROOT/.vepo/codex-last-task" 2>/dev/null || true)"
  fi
  TASK="${VEPO_TASK:-$LAST_TASK}"
  if [ -z "$TASK" ]; then
    exec "$REAL_CODEX" "$@"
  fi
else
  TASK="${VEPO_TASK:-codex-$(date +%Y%m%d-%H%M%S)-$$}"
fi
# Explicit CLI overrides are evaluated after injected settings by Codex.
EXPECT_CONFIG=0
for arg in "$@"; do
  config=""
  if [ "$EXPECT_CONFIG" -eq 1 ]; then
    config="$arg"
    EXPECT_CONFIG=0
  else
    case "$arg" in
      --) break ;;
      -c|--config) EXPECT_CONFIG=1 ;;
      --config=*) config="${arg#--config=}" ;;
      -c?*) config="${arg#-c}"; config="${config#=}" ;;
    esac
  fi
  [ -n "$config" ] || continue
  key="$(printf '%s' "${config%%=*}" | tr -d '[:space:]"\047')"
  case "$key" in
    allow_login_shell|shell_environment_policy|shell_environment_policy.*|mcp_servers|mcp_servers.vepo|mcp_servers.vepo.command|mcp_servers.vepo.args|mcp_servers.vepo.url|mcp_servers.vepo.enabled)
      echo "[vepo] The wrapped launch pins $key. Use VEPO_BIN to select Vepo or VEPO_NO_SHIM=1 for a custom Codex configuration." >&2
      exit 2
      ;;
  esac
done

# Copy once before acquiring the Slot so a default upgrade cannot change this launch.
VEPO_SOURCE="$(command -v "$VEPO")"
PIN_DIR="$(mktemp -d "${TMPDIR:-/tmp}/vepo-codex-pin.XXXXXX")"
cleanup_pin() {
  rm -f "$PIN_DIR/vepo"
  rmdir "$PIN_DIR"
}
trap cleanup_pin EXIT
PIN_DIR="$(cd "$PIN_DIR" && pwd -P)"
VEPO="$PIN_DIR/vepo"
cp -c "$VEPO_SOURCE" "$VEPO" 2>/dev/null || cp "$VEPO_SOURCE" "$VEPO"
chmod 500 "$VEPO"
if [ "$IS_RESUME" -eq 1 ] && ! "$VEPO" -C "$REPO_ROOT" diff "$TASK" --ops-only >/dev/null 2>&1; then
  cleanup_pin
  trap - EXIT
  exec "$REAL_CODEX" "$@"
fi
export VEPO_BIN="$VEPO"
export PATH="$PIN_DIR:$PATH"
VEPO_TOML="$(printf '%s' "$VEPO" | sed -e 's/\\/\\\\/g' -e 's/"/\\"/g')"
PIN_ARGS=(-c "mcp_servers.vepo.command=\"$VEPO_TOML\"" -c 'mcp_servers.vepo.args=["mcp"]' -c 'allow_login_shell=false')
HEAD_FULL="$(git -C "$REPO_ROOT" rev-parse HEAD 2>/dev/null || true)"
HEAD_SHORT="$(git -C "$REPO_ROOT" rev-parse --short HEAD 2>/dev/null || true)"
if [ -n "${VEPO_BASE:-}" ]; then
  SLOT="$("$VEPO" slot create "$TASK" --base "$VEPO_BASE")"
  BASE_BRANCH="$VEPO_BASE"
  BASE_SHA="$(git -C "$REPO_ROOT" rev-parse --short "$VEPO_BASE" 2>/dev/null || true)"
else
  SLOT="$("$VEPO" slot create "$TASK")"
  BASE_BRANCH="$(git -C "$REPO_ROOT" symbolic-ref --short HEAD 2>/dev/null || echo 'detached')"
  BASE_SHA="$HEAD_SHORT"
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
        echo "[vepo] saved Codex session to delta '$TASK' (inspect: vepo diff $TASK · preview with another Delta: vepo compose $TASK OTHER --fail-on-conflict · land: vepo land $TASK)" >&2
        ;;
    esac
  else
    rm_rc=$?
    [ -n "$rm_out" ] && echo "$rm_out" >&2
    echo "[vepo] WARNING: failed to capture/remove slot for delta '$TASK'; workspace preserved at '$SLOT'" >&2
    echo "[vepo] inspect or resolve edits there, then run: vepo slot remove '$TASK'" >&2
  fi
  if [ -n "${VEPO_SHIM_LOG:-}" ]; then
    printf '%s repo=%s task=%s rc=%s rm_rc=%s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$REPO_ROOT" "$TASK" "$rc" "$rm_rc" >> "$VEPO_SHIM_LOG" 2>/dev/null || true
  fi
  cleanup_pin || true
  if [ "$rm_rc" -ne 0 ] && [ "$rc" -eq 0 ]; then
    exit 1
  fi
}
trap cleanup EXIT

SLOT_ENV_ERR_FILE="$(mktemp "${TMPDIR:-/tmp}/vepo-slot-env.XXXXXX" 2>/dev/null || true)"
SLOT_ENV_OUT=""
SLOT_ENV_RC=0
if [ -n "$SLOT_ENV_ERR_FILE" ]; then
  if SLOT_ENV_OUT="$("$VEPO" slot env "$TASK" 2>"$SLOT_ENV_ERR_FILE")"; then
    eval "$SLOT_ENV_OUT"
  else
    SLOT_ENV_RC=$?
    SLOT_ENV_ERR="$(cat "$SLOT_ENV_ERR_FILE" 2>/dev/null || true)"
    echo "[vepo] warning: slot env failed for '$TASK': ${SLOT_ENV_ERR:-exit $SLOT_ENV_RC}" >&2
  fi
  rm -f "$SLOT_ENV_ERR_FILE" 2>/dev/null || true
else
  if SLOT_ENV_OUT="$("$VEPO" slot env "$TASK" 2>&1)"; then
    eval "$SLOT_ENV_OUT"
  else
    SLOT_ENV_RC=$?
    echo "[vepo] warning: slot env failed for '$TASK': ${SLOT_ENV_OUT:-exit $SLOT_ENV_RC}" >&2
  fi
fi

SHORT_BASE=""
BASE_FULL=""
if [ -n "${VEPO_BASE_OID:-}" ]; then
  BASE_FULL="$(git -C "$REPO_ROOT" rev-parse "$VEPO_BASE_OID" 2>/dev/null || printf '%s' "$VEPO_BASE_OID")"
  SHORT_BASE="$(git -C "$REPO_ROOT" rev-parse --short "$VEPO_BASE_OID" 2>/dev/null || printf '%s' "${VEPO_BASE_OID:0:7}")"
elif [ -n "$BASE_SHA" ]; then
  SHORT_BASE="$BASE_SHA"
fi

if [ -n "${VEPO_BASE_OID:-}" ] && [ -n "$HEAD_FULL" ] && [ "$BASE_FULL" != "$HEAD_FULL" ]; then
  BASE_DESC="Saved base $SHORT_BASE · current HEAD ${HEAD_SHORT:-unknown}"
elif [ -n "$SHORT_BASE" ]; then
  BASE_DESC="$BASE_BRANCH@$SHORT_BASE"
else
  BASE_DESC="Base unknown"
fi

if [ "$IS_RESUME" -eq 1 ]; then
  echo "[vepo] Resuming task $TASK in $SLOT. Set VEPO_TASK to select another Delta." >&2
fi
echo "[vepo] workspace ready: delta='$TASK' base=$BASE_DESC slot=$SLOT" >&2
VEPO_PATH="$(command -v "$VEPO")"
VEPO_VERSION="$("$VEPO" --version 2>/dev/null || printf unknown)"
SLOT_BASE="$(git -C "$SLOT" rev-parse HEAD 2>/dev/null || printf unknown)"
printf '[vepo] cli=%s build=%s repo=%s base_oid=%s\n' "$VEPO_PATH" "$VEPO_VERSION" "$REPO_ROOT" "$SLOT_BASE" >&2
printf '[vepo] pin_source=%s mcp_command=%s\n' "$VEPO_SOURCE" "$VEPO" >&2
HOST_DIRTY="$(git -C "$REPO_ROOT" status --porcelain --untracked-files=no 2>/dev/null | wc -l | tr -d ' ')"
if [ "${HOST_DIRTY:-0}" -gt 0 ]; then
  echo "[vepo] note: host checkout has $HOST_DIRTY uncommitted tracked file(s); slot starts clean at $BASE_DESC" >&2
fi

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

# Tell Codex it is in a vepo Slot (and nudge it toward vepo MCP tools) unless the caller already passed developer_instructions.
HAS_DEV_INSTR=0
for arg in "$@"; do
  case "$arg" in
    *developer_instructions*)
      HAS_DEV_INSTR=1
      ;;
  esac
done
SLOT_TOML="$(printf '%s' "$SLOT" | sed -e 's/\\/\\\\/g' -e 's/"/\\"/g')"
TASK_TOML="$(printf '%s' "$TASK" | sed -e 's/\\/\\\\/g' -e 's/"/\\"/g')"
DEV_INSTR='developer_instructions="@@VEPO_SLOT_GUIDANCE@@"'

if [ "$HAS_DEV_INSTR" -eq 0 ] && [ "${VEPO_CODEX_NO_MCP_HINT:-0}" != "1" ]; then
  "$REAL_CODEX" -C "$SLOT" "${PIN_ARGS[@]}" -c "$DEV_INSTR" "$@"
else
  "$REAL_CODEX" -C "$SLOT" "${PIN_ARGS[@]}" "$@"
fi
"#;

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
const CODEX_MCP_HEADER: &str = "[mcp_servers.vepo]";

/// Whether this line of a Codex `config.toml` opens the `[mcp_servers.vepo]` table.
fn is_codex_mcp_header(line: &str) -> bool {
    line.trim()
        .strip_prefix(CODEX_MCP_HEADER)
        .is_some_and(|rest| rest.trim_start().is_empty() || rest.trim_start().starts_with('#'))
}

fn codex_mcp_table_present(config: &str) -> bool {
    config.lines().any(is_codex_mcp_header)
}

/// Append `block` (lines without a final newline) to a Codex `config.toml`.
///
/// The existing bytes are kept exactly and the block is separated from them by one blank line.
/// The result ends in a newline exactly when `existing` did (or was empty), so
/// [`remove_codex_mcp_table`] can tell what was inserted and restore `existing` byte for byte.
fn append_codex_mcp_table(existing: &str, block: &str) -> String {
    let mut out = String::with_capacity(existing.len() + block.len() + 2);
    out.push_str(existing);
    if existing.is_empty() {
        out.push_str(block);
        out.push('\n');
    } else if existing.ends_with('\n') {
        out.push('\n');
        out.push_str(block);
        out.push('\n');
    } else {
        out.push_str("\n\n");
        out.push_str(block);
    }
    out
}

/// Remove the `[mcp_servers.vepo]` table that `vepo setup codex --global` or
/// `vepo setup codex-app` added to a Codex `config.toml`. Returns `None` when there is nothing
/// to remove.
///
/// A block between the `# BEGIN vepo-mcp` and `# END vepo-mcp` marker lines is removed whole.
/// With `unmarked`, a table without markers is removed too: its header, its keys and its
/// `[mcp_servers.vepo.*]` sub-tables, up to the next table. Comments and blank lines directly
/// above the next table stay, since they describe that table. Whole lines are removed, together
/// with the blank line that separated the table from the text above it, so every other byte of
/// the file is kept.
fn remove_codex_mcp_table(existing: &str, unmarked: bool) -> Option<String> {
    let mut lines: Vec<(usize, &str)> = Vec::new();
    let mut offset = 0;
    for line in existing.split_inclusive('\n') {
        lines.push((offset, line));
        offset += line.len();
    }
    let is_header = |i: usize| is_codex_mcp_header(lines[i].1);
    // Last line of the table whose header is line `header`.
    let table_end = |header: usize| {
        let mut last = header;
        for (k, (_, line)) in lines.iter().enumerate().skip(header + 1) {
            let t = line.trim();
            let own_subtable =
                t.starts_with("[mcp_servers.vepo.") || t.starts_with("[[mcp_servers.vepo.");
            if t.starts_with('[') && !own_subtable {
                break;
            }
            if !t.is_empty() && !t.starts_with('#') {
                last = k;
            }
        }
        last
    };

    let begin = lines.iter().position(|(_, l)| l.trim() == CODEX_MCP_BEGIN);
    let (first, last) = if let Some(begin) = begin {
        let end = (begin + 1..lines.len()).find(|&k| lines[k].1.trim() == CODEX_MCP_END);
        match end {
            Some(end) => (begin, end),
            // A begin marker whose end marker is gone: remove the marker, and the table when it
            // still follows directly.
            None if begin + 1 < lines.len() && is_header(begin + 1) => {
                (begin, table_end(begin + 1))
            }
            None => (begin, begin),
        }
    } else if unmarked {
        let header = (0..lines.len()).find(|&i| is_header(i))?;
        (header, table_end(header))
    } else {
        return None;
    };

    let mut start = lines[first].0;
    let end = lines[last].0 + lines[last].1.len();
    let before = &existing[..start];
    if existing[..end].ends_with('\n') {
        // Also drop the blank line that separated the table from the text above.
        if before.ends_with("\n\n") || before == "\n" {
            start -= 1;
        }
    } else if before.ends_with("\n\n") {
        // The table is the unterminated last line of the file: the file had no final newline
        // before the table was appended.
        start -= 2;
    }
    Some(format!("{}{}", &existing[..start], &existing[end..]))
}

fn merge_codex_mcp_server(config_path: &Path) -> Result<bool> {
    let existing = if config_path.is_file() {
        fs::read_to_string(config_path)?
    } else {
        String::new()
    };
    if codex_mcp_table_present(&existing) {
        return Ok(false);
    }
    if let Some(parent) = config_path.parent() {
        fs::create_dir_all(parent)?;
    }
    let block = format!(
        "{CODEX_MCP_BEGIN}\n{CODEX_MCP_HEADER}\ncommand = \"vepo\"\nargs = [\"mcp\"]\n{CODEX_MCP_END}"
    );
    fs::write(config_path, append_codex_mcp_table(&existing, &block))?;
    Ok(true)
}

/// Remove the vepo MCP table from a Codex `config.toml`; see [`remove_codex_mcp_table`].
fn remove_codex_mcp_server(config_path: &Path, unmarked: bool) -> Result<bool> {
    if !config_path.is_file() {
        return Ok(false);
    }
    let existing = fs::read_to_string(config_path)?;
    let Some(updated) = remove_codex_mcp_table(&existing, unmarked) else {
        return Ok(false);
    };
    fs::write(config_path, updated)?;
    Ok(true)
}

/// The matcher `vepo setup codex` wrote for its `PostToolUse` hook before `Bash` was added.
const CODEX_STALE_HOOK_MATCHER: &str = "apply_patch|shell";
const CODEX_HOOK_MATCHER: &str = "apply_patch|shell|Bash";

/// Replace the matcher of a hook entry that an older `vepo setup` wrote.
///
/// Only an entry that is exactly what setup wrote is changed: the `stale` matcher and a single
/// command hook running `command`, with no other keys. An entry the user edited (another
/// matcher, more hooks, extra keys such as a timeout) is left alone.
fn upgrade_json_hook_matcher(
    json_path: &Path,
    event: &str,
    command: &str,
    stale: &str,
    current: &str,
) -> Result<bool> {
    if !json_path.is_file() {
        return Ok(false);
    }
    let raw = fs::read_to_string(json_path)
        .with_context(|| format!("failed to read {}", json_path.display()))?;
    if raw.trim().is_empty() {
        return Ok(false);
    }
    let mut root: Value = serde_json::from_str(&raw)
        .with_context(|| format!("invalid JSON in {}", json_path.display()))?;
    let written_by_setup = json!({
        "matcher": stale,
        "hooks": [{ "type": "command", "command": command }],
    });
    let mut upgraded = false;
    if let Some(entries) = root
        .get_mut("hooks")
        .and_then(|h| h.get_mut(event))
        .and_then(|e| e.as_array_mut())
    {
        for entry in entries.iter_mut().filter(|e| **e == written_by_setup) {
            entry["matcher"] = json!(current);
            upgraded = true;
        }
    }
    if upgraded {
        fs::write(
            json_path,
            format!("{}\n", serde_json::to_string_pretty(&root)?),
        )?;
    }
    Ok(upgraded)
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
            if remove_codex_mcp_server(cfg_path, false)? {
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

    let upgraded = upgrade_json_hook_matcher(
        &hooks_path,
        "PostToolUse",
        "vepo slot sync --from-hook",
        CODEX_STALE_HOOK_MATCHER,
        CODEX_HOOK_MATCHER,
    )?;
    let a1 = merge_json_hook(
        &hooks_path,
        "PostToolUse",
        Some(CODEX_HOOK_MATCHER),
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
        } else if upgraded {
            "updated: the PostToolUse hook now also matches Bash"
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
    let vepo_bin = resolve_vepo_bin();
    let settings_path = if global {
        home_dir()?.join(".claude").join("settings.json")
    } else {
        repo_root.join(".claude").join("settings.json")
    };
    let mcp_path = if global {
        home_dir()?.join(".claude.json")
    } else {
        repo_root.join(".mcp.json")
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
        let r3 = remove_json_object_key(&mcp_path, "mcpServers", "vepo")?;
        println!(
            "Claude Code hooks: {} ({})",
            settings_path.display(),
            if r1 || r2 { "removed" } else { "not present" }
        );
        println!(
            "Claude Code MCP:   {} ({})",
            mcp_path.display(),
            if r3 { "removed" } else { "not present" }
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
    let a3 = merge_json_object_key(
        &mcp_path,
        "mcpServers",
        "vepo",
        json!({ "command": vepo_bin, "args": ["mcp"] }),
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
    println!(
        "Claude Code MCP:   {} ({})",
        mcp_path.display(),
        if a3 {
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
        remove_codex_mcp_server(&cfg_path, true)?;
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
    if !codex_mcp_table_present(&existing_cfg) {
        let block = format!("{CODEX_MCP_HEADER}\ncommand = {vepo_bin:?}\nargs = [\"mcp\"]");
        fs::write(&cfg_path, append_codex_mcp_table(&existing_cfg, &block))?;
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
        let has_setup_table = existing_env.lines().any(|l| {
            let t = l.trim();
            t == "[setup]"
                || t.strip_prefix("[setup]")
                    .is_some_and(|rest| rest.trim_start().starts_with('#'))
        });
        if existing_env.contains("hydrate") {
            println!(
                "Codex App worktree setup: {} (already configured)",
                env_path.display()
            );
        } else if has_setup_table {
            println!(
                "Codex App worktree setup: {} already defines [setup]; add `'{vepo_bin}' hydrate` to its script manually",
                env_path.display()
            );
        } else {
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

fn is_vepo_cursor_hydrate_cmd(cmd: &str, expected_cmd: &str) -> bool {
    let trimmed = cmd.trim();
    trimmed == expected_cmd
        || trimmed == "vepo hydrate"
        || trimmed == "vepo hydrate --from \"$ROOT_WORKTREE_PATH\""
        || trimmed == "'vepo' hydrate --from \"$ROOT_WORKTREE_PATH\""
}

fn parse_cursor_worktrees_json(wt_path: &Path) -> Result<Value> {
    let raw = fs::read_to_string(wt_path)
        .context("Cannot read worktree settings. Fix JSON and retry.")?;
    serde_json::from_str::<Value>(&raw)
        .context("Cannot read worktree settings. Fix JSON and retry.")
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
    let expected_cmd = format!("'{vepo_bin}' hydrate --from \"$ROOT_WORKTREE_PATH\"");

    if uninstall {
        // Strictly parse both files before writing either.
        let mut mcp_root: Option<Value> = if mcp_path.is_file() {
            let raw = fs::read_to_string(&mcp_path)
                .with_context(|| format!("failed to read {}", mcp_path.display()))?;
            let val: Value = serde_json::from_str(&raw)
                .with_context(|| format!("invalid JSON in {}", mcp_path.display()))?;
            Some(val)
        } else {
            None
        };
        let mut wt_root: Option<Value> = if !global && wt_path.is_file() {
            Some(parse_cursor_worktrees_json(&wt_path)?)
        } else {
            None
        };

        if let Some(ref mut root) = mcp_root {
            let removed = root
                .get_mut("mcpServers")
                .and_then(|s| s.as_object_mut())
                .and_then(|m| m.remove("vepo"))
                .is_some();
            if removed {
                fs::write(
                    &mcp_path,
                    format!("{}\n", serde_json::to_string_pretty(root)?),
                )?;
            }
        }
        if let Some(ref mut val) = wt_root {
            if let Some(arr) = val
                .get_mut("setup-worktree-unix")
                .and_then(|v| v.as_array_mut())
            {
                let before_len = arr.len();
                arr.retain(|item| {
                    item.as_str()
                        .map(|s| !is_vepo_cursor_hydrate_cmd(s, &expected_cmd))
                        .unwrap_or(true)
                });
                if arr.len() != before_len {
                    fs::write(
                        &wt_path,
                        format!("{}\n", serde_json::to_string_pretty(val)?),
                    )?;
                }
            }
        }
        println!("Cursor: removed vepo MCP / worktree hydration");
        return Ok(());
    }

    // Strictly parse and validate BOTH `.cursor/mcp.json` and `.cursor/worktrees.json`
    // BEFORE writing either file.
    let mcp_entry = json!({ "command": vepo_bin, "args": ["mcp"] });
    let mut mcp_root: Value = if mcp_path.is_file() {
        let raw = fs::read_to_string(&mcp_path)
            .with_context(|| format!("failed to read {}", mcp_path.display()))?;
        if raw.trim().is_empty() {
            json!({})
        } else {
            serde_json::from_str(&raw)
                .with_context(|| format!("invalid JSON in {}", mcp_path.display()))?
        }
    } else {
        json!({})
    };
    let mcp_changed = {
        let obj = mcp_root
            .as_object_mut()
            .with_context(|| format!("{} must contain a JSON object", mcp_path.display()))?;
        let section = obj
            .entry("mcpServers")
            .or_insert_with(|| json!({}))
            .as_object_mut()
            .context("`mcpServers` must be a JSON object")?;
        let changed = section.get("vepo") != Some(&mcp_entry);
        if changed {
            section.insert("vepo".to_string(), mcp_entry);
        }
        changed
    };

    let wt_update: Option<(Value, bool)> = if !global {
        let mut wt: Value = if wt_path.is_file() {
            parse_cursor_worktrees_json(&wt_path)?
        } else {
            json!({})
        };
        let arr = wt
            .as_object_mut()
            .context("Cannot read worktree settings. Fix JSON and retry.")?
            .entry("setup-worktree-unix")
            .or_insert_with(|| json!([]))
            .as_array_mut()
            .context("Cannot read worktree settings. Fix JSON and retry.")?;
        let exists = arr.iter().any(|v| {
            v.as_str()
                .map(|s| is_vepo_cursor_hydrate_cmd(s, &expected_cmd))
                .unwrap_or(false)
        });
        if !exists {
            arr.push(json!(expected_cmd));
        }
        Some((wt, !exists))
    } else {
        None
    };

    // Both files validated cleanly — now perform writes.
    if mcp_changed {
        if let Some(parent) = mcp_path.parent() {
            fs::create_dir_all(parent)?;
        }
        fs::write(
            &mcp_path,
            format!("{}\n", serde_json::to_string_pretty(&mcp_root)?),
        )?;
    }
    println!(
        "Cursor MCP: {} ({})",
        mcp_path.display(),
        if mcp_changed {
            "installed"
        } else {
            "already configured"
        }
    );

    if let Some((wt, wt_changed)) = wt_update {
        if wt_changed {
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
    let settings_path = home_dir()?
        .join(".config")
        .join("zed")
        .join("settings.json");
    setup_zed_with_settings(repo_root, &settings_path, global, uninstall)
}

fn setup_zed_with_settings(
    repo_root: &Path,
    settings_path: &Path,
    global: bool,
    uninstall: bool,
) -> Result<()> {
    let vepo_bin = resolve_vepo_bin();
    let tasks_path = repo_root.join(".zed").join("tasks.json");

    if uninstall {
        let mut tasks_to_write: Option<Vec<Value>> = if !global && tasks_path.is_file() {
            let raw = fs::read_to_string(&tasks_path)
                .with_context(|| format!("failed to read {}", tasks_path.display()))?;
            let cleaned = strip_jsonc(&raw);
            if cleaned.trim().is_empty() {
                None
            } else {
                let mut arr: Vec<Value> = serde_json::from_str(&cleaned).with_context(|| {
                    format!(
                        "invalid JSON/JSONC in {} — fix syntax and retry",
                        tasks_path.display()
                    )
                })?;
                let before = arr.len();
                arr.retain(|t| t.get("label").and_then(|l| l.as_str()) != Some("vepo hydrate"));
                if arr.len() != before {
                    Some(arr)
                } else {
                    None
                }
            }
        } else {
            None
        };
        let _ = remove_json_object_key(settings_path, "context_servers", "vepo")?;
        if let Some(arr) = tasks_to_write.take() {
            fs::write(
                &tasks_path,
                format!("{}\n", serde_json::to_string_pretty(&arr)?),
            )?;
        }
        println!("Zed: removed vepo context_server / create_worktree task");
        return Ok(());
    }

    let tasks_update: Option<(Vec<Value>, bool)> = if !global {
        let mut tasks: Vec<Value> = if tasks_path.is_file() {
            let raw = fs::read_to_string(&tasks_path)
                .with_context(|| format!("failed to read {}", tasks_path.display()))?;
            let cleaned = strip_jsonc(&raw);
            if cleaned.trim().is_empty() {
                Vec::new()
            } else {
                serde_json::from_str(&cleaned).with_context(|| {
                    format!(
                        "invalid JSON/JSONC in {} — fix syntax and retry",
                        tasks_path.display()
                    )
                })?
            }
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
        }
        Some((tasks, !exists))
    } else {
        None
    };

    let c1 = merge_json_object_key(
        settings_path,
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

    if let Some((tasks, changed)) = tasks_update {
        if changed {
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

const VSCODE_HOOK_BEGIN: &str = "# BEGIN vepo-hydrate";
const VSCODE_HOOK_END: &str = "# END vepo-hydrate";

/// Configure VS Code / Copilot (`.vscode/mcp.json` + Git `post-checkout` hook for new linked worktrees).
pub fn setup_vscode(repo_root: &Path, uninstall: bool) -> Result<()> {
    let vepo_bin = resolve_vepo_bin();
    let mcp_path = repo_root.join(".vscode").join("mcp.json");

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
                let mut out_lines: Vec<&str> = Vec::new();
                let mut in_block = false;
                let mut changed = false;
                for line in raw.lines() {
                    let trimmed = line.trim();
                    if trimmed == VSCODE_HOOK_BEGIN {
                        in_block = true;
                        changed = true;
                        continue;
                    }
                    if in_block {
                        if trimmed == VSCODE_HOOK_END {
                            in_block = false;
                        }
                        continue;
                    }
                    out_lines.push(line);
                }
                if changed {
                    if out_lines
                        .iter()
                        .all(|l| l.trim().is_empty() || l.starts_with("#!"))
                    {
                        let _ = fs::remove_file(hp);
                    } else {
                        fs::write(hp, format!("{}\n", out_lines.join("\n")))?;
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
        if !existing.contains(VSCODE_HOOK_BEGIN) {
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
                "{VSCODE_HOOK_BEGIN}\nif [ \"${{3:-0}}\" = \"1\" ] && [ \"$(git rev-parse --git-dir)\" != \"$(git rev-parse --git-common-dir)\" ]; then '{vepo_bin}' hydrate >/dev/null 2>&1 || true; fi\n{VSCODE_HOOK_END}\n"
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

#[cfg(test)]
mod tests {
    use super::*;

    /// Evaluate the `DEV_INSTR=...` assignment found in `script` with SLOT/TASK/SLOT_DIR set.
    #[cfg(unix)]
    fn eval_dev_instr(script: &str) -> String {
        eval_dev_instr_with(script, "/slots/slot-7", "feat-x")
    }

    #[cfg(unix)]
    fn eval_dev_instr_with(script: &str, slot: &str, task: &str) -> String {
        let lines: Vec<&str> = script
            .lines()
            .map(str::trim_start)
            .filter(|l| {
                l.starts_with("DEV_INSTR=")
                    || l.starts_with("SLOT_TOML=")
                    || l.starts_with("TASK_TOML=")
            })
            .collect();
        assert!(
            lines.iter().any(|l| l.starts_with("DEV_INSTR=")),
            "DEV_INSTR assignment"
        );
        let out = Command::new("bash")
            .arg("-c")
            .arg(format!("{}\nprintf '%s' \"$DEV_INSTR\"", lines.join("\n")))
            .env("SLOT", slot)
            .env("SLOT_DIR", slot)
            .env("TASK", task)
            .output()
            .unwrap();
        assert!(
            out.status.success(),
            "{}",
            String::from_utf8_lossy(&out.stderr)
        );
        String::from_utf8(out.stdout).unwrap()
    }

    #[cfg(unix)]
    #[test]
    fn codex_shim_carries_slot_guidance_and_stays_valid_shell() {
        let script = codex_shim_script();
        assert!(!script.contains(SHIM_GUIDANCE_MARKER));
        let tmp = tempfile::tempdir().unwrap();
        let p = tmp.path().join("codex");
        fs::write(&p, &script).unwrap();
        let syn = Command::new("bash").arg("-n").arg(&p).status().unwrap();
        assert!(syn.success(), "codex shim failed bash -n");

        let got = eval_dev_instr(&script);
        let expect = format!(
            "developer_instructions=\"{}\"",
            slot_guidance("/slots/slot-7", "feat-x")
        );
        assert_eq!(got, expect);
        for needle in [
            "do not create git worktrees",
            "Do not run git commit or git push",
            "vepo export feat-x --push --pr",
            "vepo check",
            "vepo_grep",
        ] {
            assert!(
                got.to_lowercase().contains(&needle.to_lowercase()),
                "missing {needle:?} in {got}"
            );
        }
        // The skip conditions must survive.
        assert!(script.contains("VEPO_CODEX_NO_MCP_HINT"));
        assert!(script.contains("*developer_instructions*"));
    }

    #[cfg(unix)]
    #[test]
    fn shim_escapes_quotes_and_backslashes_in_slot_and_task() {
        let slot = r#"/s/we"ird\dir"#;
        let task = r#"t"1\x"#;
        for script in [
            codex_shim_script(),
            include_str!("../../../scripts/vepo-codex").to_string(),
        ] {
            let got = eval_dev_instr_with(&script, slot, task);
            let esc = |v: &str| v.replace('\\', "\\\\").replace('"', "\\\"");
            assert_eq!(
                got,
                format!(
                    "developer_instructions=\"{}\"",
                    slot_guidance(&esc(slot), &esc(task))
                )
            );
            // The value is a valid TOML basic string that round-trips to the raw text.
            let value = got.strip_prefix("developer_instructions=").unwrap();
            let doc: toml::Value = toml::from_str(&format!("v = {value}")).unwrap();
            assert_eq!(
                doc["v"].as_str().unwrap(),
                slot_guidance(slot, task),
                "TOML value must equal the guidance with the raw slot and task"
            );
        }
    }

    #[cfg(unix)]
    #[test]
    fn vepo_codex_script_uses_same_guidance() {
        let script = include_str!("../../../scripts/vepo-codex");
        let got = eval_dev_instr(script);
        assert_eq!(
            got,
            format!(
                "developer_instructions=\"{}\"",
                slot_guidance("/slots/slot-7", "feat-x")
            )
        );
        assert!(script.contains("VEPO_CODEX_NO_MCP_HINT"));
    }

    #[test]
    fn cursor_setup_rejects_malformed_worktrees_without_touching_files() {
        let tmp = tempfile::tempdir().unwrap();
        let cursor_dir = tmp.path().join(".cursor");
        fs::create_dir_all(&cursor_dir).unwrap();

        let mcp_path = cursor_dir.join("mcp.json");
        let wt_path = cursor_dir.join("worktrees.json");
        let orig_mcp = "{\n  \"mcpServers\": {\n    \"other\": {\"command\": \"echo\"}\n  }\n}\n";
        let malformed_wt = "{ \"setup-worktree-unix\": [\"npm run hydrate-cache\", ";
        fs::write(&mcp_path, orig_mcp).unwrap();
        fs::write(&wt_path, malformed_wt).unwrap();

        let err = setup_cursor(tmp.path(), false, false).unwrap_err();
        assert!(
            err.to_string()
                .contains("Cannot read worktree settings. Fix JSON and retry."),
            "unexpected error: {err:#}"
        );
        assert_eq!(fs::read_to_string(&mcp_path).unwrap(), orig_mcp);
        assert_eq!(fs::read_to_string(&wt_path).unwrap(), malformed_wt);

        // Uninstall also refuses to modify either file when worktrees.json is malformed.
        let err_un = setup_cursor(tmp.path(), false, true).unwrap_err();
        assert!(
            err_un
                .to_string()
                .contains("Cannot read worktree settings. Fix JSON and retry."),
            "unexpected uninstall error: {err_un:#}"
        );
        assert_eq!(fs::read_to_string(&mcp_path).unwrap(), orig_mcp);
        assert_eq!(fs::read_to_string(&wt_path).unwrap(), malformed_wt);
    }

    #[test]
    fn cursor_setup_preserves_custom_hydrate_command_across_installs_and_uninstall() {
        let tmp = tempfile::tempdir().unwrap();
        let cursor_dir = tmp.path().join(".cursor");
        fs::create_dir_all(&cursor_dir).unwrap();

        let wt_path = cursor_dir.join("worktrees.json");
        fs::write(
            &wt_path,
            "{\n  \"setup-worktree-unix\": [\n    \"npm run hydrate-cache\"\n  ]\n}\n",
        )
        .unwrap();

        // First install adds vepo hydrate alongside the custom command.
        setup_cursor(tmp.path(), false, false).unwrap();
        let after_first: Value =
            serde_json::from_str(&fs::read_to_string(&wt_path).unwrap()).unwrap();
        let arr1 = after_first["setup-worktree-unix"].as_array().unwrap();
        assert_eq!(arr1.len(), 2);
        assert_eq!(arr1[0].as_str(), Some("npm run hydrate-cache"));

        // Second install is idempotent and keeps both entries without duplicating.
        setup_cursor(tmp.path(), false, false).unwrap();
        let after_second: Value =
            serde_json::from_str(&fs::read_to_string(&wt_path).unwrap()).unwrap();
        let arr2 = after_second["setup-worktree-unix"].as_array().unwrap();
        assert_eq!(arr2.len(), 2);
        assert_eq!(arr2[0].as_str(), Some("npm run hydrate-cache"));

        // Uninstall removes only the vepo hydrate command; custom command survives.
        setup_cursor(tmp.path(), false, true).unwrap();
        let after_uninstall: Value =
            serde_json::from_str(&fs::read_to_string(&wt_path).unwrap()).unwrap();
        let arr3 = after_uninstall["setup-worktree-unix"].as_array().unwrap();
        assert_eq!(arr3, &vec![json!("npm run hydrate-cache")]);
    }

    #[cfg(unix)]
    #[test]
    fn codex_shim_resume_env_diagnostics_and_base_banner() {
        use std::os::unix::fs::PermissionsExt;

        let tmp = tempfile::tempdir().unwrap();
        let repo = tmp.path().join("repo");
        let bin_dir = tmp.path().join("bin");
        let slot_dir = tmp.path().join("slot");
        fs::create_dir_all(repo.join(".vepo")).unwrap();
        fs::create_dir_all(&bin_dir).unwrap();
        fs::create_dir_all(&slot_dir).unwrap();

        // Initialize a real git repo with 2 commits so HEAD and an older commit differ.
        let run_git = |args: &[&str]| {
            let st = Command::new("git")
                .args(args)
                .current_dir(&repo)
                .env("GIT_AUTHOR_NAME", "test")
                .env("GIT_AUTHOR_EMAIL", "test@example.com")
                .env("GIT_COMMITTER_NAME", "test")
                .env("GIT_COMMITTER_EMAIL", "test@example.com")
                .status()
                .unwrap();
            assert!(st.success(), "git {args:?} failed");
        };
        run_git(&["init", "-b", "main"]);
        fs::write(repo.join("a.txt"), "one\n").unwrap();
        run_git(&["add", "a.txt"]);
        run_git(&["commit", "-m", "c1"]);
        let base_oid = String::from_utf8(
            Command::new("git")
                .args(["rev-parse", "HEAD"])
                .current_dir(&repo)
                .output()
                .unwrap()
                .stdout,
        )
        .unwrap()
        .trim()
        .to_string();
        let short_base = String::from_utf8(
            Command::new("git")
                .args(["rev-parse", "--short", &base_oid])
                .current_dir(&repo)
                .output()
                .unwrap()
                .stdout,
        )
        .unwrap()
        .trim()
        .to_string();

        fs::write(repo.join("a.txt"), "two\n").unwrap();
        run_git(&["add", "a.txt"]);
        run_git(&["commit", "-m", "c2"]);
        let short_head = String::from_utf8(
            Command::new("git")
                .args(["rev-parse", "--short", "HEAD"])
                .current_dir(&repo)
                .output()
                .unwrap()
                .stdout,
        )
        .unwrap()
        .trim()
        .to_string();
        // Dirty host checkout to trigger host-dirty warning.
        fs::write(repo.join("a.txt"), "dirty\n").unwrap();

        let shim = bin_dir.join("codex");
        fs::write(&shim, codex_shim_script()).unwrap();
        fs::set_permissions(&shim, fs::Permissions::from_mode(0o755)).unwrap();

        // Syntax check with bash -n.
        let syn = Command::new("bash")
            .args(["-n"])
            .arg(&shim)
            .status()
            .unwrap();
        assert!(syn.success(), "codex shim failed bash -n");

        let real_codex = tmp.path().join("real-codex");
        fs::write(
            &real_codex,
            "#!/usr/bin/env bash\necho REAL_CODEX \"$@\"\necho ACTIVE_VEPO \"$(command -v vepo)\"\necho VEPO_BIN \"$VEPO_BIN\"\n",
        )
        .unwrap();
        fs::set_permissions(&real_codex, fs::Permissions::from_mode(0o755)).unwrap();

        let fake_vepo = tmp.path().join("fake-vepo");
        fs::write(
            &fake_vepo,
            format!(
                r#"#!/usr/bin/env bash
if [ "$1" = "-C" ]; then shift 2; fi
case "$1" in
  diff) exit 0 ;;
  slot)
    case "$2" in
      create) echo "{}" ;;
      env)
        if [ "${{FAKE_SLOT_ENV_FAIL:-0}}" = "1" ]; then
          echo "boom env error" >&2
          exit 1
        fi
        echo "export VEPO_BASE_OID={base_oid}"
        ;;
      remove) echo "dropped=true" ;;
    esac
    ;;
esac
"#,
                slot_dir.display()
            ),
        )
        .unwrap();
        fs::set_permissions(&fake_vepo, fs::Permissions::from_mode(0o755)).unwrap();

        // 1. Explicit resume session ID without VEPO_TASK exits 2 with guidance.
        let out1 = Command::new(&shim)
            .args(["resume", "sess-123"])
            .current_dir(&repo)
            .env("VEPO_REAL_CODEX", &real_codex)
            .env("VEPO_BIN", &fake_vepo)
            .env("VEPO_CODEX_AUTO_TRUST", "0")
            .env_remove("VEPO_TASK")
            .output()
            .unwrap();
        assert_eq!(out1.status.code(), Some(2));
        let err1 = String::from_utf8_lossy(&out1.stderr);
        assert!(
            err1.contains(
                "[vepo] Choose VEPO_TASK for this session or bypass with VEPO_NO_SHIM=1."
            ),
            "stderr was: {err1}"
        );

        let conflicting = Command::new(&shim)
            .args(["exec", "-c", "mcp_servers.'vepo'.command=evil", "hi"])
            .current_dir(&repo)
            .env("VEPO_REAL_CODEX", &real_codex)
            .env("VEPO_BIN", &fake_vepo)
            .env("VEPO_CODEX_AUTO_TRUST", "0")
            .output()
            .unwrap();
        assert_eq!(conflicting.status.code(), Some(2));
        assert!(String::from_utf8_lossy(&conflicting.stderr)
            .contains("The wrapped launch pins mcp_servers.vepo.command"));

        // 2. Resume with --last and codex-last-task prints resuming notice + saved base vs HEAD.
        fs::write(repo.join(".vepo/codex-last-task"), "my-delta\n").unwrap();
        let out2 = Command::new(&shim)
            .args(["resume", "--last"])
            .current_dir(&repo)
            .env("VEPO_REAL_CODEX", &real_codex)
            .env("VEPO_BIN", &fake_vepo)
            .env("VEPO_CODEX_AUTO_TRUST", "0")
            .env_remove("VEPO_TASK")
            .output()
            .unwrap();
        assert!(
            out2.status.success(),
            "stderr: {}",
            String::from_utf8_lossy(&out2.stderr)
        );
        let err2 = String::from_utf8_lossy(&out2.stderr);
        assert!(
            err2.contains(&format!(
                "[vepo] Resuming task my-delta in {}. Set VEPO_TASK to select another Delta.",
                slot_dir.display()
            )),
            "stderr was: {err2}"
        );
        let stdout = String::from_utf8_lossy(&out2.stdout);
        let pinned = stdout
            .lines()
            .find_map(|line| line.strip_prefix("ACTIVE_VEPO "))
            .expect("the Codex child can resolve the pinned CLI");
        assert_ne!(Path::new(pinned), fake_vepo);
        assert!(stdout.contains(&format!("VEPO_BIN {pinned}")), "{stdout}");
        assert!(
            stdout.contains(&format!("mcp_servers.vepo.command=\"{pinned}\"")),
            "{stdout}"
        );
        assert!(stdout.contains("allow_login_shell=false"), "{stdout}");
        assert!(
            stdout.contains(&format!("-C {} ", slot_dir.display())),
            "{stdout}"
        );
        assert!(
            !Path::new(pinned).exists(),
            "session copy should be removed"
        );
        let expected_base = format!("Saved base {short_base} · current HEAD {short_head}");
        assert!(
            err2.contains(&format!("base={expected_base}")),
            "ready banner missing saved base: {err2}"
        );
        assert!(
            err2.contains(&format!("slot starts clean at {expected_base}")),
            "host-dirty warning missing saved base: {err2}"
        );

        let headless = Command::new(&shim)
            .args([
                "-p",
                "vepo-headless",
                "exec",
                "resume",
                "-s",
                "workspace-write",
                "--last",
            ])
            .current_dir(&repo)
            .env("VEPO_REAL_CODEX", &real_codex)
            .env("VEPO_BIN", &fake_vepo)
            .env("VEPO_CODEX_AUTO_TRUST", "0")
            .env_remove("VEPO_TASK")
            .output()
            .unwrap();
        let headless_stderr = String::from_utf8_lossy(&headless.stderr);
        assert!(headless.status.success(), "{headless_stderr}");
        assert!(
            headless_stderr.contains("[vepo] Resuming task my-delta"),
            "{headless_stderr}"
        );

        for args in [
            &["-i", "screenshot.png", "implement this design"][..],
            &[
                "--image",
                "screenshot.png",
                "-i",
                "second.png",
                "implement this design",
            ],
            &["--image=screenshot.png", "implement this design"],
            &[
                "-m",
                "test-model",
                "-p",
                "test-profile",
                "exec",
                "--output-schema",
                "schema.json",
                "implement this design",
            ],
        ] {
            let out = Command::new(&shim)
                .args(args)
                .current_dir(&repo)
                .env("VEPO_REAL_CODEX", &real_codex)
                .env("VEPO_BIN", &fake_vepo)
                .env("VEPO_CODEX_AUTO_TRUST", "0")
                .env("VEPO_TASK", "argument-test")
                .output()
                .unwrap();
            let stderr = String::from_utf8_lossy(&out.stderr);
            let stdout = String::from_utf8_lossy(&out.stdout);
            assert!(out.status.success(), "{args:?}: {stderr}");
            assert!(
                stderr.contains("workspace ready: delta='argument-test'"),
                "{args:?}: {stderr}"
            );
            assert!(
                stdout.contains(&format!("-C {} ", slot_dir.display())),
                "{args:?}: {stdout}"
            );
            assert!(stdout.contains(&args.join(" ")), "{args:?}: {stdout}");
        }

        // 3. Failing `vepo slot env` emits a visible warning instead of swallowing stderr.
        let out3 = Command::new(&shim)
            .args(["exec", "hi"])
            .current_dir(&repo)
            .env("VEPO_REAL_CODEX", &real_codex)
            .env("VEPO_BIN", &fake_vepo)
            .env("VEPO_CODEX_AUTO_TRUST", "0")
            .env("VEPO_TASK", "diag-task")
            .env("FAKE_SLOT_ENV_FAIL", "1")
            .output()
            .unwrap();
        assert!(
            out3.status.success(),
            "stderr: {}",
            String::from_utf8_lossy(&out3.stderr)
        );
        let err3 = String::from_utf8_lossy(&out3.stderr);
        assert!(
            err3.contains("[vepo] warning: slot env failed for 'diag-task': boom env error"),
            "stderr was: {err3}"
        );
    }

    #[test]
    fn zed_setup_preserves_jsonc_tasks_and_rejects_invalid_json() {
        let tmp = tempfile::tempdir().unwrap();
        let repo = tmp.path().join("repo");
        let zed_dir = repo.join(".zed");
        fs::create_dir_all(&zed_dir).unwrap();
        let settings_path = tmp.path().join("zed-settings.json");

        // Write JSONC settings.json and .zed/tasks.json with line comments, block comments,
        // string-literal URLs/slashes, and trailing commas.
        fs::write(
            &settings_path,
            r#"{
  // User theme setting
  "theme": "One Dark",
  /* Docs URL with slashes inside string */
  "docs_url": "https://zed.dev/docs/*keep*/",
}
"#,
        )
        .unwrap();
        let tasks_path = zed_dir.join("tasks.json");
        fs::write(
            &tasks_path,
            r#"[
  // Custom project task
  {
    "label": "build",
    "command": "cargo",
    "args": ["build",], /* trailing comma */
  },
]
"#,
        )
        .unwrap();

        setup_zed_with_settings(&repo, &settings_path, false, false).unwrap();

        let tasks: Vec<Value> =
            serde_json::from_str(&fs::read_to_string(&tasks_path).unwrap()).unwrap();
        assert_eq!(tasks.len(), 2, "expected existing task + vepo hydrate");
        assert_eq!(tasks[0]["label"], "build");
        assert_eq!(tasks[1]["label"], "vepo hydrate");

        let settings: Value =
            serde_json::from_str(&fs::read_to_string(&settings_path).unwrap()).unwrap();
        assert_eq!(settings["theme"], "One Dark");
        assert_eq!(settings["docs_url"], "https://zed.dev/docs/*keep*/");
        assert!(settings["context_servers"]["vepo"].is_object());

        // Uninstall removes only vepo hydrate and preserves the custom task.
        setup_zed_with_settings(&repo, &settings_path, false, true).unwrap();
        let tasks_after: Vec<Value> =
            serde_json::from_str(&fs::read_to_string(&tasks_path).unwrap()).unwrap();
        assert_eq!(tasks_after.len(), 1);
        assert_eq!(tasks_after[0]["label"], "build");

        // Invalid/corrupted JSON must fail closed and never wipe tasks.json.
        let broken = "[\n  { \"label\": \"broken\", \n";
        fs::write(&tasks_path, broken).unwrap();
        let err = setup_zed_with_settings(&repo, &settings_path, false, false).unwrap_err();
        assert!(
            err.to_string().contains("invalid JSON/JSONC"),
            "unexpected error: {err:#}"
        );
        assert_eq!(fs::read_to_string(&tasks_path).unwrap(), broken);
    }

    #[test]
    fn vscode_uninstall_preserves_custom_hydrate_hook_lines() {
        let tmp = tempfile::tempdir().unwrap();
        let repo = tmp.path().join("repo");
        fs::create_dir_all(&repo).unwrap();

        let st = Command::new("git")
            .args(["init", "-b", "main"])
            .current_dir(&repo)
            .status()
            .unwrap();
        assert!(st.success(), "git init failed");

        let hook_path = repo.join(".git").join("hooks").join("post-checkout");
        fs::create_dir_all(hook_path.parent().unwrap()).unwrap();
        fs::write(
            &hook_path,
            "#!/usr/bin/env bash\necho \"custom hydrate hook\"\nnpm run hydrate-cache\n",
        )
        .unwrap();

        setup_vscode(&repo, false).unwrap();
        let installed = fs::read_to_string(&hook_path).unwrap();
        assert!(installed.contains(VSCODE_HOOK_BEGIN));
        assert!(installed.contains(VSCODE_HOOK_END));
        assert!(installed.contains("echo \"custom hydrate hook\""));
        assert!(installed.contains("npm run hydrate-cache"));

        setup_vscode(&repo, true).unwrap();
        let uninstalled = fs::read_to_string(&hook_path).unwrap();
        assert!(!uninstalled.contains(VSCODE_HOOK_BEGIN));
        assert!(!uninstalled.contains(VSCODE_HOOK_END));
        assert!(
            uninstalled.contains("echo \"custom hydrate hook\""),
            "custom hydrate line was lost: {uninstalled}"
        );
        assert!(
            uninstalled.contains("npm run hydrate-cache"),
            "custom hydrate-cache line was lost: {uninstalled}"
        );
    }
}
