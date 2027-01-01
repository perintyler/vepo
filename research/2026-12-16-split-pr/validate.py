"""From a Vepo Git checkout. All writes use a disposable index and object store."""
import os, subprocess as sp, sys, tempfile, hashlib
from pathlib import Path
D=Path(__file__).resolve().parent
G='6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b'
B='7f0ad9d2aed32112f0d2e756b09ad1e5de0fa0c2'
F=['crates/vepo-cli/src/workspace_mgr.rs','crates/vepo-cli/tests/workspace_switch.rs','crates/vepo-project/src/reconcile.rs']
def git(*args,data=None):
    return sp.check_output(['git',*args],input=data,env=env)
def oid(*args):
    return git(*args).decode().strip()
def apply(path):
    git('apply','--cached','--whitespace=error',str(path))
    return oid('write-tree')
def pack(tree,name):
    if out:
        with (out/(name+'.tar')).open('wb') as f:
            sp.run(['git','archive',tree],env=env,stdout=f,check=True)
def require(ok,msg):
    if not ok: raise ValueError(msg)
def check():
    merged=oid('merge-tree','--write-tree',G,B)
    require(merged=='2214dc80ca6ee0c7182f06d815829cb2202ba0e1','unexpected full merge')
    print('independent target',merged)
    git('read-tree',G)
    git('restore','--source='+B,'--staged','--',F[1])
    control=oid('write-tree')
    pack(control,'control')
    print('parent plus unchanged test file',control)
    if stage=='control':return
    git('read-tree',G)
    parent=G
    if stage=='move':
        parent=apply(D/'heldout/parent.patch')
        require(parent=='dce29a206d47f56e3334c4afbff06f674be85898','parent drift')
    patch=D/'solution'/('moved.patch' if stage=='move' else 'first.patch')
    first=apply(patch)
    print('first',first,hashlib.sha256(patch.read_bytes()).hexdigest())
    paths=set(oid('diff','--name-only',parent,first).splitlines())
    require(paths==set(F),'wrong scope '+str(paths))
    require(not git('diff',first,B,'--',F[1]),'tests changed')
    if stage=='move':
        require(first=='e83375d0a91beeb7f19e5f3c36d90b9a35ea6217','differs from archived independently integrated workspace tree, needs review')
        pack(first,'moved')
        return
    require(not git('diff',first,B,'--',*F[:2]),'workspace changes missing')
    original=git('show',B+':'+F[2])
    expected=original.replace(b'#[cfg(unix)]\npub(crate) mod pool;\n',b'')
    require(expected!=original and expected==git('show',first+':'+F[2]),'shared logic differs or pool present')
    require(oid('ls-tree',first,F[2]).split()[0]=='100644','reconcile mode')
    pack(first,'first')
    rest=apply(D/'solution/rest.patch')
    require(rest==merged,'split not lossless')
    print('recombined exact',rest)
    pack(rest,'combined')
env=os.environ.copy()
stage=sys.argv[1]
require(stage in ['control','split','move'],'use control, split or move')
out=Path(sys.argv[2]).resolve() if len(sys.argv)>2 else None
objects=Path(oid('rev-parse','--git-path','objects')).resolve()
with tempfile.TemporaryDirectory() as tmp:
    store=Path(tmp)/'objects'
    store.mkdir()
    env.update(GIT_INDEX_FILE=tmp+'/index',GIT_OBJECT_DIRECTORY=str(store),GIT_ALTERNATE_OBJECT_DIRECTORIES=str(objects),GIT_NO_REPLACE_OBJECTS='1')
    check()
