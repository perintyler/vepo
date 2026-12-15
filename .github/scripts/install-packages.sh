#!/usr/bin/env bash
# Install CI tool dependencies with retries: apt on Linux, Homebrew on macOS.
#
#   install-packages.sh <command>:<package> ...
#
# A package is skipped when its command is already on PATH. Each attempt that fails is
# retried with backoff. On Linux only the Ubuntu archive is refreshed (not every third-party
# source on the runner image), and from the third attempt on the runner's regional mirror is
# swapped for archive.ubuntu.com, so one mirror returning 403 or 5xx cannot fail the job.
#
# A final failure is reported as an infrastructure failure (error annotation + job summary),
# so it is never mistaken for a test failure.
set -uo pipefail

missing=()
for spec in "$@"; do
  cmd=${spec%%:*}
  pkg=${spec#*:}
  if command -v "$cmd" >/dev/null 2>&1; then
    echo "$cmd already installed: $(command -v "$cmd")"
  else
    case " ${missing[*]-} " in *" $pkg "*) ;; *) missing+=("$pkg") ;; esac
  fi
done
if [ ${#missing[@]} -eq 0 ]; then
  exit 0
fi
echo "Installing: ${missing[*]}"

infra_failure() {
  local msg="Could not install ${missing[*]} after $1 attempts. This is a CI infrastructure failure (package mirror or network), not a test failure; re-run the job."
  echo "::error title=Infrastructure failure (not a test failure)::$msg"
  if [ -n "${GITHUB_STEP_SUMMARY:-}" ]; then
    printf '### Infrastructure failure (not a test failure)\n\n%s\n' "$msg" >>"$GITHUB_STEP_SUMMARY"
  fi
  exit 1
}

attempts=4
delays=(0 5 15 30)

if [ "$(uname -s)" = Darwin ]; then
  export HOMEBREW_NO_AUTO_UPDATE=1 HOMEBREW_NO_INSTALL_CLEANUP=1 HOMEBREW_NO_ENV_HINTS=1
  for i in $(seq 1 "$attempts"); do
    sleep "${delays[$((i - 1))]}"
    echo "::group::brew install (attempt $i/$attempts)"
    # The first attempt uses the runner's preinstalled formula index; later ones refresh it.
    [ "$i" -gt 1 ] && brew update
    brew install "${missing[@]}" && { echo "::endgroup::"; exit 0; }
    echo "::endgroup::"
    echo "::warning title=Package install retry::brew install ${missing[*]} failed (attempt $i/$attempts)"
  done
  infra_failure "$attempts"
fi

# Linux: refresh only the Ubuntu archive. A private copy of its source file lets a later
# attempt switch mirrors without touching the runner's own configuration.
work=$(mktemp -d)
apt_opts=(-o Acquire::Retries=3 -o Acquire::http::Timeout=30 -o APT::Get::List-Cleanup=0)
if [ -f /etc/apt/sources.list.d/ubuntu.sources ]; then
  mkdir -p "$work/parts"
  cp /etc/apt/sources.list.d/ubuntu.sources "$work/parts/ubuntu.sources"
  apt_opts+=(-o Dir::Etc::SourceList=/dev/null -o "Dir::Etc::SourceParts=$work/parts")
  src="$work/parts/ubuntu.sources"
elif [ -f /etc/apt/sources.list ] && grep -q '^deb ' /etc/apt/sources.list; then
  cp /etc/apt/sources.list "$work/sources.list"
  apt_opts+=(-o "Dir::Etc::SourceList=$work/sources.list" -o Dir::Etc::SourceParts=/dev/null)
  src="$work/sources.list"
else
  src=""  # unknown layout: fall back to refreshing every configured source
fi

for i in $(seq 1 "$attempts"); do
  sleep "${delays[$((i - 1))]}"
  if [ "$i" -ge 3 ] && [ -n "$src" ]; then
    # Runner images point at a regional mirror directly or through a mirror list file.
    sed -i -E -e 's#https?://[a-z0-9.-]+\.archive\.ubuntu\.com/ubuntu/?#http://archive.ubuntu.com/ubuntu/#g' \
      -e 's#mirror\+file:[^ ]+#http://archive.ubuntu.com/ubuntu/#g' "$src"
    echo "Switched to archive.ubuntu.com for attempt $i"
  fi
  echo "::group::apt-get update + install (attempt $i/$attempts)"
  if sudo apt-get "${apt_opts[@]}" update &&
    sudo DEBIAN_FRONTEND=noninteractive apt-get "${apt_opts[@]}" install -y --no-install-recommends "${missing[@]}"; then
    echo "::endgroup::"
    exit 0
  fi
  echo "::endgroup::"
  echo "::warning title=Package install retry::apt-get install ${missing[*]} failed (attempt $i/$attempts)"
done
infra_failure "$attempts"
