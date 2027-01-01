#!/usr/bin/env python3
"""Measurement 2 follow-up (1 sample): is the 11.5 s cold minimal `git status` over NFS a rehash or per-file stat cost?
Records git child user/sys CPU, server CPU, and rg total match counts native vs NFS. Reuses m2_timing helpers by import."""
import sys, os, resource, subprocess, time
sys.argv = ["m2_timing.py", "1"]
src = open(os.path.expanduser("~/work/probes/m2_timing.py")).read().split("os.makedirs(MNT, exist_ok=True)")[0]
exec(src)
def ru(argv, cwd):
    r0 = resource.getrusage(resource.RUSAGE_CHILDREN); t = time.perf_counter()
    r = subprocess.run(argv, cwd=cwd, capture_output=True, text=True)
    r1 = resource.getrusage(resource.RUSAGE_CHILDREN)
    return dict(ms=round((time.perf_counter()-t)*1000,1), user_s=round(r1.ru_utime-r0.ru_utime,3), sys_s=round(r1.ru_stime-r0.ru_stime,3), out=r.stdout)
T = f"{B}/tree"; ADM = f"{REPO}/.git/worktrees/m2-tree"
os.makedirs(MNT, exist_ok=True); unmount()
try:
    make_tree(T, ADM)
    nat = ru([RG, "-c", "EXPORT_SYMBOL", "lib"], T)
    start_server(T); time.sleep(0.5); mount()
    nfs = ru([RG, "-c", "EXPORT_SYMBOL", "lib"], MNT)
    tot = lambda o: (len(o.splitlines()), sum(int(l.rsplit(":",1)[1]) for l in o.splitlines()))
    print("rg files,total native", tot(nat["out"]), "nfs", tot(nfs["out"]))
    unmount(); stop_server()
    make_tree(T, ADM); start_server(T); time.sleep(0.5); mount()
    idx = f"{ADM}/index"; m0 = os.stat(idx).st_mtime_ns
    srv0 = subprocess.run(["ps","-o","time=","-p",str(SP.pid)],capture_output=True,text=True).stdout.strip()
    s = ru(["git", *MINIMAL, "status", "--porcelain"], MNT)
    srv1 = subprocess.run(["ps","-o","time=","-p",str(SP.pid)],capture_output=True,text=True).stdout.strip()
    print("nfs minimal cold", {k: v for k, v in s.items() if k != "out"}, "lines", len(s["out"].splitlines()),
          "server cpu", srv0, "->", srv1, "index rewritten", os.stat(idx).st_mtime_ns != m0)
    s = ru(["git", *MINIMAL, "status", "--porcelain"], MNT); print("nfs minimal warm", {k: v for k, v in s.items() if k != "out"})
    t = time.perf_counter(); n = sum(len(f) for _, _, f in os.walk(MNT)); print("os.walk over NFS after status", n, "entries", round((time.perf_counter()-t)*1000,1), "ms")
finally:
    unmount(); stop_server(); shutil.rmtree(T, ignore_errors=True); subprocess.run(["rm","-rf",ADM]); print("mounted after cleanup:", mounted())
