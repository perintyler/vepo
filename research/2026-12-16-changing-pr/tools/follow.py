import shutil,sys,subprocess,os
from pathlib import Path
from trees import tree,git,D
S=Path(sys.argv[1])
def patch(dest,base,n):
    out=S/dest
    shutil.copytree(S/base,out,symlinks=True)
    git('apply','--no-index',str(D/'inputs'/(n+'.patch')),cwd=out,env=dict(os.environ,HOME=str(S),TMPDIR=str(S)))
    print(dest,tree(out).hex())
for args in [('U','G','U'),('stepU','C','CU'),('ctrlU','C','UCtl')]:patch(*args)
assert tree(S/'U')==tree(S/'stepU')
f='crates/vepo-cli/src/workspace_mgr.rs'
p=subprocess.run(['git','merge-file','-p','-L','U','-L','G','-L','B',*[str(S/n/f) for n in ('U','G','B')]],stdout=subprocess.PIPE)
print('workspace 3-way conflicts',p.returncode)
for i,l in enumerate(p.stdout.splitlines()):
    if l.startswith(b'<<<<<<<'):print(b'\n'.join(p.stdout.splitlines()[i:i+23]).decode())
assert p.returncode==0
shutil.copytree(S/'U',S/'J',symlinks=True)
(S/'J'/f).write_bytes(p.stdout)
f='crates/vepo-cli/tests/workspace_switch.rs'
assert (S/'U'/f).read_bytes()==(S/'G'/f).read_bytes()
shutil.copyfile(S/'B'/f,S/'J'/f)
f='crates/vepo-project/src/reconcile.rs'
assert (S/'U'/f).read_text()==(S/'G'/f).read_text().replace('pub mod native;','pub mod native;\npub mod source;')
(S/'J'/f).write_text((S/'B'/f).read_text().replace('#[cfg(unix)]\npub(crate) mod pool;','pub mod source;'))
print('J simulated',tree(S/'J').hex())
