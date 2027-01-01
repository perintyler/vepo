"""Compare refreshing a private Vue tree with reconciling it by checksum. No package scripts run."""
import os,time,tempfile,json,subprocess as sp
from pathlib import Path
import bench_guard
src=Path.home()/'.cache/vepo-bench/fixtures/vue/node_modules'
assert (src/'.pnpm/lock.yaml').is_file()
run=lambda *a: sp.run(a,capture_output=True,check=True).stdout
def seed(d):run("cp","-a","--reflink=auto",src,d)
def refresh(d):run("rm","-rf","--",d);seed(d)
def repair(d):run("rsync","-a","--checksum","--delete",str(src)+"/",str(d)+"/")
f=Path('vitest/package.json')
assert (src/f).is_file()
def mutate(d):
    path=d/f
    assert not path.samefile(src/f)
    meta=path.stat()
    content=path.read_bytes()
    path.write_bytes(b'!'+content[1:])
    os.utime(path,ns=(meta.st_atime_ns,meta.st_mtime_ns))
    (d/'.pnpm/added-by-a').write_bytes(b'x')
    (d/'.bin/vitest').unlink()
    (d/'.bin/vitest').symlink_to('missing')
s=bench_guard.Session('private-dependency-refresh').begin()
exit_code=1
try:
 with tempfile.TemporaryDirectory(dir=Path.home()) as tmp:
    d=Path(tmp)/'node_modules'
    seed(d)
    for i in range(3):
        for fn in ([refresh,repair] if i%2==0 else [repair,refresh]):
            mutate(d)
            start=time.monotonic()
            fn(d)
            ms=round((time.monotonic()-start)*1000,2)
            assert (d/f).read_bytes()==(src/f).read_bytes() and not (d/f).samefile(src/f)
            assert not (d/'.pnpm/added-by-a').exists()
            assert not run('rsync','-acin','--delete',str(src)+'/',str(d)+'/')
            print(json.dumps(dict(round=i,method=fn.__name__,ms=ms,verified=True)),flush=True)
 exit_code=0
finally:
 Path('renew.json').write_text(json.dumps(s.finish(exit_code),indent=2))
