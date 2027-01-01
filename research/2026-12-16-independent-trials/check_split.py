"""From the assigned Vepo Git checkout, supply candidate cumulative steps as ordered patch files."""
from pathlib import Path
import os, tempfile, sys, subprocess as sp, hashlib
base='6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b'
p=Path(__file__).resolve().parent/'split'/'candidate.patch'
expected='dce29a206d47f56e3334c4afbff06f674be85898'
if hashlib.sha256(p.read_bytes()).hexdigest()!='59f214d69d03e5d8e5cb1f36b5d7021a045299881203c5aab121bd648d08fb28':
    raise SystemExit('Source patch changed')
env=os.environ.copy()
def git(*args):
    return sp.check_output(['git',*args],env=env).decode().strip()
def apply(path):
    git('apply','--cached','--whitespace=nowarn',str(path.resolve()))
    tree=git('write-tree')
    print(path.name,tree)
    return tree
objects=Path(git('rev-parse','--git-path','objects')).resolve()
with tempfile.TemporaryDirectory() as tmp:
    store=Path(tmp)/'objects'
    store.mkdir()
    env.update(GIT_INDEX_FILE=tmp+'/index',GIT_OBJECT_DIRECTORY=str(store),GIT_ALTERNATE_OBJECT_DIRECTORIES=str(objects),GIT_NO_REPLACE_OBJECTS='1')
    git('read-tree',base)
    if apply(p)!=expected: raise SystemExit('Reference tree differs')
    if not sys.argv[1:]:
        print('Original verified. No proposed split supplied.')
        sys.exit()
    git('read-tree',base)
    for part in sys.argv[1:]: result=apply(Path(part))
    if result!=expected:
        print(git('diff','--stat',expected,result))
        raise SystemExit('Recombination differs')
    print('Recombined tree exactly matches the full input. This does not establish behavior.')
