set -eu
mkdir -p bin
if [ "$(uname)" = Darwin ]; then arch=aarch64-apple-darwin; node=darwin-arm64; else arch=x86_64-unknown-linux-musl; node=linux-x64; fi
curl -fsSL --retry 2 https://github.com/jj-vcs/jj/releases/download/v0.48.0/jj-v0.48.0-$arch.tar.gz > jj.tgz
tar xzf jj.tgz -C bin ./jj || tar xzf jj.tgz -C bin jj
curl -fsSL --retry 2 https://github.com/max-sixty/worktrunk/releases/download/v0.85.1/worktrunk-$arch.tar.xz > wt.txz
tar xJf wt.txz -C bin --strip-components 1 worktrunk-$arch/wt
bin/wt --version; bin/jj --version
curl -fsSL --retry 2 https://nodejs.org/dist/v22.18.0/node-v22.18.0-$node.tar.gz > node.tgz
tar xzf node.tgz -C bin --strip-components 2 node-v22.18.0-$node/bin/node
bin/node --version
