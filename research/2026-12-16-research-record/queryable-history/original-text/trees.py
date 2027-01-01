"""Ordinary Git control. Rebuild identities without touching checkout, refs or real index."""
import hashlib, os, re, subprocess, tempfile, zipfile
from pathlib import Path
here=Path(__file__).resolve().parent
z=zipfile.ZipFile(here/'archive.zip')
base='6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b'
draft='7f0ad9d2aed32112f0d2e756b09ad1e5de0fa0c2'
def hashes(path):
    return {k:v for v,k in re.findall(r'^([0-9a-f]{64})  (.+)$',z.read(path).decode(),re.M)}
def digest(data):
    return hashlib.sha256(data).hexdigest()
stages={'M':'milestone-1','MP':'private-execution','MPL':'link-rebase','MPLW':'warm-pool'}
def rebuild():
    assert __debug__
    with tempfile.TemporaryDirectory(prefix='history-') as scratch:
        env=os.environ.copy()
        def git(*args, data=None):
            return subprocess.check_output(['git',*args],env=env,cwd=here.parents[1],input=data)
        env.update(GIT_ALTERNATE_OBJECT_DIRECTORIES=git('rev-parse','--path-format=absolute','--git-path','objects').decode().strip(),
                   GIT_OBJECT_DIRECTORY=scratch,GIT_INDEX_FILE=scratch+'/index')
        def apply(start,patch,*opts):
            git('read-tree',start)
            git('apply','--cached',*opts,'-',data=z.read(patch))
            return git('write-tree').decode().strip()
        def manifest(tree):
            files=git('diff','--name-only',base,tree).decode().splitlines()
            return {f:digest(git('show',tree+':'+f)) for f in files}
        trees={'B':git('rev-parse',base+'^{tree}').decode().strip(),
               'D':git('merge-tree','--write-tree',base,draft).decode().strip()}
        assert trees['D']=='2214dc80ca6ee0c7182f06d815829cb2202ba0e1'
        for state,folder in stages.items():
            tree=trees[state]=apply(base,folder+'/local.patch')
            inc={'MP':'private','MPL':'links','MPLW':'warm'}.get(state)
            if inc:
                assert apply(trees[state[:-1]],folder+'/'+inc+'.patch')==tree
            m=manifest(tree)
            recorded=hashes(folder+('/final-inputs.log' if state=='M' else '/inputs.log'))
            assert m==recorded,(state,set(m.items())^set(recorded.items()))
            print(state,len(m),'matched file digests',digest(z.read(folder+'/local.patch')))
        for state,opts in {'C':['vepo-cli/src/main.rs','vepo-mcp/src/lib.rs'],
                           'O':['vepo-project/src/*'],'CO':['*/src/*']}.items():
            trees[state]=apply(base,'milestone-1/local.patch',*('--include=crates/'+x for x in opts))
        assert manifest(trees['CO'])=={**manifest(trees['O']),**manifest(trees['C'])}
        for k,t in trees.items():
            paths=[here/d/(k+'.build') for d in ('out','next') if (here/d/(k+'.build')).is_file()]
            for p in paths:
                assert t==p.read_text().splitlines()[0].split()[1]
            print(k,t,'remote tree matched' if paths else 'archive')
        for state,old in [('MP','final-inputs'),('MPLW','artifact-regression-inputs')]:
            a=hashes(stages[state]+'/'+old+'.log')
            b=manifest(trees[state])
            print(state,old,'vs final differences',sorted(k for k in a.keys()|b.keys() if a.get(k)!=b.get(k)))
        return trees
if __name__=='__main__':
    rebuild()
