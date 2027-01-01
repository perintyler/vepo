#!/usr/bin/env bash
set -euo pipefail

# usage: scripts/reproduce.sh [out.json]
# The summary goes to target/vepo-reproduce-results.json unless a path is given; target/ is
# gitignored, so a run leaves no untracked file in the checkout.
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT_PATH="${1:-${REPO_ROOT}/target/vepo-reproduce-results.json}"
VEPO_BIN="${REPO_ROOT}/target/release/vepo"

EXPECTED_SHORT="$(git -C "${REPO_ROOT}" rev-parse --short=7 HEAD 2>/dev/null || echo "")"
NEEDS_BUILD=0
if [[ ! -x "${VEPO_BIN}" ]]; then
  NEEDS_BUILD=1
elif [[ -n "${EXPECTED_SHORT}" ]]; then
  BIN_VER="$("${VEPO_BIN}" --version 2>/dev/null || true)"
  if [[ "${BIN_VER}" != *"${EXPECTED_SHORT}"* ]]; then
    NEEDS_BUILD=1
  fi
fi
if [[ "${NEEDS_BUILD}" -eq 1 ]]; then
  echo "Building release binary (${VEPO_BIN})..." >&2
  (cd "${REPO_ROOT}" && cargo build --release -p vepo-cli)
fi

TMP_DIR="$(mktemp -d "${TMPDIR:-/tmp}/vepo-reproduce.XXXXXX")"
trap 'rm -rf "${TMP_DIR}"' EXIT
export VEPO_DATA_DIR="${VEPO_DATA_DIR:-${TMP_DIR}/vepo-data}"

MERGE_OUT="${TMP_DIR}/merge_replay.json"
WORKLOAD_OUT="${TMP_DIR}/agent_workload.json"
PERF_DIR="${TMP_DIR}/perf"
PERF_LOG="${TMP_DIR}/perf_gate.log"
mkdir -p "${PERF_DIR}"

echo "[1/3] Running merge replay benchmark (--controlled --multi-lang)..." >&2
set +e
python3 "${REPO_ROOT}/scripts/merge_replay_bench.py" \
  --vepo "${VEPO_BIN}" \
  --controlled \
  --multi-lang \
  --json > "${MERGE_OUT}"
MERGE_RC=$?
set -e

echo "[2/3] Running multi-agent workload benchmark..." >&2
set +e
python3 "${REPO_ROOT}/scripts/agent_workload_bench.py" \
  --vepo "${VEPO_BIN}" \
  --json > "${WORKLOAD_OUT}"
WORKLOAD_RC=$?
set -e

echo "[3/3] Running performance gate (--scale-profile monorepo-real)..." >&2
set +e
python3 "${REPO_ROOT}/scripts/perf_gate.py" \
  --vepo "${VEPO_BIN}" \
  --scale-profile monorepo-real \
  --out-dir "${PERF_DIR}" > "${PERF_LOG}" 2>&1
PERF_RC=$?
set -e

GIT_SHA="$(git -C "${REPO_ROOT}" rev-parse HEAD 2>/dev/null || echo "unknown")"
GIT_SHORT="$(git -C "${REPO_ROOT}" rev-parse --short HEAD 2>/dev/null || echo "unknown")"
OS_NAME="$(uname -s)"
OS_RELEASE="$(uname -r)"
ARCH="$(uname -m)"

python3 - "${OUT_PATH}" "${GIT_SHA}" "${GIT_SHORT}" "${OS_NAME}" "${OS_RELEASE}" "${ARCH}" \
  "${VEPO_BIN}" "${MERGE_OUT}" "${MERGE_RC}" "${WORKLOAD_OUT}" "${WORKLOAD_RC}" \
  "${PERF_DIR}/latest.json" "${PERF_LOG}" "${PERF_RC}" <<'PY'
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

(
    out_path,
    git_sha,
    git_short,
    os_name,
    os_release,
    arch,
    vepo_bin,
    merge_out,
    merge_rc,
    workload_out,
    workload_rc,
    perf_json,
    perf_log,
    perf_rc,
) = sys.argv[1:]


def load_json_or_raw(path_str: str):
    p = Path(path_str)
    if not p.is_file():
        return None
    text = p.read_text(encoding="utf-8", errors="replace").strip()
    if not text:
        return None
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return {"raw_output": text}


summary = {
    "timestamp": datetime.now(timezone.utc).isoformat(),
    "os": os_name,
    "os_release": os_release,
    "arch": arch,
    "git_sha": git_sha,
    "git_short_sha": git_short,
    "vepo_bin": vepo_bin,
    "benchmarks": {
        "merge_replay": {
            "command": "python3 scripts/merge_replay_bench.py --controlled --multi-lang --json",
            "exit_code": int(merge_rc),
            "result": load_json_or_raw(merge_out),
        },
        "agent_workload": {
            "command": "python3 scripts/agent_workload_bench.py --json",
            "exit_code": int(workload_rc),
            "result": load_json_or_raw(workload_out),
        },
        "perf_gate": {
            "command": "python3 scripts/perf_gate.py --scale-profile monorepo-real",
            "exit_code": int(perf_rc),
            "result": load_json_or_raw(perf_json),
            "log_tail": "\n".join(
                Path(perf_log).read_text(encoding="utf-8", errors="replace").splitlines()[-40:]
            )
            if Path(perf_log).is_file()
            else "",
        },
    },
}

out = Path(out_path)
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
print(f"Wrote benchmark summary to {out}")
PY

if [[ "${MERGE_RC}" -ne 0 || "${WORKLOAD_RC}" -ne 0 || "${PERF_RC}" -ne 0 ]]; then
  echo "One or more benchmarks exited non-zero (merge=${MERGE_RC}, workload=${WORKLOAD_RC}, perf=${PERF_RC})." >&2
  exit 1
fi
