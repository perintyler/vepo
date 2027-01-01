#!/usr/bin/env python3
"""Measurement 1: `vepo slot create` on the kernel, cold (fresh state dirs) and warm (create, remove, create),
old vs new binary interleaved. Port of post-fix-verification i1_bench.sh to macOS.
Usage: m1_lease.py <old-bin> <new-bin> <ncold> <nwarm> [root]"""
import os, sys, subprocess, time, shutil, glob

OLD, NEW = sys.argv[1], sys.argv[2]
NC, NW = int(sys.argv[3]), int(sys.argv[4])
ROOT = sys.argv[5] if len(sys.argv) > 5 else os.path.expanduser("~/work/m.noindex/p1")
SRC = os.path.expanduser("~/work/m.noindex/linux")
BIN = {"old": OLD, "new": NEW}


def sh(cmd, **kw):
    return subprocess.run(cmd, shell=True, text=True, capture_output=True, **kw)


def env_for(tag):
    h = f"{ROOT}/{tag}/state"
    e = dict(os.environ)
    e.update(VEPO_NO_SHIM="1", VEPO_LAZY_SLOT="0", VEPO_SLOT_TRACE="1",
             VEPO_SKELETON_DIR=f"{h}/sk", VEPO_CACHE_DIR=f"{h}/cache",
             VEPO_INDEX_DIR=f"{h}/index", VEPO_DEP_CACHE_DIR=f"{h}/deps")
    return e


def repo(tag): return f"{ROOT}/{tag}/linux"
def out(tag): return f"{ROOT}/{tag}/out"


def log(tag, line):
    print(f"[{tag}] {line}", flush=True)
    with open(f"{out(tag)}/wall.txt", "a") as fh:
        fh.write(line + "\n")


def load():
    return sh("uptime").stdout.strip().split("load averages:")[-1].strip()


def lease_alive(name, tag=None):
    # match this repository's daemon only (both repos use the same Delta names)
    pat = f"-C {repo(tag)} lease start {name} " if tag else f"lease start {name} "
    r = sh(f"pgrep -f '{pat}'")
    return r.stdout.strip()


def wait_gone(name, tag):
    for _ in range(300):
        if not lease_alive(name, tag):
            return
        time.sleep(0.1)
    print(f"WARN lease {name} still alive", flush=True)


def clear_logs(tag):
    for f in glob.glob(f"{repo(tag)}/.vepo/leases/*.stderr.log"):
        os.remove(f)


def save_logs(tag, label):
    data = ""
    for f in sorted(glob.glob(f"{repo(tag)}/.vepo/leases/*.stderr.log")):
        data += open(f, errors="replace").read()
    open(f"{out(tag)}/{label}.lease.stderr", "w").write(data)


def create(tag, label, name):
    e = env_for(tag)
    ld = load()
    t0 = time.perf_counter()
    r = subprocess.run([BIN[tag], "slot", "create", name], cwd=repo(tag), env=e, text=True, capture_output=True)
    ms = (time.perf_counter() - t0) * 1000
    open(f"{out(tag)}/{label}.client.stderr", "w").write(r.stderr)
    path = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else ""
    log(tag, f"{label} wall_ms={ms:.2f} rc={r.returncode} path={path} load={ld}")
    return path


def remove(tag, name):
    t0 = time.perf_counter()
    r = subprocess.run([BIN[tag], "slot", "remove", name], cwd=repo(tag), env=env_for(tag), text=True, capture_output=True)
    ms = (time.perf_counter() - t0) * 1000
    with open(f"{out(tag)}/remove.txt", "a") as fh:
        fh.write(f"remove_{name} wall_ms={ms:.2f} rc={r.returncode} {r.stderr.strip()[-200:]}\n")
    wait_gone(name, tag)


def vepo(tag, *args):
    return subprocess.run([BIN[tag], *args], cwd=repo(tag), env=env_for(tag), text=True, capture_output=True)


def status_lines(path):
    r = sh(f"git -C '{path}' status --porcelain")
    return len(r.stdout.splitlines()), r.returncode


shutil.rmtree(ROOT, ignore_errors=True)
for tag in ("old", "new"):
    os.makedirs(out(tag))
    sh(f"cp -c -R -p '{SRC}' '{repo(tag)}'")
    sh(f"rm -rf '{repo(tag)}/.git/worktrees' '{repo(tag)}/.vepo'; git -C '{repo(tag)}' worktree prune")
time.sleep(3)
for tag in ("old", "new"):
    print(tag, "host status lines", status_lines(repo(tag)), vepo(tag, "--version").stdout.strip(), flush=True)
    r = vepo(tag, "init"); print(tag, "init rc", r.returncode, r.stderr.strip()[-300:], flush=True)

# --- cold: nothing under the state directories
for i in range(1, NC + 1):
    for tag in ("old", "new"):
        shutil.rmtree(f"{ROOT}/{tag}/state", ignore_errors=True)
        clear_logs(tag)
        vepo(tag, "new", f"c{i}")
        sh("sync"); time.sleep(2)
        p = create(tag, f"cold{i}", f"c{i}")
        if i == 1 and p:
            time.sleep(2)
            print(tag, "slot files", sh(f"find '{p}' -type f | wc -l").stdout.strip(),
                  "status lines", status_lines(p), "head", sh(f"git -C '{p}' rev-parse HEAD").stdout.strip(), flush=True)
            print(tag, "lease procs:", sh("pgrep -fl 'lease start'").stdout.strip(), flush=True)
        time.sleep(20)  # let background work (index prewarm) finish
        save_logs(tag, f"cold{i}")
        pid = lease_alive(f"c{i}", tag).split("\n")[0]
        if pid:
            rss = sh(f"ps -o rss= -p {pid}").stdout.strip()
            with open(f"{out(tag)}/rss.txt", "a") as fh:
                fh.write(f"cold{i} rss_kb={rss}\n")
        remove(tag, f"c{i}")
        vepo(tag, "drop", f"c{i}")

# --- warm: released Slot reopened by the same Delta
for tag in ("old", "new"):
    vepo(tag, "new", "w")
    create(tag, "warmprep", "w")
time.sleep(20)
for i in range(1, NW + 1):
    for tag in ("old", "new"):
        remove(tag, "w")
        clear_logs(tag)
        time.sleep(2)
        p = create(tag, f"warm{i}", "w")
        if i == 1 and p:
            time.sleep(2)
            print(tag, "warm slot status lines", status_lines(p), flush=True)
        time.sleep(12)
        save_logs(tag, f"warm{i}")
for tag in ("old", "new"):
    remove(tag, "w")
    print(tag, "state du", sh(f"du -sh '{ROOT}/{tag}/state'").stdout.strip(), flush=True)
print("DONE", flush=True)
