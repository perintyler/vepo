#!/usr/bin/env bash
# Linux x86-64 with glibc. Install only the two standalone binaries into a fresh directory.
set -euo pipefail
test "$(uname -sm)" = "Linux x86_64"
tools=${1:?pass an unused directory for the test binaries}
mkdir -m 700 "$tools"
cd "$tools"
curl -fsSL --retry 3 https://nodejs.org/dist/v26.15.0/node-v26.15.0-linux-x64.tar.gz -o node.tgz
curl -fsSL --retry 3 https://registry.npmjs.org/@pnpm/exe.linux-x64/-/exe.linux-x64-12.8.1.tgz -o pnpm.tgz
sha256sum -c - <<'HASHES'
a531f5c08156828506cb0db029ef0ed4c4411482a2961763bcb1408ff2dbc0c0  node.tgz
8178a5581db169d9913fd6f918933b141cd6a760aab75a3c1f25e36a3ff1b5d8  pnpm.tgz
HASHES
tar xzf node.tgz --strip-components=2 node-v26.15.0-linux-x64/bin/node
tar xzf pnpm.tgz --strip-components=1 package/pnpm
chmod 755 node pnpm
rm node.tgz pnpm.tgz
