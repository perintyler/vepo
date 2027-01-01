#!/usr/bin/env python3
"""Measurement 2, timing part: loopback NFS (nfsserve mirrorfs, log level WARN) serving a kernel checkout, vs native.
Native "cold" = first operation on a fresh APFS clonefile of the seed worktree (new vnodes; the page cache cannot be
purged without sudo). NFS "cold" = first operation after a fresh server process and a fresh mount of that same clone.
Usage: m2_timing.py <n>"""
import os, sys, subprocess, time, statistics, ctypes, shutil, json

N = int(sys.argv[1])
B = os.path.expanduser("~/work/m.noindex/nfs")
SRV = f"{B}/nfsserve/target/release/examples/mirrorfs"
MNT = f"{B}/mnt"
SEED = os.path.expanduser("~/work/m.noindex/p3/seed")
REPO = os.path.expanduser("~/work/m.noindex/linux")
SEEDIDX = f"{REPO}/.git/worktrees/seed/index"
RG = os.path.expanduser("~/.cargo/bin/rg")
OUTF = os.path.expanduser("~/work/probes/m2_timing.jsonl")
libc = ctypes.CDLL("/usr/lib/libSystem.dylib", use_errno=True)
MINIMAL = ["-c", "core.checkStat=minimal", "-c", "core.trustctime=false"]
OPTS = "nolocks,vers=3,tcp,rsize=131072,actimeo=120,port=11111,mountport=11111"


def run(argv, cwd, timeout=180):
    t = time.perf_counter()
    try:
        r = subprocess.run(argv, cwd=cwd, capture_output=True, text=True, timeout=timeout)
        rc, out, err = r.returncode, r.stdout, r.stderr
    except subprocess.TimeoutExpired:
        rc, out, err = "TIMEOUT", "", ""
    return round((time.perf_counter() - t) * 1000, 1), rc, out, err


OPS = {
    "rg": lambda d: run([RG, "-c", "EXPORT_SYMBOL", "lib"], d),
    "status_minimal": lambda d: run(["git", *MINIMAL, "status", "--porcelain"], d),
    "status_default": lambda d: run(["git", "status", "--porcelain"], d),
    "cc": lambda d: run(["cc", "-O2", "-o", "/tmp/m2_gen_crc64table", "lib/crc/gen_crc64table.c"], d),
}


def rec(**kw):
    kw["load"] = subprocess.run(["sysctl", "-n", "vm.loadavg"], capture_output=True, text=True).stdout.strip()
    print(json.dumps(kw), flush=True)
    with open(OUTF, "a") as fh:
        fh.write(json.dumps(kw) + "\n")


def make_tree(dst, adm):
    """Fresh clonefile of the seed with its own worktree admin dir and the seed index (claimed spare, as m3)."""
    shutil.rmtree(dst, ignore_errors=True); subprocess.run(["rm", "-rf", adm])
    assert libc.clonefile(SEED.encode(), dst.encode(), 0) == 0
    os.makedirs(adm)
    commit = subprocess.run(["git", "-C", REPO, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    for f, v in (("HEAD", commit), ("commondir", "../.."), ("gitdir", f"{dst}/.git"), ("locked", "probe")):
        open(f"{adm}/{f}", "w").write(v + "\n")
    subprocess.run(["cp", "-c", "-p", SEEDIDX, f"{adm}/index"])
    open(f"{dst}/.git", "w").write(f"gitdir: {adm}\n")
    time.sleep(2.2)


def mounted():
    return MNT in subprocess.run(["mount"], capture_output=True, text=True).stdout


def unmount():
    if mounted():
        r = run(["/sbin/umount", MNT], None, 20)
        if mounted():
            r2 = run(["/sbin/umount", "-f", MNT], None, 20)
            rec(event="umount_forced", first=r[:2], forced=r2[:2], still=mounted())


SP = None


def start_server(export):
    global SP
    stop_server()
    SP = subprocess.Popen([SRV, export], stdout=subprocess.DEVNULL, stderr=open(f"{B}/server_t.log", "w"))
    for _ in range(50):
        if subprocess.run(["nc", "-z", "127.0.0.1", "11111"], capture_output=True).returncode == 0:
            return
        time.sleep(0.05)


def stop_server():
    global SP
    if SP:
        SP.terminate(); SP.wait(5); SP = None


def mount():
    ms, rc, out, err = run(["/sbin/mount_nfs", "-o", OPTS, "localhost:/", MNT], None, 30)
    return ms, rc, err.strip()


os.makedirs(MNT, exist_ok=True)
unmount()
T = f"{B}/tree"; ADM = f"{REPO}/.git/worktrees/m2-tree"
try:
    # 1. mount time, fresh server each time, export = seed
    for i in range(N):
        start_server(SEED); time.sleep(0.5)
        ms, rc, err = mount()
        ok = run(["ls", MNT], None, 10)
        rec(op="mount", i=i, ms=ms, rc=rc, err=err, ls_rc=ok[1], ls_err=ok[3].strip()[:200])
        unmount(); stop_server()
        if rc != 0 or ok[1] != 0:
            rec(event="abort", reason="mount or ls failed"); sys.exit(1)
    # 2. per op: cold native, cold NFS, then warm (repeat) on each
    cold = {"native": [], "nfs": []}
    for op in ("rg", "status_minimal", "cc", "status_default"):
        n = N if op != "status_default" else 3
        if op != "rg":
            ratio = statistics.median(cold["nfs"]) / statistics.median(cold["native"])
            rec(event="kill_check", cold_rg_ratio=round(ratio, 2))
            if ratio > 3:
                rec(event="kill", reason=f"cold rg over NFS is {ratio:.1f}x native (> 3x); remaining ops skipped")
                break
        for i in range(n):
            make_tree(T, ADM)
            ms, rc, out, _ = OPS[op](T)
            warm = [OPS[op](T)[0] for _ in range(3)]
            rec(op=op, where="native", i=i, cold_ms=ms, rc=rc, out=out[:80].replace("\n", " ") if op == "rg" else len(out.splitlines()), warm_ms=warm)
            make_tree(T, ADM)
            start_server(T); time.sleep(0.5); m = mount()
            ms, rc, out, _ = OPS[op](MNT)
            warm = [OPS[op](MNT)[0] for _ in range(3)]
            rec(op=op, where="nfs", i=i, cold_ms=ms, rc=rc, out=out[:80].replace("\n", " ") if op == "rg" else len(out.splitlines()), warm_ms=warm, mount_ms=m[0])
            unmount(); stop_server()
            if op == "rg":
                cold["native"].append(next(r for r in [json.loads(l) for l in open(OUTF)][::-1] if r.get("where") == "native")["cold_ms"])
                cold["nfs"].append(ms)
finally:
    unmount(); stop_server()
    shutil.rmtree(T, ignore_errors=True); subprocess.run(["rm", "-rf", ADM])
    rec(event="cleanup", mounted=mounted())
print("DONE")
