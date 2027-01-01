"""From Slot 0. No indexes, refs or repository writes. Optional selected on-disk outputs via DEST."""
from pathlib import Path
import hashlib,os,subprocess,tempfile,tarfile,io,re,shutil
D=Path(__file__).resolve().parents[1]
G='6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b'
B='7f0ad9d2aed32112f0d2e756b09ad1e5de0fa0c2'
def git(*args,**kw): return subprocess.check_output(['git',*args],**kw)
def sha(kind,data):
    return hashlib.sha1(kind+b' '+str(len(data)).encode()+b'\0'+data).digest()
def tree(path):
    entries=[]
    for f in path.iterdir():
        if f.is_symlink(): mode='120000'; oid=sha(b'blob',os.readlink(f).encode())
        elif f.is_file(): mode='100755' if f.stat().st_mode&0o111 else '100644'; oid=sha(b'blob',f.read_bytes())
        elif f.is_dir(): mode='40000'; oid=tree(f)
        else: raise ValueError(f)
        entries.append((f.name+('/' if mode=='40000' else ''), (mode+' '+f.name).encode()+b'\0'+oid))
    return sha(b'tree',b''.join(x[1] for x in sorted(entries)))
def run():
    with tempfile.TemporaryDirectory() as t:
        root=Path(t)
        (root/'objects').mkdir()
        env=dict(os.environ,GIT_OBJECT_DIRECTORY=str(root/'objects'),GIT_ALTERNATE_OBJECT_DIRECTORIES=git('rev-parse','--path-format=absolute','--git-path','objects').decode().strip(),HOME=t,TMPDIR=t,GIT_CONFIG_NOSYSTEM='1')
        lift=git('merge-tree','--write-tree',G,B,env=env).decode().strip()
        print('draft lift',lift)
        archive=git('archive',G,env=env)
        hashes={}
        for name,seq in [('G',''),('B','D'),('M','M'),('P','P'),('L','L'),('W','W'),('C','C'),('stepP','M MP'),('stepL','M MP PL'),('stepW','M MP PL LW'),('stepC','M MP PL LW WC')]:
            out=root/name;out.mkdir()
            with tarfile.open(fileobj=io.BytesIO(archive)) as tar: tar.extractall(out,filter='data')
            for n in seq.split(): git('apply','--no-index',str(D/'inputs'/(n+'.patch')),cwd=out,env=env)
            h=hashes[name]=tree(out).hex()
            tests=out/'crates/vepo-cli/tests/verification_boundary.rs'
            files=[tests,*sorted(tests.with_suffix('').glob('*.rs'))] if tests.exists() else []
            print(name,h,'files',sum(f.is_file() for f in out.rglob('*')),'boundary literal test markers',[(f.name,f.read_text().count('#[test]')) for f in files])
            if name.startswith('step'): assert h==hashes[name[-1]]
            if name in ('G','B'): assert h==(lift if name=='B' else git('rev-parse',G+'^{tree}').decode().strip())
            if 'DEST' in os.environ and name in ('G','B','M','P','L','W','C'): shutil.copytree(out,Path(os.environ['DEST'])/name,symlinks=True)
if __name__=='__main__': run()
