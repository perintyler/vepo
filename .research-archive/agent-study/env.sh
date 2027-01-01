export LAB="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export PATH="$LAB/bin:$PATH"
export VEPO_TRACE_LOG="$LAB/telemetry/vepo.jsonl"
export LAB_BASE=d6036f206787580a4b0f6d8548b43e1579589ecf
export LAB_DELTA=search-lab-1218
umask 077
