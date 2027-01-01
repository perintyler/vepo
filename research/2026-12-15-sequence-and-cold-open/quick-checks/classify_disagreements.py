#!/usr/bin/env python3
"""Classify the two real vepo-grep/rg disagreements found by search_check.py. Run inside a search_check work dir."""
import os, re, subprocess, sys
work, vepo = sys.argv[1], sys.argv[2]
LINE = re.compile(r"^(?:\[Δ\]|   ) (.+?):(\d+): ?(.*)$")
for name in ("synthetic", "ripgrep"):
    repo = f"{work}/{'synthetic' if name == 'synthetic' else 'ripgrep-src'}"
    base = f"{work}/vepo-{name}"
    env = dict(os.environ, HOME=f"{work}/home", GIT_CONFIG_GLOBAL=f"{work}/gitconfig", VEPO_NO_SHIM="1",
               VEPO_SKELETON_DIR=base + "/skeletons", VEPO_CACHE_DIR=base + "/cache", VEPO_INDEX_DIR=base + "/index",
               VEPO_DEP_CACHE_DIR=base + "/deps")
    files = [f for f in subprocess.run(["git", "ls-files", "-z"], cwd=repo, capture_output=True).stdout.decode().split("\0")
             if f and os.path.exists(f"{repo}/{f}")]
    def v(pattern):
        out = subprocess.run([vepo, "grep", "chk", pattern, "--max", "10000000"], cwd=repo, env=env, capture_output=True).stdout
        return {(m.group(1), int(m.group(2))) for m in map(LINE.match, out.decode(errors="replace").split("\n")) if m}
    def rg(pattern):
        out = subprocess.run(["rg", "--no-config", "--no-messages", "-n", "--no-heading", "--with-filename", "-e", pattern, "--", *files],
                             cwd=repo, capture_output=True).stdout
        return {(m.group(1), int(m.group(2))) for m in (re.match(r"^(.+?):(\d+):", x.decode(errors="replace")) for x in out.split(b"\n")) if m}
    def data(f): return open(f"{repo}/{f}", "rb").read()
    extra = v("^$") - rg("^$")
    phantom = [(f, n) for f, n in extra if b"\0" not in data(f) and data(f).endswith(b"\n") and n == data(f).count(b"\n") + 1]
    nul = [(f, n) for f, n in extra if b"\0" in data(f)]
    print(f"{name} '^$': vepo-only lines {len(extra)}; phantom line after final newline {len(phantom)}; in files with NUL {len(nul)}; "
          f"other {sorted(set(extra) - set(phantom) - set(nul))[:10]}; rg-only {sorted(rg('^$') - v('^$'))[:5]}")
    extra = v("[^a-z ]at") - rg("[^a-z ]at")
    text = sorted((f, n) for f, n in extra if b"\0" not in data(f))
    cross = [(f, n) for f, n in text if data(f).split(b"\n")[n].startswith(b"at")]
    print(f"{name} '[^a-z ]at': vepo-only lines {len(extra)}; in text files {text}; of those, next line starts with 'at' {len(cross)}; "
          f"in files with NUL {len(extra) - len(text)}")
